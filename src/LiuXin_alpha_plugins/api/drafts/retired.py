"""Migration sketches for retired interfaces; no runtime registers or executes them."""

from dataclasses import dataclass
from os import PathLike
from typing import BinaryIO, Protocol


@dataclass(frozen=True, slots=True)
class RetiredPluginMigration:
    """Explicit replacement decision for a duplicate legacy abstract API.

    Attributes:
        family names the retired interface, replacement identifies its proposed
        destination, and reason records why the old interface should stay inactive.

    Example:
        Run ``python -m liuxin_api_example.draft_walkthrough abstract-plugin-api``
        for a standalone demonstration; see docs/drafts/retired.md.
    """

    family: str
    replacement: str
    reason: str


GENERIC_PLUGIN_MIGRATION = RetiredPluginMigration(
    "abstract-plugin-api",
    "api.drafts.application.ApplicationPlugin",
    "Use the native application lifecycle plus the relevant domain contract; do not create another universal plugin superclass.",
)


class FolderStoreBridge[LegacyLocationT, RowT](Protocol):
    """Read/identity migration subset of the retired LocationDriver.

    LegacyLocationT is deliberately distinct from modern Store locations. There
    is no active host. Writes, scratch copies, cache objects and rename/delete
    operations require an explicit migration to api.storage, not name aliases.

    LegacyLocationT must preserve the old address space; RowT supplies the host
    row representation. This subset cannot be passed to a modern Store registry.

    Example:
        Run ``python -m liuxin_api_example.draft_walkthrough folder-store-driver``
        for a standalone demonstration; see docs/drafts/retired.md.
    """

    def reload_fs_row(self, new_row: RowT) -> None:
        """Replace the borrowed folder-store description with new_row.

        This historical hook does not reload a modern Store or transfer database ownership.
        """
        ...

    def direct_check_store(self) -> bool:
        """Check the legacy store described by the attached row and return usability.

        No active host invokes this retired interface; implementations must define
        which missing/inaccessible conditions return False and which raise errors.
        """
        ...

    def direct_get_file_stream(
        self, target_folder_loc: LegacyLocationT, file_name: str
    ) -> BinaryIO:
        """Open file_name under target_folder_loc and return a caller-owned binary stream.

        Validate legacy location scope. The caller must close the stream; this does
        not accept modern Store locations or define remote credentials.
        """
        ...

    def direct_get_scratch_file_copy(
        self, target_folder_loc: LegacyLocationT, target_file_name: str
    ) -> PathLike[str]:
        """Copy target_file_name from target_folder_loc to a temporary local path.

        The bridge must define cleanup ownership and copy limits. PathLike output
        is not a new modern Store location; callers must not assume it is persistent.
        """
        ...

    def direct_exists(self, location: LegacyLocationT) -> bool:
        """Return whether location identifies an existing legacy object.

        Missing is distinct from a malformed/foreign location or a failed connection.
        """
        ...

    def direct_make_sub_object_location(
        self, self_location: LegacyLocationT, object_name: str
    ) -> LegacyLocationT:
        """Build a legacy child location from self_location and object_name.

        Validate object_name as a component; this must not create directories or files.
        """
        ...

    def direct_get_parent_location(self, location: LegacyLocationT) -> LegacyLocationT:
        """Return location's legacy parent under an explicit root-boundary policy.

        Never escape the configured store when computing the parent of its root.
        """
        ...

    def direct_get_location_from_rows(
        self,
        folder_store_row: RowT,
        folder_row_index: list[RowT] | None = None,
        file_row: RowT | None = None,
    ) -> LegacyLocationT:
        """Translate a store row, optional folder_row_index and optional file_row.

        Return LegacyLocationT, not a modern Store location. The bridge owns the
        translation rules; supplied rows remain borrowed.
        """
        ...


class DatabaseTrigger[ConditionsT](Protocol):
    """Historical author hooks only; SQL trigger ownership stays with database drivers.

    ConditionsT keeps the old opaque condition shape explicit. No transaction,
    retry, dispatch or durability semantics can be inferred from this prototype.

    ConditionsT makes the historical condition representation explicit; no
    generic condition object or database implementation is invented here.

    Example:
        Run ``python -m liuxin_api_example.draft_walkthrough database-trigger``
        for a standalone demonstration; see docs/drafts/retired.md.
    """

    @property
    def trigger_conditions(self) -> ConditionsT:
        """Return ConditionsT describing the historical events/columns of interest.

        This is a property. Its representation does not imply an installed SQL
        trigger, callback dispatcher or transaction guarantee.
        """
        ...

    def process_trigger_conditions(self) -> None:
        """Normalize/expand declared conditions using the owning driver's schema policy.

        This retired hook has no runtime executor; examples may simulate expansion
        without creating SQL triggers or committing a transaction.
        """
        ...

    def pull(self, target_id: int, target_table: str) -> None:
        """Handle a simulated or host-dispatched event for target_id in target_table.

        No dispatch, retry or durability policy is supplied. Current production
        trigger ownership remains with database drivers.
        """
        ...
