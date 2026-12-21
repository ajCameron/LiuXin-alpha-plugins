"""
Provide the starting point for one-to-one link tables in a cache.

Each source has at most one destination, and each destination at most one source.
"""

from __future__ import annotations

from LiuXin_alpha_plugins.api.cache_backends.types import InterlinkRowT, RowT

__stability__ = "experimental"
import abc
from typing import TYPE_CHECKING, Any, Optional, Sequence

from LiuXin_alpha_plugins.api.cache_backends.storage_tables_api.link_tables_api.one_one_tables_api import (
    StorageCacheItemCalibreUUIDTableAPI as _StorageCacheItemCalibreUUIDTableAPI,
)
from LiuXin_alpha_plugins.api.cache_backends.storage_tables_api.link_tables_api.one_one_tables_api import (
    StorageCacheOneOneGetterAPI as _StorageCacheOneOneGetterAPI,
)
from LiuXin_alpha_plugins.api.cache_backends.storage_tables_api.link_tables_api.one_one_tables_api import (
    StorageCacheOneToOneLinkTable as _StorageCacheOneToOneLinkTable,
)
from LiuXin_alpha_plugins.api.cache_backends.storage_tables_api.link_tables_api.one_one_tables_api import (
    StorageCacheOneToOneLinkTableAPI as _StorageCacheOneToOneLinkTableAPI,
)
from LiuXin_alpha_plugins.api.cache_backends.types import DatabaseT
from LiuXin_alpha_plugins.caches.storage_tables_api.base_table_api import TableTypes
from LiuXin_alpha_plugins.caches.storage_tables_api.link_tables_api.link_table_base_api import (
    StorageCacheLinkTableBaseAPI as _DefaultStorageCacheLinkTableBaseAPI,
)
from LiuXin_alpha_plugins.caches.storage_tables_api.link_tables_api.link_table_base_api import (
    T,
)

if TYPE_CHECKING:
    from LiuXin_alpha_plugins.api.cache_backends.types import (
        DstTableID,
        SrcTableID,
        TableColumnName,
    )
    from LiuXin_alpha_plugins.caches.updates.table_updates import (
        OneOneInterLinkTableUpdate,
        OneOneInterLinkTableUpdateResults,
    )
from LiuXin_alpha_plugins.api.cache_backends.storage_tables_api.link_tables_api.one_one_tables_api import (
    OneOneLink as OneOneLink,
)


