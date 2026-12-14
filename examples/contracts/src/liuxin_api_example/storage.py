"""A small read-only backend demonstrating separate driver and Store identities."""

from collections.abc import Iterator
from io import BytesIO
from typing import BinaryIO
from uuid import uuid4

from LiuXin_alpha_plugins.api.storage import (
    Digest,
    EnumerationCompleteness,
    FileInfo,
    Location,
    StorageNotFound,
    StoragePreconditionFailed,
    StorageUnavailable,
    StoreCapabilities,
    StoreReadOnly,
    StoreStatus,
    WriteMode,
)
from LiuXin_alpha_plugins.api.storage.drivers import (
    DriverCapabilities,
    DriverObjectAddress,
    DriverObjectAddressInput,
    DriverObjectInfo,
    DriverStatus,
    ScopedDriverObjectAddressChecker,
)
from LiuXin_alpha_plugins.api.storage.placement_hints_api import StoragePlacementHints
from LiuXin_alpha_plugins.api.storage.stores import (
    StorageBackendDescriptor,
    StoreAPI,
    StoreConfiguration,
    StoreConstructionContext,
    WriteSessionAPI,
)
from LiuXin_alpha_plugins.storage import StorageDriverBase, StoreBase


class MemoryDriver(StorageDriverBase[DriverObjectAddress]):
    def __init__(self, data: dict[str, bytes]) -> None:
        self.data = dict(data)
        self._checker = ScopedDriverObjectAddressChecker(DriverObjectAddress, uuid4())
        self._available = False

    @property
    def root_uri(self) -> str:
        return "example-memory://"

    @property
    def object_address_checker(
        self,
    ) -> ScopedDriverObjectAddressChecker[DriverObjectAddress]:
        return self._checker

    @property
    def capabilities(self) -> DriverCapabilities:
        return DriverCapabilities(
            range_reads=True, enumeration=EnumerationCompleteness.UNAVAILABLE
        )

    def parse_object_address(
        self, identifier: DriverObjectAddressInput[DriverObjectAddress]
    ) -> DriverObjectAddress:
        if isinstance(identifier, DriverObjectAddress):
            return self._checker(identifier)
        return DriverObjectAddress(str(identifier), self._checker.address_space_uuid)

    def startup(self) -> DriverStatus:
        self._available = True
        return self.status()

    def status(self) -> DriverStatus:
        return DriverStatus(available=self._available, writable=False)

    def probe(self) -> DriverStatus:
        return self.status()

    def close(self) -> None:
        self._available = False

    def _bytes(self, address: DriverObjectAddress) -> bytes:
        self._checker(address)
        if not self._available:
            raise StorageUnavailable("Start the example driver before reading")
        try:
            return self.data[address.value]
        except KeyError:
            raise StorageNotFound(address.value) from None

    def stat(
        self, object_address: DriverObjectAddress
    ) -> DriverObjectInfo[DriverObjectAddress]:
        return DriverObjectInfo(object_address, size=len(self._bytes(object_address)))

    def open_read(
        self,
        object_address: DriverObjectAddress,
        *,
        offset: int = 0,
        length: int | None = None,
        if_version: str | None = None,
    ) -> BinaryIO:
        if offset < 0 or (length is not None and length < 0):
            raise ValueError("Read bounds must be nonnegative")
        if if_version is not None:
            raise StoragePreconditionFailed("The example has no version tokens")
        data = self._bytes(object_address)
        return BytesIO(
            data[offset:] if length is None else data[offset : offset + length]
        )


class MemoryStore(StoreBase):
    def __init__(self, configuration: StoreConfiguration) -> None:
        self._configuration = configuration
        self.driver = MemoryDriver({"book.txt": b"An example book"})

    @property
    def configuration(self) -> StoreConfiguration:
        return self._configuration

    @property
    def capabilities(self) -> StoreCapabilities:
        return StoreCapabilities(
            create=False,
            replace=False,
            delete=False,
            atomic_publish=False,
            range_reads=True,
            stat_digest_authoritative=False,
            enumeration=EnumerationCompleteness.COMPLETE,
        )

    def location(self, *tokens: str) -> Location:
        return Location(self.configuration.store_uuid, "/".join(tokens))

    def startup(self) -> StoreStatus:
        self.driver.startup()
        return self.status()

    def status(self, *, refresh: bool = False) -> StoreStatus:
        return StoreStatus(available=self.driver.status().available, writable=False)

    def probe(self) -> StoreStatus:
        return self.status()

    def close(self) -> None:
        self.driver.close()

    def stat(self, location: Location) -> FileInfo:
        self.require_location(location)
        info = self.driver.stat(self.driver.parse_object_address(location.key))
        assert info.size is not None
        return FileInfo(location, info.size)

    def open_read(
        self,
        location: Location,
        *,
        offset: int = 0,
        length: int | None = None,
        if_version: str | None = None,
    ) -> BinaryIO:
        self.require_location(location)
        return self.driver.open_read(
            self.driver.parse_object_address(location.key),
            offset=offset,
            length=length,
            if_version=if_version,
        )

    def iter_locations(self, *, prefix: Location | None = None) -> Iterator[Location]:
        if prefix is not None:
            self.require_location(prefix)
        for key in self.driver.data:
            if prefix is None or key.startswith(prefix.key):
                yield self.location(key)

    def begin_write(
        self,
        location: Location,
        *,
        mode: WriteMode = WriteMode.CREATE_ONLY,
        expected_size: int | None = None,
        expected_digest: Digest | None = None,
        placement_hints: StoragePlacementHints | None = None,
    ) -> WriteSessionAPI:
        raise StoreReadOnly("The example Store is read-only")

    def delete(
        self,
        location: Location,
        *,
        missing_ok: bool = False,
        if_version: str | None = None,
    ) -> None:
        raise StoreReadOnly("The example Store is read-only")


def build_store(
    configuration: StoreConfiguration, context: StoreConstructionContext
) -> StoreAPI:
    return MemoryStore(configuration)


BACKEND = StorageBackendDescriptor(
    kind="api_example",
    label="SDK memory example",
    builder=build_store,
    read_only_default=True,
    supports_folders=False,
)
