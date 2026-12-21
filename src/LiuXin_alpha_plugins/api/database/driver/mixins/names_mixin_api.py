"""
Define how a driver works out table and column names.
"""

from __future__ import annotations

__stability__ = "stable"

import abc
from typing import Literal, Optional


# Todo: I suspect this is used EVERYWHERE. So let's try and dry out the code base.
class DriverNamesMixinAPI(abc.ABC):
    """
    Work out table and column names from the naming conventions.

    A table has a plural name, such as ``works``, and its columns begin with the
    singular, such as ``work_title``. Methods that build a name do not check that the
    table exists. The method notes describe how LiuXin's SQL drivers behave; where
    SQLite and PostgreSQL differ, they say so.
    """

    # Todo: First class method. Should be used in more places. Including custom columns.
    @staticmethod
    @abc.abstractmethod
    def direct_validate_table_name(table_name: str) -> bool:
        """
        Return whether a name contains only letters and underscores.


        :param table_name: Name to check. It need not exist.
        :return: True if it does. Digits are not allowed.
        """

    @abc.abstractmethod
    def direct_validate_existing_table_name(self, test_name: str) -> bool:
        """
        Return whether a table exists, accepting some quoted forms of its name.

        A quoted form that is accepted here is not necessarily valid in SQL.


        :param test_name: Name to check.
        :return: True if the table exists.
        :raises InputIntegrityError: If the name cannot be read as text.
        """

    @staticmethod
    @abc.abstractmethod
    def direct_get_column_base(table_name: str) -> str:
        """
        Return the prefix of a table's columns, which is the singular of its name.

        For example, ``works`` gives ``work``.


        :param table_name: Name of the table.
        :return: The prefix.
        """

    # Todo: The two methods seem to be doing the same thing
    @staticmethod
    @abc.abstractmethod
    def direct_get_table_col_base(table_name: str) -> str:
        """
        Return the prefix of a table's columns, which is the singular of its name.

        For example, ``works`` gives ``work``. This is the same
        as :meth:`direct_get_column_base`.


        :param table_name: Name of the table.
        :return: The prefix.
        """

    @staticmethod
    @abc.abstractmethod
    def direct_get_column_name(table_name: str) -> str:
        """
        Return the prefix of a table's columns, which is the singular of its name.

        For example, ``works`` gives ``work``. This is the same
        as :meth:`direct_get_column_base`.


        :param table_name: Name of the table.
        :return: The prefix.
        """

    @abc.abstractmethod
    def direct_get_datestamp_column(
        self, table: str, tables_and_columns: Optional[dict[str, list[str]]] = None
    ) -> str:
        """
        Return the column that records when a row was changed.


        :param table: Name of an existing table.
        :param tables_and_columns: Accepted but not used.
        :return: Name of the column.
        :raises InputIntegrityError: If the table is unknown or has no such column.
        """

    @abc.abstractmethod
    def direct_get_id_column(
        self, table: str, tables_and_columns: Optional[dict[str, list[str]]] = None
    ) -> str:
        """
        Return a table's ID column.

        This goes by name: ``id``, or else the shortest name ending in ``_id``. The
        primary key is not looked at.


        :param table: Name of an existing table.
        :param tables_and_columns: Accepted but not used.
        :return: Name of the column.
        :raises InputIntegrityError: If the table is unknown or has no such column.
        """

    @staticmethod
    @abc.abstractmethod
    def get_allowed_types_table_name(for_table: str) -> str:
        """
        Return the name of the table that lists a link table's allowed types.


        :param for_table: Name of the link table.
        :return: The name with ``allowed_types__`` in front.
        """

    @abc.abstractmethod
    def get_allowed_types_table_name_intralinks(self, for_table: str) -> str:
        """
        Return the name of the table that lists allowed types for links within a table.


        :param for_table: Name of the main table.
        :return: The name.
        """

    @abc.abstractmethod
    def direct_get_display_column(self, table_name: str) -> str:
        """
        Choose a column to represent a table's rows when shown to people.

        This is a guess: the shortest column name that is not the ID.


        :param table_name: Name of an existing table.
        :return: Name of the column.
        :raises DatabaseIntegrityError: If the table has no other column.
        """

    # Todo: This sounds like several others methods...
    @abc.abstractmethod
    def direct_get_full_column_name(self, target_table: str) -> Optional[str]:
        """
        Return the column that holds a row's full path in a tree.


        :param target_table: Name of an existing table.
        :return: The first column ending in ``_full``, or None.
        :raises KeyError: If the table is unknown.
        """

    @staticmethod
    @abc.abstractmethod
    def get_interlink_table_name(table1: str, table2: str) -> tuple[str, str]:
        """
        Return the names used for the link table between two main tables.

        The order of the tables does not matter.


        :param table1: Name of one main table.
        :param table2: Name of the other main table.
        :return: Name of the link table, and the prefix of its columns.
        """

    @abc.abstractmethod
    def direct_get_parent_column_name(self, table_name: str) -> str | Literal[False]:
        """
        Return the column that points to a row's parent in a tree.


        :param table_name: Name of an existing table.
        :return: Name of the column, or False if the table is not a tree.
        :raises InputIntegrityError: If the table is unknown.
        :raises DatabaseIntegrityError: If several columns could be the one.
        """

    @abc.abstractmethod
    def direct_get_tree_id_column(self, target_table: str) -> Optional[str]:
        """
        Return the column that identifies which tree a row belongs to.


        :param target_table: Name of an existing table.
        :return: The first column ending in ``_tree_id``, or None.
        :raises KeyError: If the table is unknown.
        """

    @staticmethod
    @abc.abstractmethod
    def _get_link_table_name_col_name(
        primary_table: str, secondary_table: str
    ) -> tuple[str, str]:
        """
        Return the names used for the link table between two main tables.

        The order of the tables does not matter.


        :param primary_table: Name of one main table.
        :param secondary_table: Name of the other main table.
        :return: Name of the link table, and the prefix of its columns.
        """