class StorageCacheOneOneGetterBase(
    _StorageCacheOneOneGetterAPI[DatabaseT, RowT, InterlinkRowT]
):
    """
    Look up linked rows, IDs and values in a one-to-one link table.

    Each source has at most one destination, and each destination at most one source.
    "Source" and "destination" follow the direction of this view. The same database
    links can also be seen through a view in the opposite direction. All the methods are
    still abstract here.
    """

    @abc.abstractmethod
    def has_link(
        self,
        src_id: "SrcTableID",
        dst_id: "DstTableID",
        type_filter: Optional[str] = None,
    ) -> bool:
        """
        Return whether a source and a destination are linked.

        Only the link is checked. Either row may be missing from its own table.


        :param src_id: ID of the source row.
        :param dst_id: ID of the destination row.
        :param type_filter: Only consider links of this type; None allows every type. A
            table without link types has no match for any other value.
        :return: True if a matching link exists.
        """

    @abc.abstractmethod
    def has_src(self, dst_id: "DstTableID", type_filter: Optional[str] = None) -> bool:
        """
        Return whether a destination has a source.


        :param dst_id: ID of the destination row.
        :param type_filter: Only consider links of this type; None allows every type. A
            table without link types has no match for any other value.
        :return: True if a matching link exists.
        """

    @abc.abstractmethod
    def has_dst(self, src_id: "SrcTableID", type_filter: Optional[str] = None) -> bool:
        """
        Return whether a source has a destination.


        :param src_id: ID of the source row.
        :param type_filter: Only consider links of this type; None allows every type. A
            table without link types has no match for any other value.
        :return: True if a matching link exists.
        """

    @abc.abstractmethod
    def get_link(
        self,
        src_id: "SrcTableID",
        dst_id: "DstTableID",
        insist_on_singular: bool = True,
        type_filter: Optional[str] = None,
    ) -> Optional[OneOneLink]:
        """
        Return the link between a source and a destination.


        :param src_id: ID of the source row.
        :param dst_id: ID of the destination row.
        :param insist_on_singular: Raise an error if there are several links, instead of
            returning the first.
        :param type_filter: Only consider links of this type; None allows every type. A
            table without link types has no match for any other value.
        :return: Link object, or None if the rows are not linked.
        :raises RuntimeError: If there are several links and ``insist_on_singular`` is
            true.
        """

    @abc.abstractmethod
    def get_link_for_src(
        self, src_id: "SrcTableID", type_filter: Optional[str] = None
    ) -> Optional[OneOneLink]:
        """
        Return a source's link.


        :param src_id: ID of the source row.
        :param type_filter: Only consider links of this type; None allows every type. A
            table without link types has no match for any other value.
        :return: Link object, or None if the source has no link.
        """

    @abc.abstractmethod
    def get_link_for_dst(
        self, dst_id: "DstTableID", type_filter: Optional[str] = None
    ) -> Optional[OneOneLink]:
        """
        Return a destination's link.


        :param dst_id: ID of the destination row.
        :param type_filter: Only consider links of this type; None allows every type. A
            table without link types has no match for any other value.
        :return: Link object, or None if the destination has no link.
        """

    @abc.abstractmethod
    def get_link_row(
        self,
        src_id: "SrcTableID",
        dst_id: "DstTableID",
        insist_on_singular: bool = True,
        type_filter: Optional[str] = None,
    ) -> Optional["RowT"]:
        """
        Return the database row that links a source and a destination.

        Use this when you need columns of the link table itself.


        :param src_id: ID of the source row.
        :param dst_id: ID of the destination row.
        :param insist_on_singular: Raise an error if there are several links, instead of
            returning the first.
        :param type_filter: Only consider links of this type; None allows every type. A
            table without link types has no match for any other value.
        :return: Link-table row, or None if the rows are not linked.
        :raises RuntimeError: If there are several links and ``insist_on_singular`` is
            true.
        """

    @abc.abstractmethod
    def get_link_row_for_src(
        self, src_id: "SrcTableID", type_filter: Optional[str] = None
    ) -> Optional["RowT"]:
        """
        Return the database row for a source's link.


        :param src_id: ID of the source row.
        :param type_filter: Only consider links of this type; None allows every type. A
            table without link types has no match for any other value.
        :return: Link-table row, or None if the source has no link.
        """

    @abc.abstractmethod
    def get_link_row_for_dst(
        self, dst_id: "DstTableID", type_filter: Optional[str] = None
    ) -> Optional["RowT"]:
        """
        Return the database row for a destination's link.


        :param dst_id: ID of the destination row.
        :param type_filter: Only consider links of this type; None allows every type. A
            table without link types has no match for any other value.
        :return: Link-table row, or None if the destination has no link.
        """

    @abc.abstractmethod
    def get_src_id(
        self, dst_id: "DstTableID", type_filter: Optional[str] = None
    ) -> Optional["SrcTableID"]:
        """
        Return the ID of the source linked to a destination.


        :param dst_id: ID of the destination row.
        :param type_filter: Only consider links of this type; None allows every type. A
            table without link types has no match for any other value.
        :return: Source ID, or None if the destination has no link.
        """

    @abc.abstractmethod
    def get_src_row(
        self, dst_id: "DstTableID", type_filter: Optional[str] = None
    ) -> Optional["RowT"]:
        """
        Return the source row linked to a destination.


        :param dst_id: ID of the destination row.
        :param type_filter: Only consider links of this type; None allows every type. A
            table without link types has no match for any other value.
        :return: Source row, or None if there is no link or the row is missing.
        """

    @abc.abstractmethod
    def get_src_value(
        self,
        dst_id: "DstTableID",
        src_column: "TableColumnName",
        type_filter: Optional[str] = None,
    ) -> Any:
        """
        Return one column of the source row linked to a destination.


        :param dst_id: ID of the destination row.
        :param src_column: Source column to read.
        :param type_filter: Only consider links of this type; None allows every type. A
            table without link types has no match for any other value.
        :return: The value, or None if there is no link or the column is empty.
        """

    @abc.abstractmethod
    def get_src_ids_from_value(
        self,
        dst_value: Any,
        dst_column: "TableColumnName",
        require_ordering: bool = False,
        type_filter: Optional[str] = None,
    ) -> Sequence["SrcTableID"]:
        """
        Return the IDs of sources linked to any destination that holds a value.

        Several rows can hold the same value, so there may be several results even when
        each row has only one link.


        :param dst_value: Value to look for in the destination table.
        :param dst_column: Destination column to search.
        :param require_ordering: Return results in link order. Tables with priorities
            are ordered, highest first, even when this is False.
        :param type_filter: Only consider links of this type; None allows every type. A
            table without link types has no match for any other value.
        :return: Source IDs; one per link found, so an ID can appear more than once.
        """

    @abc.abstractmethod
    def get_src_rows_from_value(
        self,
        dst_value: Any,
        dst_column: "TableColumnName",
        require_ordering: bool = False,
        type_filter: Optional[str] = None,
    ) -> Sequence["RowT"]:
        """
        Return the source rows linked to any destination that holds a value.

        Several rows can hold the same value, so there may be several results even when
        each row has only one link.


        :param dst_value: Value to look for in the destination table.
        :param dst_column: Destination column to search.
        :param require_ordering: Return results in link order. Tables with priorities
            are ordered, highest first, even when this is False.
        :param type_filter: Only consider links of this type; None allows every type. A
            table without link types has no match for any other value.
        :return: Source rows; one per link found.
        """

    @abc.abstractmethod
    def get_dst_id(
        self, src_id: "SrcTableID", type_filter: Optional[str] = None
    ) -> Optional["DstTableID"]:
        """
        Return the ID of the destination linked to a source.


        :param src_id: ID of the source row.
        :param type_filter: Only consider links of this type; None allows every type. A
            table without link types has no match for any other value.
        :return: Destination ID, or None if the source has no link.
        """

    @abc.abstractmethod
    def get_dst_row(
        self, src_id: "SrcTableID", type_filter: Optional[str] = None
    ) -> Optional["RowT"]:
        """
        Return the destination row linked to a source.


        :param src_id: ID of the source row.
        :param type_filter: Only consider links of this type; None allows every type. A
            table without link types has no match for any other value.
        :return: Destination row, or None if there is no link or the row is missing.
        """

    @abc.abstractmethod
    def get_dst_value(
        self,
        src_id: "SrcTableID",
        dst_column: "TableColumnName",
        type_filter: Optional[str] = None,
    ) -> Any:
        """
        Return one column of the destination row linked to a source.


        :param src_id: ID of the source row.
        :param dst_column: Destination column to read.
        :param type_filter: Only consider links of this type; None allows every type. A
            table without link types has no match for any other value.
        :return: The value, or None if there is no link or the column is empty.
        """

    @abc.abstractmethod
    def get_dst_ids_from_value(
        self,
        src_value: Any,
        src_column: "TableColumnName",
        require_ordering: bool = False,
        type_filter: Optional[str] = None,
    ) -> Sequence["DstTableID"]:
        """
        Return the IDs of destinations linked to any source that holds a value.

        Several rows can hold the same value, so there may be several results even when
        each row has only one link.


        :param src_value: Value to look for in the source table.
        :param src_column: Source column to search.
        :param require_ordering: Return results in link order. Tables with priorities
            are ordered, highest first, even when this is False.
        :param type_filter: Only consider links of this type; None allows every type. A
            table without link types has no match for any other value.
        :return: Destination IDs; one per link found, so an ID can appear more than
            once.
        """

    @abc.abstractmethod
    def get_dst_rows_from_value(
        self,
        src_value: Any,
        src_column: "TableColumnName",
        require_ordering: bool = False,
        type_filter: Optional[str] = None,
    ) -> Sequence["RowT"]:
        """
        Return the destination rows linked to any source that holds a value.

        Several rows can hold the same value, so there may be several results even when
        each row has only one link.


        :param src_value: Value to look for in the source table.
        :param src_column: Source column to search.
        :param require_ordering: Return results in link order. Tables with priorities
            are ordered, highest first, even when this is False.
        :param type_filter: Only consider links of this type; None allows every type. A
            table without link types has no match for any other value.
        :return: Destination rows; one per link found.
        """


