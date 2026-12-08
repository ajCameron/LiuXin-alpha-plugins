"""Migration/simulation fixtures only. No retired plugin family is registered."""

from dataclasses import dataclass
from io import BytesIO
from os import PathLike
from pathlib import Path
from typing import BinaryIO

from LiuXin_alpha_plugins.api.drafts.retired import (
    GENERIC_PLUGIN_MIGRATION,
    DatabaseTrigger,
    FolderStoreBridge,
    RetiredPluginMigration,
)


@dataclass(frozen=True)
class LegacyPath:
    """A deliberately distinct address type, unrelated to a modern Store Location."""

    parts: tuple[str, ...] = ()


@dataclass(frozen=True)
class LegacyRow:
    name: str


class MemoryFolderBridge:
    """Read-only legacy translation example; caller owns the scratch directory."""

    def __init__(self, scratch: Path):
        self.scratch = scratch
        self.row = LegacyRow("example-store")
        self.files: dict[tuple[str, ...], bytes] = {
            ("books", "book.txt"): b"Legacy bytes"
        }

    def reload_fs_row(self, new_row: LegacyRow) -> None:
        self.row = new_row

    def direct_check_store(self) -> bool:
        return bool(self.row.name)

    def direct_get_file_stream(
        self, target_folder_loc: LegacyPath, file_name: str
    ) -> BinaryIO:
        location = self.direct_make_sub_object_location(target_folder_loc, file_name)
        return BytesIO(self.files[location.parts])

    def direct_get_scratch_file_copy(
        self, target_folder_loc: LegacyPath, target_file_name: str
    ) -> PathLike[str]:
        # The caller's TemporaryDirectory removes this copy after the demonstration.
        with self.direct_get_file_stream(target_folder_loc, target_file_name) as source:
            data = source.read()
        target = self.scratch / target_file_name
        with target.open("xb") as output:
            output.write(data)
        return target

    def direct_exists(self, location: LegacyPath) -> bool:
        return location.parts in self.files or any(
            key[: len(location.parts)] == location.parts for key in self.files
        )

    def direct_make_sub_object_location(
        self, self_location: LegacyPath, object_name: str
    ) -> LegacyPath:
        if (
            not object_name
            or object_name in {".", ".."}
            or any(c in object_name for c in "/\\:\x00")
        ):
            raise ValueError("Expected one legacy path component")
        return LegacyPath((*self_location.parts, object_name))

    def direct_get_parent_location(self, location: LegacyPath) -> LegacyPath:
        return LegacyPath(location.parts[:-1])  # Root's parent stays root.

    def direct_get_location_from_rows(
        self,
        folder_store_row: LegacyRow,
        folder_row_index: list[LegacyRow] | None = None,
        file_row: LegacyRow | None = None,
    ) -> LegacyPath:
        if folder_store_row != self.row:
            raise ValueError("Foreign store")
        location = LegacyPath()
        for row in [*(folder_row_index or ()), *([file_row] if file_row else ())]:
            location = self.direct_make_sub_object_location(location, row.name)
        return location


class TriggerSimulation:
    """Record explicit calls; no SQL, event dispatcher or transaction is created."""

    def __init__(self) -> None:
        self.conditions = {"after update": {"books"}}
        self.events: list[tuple[int, str]] = []

    @property
    def trigger_conditions(self) -> dict[str, set[str]]:
        return {key: set(value) for key, value in self.conditions.items()}

    def process_trigger_conditions(self) -> None:
        if "books" in self.conditions["after update"]:
            self.conditions["after update"] = {"book_title"}

    def pull(self, target_id: int, target_table: str) -> None:
        if target_table != "books":
            raise ValueError("Unknown table in simulation")
        self.events.append((target_id, target_table))


def folder_demo(root: Path) -> None:
    bridge: FolderStoreBridge[LegacyPath, LegacyRow] = MemoryFolderBridge(root)
    row = LegacyRow("example-store")
    bridge.reload_fs_row(row)
    assert bridge.direct_check_store()
    book = bridge.direct_get_location_from_rows(
        row, [LegacyRow("books")], LegacyRow("book.txt")
    )
    parent = bridge.direct_get_parent_location(book)
    assert book == bridge.direct_make_sub_object_location(parent, "book.txt")
    assert bridge.direct_exists(book)
    with bridge.direct_get_file_stream(parent, "book.txt") as stream:
        assert stream.read() == b"Legacy bytes"
    scratch = bridge.direct_get_scratch_file_copy(parent, "book.txt")
    assert Path(scratch).read_bytes() == b"Legacy bytes"


def trigger_demo() -> None:
    simulation = TriggerSimulation()
    trigger: DatabaseTrigger[dict[str, set[str]]] = simulation
    trigger.process_trigger_conditions()
    assert trigger.trigger_conditions == {"after update": {"book_title"}}
    trigger.pull(7, "books")
    assert simulation.events == [(7, "books")]


def migration_demo() -> None:
    """Review a replacement decision instead of implementing another generic ABC."""
    decision: RetiredPluginMigration = GENERIC_PLUGIN_MIGRATION
    assert decision.family == "abstract-plugin-api"
    assert decision.replacement == "api.drafts.application.ApplicationPlugin"
    assert "domain contract" in decision.reason
