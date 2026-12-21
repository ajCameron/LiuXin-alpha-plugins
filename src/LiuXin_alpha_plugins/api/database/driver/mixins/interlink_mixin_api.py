"""
Define how a driver creates link tables between main tables.
"""

from __future__ import annotations

__stability__ = "stable"

import abc
from typing import Iterable, Literal, Optional, Union

from LiuXin_alpha_plugins.api.database.driver_types import SQLConnection


class DriverInterlinkMixinAPI(abc.ABC):
    """
    Create and remove the tables that link two different main tables.

    Some methods only return SQL and others run it, as each one says. Names, types and
    raw constraints are placed into the SQL unchanged, so only pass values you trust.
    The method notes describe how LiuXin's SQL drivers behave; where SQLite and
    PostgreSQL differ, they say so.
    """

    @abc.abstractmethod
    def _bad_link_type_error(self, link_type: str) -> str:
        """
        Write the error message for an unknown cardinality.


        :param link_type: The value that was rejected.
        :return: Message that lists the allowed values.
        """

    # Todo: Merge these methods
    @abc.abstractmethod
    def _build_allowed_types_table_interlink(
        self, for_table: str, allowed_types: Iterable[str]
    ) -> list[str]:
        """
        Return the SQL that creates and fills a table of allowed link types.

        Running it twice can fail, because the types are inserted again.


        :param for_table: Name of the link table the types are for.
        :param allowed_types: Types to allow.
        :return: SQL statements, in order.
        """

    @abc.abstractmethod
    def build_allowed_types_table_interlink(
        self, for_table: str, allowed_types: Optional[Iterable[str]] = None
    ) -> list[str]:
        """
        Return the SQL that creates and fills a table of allowed link types.

        Running it twice can fail, because the types are inserted again.


        :param for_table: Name of the link table the types are for.
        :param allowed_types: Types to allow, or None for no restriction.
        :return: SQL statements, in order; empty if there is no restriction.
        """

    # Todo: May not be a general drive method - should only be sql
    @abc.abstractmethod
    def direct_get_direct_link_main_tables_sql(
        self,
        primary_table: str,
        secondary_table: str,
        link_type: str = "many_many",
        requested_cols: str | Iterable[str] | None = "all",
        index_both: bool = True,
        allowed_types: Optional[Iterable[str]] = None,
        one_link_with_one_type: bool = True,
        override_restriction_sql: Optional[str] = None,
        nullable_fks: bool = True,
    ) -> tuple[list[str], str]:
        """
        Return the SQL that creates a link table, without running it.


        :param primary_table: Name of the first main table.
        :param secondary_table: Name of the second main table.
        :param link_type: Cardinality: ``one_one``, ``one_many``, ``many_one`` or
            ``many_many``.
        :param requested_cols: Optional link columns to create, such as ``priority`` or
            ``type``; ``"all"`` for every one, or None for none.
        :param index_both: Create an index on each end of the link.
        :param allowed_types: Link types to allow, or None for no restriction.
        :param one_link_with_one_type: Accepted but not used.
        :param override_restriction_sql: Constraint SQL to use instead of the ones that
            follow from the cardinality and types.
        :param nullable_fks: Allow either end of a link to be empty.
        :return: SQL statements, and the name of the link table.
        """

    # Todo: Might want to be a private method - we do, eventually, want to be not SQL
    @abc.abstractmethod
    def build_interlink_table_sqlite(
        self,
        table1: str,
        table2: str,
        requested_cols: Optional[Union[str, Iterable[str]]] = None,
        allowed_types: Optional[Iterable[str]] = None,
        nullable_fks: bool = True,
    ) -> list[str]:
        """
        Return the SQL that creates a link table from the driver's built-in constraints.

        Unlike :meth:`direct_get_direct_link_main_tables_sql`, this looks the
        cardinality up, so it works only for pairs of tables the driver already knows.


        :param table1: Name of one main table.
        :param table2: Name of the other main table.
        :param requested_cols: Optional link columns to create, such as ``priority`` or
            ``type``; ``"all"`` for every one, or None for none.
        :param allowed_types: Link types to allow, or None to use the built-in ones.
        :param nullable_fks: Allow either end of a link to be empty.
        :return: SQL statements; they are not run.
        """

    # Todo: A view showing type counts for intralinks/intralinks
    @abc.abstractmethod
    def direct_create_interlink_types_reference_table(
        self,
        interlink_table_name: str,
        interlink_column_base: str,
        allowed_types: list[str],
        connection: SQLConnection,
    ) -> None:
        """
        Create a table of allowed types for a link table, and enforce it with triggers.

        After this, a link may have one of the listed types or no type. Calling it again
        adds any new types. The caller's connection is committed.


        :param interlink_table_name: Name of an existing link table.
        :param interlink_column_base: Prefix of the link table's columns, such as
            ``agent_work_link``.
        :param allowed_types: Types to allow, or None for none yet.
        :param connection: Connection to use; it is left open.
        :return: None.
        """

    # Todo: We need to get a type for "allowed sql types"
    @abc.abstractmethod
    def direct_link_main_tables(
        self,
        primary_table: str,
        secondary_table: str,
        link_type: Literal[
            "many_many", "many_one", "one_many", "one_one"
        ] = "many_many",
        requested_cols: str | Iterable[str] | None = "all",
        index_both: bool = True,
        allowed_types: Iterable[str] | None = None,
        override_restriction_sql: str | None = None,
        nullable_fks: bool = True,
    ) -> str:
        """
        Create a link table between two main tables.


        :param primary_table: Name of the first main table.
        :param secondary_table: Name of the second main table.
        :param link_type: Cardinality: ``one_one``, ``one_many``, ``many_one`` or
            ``many_many``.
        :param requested_cols: Optional link columns to create, such as ``priority`` or
            ``type``; ``"all"`` for every one, or None for none.
        :param index_both: Create an index on each end of the link.
        :param allowed_types: Link types to allow, or None for no restriction.
        :param override_restriction_sql: Constraint SQL to use instead of the ones that
            follow from the cardinality and types.
        :param nullable_fks: Allow either end of a link to be empty.
        :return: Name of the new link table.
        """

    @abc.abstractmethod
    def direct_unlink_main_tables(
        self, primary_table: str, secondary_table: str
    ) -> None:
        """
        Drop the link table between two main tables, and with it every link.


        :param primary_table: Name of one main table.
        :param secondary_table: Name of the other main table.
        :return: None.
        """
