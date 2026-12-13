"""New device design proposal: no recovered driver compatibility or working host."""

__stability__ = "experimental"

from collections.abc import Iterable
from contextlib import AbstractContextManager
from dataclasses import dataclass
from typing import BinaryIO, Literal, Protocol

from LiuXin_alpha_plugins.api.execution import InvocationContext


@dataclass(frozen=True, slots=True)
class DeviceIdentity:
    """
    Opaque per-driver ID; it must not be treated as a filesystem path.

    The identity is not a transport address, credential or proof that a device is
    connected.

    Example:
        Run ``python -m liuxin_api_example.contract_walkthrough device-drivers``
        for a standalone demonstration; see docs/contracts/devices.md.


    :ivar driver: Driver identity that scopes ``device_id``.
    :ivar device_id: Opaque per-driver identifier, never a filesystem path.
    :ivar label: Human-readable device label.
    """

    driver: str
    device_id: str
    label: str


@dataclass(frozen=True, slots=True)
class DeviceCapabilities:
    """
    Advertise proposed device features without enabling any transport.

    Read and write flags require the corresponding optional DeviceReader and
    DeviceWriter implementations; advertising a flag alone supplies no I/O.

    Example:
        Run ``python -m liuxin_api_example.contract_walkthrough device-drivers``
        for a standalone demonstration; see docs/contracts/devices.md.


    :ivar enumerate_books: Whether the proposed inventory operation is advertised.
    :ivar read_books: Whether the session implements DeviceReader.
    :ivar write_books: Whether the session implements DeviceWriter.
    """

    enumerate_books: bool = False
    read_books: bool = False
    write_books: bool = False


class DeviceSession[BookT](Protocol):
    """
    Session owned by the opener. close is idempotent; use after close must fail.

    This base session specifies inventory. Optional read/write/delete/synchronisation
    protocols compose with it; pairing, transport and trust still require a host.

    Example:
        Run ``python -m liuxin_api_example.contract_walkthrough device-drivers``
        for a standalone demonstration; see docs/contracts/devices.md.
    """

    @property
    def identity(self) -> DeviceIdentity:
        """
        Return the opaque identity associated with this opened session.


        :return: The opaque identity associated with this opened session.
        """
        ...

    @property
    def capabilities(self) -> DeviceCapabilities:
        """
        Return this session's declared device operations.

        This base specifies inventory; read/write flags must agree with optional
        DeviceReader/DeviceWriter implementations validated by the host.


        :return: This session's declared device operations.
        """
        ...

    def books(self) -> Iterable[BookT]:
        """
        Iterate BookT inventory entries while the session remains open.

        BookT belongs to the chosen host schema. Iteration may be lazy, so keep the
        session alive until consumption finishes; propagate transport/cancellation errors.


        :return: Iterable of BookT inventory entries while the session remains open.
        """
        ...

    def close(self) -> None:
        """
        Release session-owned resources; repeated close calls must be harmless.

        Subsequent operations must fail rather than silently reconnecting.


        :return: ``None``.
        """
        ...


class DeviceDriver[SessionT](Protocol):
    """
    Propose explicit discovery and session opening for a future device host.

    SessionT must implement the chosen session contract. There is no compatible
    legacy implementation or automatic discovery in this SDK.

    Example:
        Run ``python -m liuxin_api_example.contract_walkthrough device-drivers``
        for a standalone demonstration; see docs/contracts/devices.md.
    """

    def detect(self) -> Iterable[DeviceIdentity]:
        """
        Enumerate candidate identities without opening persistent device sessions.

        This is a new proposal, not a hardware discovery implementation. The host
        must define probing permissions, transport timeouts and stale-identity handling.


        :return: Iterable of candidate identities; no persistent sessions are opened.
        """
        ...

    def open(self, identity: DeviceIdentity) -> SessionT:
        """
        Open a caller-owned SessionT for identity recognized by this driver.

        Reject foreign/stale identities instead of interpreting device_id as a path.
        On partial connection failure, release any transport resources already opened.


        :param identity: Candidate identity belonging to this driver; foreign or stale
            identities must fail.
        :return: Caller-owned session for the requested device identity.
        """
        ...


