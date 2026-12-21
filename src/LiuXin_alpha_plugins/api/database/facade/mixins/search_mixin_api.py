"""
Define how the facade finds rows and values.
"""

from __future__ import annotations

__stability__ = "experimental"
import abc
from typing import TYPE_CHECKING, Any, Iterator, Literal, Optional, Union, overload

if TYPE_CHECKING:
    from LiuXin_alpha_plugins.api.database.query_types import SearchIndex


class DatabaseSearchMixinAPI[RowT](abc.ABC):
    """
    Find rows and collect column values.

    The method notes describe LiuXin's own ``Database`` class.
    """

    @abc.abstractmethod
    def search(self, table: str, column: str, search_term: Any) -> list["RowT"]:
        """
        Find the rows whose column has a given value.


        :param table: Name of the table.
        :param column: Name of the column.
        :param search_term: Value to match exactly, or None to find empty values.
        :return: The matching rows.
        """

    @abc.abstractmethod
    def multi_column_search(
        self, search_index: SearchIndex, iterator_return: bool = False
    ) -> Any:
        """
        Find the rows that meet several conditions at once.


        :param search_index: Conditions as ``(column, operator, value)``, such as
            ``("work_id", "IN", [1, 2])``. All the columns must be in the same table.
        :param iterator_return: Read the rows one at a time internally. The result is
            still a list.
        :return: The matching rows.
        """

    @abc.abstractmethod
    def get_unique(self, target_column: str) -> set[Any]:
        """
        Return the different values in a column.

        This is the same as :meth:`get_values_set`.


        :param target_column: Name of the column. Its table is found automatically.
        :return: Set of values.
        """

    @overload
    @abc.abstractmethod
    def get_values_set(
        self, target_column: str, iterator_return: Literal[False] = False
    ) -> set[Any]:
        """
        Return the different values in a column.


        :param target_column: Name of the column. Its table is found automatically.
        :param iterator_return: Return an iterator instead of a set.
        :return: The values.
        """
        ...

    @overload
    @abc.abstractmethod
    def get_values_set(
        self, target_column: str, iterator_return: Literal[True]
    ) -> Iterator[Any]:
        """
        Return the different values in a column.


        :param target_column: Name of the column. Its table is found automatically.
        :param iterator_return: Return an iterator instead of a set.
        :return: The values.
        """
        ...

    @overload
    @abc.abstractmethod
    def get_values_set(
        self, target_column: str, iterator_return: bool
    ) -> set[Any] | Iterator[Any]:
        """
        Return the different values in a column.


        :param target_column: Name of the column. Its table is found automatically.
        :param iterator_return: Return an iterator instead of a set.
        :return: The values.
        """
        ...

    @abc.abstractmethod
    def get_values_set(
        self, target_column: str, iterator_return: bool = False
    ) -> set[Any] | Iterator[Any]:
        """
        Return the different values in a column.


        :param target_column: Name of the column. Its table is found automatically.
        :param iterator_return: Return an iterator instead of a set.
        :return: The values.
        """

    @abc.abstractmethod
    def get_row_from_id(self, table: str, row_id: int) -> Optional["RowT"]:
        """
        Return one row by ID.


        :param table: Name of the table.
        :param row_id: ID of the row.
        :return: The row, or None if it does not exist.
        """

    @abc.abstractmethod
    def get_random_row(self, table: str) -> "RowT":
        """
        Return a row chosen at random.


        :param table: Name of the table. Check first that it has rows: for an empty
            table the result is a row object without a table or an ID.
        :return: The row.
        """

    @abc.abstractmethod
    def get_all_rows(
        self,
        table: str,
        iterator_return: bool = True,
        sort_column: Optional[str] = None,
        reverse: bool = False,
    ) -> Union[list["RowT"], Iterator["RowT"]]:
        """
        Return every row of a table.


        :param table: Name of the table.
        :param iterator_return: Return an iterator, which uses little memory. Pass False
            for a list, which can be sorted.
        :param sort_column: Column to sort by; only for a list.
        :param reverse: Sort in descending order; only for a list.
        :return: The rows.
        :raises NotImplementedError: If an iterator is asked to sort.
        """

    @abc.abstractmethod
    def chunk_iterator(
        self, column: str, target_table: Optional[str] = None
    ) -> Iterator[list["RowT | None"]]:
        """
        Go through a table's rows in groups that share a value in one column.


        :param column: Column to group by. Its table is found automatically.
        :param target_table: Name of another table, to return the linked rows from there
            instead of the grouped rows themselves. A row can then appear more than once
            in a group.
        :return: Iterator over the groups, each a list of rows. The rows with an empty
            value form one group.
        """
