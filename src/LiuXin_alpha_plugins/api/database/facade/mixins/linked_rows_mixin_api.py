"""
Define simple lookups of the rows linked to a row.
"""

from __future__ import annotations

__stability__ = "experimental"
import abc
from typing import Any, Iterable, Optional


class DatabaseLinkedRowsMixinAPI[RowT](abc.ABC):
    """
    Look up directly linked rows without knowing how the tables are joined.

    Asking for a row's own table returns the row itself, not other rows of that table
    that it is linked to.

    The method notes describe LiuXin's own ``Database`` class.
    """

    @abc.abstractmethod
    def get_linked_rows(
        self,
        seed_row: "RowT | dict[str, Any]",
        target_table: str,
        *,
        type_filter: Optional[str] = None,
    ) -> list["RowT | None"]:
        """
        Return the rows in a table that a row is linked to.


        :param seed_row: Row to start from, or its dictionary.
        :param target_table: Name of the table to look in.
        :param type_filter: Only follow links of exactly this type; None follows every
            type.
        :return: The rows, highest priority first. A link to a missing row gives None.
        """

    @abc.abstractmethod
    def get_first_linked_row(
        self,
        seed_row: "RowT | dict[str, Any]",
        target_table: str,
        *,
        type_filter: Optional[str] = None,
    ) -> Optional["RowT"]:
        """
        Return the linked row with the highest priority.


        :param seed_row: Row to start from, or its dictionary.
        :param target_table: Name of the table to look in.
        :param type_filter: Only follow links of exactly this type; None follows every
            type.
        :return: The row, or None if there is none.
        """

    @abc.abstractmethod
    def get_linked_ids_set(
        self,
        seed_row: "RowT | dict[str, Any]",
        target_table: str,
        *,
        type_filter: Optional[str] = None,
    ) -> set[Any]:
        """
        Return the IDs of the rows in a table that a row is linked to.


        :param seed_row: Row to start from, or its dictionary.
        :param target_table: Name of the table to look in.
        :param type_filter: Only follow links of exactly this type; None follows every
            type.
        :return: Set of IDs.
        """

    @abc.abstractmethod
    def get_linked_fingerprint(
        self,
        seed_row: "RowT | dict[str, Any]",
        *,
        target_tables: Optional[Iterable[str]] = None,
        type_filter: Optional[str] = None,
    ) -> set[str]:
        """
        Return names for everything a row is directly linked to, for comparing two rows'
        links.


        :param seed_row: Row to start from, or its dictionary.
        :param target_tables: Names of the tables to include, or None for every main
            table.
        :param type_filter: Only follow links of exactly this type; None follows every
            type.
        :return: Set of texts such as ``works_12``. The row itself is included if its
            own table is.
        """
