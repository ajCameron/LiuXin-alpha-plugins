"""
Provide the starting point for fields that hold one value per row.

The value is either in the row itself or in a separate row that is linked to it
one-to-one.
"""

from __future__ import annotations

from LiuXin_alpha_plugins.api.cache_backends.types import InterlinkRowT, RowT

__stability__ = "experimental"
import abc
from typing import TYPE_CHECKING, Any, Optional, TypeVar, Union

from LiuXin_alpha_plugins.api.cache_backends.storage_fields_api.one_one_field_api import (
    CacheOneOneInSameTableFieldAPI as _CacheOneOneInSameTableFieldAPI,
)
from LiuXin_alpha_plugins.api.cache_backends.storage_fields_api.one_one_field_api import (
    CacheOneOneInSameTableFieldUniqueAPI as _CacheOneOneInSameTableFieldUniqueAPI,
)
from LiuXin_alpha_plugins.api.cache_backends.storage_fields_api.one_one_field_api import (
    CacheOneOneInTwoTableFieldAPI as _CacheOneOneInTwoTableFieldAPI,
)
from LiuXin_alpha_plugins.api.cache_backends.storage_fields_api.one_one_field_api import (
    CacheOneOneInTwoTableFieldUniqueAPI as _CacheOneOneInTwoTableFieldUniqueAPI,
)
from LiuXin_alpha_plugins.api.cache_backends.storage_fields_api.one_one_field_api import (
    OneOneInTwoTableFieldUpdate as OneOneInTwoTableFieldUpdate,
)
from LiuXin_alpha_plugins.api.cache_backends.types import DatabaseT
from LiuXin_alpha_plugins.api.cache_backends.updates.field_updates import (
    OneOneInOneTableFieldUpdate as OneOneInOneTableFieldUpdate,
)
from LiuXin_alpha_plugins.caches.storage_fields_api.base_field_api import (
    RelationFieldBasicInterfaceAPI as _DefaultRelationFieldBasicInterfaceAPI,
)
from LiuXin_alpha_plugins.caches.storage_fields_api.base_field_api import (
    ScalarFieldBasicInterfaceAPI as _DefaultScalarFieldBasicInterfaceAPI,
)

if TYPE_CHECKING:
    from LiuXin_alpha_plugins.api.cache_backends.storage_tables_api.link_tables_api.one_one_tables_api import (
        StorageCacheOneToOneLinkTable,
    )
    from LiuXin_alpha_plugins.api.cache_backends.storage_tables_api.single_table_api import (
        StorageCacheSingleTableAPI,
    )
    from LiuXin_alpha_plugins.api.cache_backends.types import (
        DatabaseT,
        MainTableColumnName,
        MainTableID,
        MainTableName,
    )
T = TypeVar("T")


class CacheOneOneInSameTableFieldBase(
    _CacheOneOneInSameTableFieldAPI[T, DatabaseT, RowT, InterlinkRowT],
    _DefaultScalarFieldBasicInterfaceAPI[T, DatabaseT, RowT, InterlinkRowT],
):
    """
    Expose a column of a table as a field.

    For example, the title of a work, stored in the work's own row. This class stores
    the table; subclasses load and look up the values.
    """

    in_table: "StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT]"
    _table_id_col: "MainTableName"
    _table_cached_col: "MainTableName"
    _db: "DatabaseT | None"

    def __init__(
        self,
        in_table: Union[
            "StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT]",
            "MainTableName",
        ],
        db: "DatabaseT",
    ) -> None:
        """
        Attach the field to its table.


        :param in_table: Table that holds the value, or its name.
        :param db: Database to keep for later reads and writes.
        :return: None; values are loaded later, by :meth:`read`.
        """
        self.in_table = self.get_main_table(in_table)
        self._db = db

    @abc.abstractmethod
    def update(self, update: OneOneInOneTableFieldUpdate[T]) -> None:
        """
        Write new values to the table and bring the field up to date.

        ``deleted_ids`` empties the column for those rows. It does not delete the rows.


        :param update: Values to write, clear and refresh.
        :return: None.
        """

    @property
    def table_name(self) -> MainTableName:
        """
        Return the name of the table that holds the value.


        :return: Name of the table.
        """
        return self.in_table.table

    @property
    @abc.abstractmethod
    def ids(self) -> set[MainTableID]:
        """
        Return the IDs of the rows that have an entry in this field.


        :return: Set of row IDs.
        """

    @property
    @abc.abstractmethod
    def values(self) -> list[T]:
        """
        Return every value in the field, repeats included.


        :return: List of values, with one entry per row.
        """

    @property
    @abc.abstractmethod
    def values_set(self) -> set[T]:
        """
        Return the different values in the field.


        :return: Set of values.
        """

    @property
    @abc.abstractmethod
    def ids_values_map(self) -> dict[MainTableID, Optional[T]]:
        """
        Return the field as a mapping from row ID to value.


        :return: Dictionary keyed by row ID.
        """

    @abc.abstractmethod
    def get_value_from_id(self, table_id: MainTableID) -> Optional[T]:
        """
        Return the value for one row.


        :param table_id: ID of the row.
        :return: The value, or None if it is empty or the row is unknown.
        """

    @abc.abstractmethod
    def get_ids_from_value(self, value: T) -> list[MainTableID]:
        """
        Return the IDs of the rows that hold a value.


        :param value: Value to look for.
        :return: List of row IDs; empty if the value is not found.
        """


