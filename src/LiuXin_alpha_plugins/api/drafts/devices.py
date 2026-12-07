"""New device design proposal: no recovered driver compatibility or working host."""

from collections.abc import Iterable
from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True, slots=True)
class DeviceIdentity:
    """Opaque per-driver ID; it must not be treated as a filesystem path."""

    driver: str
    device_id: str
    label: str


@dataclass(frozen=True, slots=True)
class DeviceCapabilities:
    enumerate_books: bool = False
    read_books: bool = False
    write_books: bool = False


class DeviceSession[BookT](Protocol):
    """Session owned by the opener. close is idempotent; use after close must fail.

    Only inventory is proposed here. Upload/delete, pairing, transport and trust
    policies need a device host design before they can become authoring APIs.
    """

    @property
    def identity(self) -> DeviceIdentity: ...
    @property
    def capabilities(self) -> DeviceCapabilities: ...
    def books(self) -> Iterable[BookT]: ...
    def close(self) -> None: ...


class DeviceDriver[SessionT](Protocol):
    def detect(self) -> Iterable[DeviceIdentity]: ...
    def open(self, identity: DeviceIdentity) -> SessionT: ...