StorageCacheOneOneGetterAPI = StorageCacheOneOneGetterBase


class StorageCacheOneToOneLinkTableBase(
    _StorageCacheOneToOneLinkTable[T, DatabaseT, RowT, InterlinkRowT],
    _DefaultStorageCacheLinkTableBaseAPI[T, DatabaseT, RowT, InterlinkRowT],
    StorageCacheOneOneGetterAPI[DatabaseT, RowT, InterlinkRowT],
):
    """
    Cache a one-to-one link table and write changes to it.

    Each source has at most one destination, and each destination at most one source.
    The lookups and update steps are still abstract; this class combines the shared
    table state with the lookup interface.
    """

    _table_type: TableTypes = TableTypes.ONE_ONE
    _typed: bool = False
    _priority: bool = False

    @abc.abstractmethod
    def update(
        self, update: "OneOneInterLinkTableUpdate"
    ) -> "OneOneInterLinkTableUpdateResults":
        """
        Write link changes to the database and bring the cache up to date.

        LiuXin's backends
        run :meth:`update_preflight`, :meth:`update_precheck`, :meth:`update_db`
        and :meth:`update_cache`, in that order. The caller owns the transaction. If the
        cache refresh fails, the database changes have already been made.


        :param update: Link changes to make.
        :return: A result object, or the update itself in backends that do not build
            one.
        """

    @abc.abstractmethod
    def update_preflight(
        self, update: "OneOneInterLinkTableUpdate"
    ) -> "OneOneInterLinkTableUpdate":
        """
        Prepare an update before it is checked and written.

        A backend can normalize IDs or fill in missing parts here.


        :param update: Link changes requested.
        :return: The update to continue with, which may be the same object.
        """

    @abc.abstractmethod
    def update_precheck(self, update: "OneOneInterLinkTableUpdate") -> bool:
        """
        Check that a prepared update is acceptable.

        Raise an exception to stop a bad update. LiuXin's backends ignore the result of
        this method, so returning False does not stop the write.


        :param update: Prepared link changes.
        :return: True if the update may go ahead.
        """

    @abc.abstractmethod
    def update_db(self, update: "OneOneInterLinkTableUpdate") -> bool:
        """
        Write a prepared update to the database.

        The cache is not touched; :meth:`update_cache` does that next.


        :param update: Prepared link changes.
        :return: True when the changes were written. LiuXin's backends ignore this
            value.
        """

    @abc.abstractmethod
    def update_cache(self, update: "OneOneInterLinkTableUpdate") -> bool:
        """
        Bring the cached links up to date after a database write.

        A backend may reload the whole table instead of only the changed links.


        :param update: Link changes that were written.
        :return: True when the cache was refreshed. LiuXin's backends ignore this value.
        """

    @abc.abstractmethod
    def get_primary_id_secondary_value_map(self) -> dict[int, T]:
        """
        Return the main destination value for each linked source.

        The value comes from :meth:`designated_secondary_col`.


        :return: Dictionary from source ID to value.
        """


