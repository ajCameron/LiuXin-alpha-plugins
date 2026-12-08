"""New device design proposal: no recovered driver compatibility or working host."""

from collections.abc import Iterable
from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True, slots=True)
class DeviceIdentity:
    """
    Opaque per-driver ID; it must not be treated as a filesystem path.

    The identity is not a transport address, credential or proof that a device is
    connected.

    Example:
        Run ``python -m liuxin_api_example.draft_walkthrough device-drivers``
        for a standalone demonstration; see docs/drafts/devices.md.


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

    Read and write flags reserve features whose I/O APIs are not specified by this
    draft.

    Example:
        Run ``python -m liuxin_api_example.draft_walkthrough device-drivers``
        for a standalone demonstration; see docs/drafts/devices.md.


    :ivar enumerate_books: Whether the proposed inventory operation is advertised.
    :ivar read_books: Reserved read capability; no corresponding I/O API is specified.
    :ivar write_books: Reserved write capability; no corresponding I/O API is specified.
    """

    enumerate_books: bool = False
    read_books: bool = False
    write_books: bool = False


class DeviceSession[BookT](Protocol):
    """
    Session owned by the opener. close is idempotent; use after close must fail.

    Only inventory is proposed here. Upload/delete, pairing, transport and trust
    policies need a device host design before they can become authoring APIs.

    Example:
        Run ``python -m liuxin_api_example.draft_walkthrough device-drivers``
        for a standalone demonstration; see docs/drafts/devices.md.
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

        Only inventory is specified by this draft; true read/write flags do not
        provide an upload/download API.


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
        Run ``python -m liuxin_api_example.draft_walkthrough device-drivers``
        for a standalone demonstration; see docs/drafts/devices.md.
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
