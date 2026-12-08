"""New device design proposal: no recovered driver compatibility or working host."""

from collections.abc import Iterable
from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True, slots=True)
class DeviceIdentity:
    """Opaque per-driver ID; it must not be treated as a filesystem path.

    Attributes:
        driver scopes device_id to one driver; label is display text. The identity
        is not a transport address, credential or proof that a device is connected.

    Example:
        Run ``python -m liuxin_api_example.draft_walkthrough device-drivers``
        for a standalone demonstration; see docs/drafts/devices.md.
    """

    driver: str
    device_id: str
    label: str


@dataclass(frozen=True, slots=True)
class DeviceCapabilities:
    """Advertise proposed device features without enabling any transport.

    Attributes:
        enumerate_books controls inventory support. read_books/write_books reserve
        feature declarations, but their I/O APIs are not specified by this draft.

    Example:
        Run ``python -m liuxin_api_example.draft_walkthrough device-drivers``
        for a standalone demonstration; see docs/drafts/devices.md.
    """

    enumerate_books: bool = False
    read_books: bool = False
    write_books: bool = False


class DeviceSession[BookT](Protocol):
    """Session owned by the opener. close is idempotent; use after close must fail.

    Only inventory is proposed here. Upload/delete, pairing, transport and trust
    policies need a device host design before they can become authoring APIs.

    Example:
        Run ``python -m liuxin_api_example.draft_walkthrough device-drivers``
        for a standalone demonstration; see docs/drafts/devices.md.
    """

    @property
    def identity(self) -> DeviceIdentity:
        """Return the opaque identity associated with this opened session."""
        ...

    @property
    def capabilities(self) -> DeviceCapabilities:
        """Return this session's declared device operations.

        Only inventory is specified by this draft; true read/write flags do not
        provide an upload/download API.
        """
        ...

    def books(self) -> Iterable[BookT]:
        """Iterate BookT inventory entries while the session remains open.

        BookT belongs to the chosen host schema. Iteration may be lazy, so keep the
        session alive until consumption finishes; propagate transport/cancellation errors.
        """
        ...

    def close(self) -> None:
        """Release session-owned resources; repeated close calls must be harmless.

        Subsequent operations must fail rather than silently reconnecting.
        """
        ...


class DeviceDriver[SessionT](Protocol):
    """Propose explicit discovery and session opening for a future device host.

    SessionT must implement the chosen session contract. There is no compatible
    legacy implementation or automatic discovery in this SDK.

    Example:
        Run ``python -m liuxin_api_example.draft_walkthrough device-drivers``
        for a standalone demonstration; see docs/drafts/devices.md.
    """

    def detect(self) -> Iterable[DeviceIdentity]:
        """Enumerate candidate identities without opening persistent device sessions.

        This is a new proposal, not a hardware discovery implementation. The host
        must define probing permissions, transport timeouts and stale-identity handling.
        """
        ...

    def open(self, identity: DeviceIdentity) -> SessionT:
        """Open a caller-owned SessionT for identity recognized by this driver.

        Reject foreign/stale identities instead of interpreting device_id as a path.
        On partial connection failure, release any transport resources already opened.
        """
        ...
