"""
Define how the facade links rows within one table.
"""

from __future__ import annotations

__stability__ = "experimental"
import abc
from typing import Optional


class DatabaseIntralinkRowsMixinAPI[RowT](abc.ABC):
    """
    Create, read and remove links between rows of the same table.

    An example is a work that is a sequel to another. A link has a direction, from the
    *primary* row to the *secondary* row.

    The method notes describe LiuXin's own ``Database`` class.
    """

    @abc.abstractmethod
    def intralink_rows(
        self, primary_row: "RowT", secondary_row: "RowT", link_type: str
    ) -> "RowT":
        """
        Link two rows of the same table.


        :param primary_row: Row the link starts from.
        :param secondary_row: Row the link leads to, in the same table.
        :param link_type: Type of the link. It is stored in lower case without
            surrounding spaces.
        :return: The new link row.
        :raises InputIntegrityError: If the rows cannot be linked or the type is not
            allowed.
        :raises DatabaseIntegrityError: If the link breaks a rule of the database.
        """

    @abc.abstractmethod
    def get_intralink_row(
        self, primary_row: "RowT", secondary_row: "RowT"
    ) -> Optional["RowT"]:
        """
        Return the link row that leads from one row to another.


        :param primary_row: Row the link starts from.
        :param secondary_row: Row the link leads to, in the same table.
        :return: The link row, or None if there is no link in this direction.
        :raises InputIntegrityError: If the rows are in different tables or the table
            has no such links.
        :raises DatabaseIntegrityError: If there are several links, for example of
            different types.
        """

    @abc.abstractmethod
    def get_intralink_rows(
        self,
        row: "RowT",
        primary: bool = True,
        secondary: bool = True,
        link_type_filter: Optional[str] = None,
    ) -> list["RowT"]:
        """
        Return the link rows that start from or lead to a row.


        :param row: Row to look for.
        :param primary: Include links that start from the row.
        :param secondary: Include links that lead to the row.
        :param link_type_filter: Only include links of exactly this type; None includes
            every type. Types are stored in lower case.
        :return: The link rows, those that start from the row first.
        """

    @abc.abstractmethod
    def get_intralinked_rows(
        self, primary_row: Optional["RowT"], secondary_row: Optional["RowT"]
    ) -> list["RowT"]:
        """
        Return the rows at the other end of a row's links.

        Give one of the two arguments: ``primary_row`` to follow links away from it, or
        ``secondary_row`` to follow links back from it.


        :param primary_row: Row the links start from, or None.
        :param secondary_row: Row the links lead to, or None.
        :return: The linked rows. A row linked twice appears twice.
        :raises InputIntegrityError: If neither or both are given, or the row has no ID.
        :raises DatabaseIntegrityError: If a link leads to a missing row.
        """

    @abc.abstractmethod
    def unlinked_intralink(
        self, primary_row: Optional["RowT"], secondary_row: Optional["RowT"]
    ) -> None:
        """
        Remove links within a table. The rows themselves stay.

        Give both rows to remove the link from one to the other. Give only one to remove
        every link that starts from it, or every link that leads to it.


        :param primary_row: Row the links start from, or None.
        :param secondary_row: Row the links lead to, or None.
        :return: None, even if there was nothing to remove.
        :raises InputIntegrityError: If neither row is given.
        :raises DatabaseIntegrityError: If the two rows have several links.
        """
