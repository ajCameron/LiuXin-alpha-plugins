"""
Define how a driver describes tables, links and column rules.
"""

from __future__ import annotations

__stability__ = "stable"

import abc
from collections.abc import Mapping
from typing import TYPE_CHECKING, Iterator

from LiuXin_alpha_plugins.api.database.schema import LinkCapabilities

if TYPE_CHECKING:
    from LiuXin_alpha_plugins.api.database.column_types import ColumnOptions
    from LiuXin_alpha_plugins.api.database.columns import ColumnMetadata
    from LiuXin_alpha_plugins.api.database.driver_types import RowSQLConnection
    from LiuXin_alpha_plugins.api.database.identities import NormalizedIdentitySpec
    from LiuXin_alpha_plugins.api.database.normalization import (
        ColumnEmptyValuePolicy,
        ColumnMergePolicy,
        ColumnNormalizationProfile,
        ColumnSemanticRole,
        ColumnValidationProfile,
    )


class DriverDatabasePropertiesMixinAPI(abc.ABC):
    """
    Describe tables and links, and read or set the rules for each column.

    The rules for a column form one ``ColumnMetadata`` record: what the values mean, how
    they are compared and merged, and how they are shown. Changing a rule does not
    change values that are already stored.

    A setter for one rule reads the whole record, changes that part and writes it all
    back, so two setters running at once can undo each other. The method notes describe
    how LiuXin's SQL drivers behave; where SQLite and PostgreSQL differ, they say so.
    """

    @abc.abstractmethod
    def direct_get_link_capabilities(
        self,
        table1: str,
        table2: str,
        *,
        force_refresh: bool = False,
    ) -> LinkCapabilities | None:
        """
        Describe the links between two tables: whether they have types and priorities.


        :param table1: Name of the first table.
        :param table2: Name of the second table, or the same table for links within it.
        :param force_refresh: Read the schema again instead of using cached information.
        :return: The description, or None if the tables are not linked.
        :raises InputIntegrityError: If either table is unknown.
        """

    @abc.abstractmethod
    def direct_is_link_typed(
        self,
        table1: str,
        table2: str,
        *,
        force_refresh: bool = False,
    ) -> bool:
        """
        Return whether links between two tables have a type.


        :param table1: Name of the first table.
        :param table2: Name of the second table, or the same table for links within it.
        :param force_refresh: Read the schema again instead of using cached information.
        :return: True if they do; False if they do not or the tables are not linked.
        :raises InputIntegrityError: If either table is unknown.
        """

    @abc.abstractmethod
    def direct_is_link_priority(
        self,
        table1: str,
        table2: str,
        *,
        force_refresh: bool = False,
    ) -> bool:
        """
        Return whether links between two tables have a priority.


        :param table1: Name of the first table.
        :param table2: Name of the second table, or the same table for links within it.
        :param force_refresh: Read the schema again instead of using cached information.
        :return: True if they do; False if they do not or the tables are not linked.
        :raises InputIntegrityError: If either table is unknown.
        """

    @abc.abstractmethod
    def direct_get_declared_column_datatype(self, table: str, column: str) -> str:
        """
        Return a column's type as written in the table definition.


        :param table: Name of an existing table.
        :param column: Name of a column in that table.
        :return: The type in the database's own spelling, or empty text if none was
            given.
        :raises InputIntegrityError: If the column does not exist.
        """

    @abc.abstractmethod
    def direct_get_case_sensitivity(self, table: str, column: str) -> bool:
        """
        Return whether capitals matter when values in a column are compared.


        :param table: Name of an existing table.
        :param column: Name of a column in that table.
        :return: True if they matter.
        """

    @abc.abstractmethod
    def direct_get_column_metadata(self, table: str, column: str) -> ColumnMetadata:
        """
        Return all the rules for a column.

        Where no rules are stored, defaults are worked out from the column's name and
        type.


        :param table: Name of an existing table.
        :param column: Name of a column in that table.
        :return: The rules.
        :raises InputIntegrityError: If the column does not exist.
        :raises DatabaseIntegrityError: If the stored rules are damaged.
        """

    @abc.abstractmethod
    def direct_set_column_metadata(self, metadata: ColumnMetadata) -> None:
        """
        Replace all the rules for a column and commit.


        :param metadata: The new rules, including the table and column they are for.
        :return: None.
        :raises InputIntegrityError: If the rules are not valid for this column.
        :raises DatabaseIntegrityError: If the catalogue is too old to store rules.
        """

    @abc.abstractmethod
    def direct_get_semantic_role(
        self,
        table: str,
        column: str,
    ) -> ColumnSemanticRole:
        """
        Return the rule for what a column's values mean.


        :param table: Name of an existing table.
        :param column: Name of a column in that table.
        :return: The meaning, such as a title or a name.
        """

    @abc.abstractmethod
    def direct_set_semantic_role(
        self,
        table: str,
        column: str,
        semantic_role: ColumnSemanticRole,
    ) -> None:
        """
        Set the rule for what a column's values mean, and commit.


        :param table: Name of an existing table.
        :param column: Name of a column in that table.
        :param semantic_role: The new rule.
        :return: None.
        """

    @abc.abstractmethod
    def direct_get_normalization_profile(
        self,
        table: str,
        column: str,
    ) -> ColumnNormalizationProfile:
        """
        Return the rule for how values are simplified before being compared.


        :param table: Name of an existing table.
        :param column: Name of a column in that table.
        :return: The kind of simplification.
        """

    @abc.abstractmethod
    def direct_set_normalization_profile(
        self,
        table: str,
        column: str,
        normalization_profile: ColumnNormalizationProfile,
    ) -> None:
        """
        Set the rule for how values are simplified before being compared, and commit.

        A column that identifies rows by a normalized key does not allow every choice.


        :param table: Name of an existing table.
        :param column: Name of a column in that table.
        :param normalization_profile: The new rule.
        :return: None.
        """

    @abc.abstractmethod
    def direct_get_comparison_column(
        self,
        table: str,
        column: str,
    ) -> str | None:
        """
        Return the companion column that holds a simplified copy of the values, for
        comparing.


        :param table: Name of an existing table.
        :param column: Name of a column in that table.
        :return: Name of the companion column, or None if there is none.
        """

    @abc.abstractmethod
    def direct_get_normalized_identity_spec(
        self,
        table: str,
        value_column: str,
    ) -> NormalizedIdentitySpec | None:
        """
        Return how a column's values identify a row, if they do.

        For example, two tags are the same tag if their simplified names match, even if
        their capitals differ.


        :param table: Name of an existing table.
        :param value_column: Column that holds the value as shown.
        :return: The description, or None if the column does not identify rows.
        :raises DatabaseIntegrityError: If the description names a column that does not
            exist.
        """

    @abc.abstractmethod
    def direct_iter_normalized_identity_specs(
        self,
        *,
        table: str | None = None,
    ) -> Iterator[NormalizedIdentitySpec]:
        """
        Go through every column whose values identify a row.

        Each description is checked as it is reached, so a damaged one raises an error
        only after earlier ones have been returned.


        :param table: Name of a table to limit this to, or None for all tables.
        :return: Iterator over the descriptions.
        """

    @abc.abstractmethod
    def direct_set_comparison_column(
        self,
        table: str,
        column: str,
        comparison_column: str | None,
    ) -> None:
        """
        Set which companion column is used for comparing values, and commit.

        This records the name only. It does not fill in the companion column.


        :param table: Name of an existing table.
        :param column: Name of a column in that table.
        :param comparison_column: Name of a column in the same table, or None for no
            companion.
        :return: None.
        """

    @abc.abstractmethod
    def direct_get_empty_value_policy(
        self,
        table: str,
        column: str,
    ) -> ColumnEmptyValuePolicy:
        """
        Return the rule for which values count as empty.


        :param table: Name of an existing table.
        :param column: Name of a column in that table.
        :return: The rule for empty values.
        """

    @abc.abstractmethod
    def direct_set_empty_value_policy(
        self,
        table: str,
        column: str,
        empty_value_policy: ColumnEmptyValuePolicy,
    ) -> None:
        """
        Set the rule for which values count as empty, and commit.


        :param table: Name of an existing table.
        :param column: Name of a column in that table.
        :param empty_value_policy: The new rule.
        :return: None.
        """

    @abc.abstractmethod
    def direct_get_merge_policy(
        self,
        table: str,
        column: str,
    ) -> ColumnMergePolicy:
        """
        Return the rule for what happens when a new value meets an existing one.


        :param table: Name of an existing table.
        :param column: Name of a column in that table.
        :return: The rule for merging.
        """

    @abc.abstractmethod
    def direct_set_merge_policy(
        self,
        table: str,
        column: str,
        merge_policy: ColumnMergePolicy,
    ) -> None:
        """
        Set the rule for what happens when a new value meets an existing one, and
        commit.


        :param table: Name of an existing table.
        :param column: Name of a column in that table.
        :param merge_policy: The new rule.
        :return: None.
        """

    @abc.abstractmethod
    def direct_get_validation_profile(
        self,
        table: str,
        column: str,
    ) -> ColumnValidationProfile:
        """
        Return the rule for how new values are checked.


        :param table: Name of an existing table.
        :param column: Name of a column in that table.
        :return: The kind of check.
        """

    @abc.abstractmethod
    def direct_set_validation_profile(
        self,
        table: str,
        column: str,
        validation_profile: ColumnValidationProfile,
    ) -> None:
        """
        Set the rule for how new values are checked, and commit.


        :param table: Name of an existing table.
        :param column: Name of a column in that table.
        :param validation_profile: The new rule.
        :return: None.
        """

    @abc.abstractmethod
    def direct_get_formatting_options(
        self,
        table: str,
        column: str,
    ) -> ColumnOptions:
        """
        Return the hints for formatting values as text.


        :param table: Name of an existing table.
        :param column: Name of a column in that table.
        :return: The hints by name. The mapping cannot be modified.
        """

    @abc.abstractmethod
    def direct_set_formatting_options(
        self,
        table: str,
        column: str,
        formatting_options: Mapping[str, object],
    ) -> None:
        """
        Replace the hints for formatting values as text, and commit.


        :param table: Name of an existing table.
        :param column: Name of a column in that table.
        :param formatting_options: The new hints by name. Values must be of kinds that
            JSON can store.
        :return: None.
        :raises InputIntegrityError: If a hint cannot be stored as JSON.
        """

    @abc.abstractmethod
    def direct_get_display_options(
        self,
        table: str,
        column: str,
    ) -> ColumnOptions:
        """
        Return the hints for showing the column in an interface.


        :param table: Name of an existing table.
        :param column: Name of a column in that table.
        :return: The hints by name. The mapping cannot be modified.
        """

    @abc.abstractmethod
    def direct_set_display_options(
        self,
        table: str,
        column: str,
        display_options: Mapping[str, object],
    ) -> None:
        """
        Replace the hints for showing the column in an interface, and commit.


        :param table: Name of an existing table.
        :param column: Name of a column in that table.
        :param display_options: The new hints by name. Values must be of kinds that JSON
            can store.
        :return: None.
        :raises InputIntegrityError: If a hint cannot be stored as JSON.
        """

    @abc.abstractmethod
    def direct_set_case_sensitivity(
        self,
        table: str,
        column: str,
        case_sensitive: bool,
    ) -> None:
        """
        Set whether capitals matter when values in a column are compared, and commit.


        :param table: Name of an existing table.
        :param column: Name of a column in that table.
        :param case_sensitive: True if they matter. It must be a real ``bool``.
        :return: None.
        :raises DatabaseIntegrityError: If the catalogue is too old to store this rule.
        """

    @abc.abstractmethod
    def direct_is_column_case_sensitive(self, table: str, column: str) -> bool:
        """
        Return whether capitals matter, under this method's older name.

        See :meth:`direct_get_case_sensitivity`.


        :param table: Name of an existing table.
        :param column: Name of a column in that table.
        :return: True if they matter.
        """
        ...

    @abc.abstractmethod
    def direct_set_column_case_sensitive(
        self,
        table: str,
        column: str,
        case_sensitive: bool,
    ) -> None:
        """
        Set whether capitals matter, under this method's older name.

        See :meth:`direct_set_case_sensitivity`.


        :param table: Name of an existing table.
        :param column: Name of a column in that table.
        :param case_sensitive: True if they matter.
        :return: None.
        """
        ...

    @abc.abstractmethod
    def direct_get_declared_types_for_table(self, table: str) -> dict[str, str]:
        """
        Return the declared type of every column in a table.


        :param table: Name of a table or view.
        :return: Types by column name; empty if the table is unknown. This is the
            driver's cached copy, so do not modify it.
        """

    @abc.abstractmethod
    def _invalidate_schema_caches(self) -> None:
        """
        Forget everything cached about tables, columns and types.


        :return: None.
        """

    @abc.abstractmethod
    def direct_get_column_headings(
        self, table: str, normalize: bool = False
    ) -> list[str]:
        """
        Return a table's column names.


        :param table: Name of a table or view.
        :param normalize: Accepted but not used.
        :return: Names in table order. This is the driver's cached list, so do not
            modify it.
        :raises InputIntegrityError: If the table is unknown.
        """

    @abc.abstractmethod
    def direct_get_record_count(self, target_table: str) -> int:
        """
        Count a table's rows, after checking that the table exists.


        :param target_table: Name of an existing table.
        :return: Number of rows.
        :raises InputIntegrityError: If the table is unknown.
        """

    # Todo: Merge with the above method
    @abc.abstractmethod
    def direct_get_row_count(self, table: str) -> int:
        """
        Count a table's rows without checking its name first.


        :param table: Name of a table. It goes straight into the SQL, so it must be
            trusted.
        :return: Number of rows.
        """

    @abc.abstractmethod
    def direct_get_tables(self, force_refresh: bool = False) -> list[str]:
        """
        Return the names of all tables and views.

        Where a table ``x`` has a companion view ``x_v``, only ``x`` is listed.


        :param force_refresh: Read the schema again instead of using the cached list.
        :return: The names. This is the driver's cached list, so do not modify it.
        """

    @abc.abstractmethod
    def direct_get_tables_and_columns(
        self, force_refresh: bool = False
    ) -> dict[str, list[str]]:
        """
        Return the columns of every table and view.


        :param force_refresh: Read the schema again instead of using cached information.
        :return: Column names by table. This is the driver's cached copy, so do not
            modify it.
        """

    # Todo: direct_*
    @abc.abstractmethod
    def direct_get_table_sqlite(
        self, table: str, conn: RowSQLConnection | None = None
    ) -> str | None:
        """
        Return the SQL that created a table.


        :param table: Exact name of the table. Views are not found.
        :param conn: Connection to use, or None to open one. A connection passed in is
            not closed.
        :return: The ``CREATE TABLE`` statement, or None for SQLite's own internal
            tables.
        :raises InputIntegrityError: If there is no such table.
        """