StorageCacheOneToOneLinkTable = StorageCacheOneToOneLinkTableBase


class StorageCacheOneToOneLinkTableCompatibilityBase(
    _StorageCacheOneToOneLinkTableAPI[T, DatabaseT, RowT, InterlinkRowT],
    StorageCacheOneToOneLinkTable[T, DatabaseT, RowT, InterlinkRowT],
):
    """
    Keep an older class name for the one-to-one link table working.

    It adds nothing to its parent, but it is a separate class: an instance of the parent
    is not an instance of this.
    """


StorageCacheOneToOneLinkTableAPI = StorageCacheOneToOneLinkTableCompatibilityBase


class StorageCacheItemCalibreUUIDTableBase(
    _StorageCacheItemCalibreUUIDTableAPI[DatabaseT, RowT, InterlinkRowT],
    _DefaultStorageCacheLinkTableBaseAPI[Any, DatabaseT, RowT, InterlinkRowT],
):
    """
    Find Items by the UUID that calibre gave them.

    This links calibre UUIDs to Items, the lowest level of the WEMI model.
    """

    @abc.abstractmethod
    def lookup_by_uuid(self, uuid: str) -> int:
        """
        Return the Item that has a calibre UUID.


        :param uuid: UUID that calibre gave the book.
        :return: ID of the Item. How a missing or duplicated UUID is reported depends on
            the backend.
        """


StorageCacheItemCalibreUUIDTableAPI = StorageCacheItemCalibreUUIDTableBase
