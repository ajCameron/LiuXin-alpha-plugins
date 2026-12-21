"""
Define how the facade works with rows that form trees.
"""

from __future__ import annotations

__stability__ = "experimental"
import abc
from typing import Iterable, Iterator, Union


class DatabaseTreeMixinAPI[RowT](abc.ABC):
    """
    Read and change tables in which each row can have a parent, such as series.

    The method notes describe LiuXin's own ``Database`` class.
    """

    @abc.abstractmethod
    def get_root_row(self, start_row: "RowT") -> "RowT":
        """
        Return the root of the tree that a row belongs to.


        :param start_row: Any row of the tree.
        :return: The root, which is the same row if it has no parent.
        """

    @abc.abstractmethod
    def get_root_series(self, start_row: "RowT") -> "RowT":
        """
        Return the root of the tree that a row belongs to, under this method's older
        name.

        It works for any table that forms trees, not only series.
        See :meth:`get_root_row`.


        :param start_row: Any row of the tree.
        :return: The root.
        """

    @abc.abstractmethod
    def get_children(self, src_row: "RowT") -> list["RowT"]:
        """
        Return the rows directly below a row.


        :param src_row: The parent row.
        :return: Its children, in no particular order.
        """

    @abc.abstractmethod
    def get_linear_row_list(self, start_row: "RowT") -> list["RowT"]:
        """
        Return the rows from the root down to a given row.


        :param start_row: The last row.
        :return: The rows, root first.
        """

    @abc.abstractmethod
    def get_all_tree_rows(
        self, start_row: "RowT", back_iterate: bool = True
    ) -> set["RowT"]:
        """
        Return every row of a tree or of one branch.


        :param start_row: Row to start from.
        :param back_iterate: Go up to the root first, to get the whole tree. Pass False
            for the row and those below it.
        :return: Set of rows.
        :raises InputIntegrityError: If the tree loops back on itself.
        """

    @abc.abstractmethod
    def walk(self, start_row: "RowT") -> Iterator["RowT"]:
        """
        Go through a row and every row below it.


        :param start_row: Row to start from.
        :return: Iterator over the rows.
        """

    @abc.abstractmethod
    def search_tree(self, root_row: "RowT", for_ids: Iterable[int]) -> set[int]:
        """
        Return which of some IDs are in a tree.


        :param root_row: Root of the tree.
        :param for_ids: IDs to look for.
        :return: Set of the IDs that were found.
        """

    @abc.abstractmethod
    def nest_rows(
        self, parent_row: "RowT", child_rows: Union["RowT", Iterable["RowT"]]
    ) -> None:
        """
        Move rows under a new parent.

        This either succeeds completely or changes nothing. Other unsaved changes to the
        row objects stay unsaved.


        :param parent_row: The new parent.
        :param child_rows: One row, or several, in the same table as the parent.
        :return: None.
        :raises InputIntegrityError: If a row is missing, or would end up below itself.
        """

    @abc.abstractmethod
    def delete_tree(self, parent_row: "RowT") -> None:
        """
        Delete a row and every row below it.

        This either succeeds completely or changes nothing.


        :param parent_row: Top row of the branch to delete.
        :return: None, even if the row was already gone.
        """
