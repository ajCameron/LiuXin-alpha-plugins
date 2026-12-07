"""Draft storage-cache backend surface; the composed application CacheAPI stays host-owned.

Database, table, link, field and cardinality objects remain explicit parameters.
No host enum/dataclass identity is implied. Registers/loaders and child mutation
transactions remain host-owned; see docs/drafts.md before attempting an adapter.
"""

from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from typing import Optional, Protocol, Self, Union


class CacheCapabilitiesView(Protocol):
    @property
    def live_reads(self) -> bool: ...
    @property
    def live_child_objects(self) -> bool: ...
    @property
    def vectorized_helpers(self) -> bool: ...
    @property
    def requires_reload_for_external_changes(self) -> bool: ...


@dataclass(frozen=True, slots=True)
class CacheCapabilities:
    """Defaults describe snapshots. Flags are declarations, not verified guarantees."""

    live_reads: bool = False
    live_child_objects: bool = False
    vectorized_helpers: bool = False
    requires_reload_for_external_changes: bool = True


@dataclass(frozen=True, slots=True)
class CacheRegistration:
    """Passive counterpart of the existing registry record; registration is explicit."""

    canonical_name: str
    cache_module: str
    cache_attr: str = "StorageCache"
    package_dir: str | None = None
    aliases: tuple[str, ...] = ()


class CacheFactory[DatabaseT, CacheT](Protocol):
    def __call__(self, db: DatabaseT | None) -> CacheT: ...


class StorageCache[DatabaseT, TableT, LinkT, FieldT, TableKindT](Protocol):
    """Complete public backend method surface, excluding constructor/private helpers.

    Database handles are borrowed. close/detach_db never close the database.
    query_view is borrowed and must not be closed independently. read/reload
    establish readiness; clear removes cached data; assert_ready rejects an
    unattached or unloaded cache. Invalidation must preserve dependency freshness.
    Child objects may be snapshots even when ordinary reads are live; honor both
    capability flags. Specific cardinality returns share LinkT in this draft:
    specialize it with a union or expose richer child contracts in an adapter.
    """

    @property
    def main_tables(self) -> Mapping[str, TableT]: ...

    @property
    def link_tables(self) -> Mapping[tuple[str, str], LinkT]: ...

    @property
    def fields(self) -> Mapping[str, FieldT]: ...

    def query_view(self) -> Self: ...

    @property
    def catalog(self) -> Optional[DatabaseT]: ...

    @catalog.setter
    def catalog(self, database: Optional[DatabaseT]) -> None: ...

    @property
    def cache_type(self) -> str: ...

    @property
    def capabilities(self) -> CacheCapabilitiesView: ...

    @property
    def is_loaded(self) -> bool: ...

    @property
    def is_initialized(self) -> bool: ...

    def assert_ready(self) -> None: ...

    def read(self, db: Optional[DatabaseT] = None) -> None: ...

    def reload(self, db: Optional[DatabaseT] = None) -> None: ...

    def clear(self) -> None: ...

    def detach_db(self) -> Optional[DatabaseT]: ...

    def close(self) -> None: ...

    def read_tables(self, db: Optional[DatabaseT] = None) -> None: ...

    def initialize_tables(self, db: Optional[DatabaseT] = None) -> None: ...

    def read_fields(self, db: Optional[DatabaseT] = None) -> None: ...

    def initialize_fields(self, db: Optional[DatabaseT] = None) -> None: ...

    def get_cached_value(
        self, owner_id: int, field_key: str, default_value: object = None
    ) -> object: ...

    def get_cached_row_values(
        self, owner_id: int, field_keys: Sequence[str], default_value: object = None
    ) -> Sequence[object]: ...

    def has_main_table(self, name: str) -> bool: ...

    def get_main_table(self, name: Union[str, TableT]) -> TableT: ...

    def iter_main_tables(self) -> Iterable[TableT]: ...

    def get_table(self, name: str) -> TableT: ...

    def iter_tables(self) -> Iterable[TableT]: ...

    def has_link_table(
        self,
        src_table: Union[str, TableT],
        dst_table: Union[str, TableT],
        table_type: Optional[TableKindT] = None,
    ) -> bool: ...

    def get_link_table(
        self,
        src_table: Union[str, TableT],
        dst_table: Union[str, TableT],
        table_type: Optional[TableKindT] = None,
    ) -> LinkT: ...

    def get_link_rows_for_source(
        self,
        source_table: Union[str, TableT],
        source_id: int,
        target_table: Union[str, TableT],
        *,
        require_ordering: bool = False,
        type_filter: Optional[str] = None,
    ) -> Sequence[object]: ...

    def get_one_one_link_table(
        self, src_table: Union[str, TableT], dst_table: Union[str, TableT]
    ) -> LinkT: ...

    def get_one_many_link_table(
        self, src_table: Union[str, TableT], dst_table: Union[str, TableT]
    ) -> LinkT: ...

    def get_many_one_link_table(
        self, src_table: Union[str, TableT], dst_table: Union[str, TableT]
    ) -> LinkT: ...

    def get_many_many_link_table(
        self, src_table: Union[str, TableT], dst_table: Union[str, TableT]
    ) -> LinkT: ...

    def iter_link_tables(self) -> Iterable[LinkT]: ...

    def has_field(self, name: str) -> bool: ...

    def get_field(self, name: Union[str, FieldT]) -> FieldT: ...

    def iter_fields(self) -> Iterable[FieldT]: ...

    def get_fields_for_table(self, table: Union[str, TableT]) -> Sequence[FieldT]: ...

    def reload_main_table(
        self, name: Union[str, TableT], db: Optional[DatabaseT] = None
    ) -> None: ...

    def reload_ids(
        self,
        table: Union[str, TableT],
        ids: Iterable[int],
        db: Optional[DatabaseT] = None,
    ) -> None: ...

    def reload_link_rows(
        self, link_table: str, row_ids: Iterable[int], db: DatabaseT | None = None
    ) -> None: ...

    def reload_link_table(
        self,
        src_table: Union[str, TableT],
        dst_table: Union[str, TableT],
        db: Optional[DatabaseT] = None,
        table_type: Optional[TableKindT] = None,
    ) -> None: ...

    def reload_field(
        self, name: Union[str, FieldT], db: Optional[DatabaseT] = None
    ) -> None: ...

    def invalidate_table(self, table: Union[str, TableT]) -> None: ...

    def invalidate_link_table(
        self,
        src_table: Union[str, TableT],
        dst_table: Union[str, TableT],
        table_type: Optional[TableKindT] = None,
    ) -> None: ...

    def invalidate_field(self, name: Union[str, FieldT]) -> None: ...

    def invalidate_ids(self, table: Union[str, TableT], ids: Iterable[int]) -> None: ...


