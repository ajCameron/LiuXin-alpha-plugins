"""
Define how the facade links rows of different tables.
"""

from __future__ import annotations

__stability__ = "experimental"
import abc
from typing import Any, Iterable, Literal, Optional, Union, overload


class DatabaseInterlinkRowsMixinAPI[RowT](abc.ABC):
    """
    Create, read, order and remove links between rows of different main tables.

    A *link row* is the row in the link table; a *linked row* is the row at its other
    end. Links can have a type, such as an author's role, and a priority, where the
    highest comes first.

    The method notes describe LiuXin's own ``Database`` class.
    """

    @overload
    @abc.abstractmethod
    def get_interlink_row(
        self, primary_row: "RowT", secondary_row: "RowT", onelink: Literal[True] = True
    ) -> Optional["RowT"]:
        """
        Return the link row that joins two rows.


        :param primary_row: Row at one end.
        :param secondary_row: Row at the other end, in a different table.
        :param onelink: Expect at most one link. Pass False to get all of them, for rows
            that are linked with several types.
        :return: One link row, or a list of them if ``onelink`` is False; None if the
            rows are not linked.
        :raises InputIntegrityError: If the two tables cannot be linked.
        :raises DatabaseIntegrityError: If there are several links and ``onelink`` is
            True.
        """
        ...

    @overload
    @abc.abstractmethod
    def get_interlink_row(
        self, primary_row: "RowT", secondary_row: "RowT", onelink: Literal[False]
    ) -> Optional[list["RowT"]]:
        """
        Return the link row that joins two rows.


        :param primary_row: Row at one end.
        :param secondary_row: Row at the other end, in a different table.
        :param onelink: Expect at most one link. Pass False to get all of them, for rows
            that are linked with several types.
        :return: One link row, or a list of them if ``onelink`` is False; None if the
            rows are not linked.
        :raises InputIntegrityError: If the two tables cannot be linked.
        :raises DatabaseIntegrityError: If there are several links and ``onelink`` is
            True.
        """
        ...

    @overload
    @abc.abstractmethod
    def get_interlink_row(
        self, primary_row: "RowT", secondary_row: "RowT", onelink: bool
    ) -> Optional[Union["RowT", list["RowT"]]]:
        """
        Return the link row that joins two rows.


        :param primary_row: Row at one end.
        :param secondary_row: Row at the other end, in a different table.
        :param onelink: Expect at most one link. Pass False to get all of them, for rows
            that are linked with several types.
        :return: One link row, or a list of them if ``onelink`` is False; None if the
            rows are not linked.
        :raises InputIntegrityError: If the two tables cannot be linked.
        :raises DatabaseIntegrityError: If there are several links and ``onelink`` is
            True.
        """
        ...

    @abc.abstractmethod
    def get_interlink_row(
        self, primary_row: "RowT", secondary_row: "RowT", onelink: bool = True
    ) -> Optional[Union["RowT", list["RowT"]]]:
        """
        Return the link row that joins two rows.


        :param primary_row: Row at one end.
        :param secondary_row: Row at the other end, in a different table.
        :param onelink: Expect at most one link. Pass False to get all of them, for rows
            that are linked with several types.
        :return: One link row, or a list of them if ``onelink`` is False; None if the
            rows are not linked.
        :raises InputIntegrityError: If the two tables cannot be linked.
        :raises DatabaseIntegrityError: If there are several links and ``onelink`` is
            True.
        """

    @abc.abstractmethod
    def get_interlink_rows(
        self, primary_row: "RowT", secondary_table: str
    ) -> list["RowT"]:
        """
        Return the link rows from one row to another table.

        These are sorted with the lowest priority first, the opposite
        of :meth:`get_interlinked_rows`.


        :param primary_row: Row to start from.
        :param secondary_table: Name of the other table.
        :return: The link rows.
        :raises InputIntegrityError: If the two tables cannot be linked.
        """

    @abc.abstractmethod
    def get_interlinked_rows(
        self,
        target_row: Optional["RowT"] = None,
        secondary_table: Optional[str] = None,
        type_filter: Optional[str] = None,
        **kwargs: Any,
    ) -> list["RowT | None"]:
        """
        Return the rows that one row is linked to in another table.


        :param target_row: Row to start from.
        :param secondary_table: Name of the other table. It is required.
        :param type_filter: Only follow links of exactly this type; None follows every
            type.
        :param kwargs: ``primary_row`` is accepted as an older name for ``target_row``.
        :return: The linked rows, highest priority first. A row linked twice appears
            twice, and a link to a missing row gives None.
        :raises TypeError: If ``secondary_table`` is missing or another keyword is
            given.
        :raises InputIntegrityError: If the row or the table cannot be used.
        """

    @abc.abstractmethod
    def get_interlink_values(
        self, target_row: "RowT", secondary_column: str
    ) -> set[Any]:
        """
        Collect one column's values from the rows that a row is linked to.


        :param target_row: Row to start from.
        :param secondary_column: Column to read. Its table is found automatically.
        :return: Set of values.
        :raises DatabaseIntegrityError: If a link leads to a missing row.
        """

    @abc.abstractmethod
    def interlink_rows(
        self,
        primary_row: "RowT",
        secondary_row: "RowT",
        priority: Optional[Union[int, float, str]] = "highest",
        type: Optional[str] = None,
        **col_value_pairs: Any,
    ) -> "RowT":
        """
        Link two rows.

        This either succeeds completely or changes nothing.


        :param primary_row: Row at one end.
        :param secondary_row: Row at the other end, in a different table.
        :param priority: Position among the links: a number, ``"highest"`` or
            ``"lowest"`` to go before or after every existing link, None for 0, or
            ``"not_set"`` for the database's default.
        :param type: Type of the link, or None.
        :param col_value_pairs: Values for other link columns, by their short names.
        :return: The new link row.
        :raises InputIntegrityError: If the tables cannot be linked, a row has no ID or
            the priority is not valid.
        :raises DatabaseIntegrityError: If the link breaks a rule of the database, such
            as a second link where only one is allowed.
        """

    @abc.abstractmethod
    def dupe_interlinks(
        self,
        src_row: "RowT",
        dst_row: "RowT",
        swap_priorities: bool = False,
        restrict_to_tables: Optional[Iterable[str]] = None,
        force_priority: Optional[Union[int, float, str]] = None,
    ) -> None:
        """
        Link a second row to everything that a first row is linked to.

        The order is kept, but link types and other link columns are not copied. This
        either succeeds completely or changes nothing.


        :param src_row: Row whose links are copied.
        :param dst_row: Row that gets the new links, in the same table.
        :param swap_priorities: Exchange the priorities of each old link and its copy.
        :param restrict_to_tables: Names of the tables to copy links to, or None for
            every main table.
        :param force_priority: Priority for all of the new links, or None to keep their
            order.
        :return: None.
        """

    @abc.abstractmethod
    def swap_priorities(
        self, src_row: "RowT", dst_row_1: "RowT", dst_row_2: "RowT"
    ) -> None:
        """
        Exchange the priorities of two links from the same row.

        This either succeeds completely or changes nothing.


        :param src_row: Row that both links start from.
        :param dst_row_1: Row at the end of the first link.
        :param dst_row_2: Row at the end of the second link, in the same table as the
            first.
        :return: None.
        """

    @abc.abstractmethod
    def update_interlink(
        self,
        primary_row: "RowT",
        secondary_row: "RowT",
        priority: Optional[Union[int, float, str]] = "unchanged",
        **col_value_pairs: Any,
    ) -> "RowT":
        """
        Change the columns of an existing link.


        :param primary_row: Row at one end.
        :param secondary_row: Row at the other end, in a different table.
        :param priority: Position among the links: a number, ``"highest"`` or
            ``"lowest"`` to go before or after every existing link, None for 0, or
            ``"unchanged"``.
        :param col_value_pairs: New values for other link columns, by their short names.
        :return: The changed link row.
        :raises InputIntegrityError: If the rows are not linked or the priority is not
            valid.
        :raises DatabaseIntegrityError: If the rows have several links or the change
            breaks a rule of the database.
        """

    @abc.abstractmethod
    def update_interlink_priority(
        self, primary_row: "RowT", secondary_table: str, ordered_ids: Iterable[int]
    ) -> None:
        """
        Put a row's links to one table in a given order.

        The links are changed one at a time, so a failure can leave them partly
        reordered. Use a transaction to avoid that.


        :param primary_row: Row that the links start from.
        :param secondary_table: Name of the other table.
        :param ordered_ids: IDs of all of the linked rows, first to last.
        :return: None.
        :raises AssertionError: If the number of IDs differs from the number of linked
            rows.
        :raises KeyError: If an ID is not one of the linked rows.
        """

    @abc.abstractmethod
    def unlink_interlink(self, primary_row: "RowT", secondary_row: "RowT") -> None:
        """
        Remove the one link between two rows. The rows themselves stay.

        For rows with several links, use :meth:`unlink_all`.


        :param primary_row: Row at one end.
        :param secondary_row: Row at the other end, in a different table.
        :return: None.
        :raises InputIntegrityError: If the rows are not linked.
        :raises DatabaseIntegrityError: If the rows have several links.
        """

    @abc.abstractmethod
    def unlink_all(
        self,
        primary_row: "RowT",
        secondary_table: str,
        type_filter: Optional[str] = None,
    ) -> None:
        """
        Remove all links from one row to another table. The rows themselves stay.

        This either succeeds completely or changes nothing.


        :param primary_row: Row that the links start from.
        :param secondary_table: Name of the other table.
        :param type_filter: Only remove links of exactly this type; None removes every
            type.
        :return: None.
        """
