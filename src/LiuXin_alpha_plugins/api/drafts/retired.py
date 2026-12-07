"""Migration sketches for retired interfaces; no runtime registers or executes them."""

from dataclasses import dataclass
from os import PathLike
from typing import BinaryIO, Protocol


@dataclass(frozen=True, slots=True)
class RetiredPluginMigration:
    """Explicit replacement decision for a duplicate legacy abstract API."""

    family: str
    replacement: str
    reason: str


GENERIC_PLUGIN_MIGRATION = RetiredPluginMigration(
    "abstract-plugin-api",
    "api.drafts.application.ApplicationPlugin",
    "Use the native application lifecycle plus the relevant domain contract; "
    "do not create another universal plugin superclass.",
)


class FolderStoreBridge[LegacyLocationT, RowT](Protocol):
    """Read/identity migration subset of the retired LocationDriver.

    LegacyLocationT is deliberately distinct from modern Store locations. There
    is no active host. Writes, scratch copies, cache objects and rename/delete
    operations require an explicit migration to api.storage, not name aliases.
    """

    def reload_fs_row(self, new_row: RowT) -> None: ...
    def direct_check_store(self) -> bool: ...
    def direct_get_file_stream(
        self, target_folder_loc: LegacyLocationT, file_name: str
    ) -> BinaryIO: ...
    def direct_get_scratch_file_copy(
        self, target_folder_loc: LegacyLocationT, target_file_name: str
    ) -> PathLike[str]: ...
    def direct_exists(self, location: LegacyLocationT) -> bool: ...
    def direct_make_sub_object_location(
        self, self_location: LegacyLocationT, object_name: str
    ) -> LegacyLocationT: ...
    def direct_get_parent_location(
        self, location: LegacyLocationT
    ) -> LegacyLocationT: ...
    def direct_get_location_from_rows(
        self,
        folder_store_row: RowT,
        folder_row_index: list[RowT] | None = None,
        file_row: RowT | None = None,
    ) -> LegacyLocationT: ...


class DatabaseTrigger[ConditionsT](Protocol):
    """Historical author hooks only; SQL trigger ownership stays with database drivers.

    ConditionsT keeps the old opaque condition shape explicit. No transaction,
    retry, dispatch or durability semantics can be inferred from this prototype.
    """

    @property
    def trigger_conditions(self) -> ConditionsT: ...
    def process_trigger_conditions(self) -> None: ...
    def pull(self, target_id: int, target_table: str) -> None: ...