class CacheTable[DatabaseT](Protocol):
    """Common child loading port. The borrowed catalog may be detached by its parent."""

    @property
    def catalog(self) -> DatabaseT | None: ...
    @catalog.setter
    def catalog(self, db: DatabaseT | None) -> None: ...
    def read(self, db: DatabaseT) -> None: ...
    def reload(self, db: DatabaseT) -> None: ...
    @property
    def column_headings(self) -> list[str]: ...
    @property
    def column_types(self) -> dict[str, str]: ...


class MainTable[DatabaseT, ValueT](CacheTable[DatabaseT], Protocol):
    @property
    def row_ids(self) -> Sequence[int]: ...
    @property
    def id_column(self) -> str: ...
    def has_id(self, table_id: int) -> bool: ...
    def get_row_snapshot(self, table_id: int) -> dict[str, ValueT]: ...
    def linked_to(self) -> Iterable[str]: ...
    def get_values_for(self, column: str) -> Sequence[ValueT]: ...
    def get_unique_values(self, column: str) -> set[ValueT]: ...
    def get_ids_for_value(self, column: str, value: ValueT) -> set[int]: ...
    def get_col_value_from_id(self, table_id: int) -> ValueT: ...


class CacheField[DatabaseT, TableT](Protocol):
    """Common child refresh port; cardinality-specific getters/updates remain generic."""

    @property
    def field_key(self) -> str: ...
    def read(self, db: DatabaseT) -> None: ...
    def get_main_table(self, name: str | TableT) -> TableT: ...
    def refresh_ids(self, ids: Iterable[int], db: DatabaseT | None = None) -> None: ...
    def remove_ids(self, ids: Iterable[int]) -> None: ...


class LinkTable[TableKindT](Protocol):
    """Link identity port. Cardinality-specific update batches are not redefined."""

    @property
    def table_type(self) -> TableKindT: ...
    @property
    def priority(self) -> bool: ...
    @property
    def typed(self) -> bool: ...
    @property
    def primary_table(self) -> str: ...
    @property
    def secondary_table(self) -> str: ...
    @property
    def designated_secondary_col(self) -> str: ...
    def get_primary_id_secondary_value_id_map(self) -> dict[int, int]: ...
    def get_secondary_id_primary_id_map(self) -> dict[int, int]: ...