@dataclass(frozen=True, slots=True)
class DeviceBookReference:
    """
    Book identity scoped to one device; never a host filesystem path.


    :ivar device: Owning device identity.
    :ivar book_id: Opaque device-local book identifier.
    """

    device: DeviceIdentity
    book_id: str


@dataclass(frozen=True, slots=True)
class TransferRequest:
    """
    Upload intent. The source stream is passed separately and remains borrowed.


    :ivar name: Suggested device filename, validated by the device adapter.
    :ivar format: Content format selector.
    :ivar expected_bytes: Expected byte count, or None if unknown.
    """

    name: str
    format: str
    expected_bytes: int | None


@dataclass(frozen=True, slots=True)
class TransferResult:
    """
    Detached transfer outcome. Retained effects are explicit even on cancellation.


    :ivar status: Terminal transfer status.
    :ivar book: Published or partially retained book, if any.
    :ivar bytes_transferred: Nonnegative number of accepted bytes.
    :ivar diagnostics: Failure or partial-effect details.
    """

    status: Literal["completed", "cancelled", "failed"]
    book: DeviceBookReference | None
    bytes_transferred: int
    diagnostics: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class DeviceChangeResult:
    """
    Outcome of delete or synchronisation; never imply whole-device rollback.


    :ivar status: Terminal operation status.
    :ivar changed: Books whose changes completed.
    :ivar diagnostics: Failure or partial-effect details.
    """

    status: Literal["completed", "cancelled", "failed"]
    changed: tuple[DeviceBookReference, ...]
    diagnostics: tuple[str, ...]


class DeviceDisconnected(ConnectionError):
    """
    The session lost its device. Calls fail until a new session is explicitly opened.
    """


class DeviceReader(Protocol):
    """
    Optional read capability on a device session; unrelated to inventory flags.
    """

    def open_book(
        self, book: DeviceBookReference, context: InvocationContext
    ) -> AbstractContextManager[BinaryIO]:
        """
        Open device bytes while the session remains alive.
        Reject foreign identities. The returned context closes its stream on every path.


        :param book: Scoped device book.
        :param context: Borrowed invocation services.
        :return: Owned stream context.
        """
        ...


class DeviceWriter(Protocol):
    """
    Optional upload capability. Source stream ownership never transfers.
    """

    def upload(
        self, request: TransferRequest, source: BinaryIO, context: InvocationContext
    ) -> TransferResult:
        """
        Upload and return explicit completed/partial effects.
        Check cancellation between chunks. Disconnection before effects raises
        DeviceDisconnected; after retained effects return a failed receipt.


        :param request: Captured upload intent.
        :param source: Borrowed input stream; do not close it.
        :param context: Borrowed execution services.
        :return: Terminal transfer receipt.
        """
        ...


class DeviceDeletion(Protocol):
    """
    Optional device deletion capability.
    """

    def delete(
        self, books: tuple[DeviceBookReference, ...], context: InvocationContext
    ) -> DeviceChangeResult:
        """
        Delete selected books; reject foreign identities before changing anything.


        :param books: Device-scoped book identities.
        :param context: Borrowed execution services.
        :return: Completed changes and terminal status.
        """
        ...


class DeviceSynchronisation[MetadataT](Protocol):
    """
    Optional device metadata and collection synchronisation capability.
    """

    def update(
        self,
        book: DeviceBookReference,
        metadata: MetadataT,
        collections: tuple[str, ...],
        context: InvocationContext,
    ) -> DeviceChangeResult:
        """
        Update a device record. Metadata and collection semantics belong to the driver.
        Report completed effects if only part of the update succeeds.


        :param book: Device-scoped book identity.
        :param metadata: Detached desired metadata.
        :param collections: Desired collection membership.
        :param context: Borrowed execution services.
        :return: Completed changes and terminal status.
        """
        ...
