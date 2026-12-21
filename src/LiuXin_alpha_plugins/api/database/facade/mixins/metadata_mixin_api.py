"""
Define how the facade describes tables, links and column rules.
"""

from __future__ import annotations

__stability__ = "experimental"
import abc
from typing import TYPE_CHECKING, Any, Iterable, Iterator, Mapping

from LiuXin_alpha_plugins.api.database.macro_types import (
    CanonicalIdentity,
    NormalizedIdentityMigrationReport,
)
from LiuXin_alpha_plugins.api.database.schema import LinkCapabilities

if TYPE_CHECKING:
    from LiuXin_alpha_plugins.api.database.column_types import ColumnOptions
    from LiuXin_alpha_plugins.api.database.columns import ColumnMetadata
    from LiuXin_alpha_plugins.api.database.identities import NormalizedIdentitySpec
    from LiuXin_alpha_plugins.api.database.indexes import QueryIndexReport
    from LiuXin_alpha_plugins.api.database.normalization import (
        ColumnEmptyValuePolicy,
        ColumnMergePolicy,
        ColumnNormalizationProfile,
        ColumnSemanticRole,
        ColumnValidationProfile,
    )


class DatabaseMetadataMixinAPI(abc.ABC):
    """
    Describe tables and links, and read or set the rules for each column.

    The rules for a column say what its values mean, how they are compared and merged,
    and how they are shown. Changing a rule does not change values that are already
    stored. Rules are checked by the driver, so its errors appear here.

    The method notes describe LiuXin's own ``Database`` class.
    """

    @abc.abstractmethod
    def get_tables(self, force_refresh: bool = False) -> Iterable[str]:
        """
        Return the names of all tables. Views may be included.


        :param force_refresh: Read the schema again instead of using the cached names.
        :return: The names.
        """

    @abc.abstractmethod
    def get_column_headings(self, table: str) -> list[str]:
        """
        Return a table's column names.


        :param table: Name of the table.
        :return: Names in table order.
        """

    @abc.abstractmethod
    def get_declared_column_datatype(self, table: str, column: str) -> str:
        """
        Return a column's type as written in the table definition.


        :param table: Name of the table.
        :param column: Name of the column.
        :return: The type in the database's own spelling, such as ``"TEXT"``.
        """

    @abc.abstractmethod
    def get_link_capabilities(
        self, table1: str, table2: str, *, force_refresh: bool = False
    ) -> LinkCapabilities | None:
        """
        Describe the links between two tables: whether they have types and priorities.


        :param table1: Name of the first table.
        :param table2: Name of the second table, or the same table for links within it.
        :param force_refresh: Read the schema again instead of using cached information.
        :return: The description, or None if the tables are not linked.
        """

    @abc.abstractmethod
    def is_link_typed(
        self, table1: str, table2: str, *, force_refresh: bool = False
    ) -> bool:
        """
        Return whether links between two tables have a type.


        :param table1: Name of the first table.
        :param table2: Name of the second table.
        :param force_refresh: Read the schema again instead of using cached information.
        :return: True if they do.
        """

    @abc.abstractmethod
    def is_link_priority(
        self, table1: str, table2: str, *, force_refresh: bool = False
    ) -> bool:
        """
        Return whether links between two tables have a priority.


        :param table1: Name of the first table.
        :param table2: Name of the second table.
        :param force_refresh: Read the schema again instead of using cached information.
        :return: True if they do.
        """

    @abc.abstractmethod
    def get_case_sensitivity(self, table: str, column: str) -> bool:
        """
        Return whether capitals matter when values in a column are compared.


        :param table: Name of the table.
        :param column: Name of the column.
        :return: True if they matter.
        """

    @abc.abstractmethod
    def get_column_metadata(self, table: str, column: str) -> ColumnMetadata:
        """
        Return all the rules for a column.


        :param table: Name of the table.
        :param column: Name of the column.
        :return: The rules, with defaults where none are stored.
        """

    @abc.abstractmethod
    def set_column_metadata(self, metadata: ColumnMetadata) -> None:
        """
        Replace all the rules for a column.

        To change a few of them, copy the current record
        with :func:`dataclasses.replace`.


        :param metadata: The new rules, including the table and column they are for.
        :return: None.
        """

    @abc.abstractmethod
    def get_semantic_role(self, table: str, column: str) -> ColumnSemanticRole:
        """
        Return the rule for what a column's values mean.


        :param table: Name of the table.
        :param column: Name of the column.
        :return: The meaning, such as a title or a name.
        """

    @abc.abstractmethod
    def set_semantic_role(
        self, table: str, column: str, semantic_role: ColumnSemanticRole
    ) -> None:
        """
        Set the rule for what a column's values mean.


        :param table: Name of the table.
        :param column: Name of the column.
        :param semantic_role: The new rule.
        :return: None.
        """

    @abc.abstractmethod
    def get_normalization_profile(
        self, table: str, column: str
    ) -> ColumnNormalizationProfile:
        """
        Return the rule for how values are simplified before being compared.


        :param table: Name of the table.
        :param column: Name of the column.
        :return: The kind of simplification.
        """

    @abc.abstractmethod
    def set_normalization_profile(
        self, table: str, column: str, normalization_profile: ColumnNormalizationProfile
    ) -> None:
        """
        Set the rule for how values are simplified before being compared.


        :param table: Name of the table.
        :param column: Name of the column.
        :param normalization_profile: The new rule.
        :return: None.
        """

    @abc.abstractmethod
    def get_comparison_column(self, table: str, column: str) -> str | None:
        """
        Return the companion column that holds a simplified copy of the values, for
        comparing.


        :param table: Name of the table.
        :param column: Name of the column.
        :return: Name of the companion column, or None if there is none.
        """

    @abc.abstractmethod
    def get_normalized_identity_spec(
        self, table: str, value_column: str
    ) -> NormalizedIdentitySpec | None:
        """
        Return how a column's values identify a row, if they do.

        For example, two tags are the same tag if their simplified names match, even if
        their capitals differ.


        :param table: Name of the table.
        :param value_column: Column that holds the value as shown, such as ``tag``.
        :return: The description, or None if the column does not identify rows.
        """

    @abc.abstractmethod
    def iter_normalized_identity_specs(
        self, *, table: str | None = None
    ) -> Iterator[NormalizedIdentitySpec]:
        """
        Go through every column whose values identify a row.


        :param table: Name of a table to limit this to, or None for all tables.
        :return: Iterator over the descriptions. Errors appear as it is read.
        """

    @abc.abstractmethod
    def derive_identity_value(self, table: str, value_column: str, value: Any) -> Any:
        """
        Turn a value into the simplified key that identifies its row.


        :param table: Name of the table.
        :param value_column: Column that holds the value as shown, such as ``tag``.
        :param value: Value as shown, such as ``" Example "``.
        :return: The key. Nothing is looked up or stored.
        """

    @abc.abstractmethod
    def get_canonical_identity(
        self,
        table: str,
        value_column: str,
        value: Any,
        *,
        scope_values: Mapping[str, Any] | None = None,
        id_column: str | None = None,
    ) -> CanonicalIdentity | None:
        """
        Find the row that a value identifies, ignoring differences in spelling that do
        not matter.


        :param table: Name of the table.
        :param value_column: Column that holds the value as shown, such as ``tag``.
        :param value: Value as shown.
        :param scope_values: Values of the other columns that narrow the search, for
            identities that are only unique within a group.
        :param id_column: ID column to return, or None for the usual one.
        :return: The row's ID and stored spelling, or None if there is no match.
        :raises DatabaseIntegrityError: If several rows match.
        """

    @abc.abstractmethod
    def get_canonical_identity_by_key(
        self,
        table: str,
        value_column: str,
        identity_value: Any,
        *,
        scope_values: Mapping[str, Any] | None = None,
        id_column: str | None = None,
    ) -> CanonicalIdentity | None:
        """
        Find the row that a simplified key identifies.


        :param table: Name of the table.
        :param value_column: Column that holds the value as shown, such as ``tag``.
        :param identity_value: Key from :meth:`derive_identity_value`.
        :param scope_values: Values of the other columns that narrow the search, for
            identities that are only unique within a group.
        :param id_column: ID column to return, or None for the usual one.
        :return: The row's ID and stored spelling, or None if there is no match.
        :raises DatabaseIntegrityError: If several rows match.
        """

    @abc.abstractmethod
    def get_canonical_value(
        self,
        table: str,
        value_column: str,
        value: Any,
        *,
        scope_values: Mapping[str, Any] | None = None,
    ) -> Any | None:
        """
        Return the stored spelling of a value.


        :param table: Name of the table.
        :param value_column: Column that holds the value as shown, such as ``tag``.
        :param value: Value as shown.
        :param scope_values: Values of the other columns that narrow the search, for
            identities that are only unique within a group.
        :return: The spelling in the database, or None if there is no match.
        """

    @abc.abstractmethod
    def get_canonical_value_by_identity(
        self,
        table: str,
        value_column: str,
        identity_value: Any,
        *,
        scope_values: Mapping[str, Any] | None = None,
    ) -> Any | None:
        """
        Return the stored spelling for a simplified key.


        :param table: Name of the table.
        :param value_column: Column that holds the value as shown, such as ``tag``.
        :param identity_value: Key from :meth:`derive_identity_value`.
        :param scope_values: Values of the other columns that narrow the search, for
            identities that are only unique within a group.
        :return: The spelling in the database, or None if there is no match.
        """

    @abc.abstractmethod
    def audit_normalized_identities(self) -> NormalizedIdentityMigrationReport:
        """
        Look for simplified keys that are out of date or shared by several rows.

        Nothing is changed. Run this before :meth:`migrate_normalized_identities`.


        :return: Report of the problems found.
        """

    @abc.abstractmethod
    def migrate_normalized_identities(self) -> NormalizedIdentityMigrationReport:
        """
        Fill in simplified keys and add the indexes that keep them unique.


        :return: Report of the changes made.
        :raises DatabaseIntegrityError: If several rows share a key. Nothing is changed
            in that case.
        """

    @abc.abstractmethod
    def audit_query_indexes(self) -> QueryIndexReport:
        """
        Check for missing or incorrect indexes used by common queries. Nothing is
        changed.


        :return: Report of the problems found.
        """

    @abc.abstractmethod
    def migrate_query_indexes(self) -> QueryIndexReport:
        """
        Add the missing indexes used by common queries.


        :return: Report after the changes.
        """

    @abc.abstractmethod
    def set_comparison_column(
        self, table: str, column: str, comparison_column: str | None
    ) -> None:
        """
        Set which companion column is used for comparing values.

        This records the name only. It does not fill in the companion column.


        :param table: Name of the table.
        :param column: Name of the column.
        :param comparison_column: Name of a column in the same table, or None for no
            companion.
        :return: None.
        """

    @abc.abstractmethod
    def get_empty_value_policy(self, table: str, column: str) -> ColumnEmptyValuePolicy:
        """
        Return the rule for which values count as empty.


        :param table: Name of the table.
        :param column: Name of the column.
        :return: The rule for empty values.
        """

    @abc.abstractmethod
    def set_empty_value_policy(
        self, table: str, column: str, empty_value_policy: ColumnEmptyValuePolicy
    ) -> None:
        """
        Set the rule for which values count as empty.


        :param table: Name of the table.
        :param column: Name of the column.
        :param empty_value_policy: The new rule.
        :return: None.
        """

    @abc.abstractmethod
    def get_merge_policy(self, table: str, column: str) -> ColumnMergePolicy:
        """
        Return the rule for what happens when a new value meets an existing one.


        :param table: Name of the table.
        :param column: Name of the column.
        :return: The rule for merging.
        """

    @abc.abstractmethod
    def set_merge_policy(
        self, table: str, column: str, merge_policy: ColumnMergePolicy
    ) -> None:
        """
        Set the rule for what happens when a new value meets an existing one.


        :param table: Name of the table.
        :param column: Name of the column.
        :param merge_policy: The new rule.
        :return: None.
        """

    @abc.abstractmethod
    def get_validation_profile(
        self, table: str, column: str
    ) -> ColumnValidationProfile:
        """
        Return the rule for how new values are checked.


        :param table: Name of the table.
        :param column: Name of the column.
        :return: The kind of check.
        """

    @abc.abstractmethod
    def set_validation_profile(
        self, table: str, column: str, validation_profile: ColumnValidationProfile
    ) -> None:
        """
        Set the rule for how new values are checked.


        :param table: Name of the table.
        :param column: Name of the column.
        :param validation_profile: The new rule.
        :return: None.
        """

    @abc.abstractmethod
    def get_formatting_options(self, table: str, column: str) -> ColumnOptions:
        """
        Return the hints for formatting values as text.


        :param table: Name of the table.
        :param column: Name of the column.
        :return: The hints by name.
        """

    @abc.abstractmethod
    def set_formatting_options(
        self, table: str, column: str, formatting_options: Mapping[str, object]
    ) -> None:
        """
        Replace the hints for formatting values as text.


        :param table: Name of the table.
        :param column: Name of the column.
        :param formatting_options: The new hints by name, such as ``{"template":
            "{value}"}``.
        :return: None.
        """

    @abc.abstractmethod
    def get_display_options(self, table: str, column: str) -> ColumnOptions:
        """
        Return the hints for showing the column in an interface.


        :param table: Name of the table.
        :param column: Name of the column.
        :return: The hints by name.
        """

    @abc.abstractmethod
    def set_display_options(
        self, table: str, column: str, display_options: Mapping[str, object]
    ) -> None:
        """
        Replace the hints for showing the column in an interface.


        :param table: Name of the table.
        :param column: Name of the column.
        :param display_options: The new hints by name, such as ``{"label": "Title",
            "visible": True}``.
        :return: None.
        """

    @abc.abstractmethod
    def set_case_sensitivity(
        self, table: str, column: str, case_sensitive: bool
    ) -> None:
        """
        Set whether capitals matter when values in a column are compared.


        :param table: Name of the table.
        :param column: Name of the column.
        :param case_sensitive: True if they matter.
        :return: None.
        """

    @abc.abstractmethod
    def is_column_case_sensitive(self, table: str, column: str) -> bool:
        """
        Return whether capitals matter, under this method's older name.

        See :meth:`get_case_sensitivity`.


        :param table: Name of the table.
        :param column: Name of the column.
        :return: True if they matter.
        """
        ...

    @abc.abstractmethod
    def set_column_case_sensitive(
        self, table: str, column: str, case_sensitive: bool
    ) -> None:
        """
        Set whether capitals matter, under this method's older name.

        See :meth:`set_case_sensitivity`.


        :param table: Name of the table.
        :param column: Name of the column.
        :param case_sensitive: True if they matter.
        :return: None.
        """
        ...

    @abc.abstractmethod
    def get_view_column_headings(self, view: str) -> list[str]:
        """
        Return a view's column names.


        :param view: Name of the view.
        :return: Names in order.
        """

    @abc.abstractmethod
    def get_tables_and_columns(self) -> dict[str, list[str]]:
        """
        Return the columns of every table.


        :return: Column names by table.
        """

    @abc.abstractmethod
    def get_record_count(self, target_table: str) -> int:
        """
        Count a table's rows.


        :param target_table: Name of the table.
        :return: Number of rows.
        """

    @abc.abstractmethod
    def get_max(self, column: str) -> int | None:
        """
        Return the highest value in a column.


        :param column: Name of the column. Its table is found automatically.
        :return: The value as a whole number, or None if there is none.
        """

    @abc.abstractmethod
    def get_min(self, column: str) -> int | None:
        """
        Return the lowest value in a column.


        :param column: Name of the column. Its table is found automatically.
        :return: The value as a whole number, or None if there is none.
        """

    @abc.abstractmethod
    def row_counts(self) -> str:
        """
        Describe how many rows each table has, grouped by kind of table.

        The tables are counted one after another, so the numbers may not be from a
        single moment.


        :return: Text for people to read.
        """

    @property
    @abc.abstractmethod
    def uuid(self) -> str | None:
        """
        Return the ID that identifies this catalogue.


        :return: The ID, or None if it has not been set.
        """

    @uuid.setter
    @abc.abstractmethod
    def uuid(self, value: str) -> None:
        """
        Set the ID that identifies this catalogue.

        If storing it fails, the facade still reports the new value until it is
        reopened.


        :param value: The new ID.
        :return: None.
        """
        ...

    @property
    @abc.abstractmethod
    def library_id(self) -> str:
        """
        Return calibre's ID for this library, creating and storing one if there is none.

        Reading this can therefore write to the database.


        :return: The ID as text.
        """

    @library_id.setter
    @abc.abstractmethod
    def library_id(self, value: str) -> None:
        """
        Set calibre's ID for this library.

        If storing it fails, the facade still reports the new value until it is
        reopened.


        :param value: The new ID.
        :return: None.
        """
        ...

    @property
    @abc.abstractmethod
    def database_version(self) -> str | None:
        """
        Return the version text stored in the database.


        :return: The version, or None if there is none.
        """

    @database_version.setter
    @abc.abstractmethod
    def database_version(self, value: str) -> None:
        """
        Store a version text in the database, where it permits that.

        If storing it fails, the facade still reports the new value until it is
        reopened.


        :param value: The new version.
        :return: None.
        """
        ...
