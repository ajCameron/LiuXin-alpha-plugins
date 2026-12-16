"""A small snapshot table authored entirely against the independent SDK."""

from typing import Any

from LiuXin_alpha_plugins.api.cache_backends.storage_tables_api.base_table_api import (
    TableMetadata,
)
from LiuXin_alpha_plugins.caches.storage_tables_api.single_table_api import (
    StorageCacheSingleTableBase,
)


class SnapshotTable(StorageCacheSingleTableBase[object]):
    """Borrow an opaque attachment and retain caller-independent row snapshots."""

    def __init__(self, attachment: object, rows: dict[int, dict[str, Any]]) -> None:
        super().__init__("books", attachment, TableMetadata("books", main_table=True))
        self._rows = {key: dict(value) for key, value in rows.items()}

    @property
    def row_ids(self) -> tuple[int, ...]:
        return tuple(self._rows)

    @property
    def id_column(self) -> str:
        return "id"

    @property
    def column_headings(self) -> list[str]:
        return ["id", "title"]

    @property
    def column_types(self) -> dict[str, str]:
        return {"id": "INTEGER", "title": "TEXT"}

    def has_id(self, table_id: int) -> bool:
        return table_id in self._rows

    def get_row_snapshot(self, table_id: int) -> dict[str, Any]:
        return dict(self._rows[table_id])

    def linked_to(self) -> tuple[str, ...]:
        return ()

    def get_values_for(self, column: str) -> tuple[Any, ...]:
        return tuple(row[column] for row in self._rows.values())

    def get_ids_for_value(self, column: str, value: Any) -> set[int]:
        return {key for key, row in self._rows.items() if row[column] == value}

    def get_unique_values(self, column: str) -> set[Any]:
        return set(self.get_values_for(column))

    def get_col_value_from_id(self, table_id: int) -> Any:
        return self._rows[table_id]["title"]

    def read(self, db: object) -> None:
        self.catalog = db

    def reload(self, db: object) -> None:
        self.read(db)
