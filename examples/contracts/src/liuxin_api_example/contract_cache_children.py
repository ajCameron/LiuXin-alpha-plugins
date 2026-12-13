"""Small child-port examples, separate from the scalar backend's mapping children."""

from collections.abc import Iterable, Sequence

from LiuXin_alpha_plugins.api.caches import (
    CacheField,
    CacheTable,
    LinkTable,
    MainTable,
)
from liuxin_api_example.contract_cache import MemoryCatalogue


class Titles:
    """A title snapshot attached to a borrowed in-memory catalogue."""

    def __init__(self) -> None:
        self.catalog: MemoryCatalogue | None = None
        self.rows: dict[int, str] = {}

    def read(self, db: MemoryCatalogue) -> None:
        if db.closed:
            raise RuntimeError("Catalogue closed")
        self.catalog = db
        self.rows = dict(db.titles)

    def reload(self, db: MemoryCatalogue) -> None:
        self.read(db)

    @property
    def column_headings(self) -> list[str]:
        return ["id", "title"]

    @property
    def column_types(self) -> dict[str, str]:
        return {"id": "integer", "title": "text"}

    @property
    def row_ids(self) -> Sequence[int]:
        return tuple(self.rows)

    @property
    def id_column(self) -> str:
        return "id"

    def has_id(self, table_id: int) -> bool:
        return table_id in self.rows

    def get_row_snapshot(self, table_id: int) -> dict[str, object]:
        return {"id": table_id, "title": self.rows[table_id]}

    def linked_to(self) -> Iterable[str]:
        return ()

    def get_values_for(self, column: str) -> Sequence[object]:
        if column == "id":
            return tuple(self.rows)
        if column == "title":
            return tuple(self.rows.values())
        raise KeyError(column)

    def get_unique_values(self, column: str) -> set[object]:
        return set(self.get_values_for(column))

    def get_ids_for_value(self, column: str, value: object) -> set[int]:
        return {
            row_id
            for row_id in self.rows
            if self.get_row_snapshot(row_id)[column] == value
        }

    def get_col_value_from_id(self, table_id: int) -> object:
        return self.rows[table_id]


class TitleField:
    """A field snapshot whose removal affects the field cache, not the database."""

    field_key = "title"

    def __init__(self, table: Titles) -> None:
        self.table = table
        self.values: dict[int, str] = {}

    def read(self, db: MemoryCatalogue) -> None:
        self.table.read(db)
        self.values = dict(self.table.rows)

    def get_main_table(self, name: str | Titles) -> Titles:
        if name == "books" or name is self.table:
            return self.table
        raise KeyError(str(name))

    def refresh_ids(
        self, ids: Iterable[int], db: MemoryCatalogue | None = None
    ) -> None:
        attachment = db if db is not None else self.table.catalog
        if attachment is None or attachment.closed:
            raise RuntimeError("No open catalogue")
        for row_id in ids:
            if row_id in attachment.titles:
                self.values[row_id] = attachment.titles[row_id]
            else:
                self.values.pop(row_id, None)

    def remove_ids(self, ids: Iterable[int]) -> None:
        for row_id in ids:
            self.values.pop(row_id, None)


class OneLink:
    """An isolated singular relationship, not a relationship mutation engine."""

    table_type = "one-one"
    priority = False
    typed = False
    primary_table = "books"
    secondary_table = "covers"
    designated_secondary_col = "id"

    def get_primary_id_secondary_value_id_map(self) -> dict[int, int]:
        return {1: 2}

    def get_secondary_id_primary_id_map(self) -> dict[int, int]:
        return {2: 1}


def child_demo() -> None:
    db = MemoryCatalogue({1: "Title"})
    titles = Titles()
    base: CacheTable[MemoryCatalogue] = titles
    table: MainTable[MemoryCatalogue, object] = titles
    field: CacheField[MemoryCatalogue, Titles] = TitleField(titles)
    link: LinkTable[str] = OneLink()
    base.read(db)
    field.read(db)
    snapshot = table.get_row_snapshot(1)
    db.titles[1] = "Changed"
    field.refresh_ids([1])
    table.reload(db)
    assert snapshot["title"] == "Title" and table.get_col_value_from_id(1) == "Changed"
    assert table.has_id(1) and table.get_ids_for_value("title", "Changed") == {1}
    assert table.get_unique_values("title") == {"Changed"}
    assert table.id_column == "id" and base.column_types["title"] == "text"
    assert table.row_ids == (1,) and base.column_headings == ["id", "title"]
    assert not tuple(table.linked_to()) and field.get_main_table("books") is titles
    field.remove_ids([1])
    assert db.titles == {1: "Changed"}
    assert link.get_primary_id_secondary_value_id_map() == {1: 2}
    assert link.get_secondary_id_primary_id_map() == {2: 1}
    base.catalog = None
    assert not db.closed
