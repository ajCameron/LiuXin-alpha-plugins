"""
Provide the starting point for read access to one cached main table.

There are no write methods. Changes go through the public cache or catalogue, which keep
every dependent view up to date.
"""

from __future__ import annotations

from LiuXin_alpha_plugins.api.cache_backends.types import InterlinkRowT, RowT

__stability__ = "experimental"
import abc
from collections.abc import Iterable, Sequence
from typing import TYPE_CHECKING, Any

from LiuXin_alpha_plugins.api.cache_backends.storage_tables_api.single_table_api import (
    StorageCacheSingleTableAPI as _StorageCacheSingleTableAPI,
)
from LiuXin_alpha_plugins.api.cache_backends.types import DatabaseT
from LiuXin_alpha_plugins.caches.storage_tables_api.base_table_api import (
    StorageCacheBaseTableAPI as _DefaultStorageCacheBaseTableAPI,
)

if TYPE_CHECKING:
    from LiuXin_alpha_plugins.api.cache_backends.types import MainTableID


class StorageCacheSingleTableBase(
    _StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT],
    _DefaultStorageCacheBaseTableAPI[DatabaseT, RowT, InterlinkRowT],
):
    """
    Read rows and columns of one cached main table.

    Values are returned as the database holds them, without defaults or formatting. All
    the methods are still abstract here.
    """

    @property
    @abc.abstractmethod
    def row_ids(self) -> Sequence[int]:
        """
        Return the IDs of all cached rows.


        :return: Row IDs, in the same order as the values from :meth:`get_values_for`.
        """
        raise NotImplementedError

    @property
    @abc.abstractmethod
    def id_column(self) -> str:
        """
        Return the name of the column that holds the row ID.


        :return: Column name.
        """
        raise NotImplementedError

    @abc.abstractmethod
    def has_id(self, table_id: int) -> bool:
        """
        Return whether a row is in the cache.


        :param table_id: ID of the row.
        :return: True if the row is cached. A row just added by another process may not
            be.
        """
        raise NotImplementedError

    @abc.abstractmethod
    def get_row_snapshot(self, table_id: int) -> dict[str, Any]:
        """
        Return a copy of one row, which the caller is free to change.


        :param table_id: ID of the row.
        :return: Dictionary from column name to value.
        :raises KeyError: If the row is not in the cache.
        """
        raise NotImplementedError

    @abc.abstractmethod
    def linked_to(self) -> Iterable[str]:
        """
        Return the names of the tables that this one can be linked to.


        :return: Table names from the schema, whether or not any links exist yet.
        """

    @abc.abstractmethod
    def get_values_for(self, column: str) -> Sequence[Any]:
        """
        Return one column's value for every row.


        :param column: Column to read.
        :return: One value per row, in the order of :meth:`row_ids`, with repeats and
            None included.
        """

    @abc.abstractmethod
    def get_unique_values(self, column: str) -> set[Any]:
        """
        Return the different values in one column.


        :param column: Column to read.
        :return: Set of values.
        """

    @abc.abstractmethod
    def get_ids_for_value(self, column: str, value: Any) -> set[int]:
        """
        Return the IDs of the rows that hold a value in one column.


        :param column: Column to search.
        :param value: Value to look for. It must match exactly.
        :return: Set of row IDs; empty if the value is not found.
        """

    @abc.abstractmethod
    def get_col_value_from_id(self, table_id: MainTableID) -> Any:
        """
        Return the value that best represents a row, such as its name or title.

        Unlike the other methods, this lets the backend choose the column.


        :param table_id: ID of the row.
        :return: The value. If the table has no obvious column to use, a backend may
            return the whole row.
        """


StorageCacheSingleTableAPI = StorageCacheSingleTableBase