CacheOneOneInSameTableFieldAPI = CacheOneOneInSameTableFieldBase


class CacheOneOneInSameTableFieldUniqueBase(
    _CacheOneOneInSameTableFieldUniqueAPI[T, DatabaseT, RowT, InterlinkRowT],
    CacheOneOneInSameTableFieldAPI[T, DatabaseT, RowT, InterlinkRowT],
):
    """
    Expose a column whose values are unique within its table.

    This adds a lookup from a value to its single row. It does not enforce uniqueness;
    the database does.
    """

    @abc.abstractmethod
    def get_id_from_value(self, value: T) -> Optional[MainTableID]:
        """
        Return the ID of the one row that holds a value.

        This is for columns whose values are unique.


        :param value: Value to look for.
        :return: Row ID, or None if the value is not found.
        """


CacheOneOneInSameTableFieldUniqueAPI = CacheOneOneInSameTableFieldUniqueBase


class CacheOneOneInTwoTableFieldBase(
    _CacheOneOneInTwoTableFieldAPI[T, DatabaseT, RowT, InterlinkRowT],
    _DefaultRelationFieldBasicInterfaceAPI[T, DatabaseT, RowT, InterlinkRowT],
):
    """
    Expose a column of a linked table as a field of the source rows.

    Each source has at most one destination, and each destination at most one source.
    The values are read from the destination column ``dst_table_cache_col``. This class
    finds the tables; subclasses load and look up the values.
    """

    src_table: "StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT]"
    dst_table: "StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT]"
    src_table_id_col: MainTableColumnName
    dst_table_cache_col: MainTableColumnName
    link_table: "StorageCacheOneToOneLinkTable[Any, DatabaseT, RowT, InterlinkRowT]"
    _db: "DatabaseT | None"

    def __init__(
        self,
        src_table: Union[
            "StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT]",
            "MainTableName",
        ],
        src_table_id_col: MainTableColumnName,
        dst_table: Union[
            "StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT]",
            "MainTableName",
        ],
        dst_table_cache_col: MainTableColumnName,
        db: "DatabaseT",
    ) -> None:
        """
        Attach the field to its source, destination and link tables.

        This calls :meth:`get_main_table` and :meth:`get_link_table`, so a subclass must
        set up whatever those need first.


        :param src_table: Source table, or its name.
        :param src_table_id_col: Name of the source table's ID column.
        :param dst_table: Destination table, or its name.
        :param dst_table_cache_col: Destination column that supplies the values.
        :param db: Database to keep for later reads and writes.
        :return: None; values are loaded later, by :meth:`read`.
        """
        self.src_table = self.get_main_table(src_table)
        self.dst_table = self.get_main_table(dst_table)
        self.link_table = self.get_link_table(self.src_table, self.dst_table)
        self.src_table_id_col = src_table_id_col
        self.dst_table_cache_col = dst_table_cache_col
        self._db = db

    @abc.abstractmethod
    def get_link_table(
        self,
        src_table: Union[
            "StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT]", MainTableName
        ],
        dst_table: Union[
            "StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT]", MainTableName
        ],
    ) -> "StorageCacheOneToOneLinkTable[Any, DatabaseT, RowT, InterlinkRowT]":
        """
        Find the link table that joins the source and destination tables.


        :param src_table: Source table, or its name.
        :param dst_table: Destination table, or its name.
        :return: Link table for this direction. The backend raises an error if the cache
            has none of the right kind.
        """

    @abc.abstractmethod
    def update(self, update: OneOneInTwoTableFieldUpdate[T]) -> None:
        """
        Write new values and bring the field up to date.

        If a source already has a link, the new value is written to the row it is linked
        to. Otherwise a link, and if necessary a destination row, is created when the
        update allows it. A value of None, or an entry in ``deleted_ids``, removes the
        link; the rows on both sides stay.


        :param update: Changes to make, keyed by source ID.
        :return: None.
        """

    @property
    def src_table_name(self) -> MainTableName:
        """
        Return the name of the source table.


        :return: Name of the source table.
        """
        return self.src_table.table

    @property
    def dst_table_name(self) -> MainTableName:
        """
        Return the name of the destination table.


        :return: Name of the destination table.
        """
        return self.dst_table.table

    @property
    @abc.abstractmethod
    def ids(self) -> set[MainTableID]:
        """
        Return the IDs of the source rows that have an entry in this field.


        :return: Set of source row IDs. Sources without a link may be left out.
        """

    @property
    @abc.abstractmethod
    def values(self) -> list[T]:
        """
        Return every value in the field, repeats included.


        :return: List of values, with one entry per link.
        """

    @property
    @abc.abstractmethod
    def values_set(self) -> set[T]:
        """
        Return the different values in the field.


        :return: Set of values.
        """

    @property
    @abc.abstractmethod
    def ids_values_map(self) -> dict[MainTableID, Optional[T]]:
        """
        Return the field as a mapping from source row ID to value.


        :return: Dictionary keyed by source row ID. Sources without a link may be left
            out.
        """

    @property
    @abc.abstractmethod
    def dst_ids_values_map(self) -> dict[MainTableID, Optional[T]]:
        """
        Return the value of each linked destination row.


        :return: Dictionary keyed by destination row ID.
        """

    @abc.abstractmethod
    def get_value_from_src_id(self, src_id: MainTableID) -> Optional[T]:
        """
        Return the value for one source row.


        :param src_id: ID of the source row.
        :return: The value, or None if it is empty or the source has no link.
        """

    def get_value_from_id(self, table_id: MainTableID) -> Optional[T]:
        """
        Return the value for one source row, using the name shared by all single-value
        fields.

        This is another name for :meth:`get_value_from_src_id`.


        :param table_id: ID of the source row.
        :return: The value, or None if it is empty or the source has no link.
        """
        return self.get_value_from_src_id(table_id)

    @abc.abstractmethod
    def get_value_from_dst_id(self, dst_id: MainTableID) -> Optional[T]:
        """
        Return the value held by one destination row.


        :param dst_id: ID of the destination row.
        :return: The value, or None if it is empty or the row is unknown.
        """

    @abc.abstractmethod
    def get_dst_id_from_src_id(self, src_id: MainTableID) -> Optional[MainTableID]:
        """
        Return the ID of the destination linked to a source.


        :param src_id: ID of the source row.
        :return: Destination ID, or None if the source has no link.
        """

    @abc.abstractmethod
    def get_src_id_from_dst_id(self, dst_id: MainTableID) -> Optional[MainTableID]:
        """
        Return the ID of the source linked to a destination.


        :param dst_id: ID of the destination row.
        :return: Source ID, or None if the destination has no link.
        """

    @abc.abstractmethod
    def get_src_ids_from_value(self, value: T) -> list[MainTableID]:
        """
        Return the IDs of the sources that have a value.


        :param value: Value to look for.
        :return: List of source IDs; empty if the value is not found.
        """

    @abc.abstractmethod
    def get_dst_ids_from_value(self, value: T) -> list[MainTableID]:
        """
        Return the IDs of the destination rows that hold a value.


        :param value: Value to look for.
        :return: List of destination IDs; empty if the value is not found.
        """


CacheOneOneInTwoTableFieldAPI = CacheOneOneInTwoTableFieldBase


class CacheOneOneInTwoTableFieldUniqueBase(
    _CacheOneOneInTwoTableFieldUniqueAPI[T, DatabaseT, RowT, InterlinkRowT],
    CacheOneOneInTwoTableFieldAPI[T, DatabaseT, RowT, InterlinkRowT],
):
    """
    Expose a linked column whose values are unique within the destination table.

    This adds lookups from a value to its single source or destination. It does not
    enforce uniqueness; the database does.
    """

    @abc.abstractmethod
    def get_src_id_from_unique_value(self, value: T) -> Optional[MainTableID]:
        """
        Return the ID of the one source that has a value.

        This is for destination columns whose values are unique.


        :param value: Value to look for.
        :return: Source ID, or None if the value is not found.
        """

    @abc.abstractmethod
    def get_dst_id_from_unique_value(self, value: T) -> Optional[MainTableID]:
        """
        Return the ID of the one destination row that holds a value.

        This is for destination columns whose values are unique.


        :param value: Value to look for.
        :return: Destination ID, or None if the value is not found.
        """


CacheOneOneInTwoTableFieldUniqueAPI = CacheOneOneInTwoTableFieldUniqueBase
