"""
Define how a driver handles tables whose rows form trees.
"""

from __future__ import annotations

__stability__ = "stable"

import abc
from typing import Any


class DriverTreeMixinAPI(abc.ABC):
    """
    Work with tables in which each row can have a parent, such as series.

    The method notes describe how LiuXin's SQL drivers behave; where SQLite and
    PostgreSQL differ, they say so.
    """

    @abc.abstractmethod
    def direct_get_linear_index_of_columns(
        self, start_row: dict[str, Any], display_column: str
    ) -> list[Any]:
        """
        Return one column's value for each row from the root down to a given row.


        :param start_row: The last row, as a dictionary.
        :param display_column: Column to read.
        :return: Values, root first.
        :raises InputIntegrityError: If a row does not have the column.
        """

    # Todo: should just be the above
    @abc.abstractmethod
    def direct_get_root_series(self, start_row: dict[str, Any]) -> dict[str, Any]:
        """
        Return the root of the tree that a row belongs to.

        Despite its name, this works for any table that forms trees.


        :param start_row: The row, as a dictionary.
        :return: The root row, which is the same row if it has no parent.
        """

    @abc.abstractmethod
    def direct_set_full_column(self, target_table: str) -> bool:
        """
        Fill in the column that holds each row's full path, such as ``Dune: Dune
        Messiah``.

        Each row is committed separately, so a failure leaves the earlier ones updated.


        :param target_table: Name of an existing table with a ``_full`` column.
        :return: True.
        :raises InputIntegrityError: If the table has no such column.
        """
        ...

    # Todo: This also should - probably - be a macros
    @abc.abstractmethod
    def direct_set_tree_ids(self, table: str) -> bool:
        """
        Fill in the column that says which tree each row belongs to.

        The value is the root's ID and name joined by an underscore. Each row is
        committed separately, so a failure leaves the earlier ones updated.


        :param table: Name of an existing table with a ``_tree_id`` column.
        :return: True.
        :raises InputIntegrityError: If the table has no such column.
        """

    # Todo: Make sure all methods are exposed via the driver wrapper.
    @abc.abstractmethod
    def direct_get_all_tree_rows(
        self, start_row: dict[str, Any]
    ) -> list[dict[str, Any]]:
        """
        Return every row of the tree that a row belongs to.


        :param start_row: Any row of the tree, as a dictionary.
        :return: The root and all rows below it. In a table without parents, only the
            row itself.
        :raises DatabaseIntegrityError: If a parent is missing or the tree loops back on
            itself.
        """

    @abc.abstractmethod
    def get_linear_row_index(self, start_row: dict[str, Any]) -> list[dict[str, Any]]:
        """
        Return the rows from the root down to a given row.


        :param start_row: The last row, as a dictionary. A ``table`` entry may be
            removed from it.
        :return: The rows, root first.
        :raises DatabaseIntegrityError: If a parent is missing or the tree loops back on
            itself.
        """

    @abc.abstractmethod
    def direct_get_tree_aggregation_str(
        self, table: str, table_display_column: str, table_row_id: int
    ) -> str:
        """
        Return the path from the root to a row as text, such as ``Dune: Dune Messiah``.


        :param table: Name of an existing table.
        :param table_display_column: Column to show for each row.
        :param table_row_id: ID of the last row.
        :return: The values, root first, joined by ``": "``.
        :raises InputIntegrityError: If the row does not exist.
        :raises DatabaseIntegrityError: If a parent is missing or the tree loops back on
            itself.
        """
