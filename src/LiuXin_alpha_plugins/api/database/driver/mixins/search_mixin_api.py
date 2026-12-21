"""
Define how a driver looks rows up.
"""

from __future__ import annotations

__stability__ = "stable"

import abc
from collections.abc import Sequence
from typing import TYPE_CHECKING, Any, Iterator, Literal, Optional, Union

if TYPE_CHECKING:
    from LiuXin_alpha_plugins.api.database.query_types import SearchIndex


class DriverSearchMixinAPI(abc.ABC):
    """
    Look rows up and read column values.

    Rows are returned as dictionaries. A missing single row is reported as False or
    None, as each method says. The method notes describe how LiuXin's SQL drivers
    behave; where SQLite and PostgreSQL differ, they say so.
    """

    @staticmethod
    @abc.abstractmethod
    def can_index_be_transformed(target_index: object) -> bool:
        """
        Return whether a parsed query part is ready to be turned into text.


        :param target_index: Part of a parsed query.
        :return: True for a group of three whose last two members are not collections.
            Text counts as a collection here.
        :raises InputIntegrityError: If the part is a collection of some other length.
        """

    # Todo: Check actually returning an iterable
    @abc.abstractmethod
    def direct_get_all_hashes(self) -> set[str]:
        """
        Collect every file hash stored anywhere in the database.


        :return: Set of hashes.
        """

    @abc.abstractmethod
    def direct_get_all_rows(
        self, table: str, sort_column: Optional[str] = None, reverse: bool = False
    ) -> list[dict[str, Any]]:
        """
        Return every row of a table at once.

        For a large table, use :meth:`direct_get_row_dict_iterator` instead.


        :param table: Name of an existing table.
        :param sort_column: Column to sort by, or None for no particular order.
        :param reverse: Sort in descending order. Ignored without ``sort_column``.
        :return: The rows.
        """

    @abc.abstractmethod
    def direct_get_all_values(self, table: str | None, column: str) -> set[Any]:
        """
        Collect every different value in a column.


        :param table: Name of the table, or None to find it from the column.
        :param column: Name of the column.
        :return: Set of values, with None if any row is empty.
        """

    @abc.abstractmethod
    def direct_get_highest_id(self, target_table: str) -> int | None:
        """
        Return the highest row ID in a table.


        :param target_table: Name of an existing table.
        :return: The ID, or None if the table is empty.
        """

    @abc.abstractmethod
    def direct_get_max(self, column: str) -> Optional[int]:
        """
        Return the highest value in a column as a whole number.


        :param column: Name of the column. Its table is found automatically.
        :return: The value with any fraction cut off, or None if the column is empty or
            not numeric.
        """

    @abc.abstractmethod
    def direct_get_min(self, column: str) -> Optional[int]:
        """
        Return the lowest value in a column as a whole number.


        :param column: Name of the column. Its table is found automatically.
        :return: The value with any fraction cut off, or None if the column is empty or
            not numeric.
        """

    @abc.abstractmethod
    def direct_get_random_row_dict(
        self, target_table: str, direct: bool = False
    ) -> Optional[dict[str, Any]]:
        """
        Return a row chosen at random.


        :param target_table: Name of an existing table.
        :param direct: Let the database choose, which is slow for a large table.
            Otherwise IDs are tried at random, which is slow if many are unused.
        :return: The row, or None if the table is empty.
        """

    @abc.abstractmethod
    def direct_get_row_dict_from_id(
        self, table: str, row_id: int
    ) -> dict[str, Any] | Literal[False]:
        """
        Return one row by ID.


        :param table: Name of an existing table.
        :param row_id: ID of the row.
        :return: The row, or False if it does not exist.
        :raises DatabaseIntegrityError: If several rows have the ID.
        """

    @abc.abstractmethod
    def direct_get_row_dict_iterator(
        self, table: str, sort_column: Optional[str] = None, reverse: bool = False
    ) -> Iterator[dict[str, Any]]:
        """
        Go through a table a few rows at a time, in ID order.

        The row with ID 0 is left out. Rows added or removed meanwhile may or may not be
        seen.


        :param table: Name of an existing table.
        :param sort_column: Column to sort by. PostgreSQL supports this; SQLite raises
            :class:`NotImplementedError`.
        :param reverse: Sort in descending order. Ignored without ``sort_column``.
        :return: Iterator over the rows.
        """

    @abc.abstractmethod
    def direct_get_unique_values_iterator(self, target_column: str) -> Iterator[Any]:
        """
        Go through the different values in a column.

        All of the values are loaded before the first is returned, so this saves no
        memory over :meth:`direct_get_unique_values_set`.


        :param target_column: Name of the column. Its table is found automatically.
        :return: Iterator over the values, in no particular order.
        """

    @abc.abstractmethod
    def direct_get_unique_values_set(self, target_column: str) -> set[Any]:
        """
        Return the different values in a column.


        :param target_column: Name of the column. Its table is found automatically.
        :return: Set of values.
        """

    # Todo: We need to pass the search in as values - this is not secure.
    @abc.abstractmethod
    def direct_multi_column_search(
        self, search_index: SearchIndex, iterator_return: bool = False
    ) -> Optional[Union[Iterator[dict[str, Any]], list[dict[str, Any]]]]:
        """
        Find the rows that meet several conditions at once.

        Example conditions are ``("work_title", "=", "Dune")`` and ``("work_id", "IN",
        [1, 2])``. Comparing with None finds empty values. Values are passed to the
        database safely, but column names and operators must be trusted.


        :param search_index: Conditions as ``(column, operator, value)``. All the
            columns must be in the same table.
        :param iterator_return: Return an iterator instead of a list. It holds a
            connection open until it is finished.
        :return: The matching rows, or None if there are no conditions.
        :raises InputIntegrityError: If a condition is not valid.
        """

    @abc.abstractmethod
    def direct_search_table(
        self,
        table: Optional[str] = None,
        column: Optional[str] = None,
        search_term: Optional[Any] = None,
    ) -> list[dict[str, Any]]:
        """
        Find the rows whose column has a given value.


        :param table: Name of an existing table. It is required, although the signature
            allows None.
        :param column: Name of a column in that table.
        :param search_term: Value to match exactly, or None to find empty values. SQLite
            compares it as text.
        :return: The matching rows.
        :raises InputIntegrityError: If the table or column does not exist.
        """

    # Todo: Kill this along with locational_search
    @staticmethod
    @abc.abstractmethod
    def transform_index(target_index: Sequence[str]) -> str:
        """
        Turn one part of a parsed query into text.


        :param target_index: An operator (``token``, ``or`` or ``and``) and two pieces
            of text.
        :return: The text. It is not escaped, so it is not safe to run as SQL.
        :raises LogicalError: If the operator is unknown.
        """

    # Todo: Just remove this entirely
    @abc.abstractmethod
    def direct_locational_search(self, parsed_query: str | Sequence[object]) -> None:
        """
        Search with a parsed query. This was never finished and does not search.


        :param parsed_query: Query from the search parser.
        :return: None if the query is plain text, which is only logged.
        :raises NotImplementedError: For any other query.
        """
        ...
