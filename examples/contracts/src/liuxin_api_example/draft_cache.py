"""
Complete scalar-only draft cache example, with no application dependency.

The sample deliberately has no link tables. It demonstrates the full backend
port with simple mapping children, not a replacement for production cache child
classes or the application's composed CacheAPI.
"""

from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from types import MappingProxyType
from typing import Self

from LiuXin_alpha_plugins.api.drafts.caches import (
    CacheCapabilities,
    CacheFactory,
    StorageCache,
)


@dataclass
class MemoryCatalogue:
    titles: dict[int, str] = field(default_factory=dict)
    closed: bool = False


class ScalarCache:
    plugin_name = "draft-example"
    capabilities = CacheCapabilities()
    cache_type = "draft-example"

    def __init__(self, db: MemoryCatalogue | None):
        self.catalog = db
        self._rows: Mapping[int, str] = MappingProxyType({})
        self.is_loaded = False
        self.is_initialized = False

    @property
    def main_tables(self) -> Mapping[str, Mapping[int, str]]:
        self.assert_ready()
        return MappingProxyType({"books": self._rows})

    @property
    def link_tables(self) -> Mapping[tuple[str, str], object]:
        self.assert_ready()
        return MappingProxyType({})

    @property
    def fields(self) -> Mapping[str, str]:
        self.assert_ready()
        return MappingProxyType({"title": "title"})

    def query_view(self) -> Self:
        return self

    def assert_ready(self) -> None:
        if self.catalog is None or self.catalog.closed or not self.is_loaded:
            raise RuntimeError("Cache is not ready")

    def read(self, db: MemoryCatalogue | None = None) -> None:
        if db is not None:
            self.catalog = db
        if self.catalog is None or self.catalog.closed:
            raise RuntimeError("No open catalogue")
        self._rows = MappingProxyType(dict(self.catalog.titles))
        self.is_loaded = self.is_initialized = True

    reload = read
    read_tables = read
    initialize_tables = read
    read_fields = read
    initialize_fields = read

    def clear(self) -> None:
        self._rows = MappingProxyType({})
        self.is_loaded = self.is_initialized = False

    def detach_db(self) -> MemoryCatalogue | None:
        old = self.catalog
        self.catalog = None
        self.clear()
        return old

    def close(self) -> None:
        self.detach_db()

    def get_cached_value(
        self, owner_id: int, field_key: str, default_value: object = None
    ) -> object:
        self.get_field(field_key)
        return self._rows.get(owner_id, default_value)

    def get_cached_row_values(
        self, owner_id: int, field_keys: Sequence[str], default_value: object = None
    ) -> Sequence[object]:
        return tuple(
            self.get_cached_value(owner_id, key, default_value) for key in field_keys
        )

    def has_main_table(self, name: str) -> bool:
        return name in self.main_tables

    def get_main_table(self, name: str | Mapping[int, str]) -> Mapping[int, str]:
        self.assert_ready()
        if name is self._rows or name == "books":
            return self._rows
        raise KeyError(str(name))

    def iter_main_tables(self) -> Iterable[Mapping[int, str]]:
        return tuple(self.main_tables.values())

    def get_table(self, name: str) -> Mapping[int, str]:
        return self.get_main_table(name)

    def iter_tables(self) -> Iterable[Mapping[int, str]]:
        return self.iter_main_tables()

    def has_link_table(
        self,
        src_table: str | Mapping[int, str],
        dst_table: str | Mapping[int, str],
        table_type: str | None = None,
    ) -> bool:
        self.assert_ready()
        return False

    def get_link_table(
        self,
        src_table: str | Mapping[int, str],
        dst_table: str | Mapping[int, str],
        table_type: str | None = None,
    ) -> object:
        self.assert_ready()
        raise KeyError("The scalar example has no link tables")

    get_one_one_link_table = get_link_table
    get_one_many_link_table = get_link_table
    get_many_one_link_table = get_link_table
    get_many_many_link_table = get_link_table

    def get_link_rows_for_source(
        self,
        source_table: str | Mapping[int, str],
        source_id: int,
        target_table: str | Mapping[int, str],
        *,
        require_ordering: bool = False,
        type_filter: str | None = None,
    ) -> Sequence[object]:
        self.get_link_table(source_table, target_table)
        raise AssertionError("unreachable")

    def iter_link_tables(self) -> Iterable[object]:
        return tuple(self.link_tables.values())

    def has_field(self, name: str) -> bool:
        return name in self.fields

    def get_field(self, name: str) -> str:
        return self.fields[name]

    def iter_fields(self) -> Iterable[str]:
        return tuple(self.fields.values())

    def get_fields_for_table(self, table: str | Mapping[int, str]) -> Sequence[str]:
        self.get_main_table(table)
        return ("title",)

    def reload_main_table(
        self, name: str | Mapping[int, str], db: MemoryCatalogue | None = None
    ) -> None:
        self.get_main_table(name)
        self.read(db)

    def reload_ids(
        self,
        table: str | Mapping[int, str],
        ids: Iterable[int],
        db: MemoryCatalogue | None = None,
    ) -> None:
        self.get_main_table(table)
        if db is not None:
            # A new attachment needs a complete snapshot, not a mixture of DBs.
            self.read(db)
            return
        assert self.catalog is not None
        rows = dict(self._rows)
        for row_id in ids:
            if row_id in self.catalog.titles:
                rows[row_id] = self.catalog.titles[row_id]
            else:
                rows.pop(row_id, None)
        self._rows = MappingProxyType(rows)

    def reload_link_rows(
        self, link_table: str, row_ids: Iterable[int], db: MemoryCatalogue | None = None
    ) -> None:
        self.assert_ready()
        raise KeyError(link_table)

    def reload_link_table(
        self,
        src_table: str | Mapping[int, str],
        dst_table: str | Mapping[int, str],
        db: MemoryCatalogue | None = None,
        table_type: str | None = None,
    ) -> None:
        self.get_link_table(src_table, dst_table, table_type)

    def reload_field(self, name: str, db: MemoryCatalogue | None = None) -> None:
        self.get_field(name)
        self.read(db)

    def invalidate_table(self, table: str | Mapping[int, str]) -> None:
        self.reload_main_table(table)

    def invalidate_link_table(
        self,
        src_table: str | Mapping[int, str],
        dst_table: str | Mapping[int, str],
        table_type: str | None = None,
    ) -> None:
        self.get_link_table(src_table, dst_table, table_type)

    def invalidate_field(self, name: str) -> None:
        self.reload_field(name)

    def invalidate_ids(
        self, table: str | Mapping[int, str], ids: Iterable[int]
    ) -> None:
        self.reload_ids(table, ids)


def cache_factory() -> CacheFactory[
    MemoryCatalogue, StorageCache[MemoryCatalogue, Mapping[int, str], object, str, str]
]:
    """Type-checked structural conformance; does not instantiate or register."""
    return ScalarCache
