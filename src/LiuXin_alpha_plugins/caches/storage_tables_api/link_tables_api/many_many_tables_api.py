"""
Provide the starting point for many-to-many link tables in a cache.

Sources and destinations can both have several links.
"""

from __future__ import annotations

from LiuXin_alpha_plugins.api.cache_backends.types import InterlinkRowT, RowT

__stability__ = "experimental"
import abc
from typing import TYPE_CHECKING, Any, Optional, Sequence

from LiuXin_alpha_plugins.api.cache_backends.storage_tables_api.link_tables_api.many_many_tables_api import (
    StorageCacheManyManyGetterAPI as _StorageCacheManyManyGetterAPI,
)
from LiuXin_alpha_plugins.api.cache_backends.storage_tables_api.link_tables_api.many_many_tables_api import (
    StorageCacheManyToManyLinkTable as _StorageCacheManyToManyLinkTable,
)
from LiuXin_alpha_plugins.api.cache_backends.types import DatabaseT
from LiuXin_alpha_plugins.caches.storage_tables_api.link_tables_api.link_table_base_api import (
    StorageCacheLinkTableBaseAPI as _DefaultStorageCacheLinkTableBaseAPI,
)

if TYPE_CHECKING:
    from LiuXin_alpha_plugins.api.cache_backends.types import (
        DstTableID,
        SrcTableID,
        TableColumnName,
    )
    from LiuXin_alpha_plugins.api.cache_backends.updates.table_updates import (
        ManyManyInterLinkTableUpdateResults,
    )
    from LiuXin_alpha_plugins.caches.updates.table_updates import (
        ManyManyInterlinkTableUpdate,
    )
from LiuXin_alpha_plugins.api.cache_backends.storage_tables_api.link_tables_api.many_many_tables_api import (
    ManyManyLink as ManyManyLink,
)


class StorageCacheManyManyGetterBase(
    _StorageCacheManyManyGetterAPI[DatabaseT, RowT, InterlinkRowT]
):
    """
    Look up linked rows, IDs and values in a many-to-many link table.

    Sources and destinations can both have several links. "Source" and "destination"
    follow the direction of this view. The same database links can also be seen through
    a view in the opposite direction. All the methods are still abstract here.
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
    def get_link(
        self,
        src_id: "SrcTableID",
        dst_id: "DstTableID",
        insist_on_singular: bool = True,
    ) -> Optional[ManyManyLink]:
        """
        Return the link between a source and a destination.


        :param src_id: ID of the source row.
        :param dst_id: ID of the destination row.
        :param insist_on_singular: Raise an error if there are several links, instead of
            returning the first.
        :return: Link object, or None if the rows are not linked.
        :raises RuntimeError: If there are several links and ``insist_on_singular`` is
            true.
        """

    @abc.abstractmethod
    def get_links(
        self, src_id: "SrcTableID", dst_id: "DstTableID"
    ) -> Sequence[ManyManyLink]:
        """
        Return every link between a source and a destination.

        The same two rows can be linked more than once, for example with different link
        types.


        :param src_id: ID of the source row.
        :param dst_id: ID of the destination row.
        :return: Link objects; empty if the rows are not linked.
        """

    @abc.abstractmethod
    def get_links_for_src(
        self,
        src_id: "SrcTableID",
        require_ordering: bool = False,
        type_filter: Optional[str] = None,
    ) -> Sequence[ManyManyLink]:
        """
        Return all links from a source.


        :param src_id: ID of the source row.
        :param require_ordering: Return results in link order. Tables with priorities
            are ordered, highest first, even when this is False.
        :param type_filter: Only consider links of this type; None allows every type. A
            table without link types has no match for any other value.
        :return: Link objects; empty if there are none.
        """

    @abc.abstractmethod
    def get_links_for_dst(
        self,
        dst_id: "DstTableID",
        require_ordering: bool = False,
        type_filter: Optional[str] = None,
    ) -> Sequence[ManyManyLink]:
        """
        Return all links to a destination.


        :param dst_id: ID of the destination row.
        :param require_ordering: Return results in link order. Tables with priorities
            are ordered, highest first, even when this is False.
        :param type_filter: Only consider links of this type; None allows every type. A
            table without link types has no match for any other value.
        :return: Link objects; empty if there are none.
        """

    @abc.abstractmethod
    def get_link_row(
        self,
        src_id: "SrcTableID",
        dst_id: "DstTableID",
        insist_on_singular: bool = True,
    ) -> Optional["RowT"]:
        """
        Return the database row that links a source and a destination.

        Use this when you need columns of the link table itself.


        :param src_id: ID of the source row.
        :param dst_id: ID of the destination row.
        :param insist_on_singular: Raise an error if there are several links, instead of
            returning the first.
        :return: Link-table row, or None if the rows are not linked.
        :raises RuntimeError: If there are several links and ``insist_on_singular`` is
            true.
        """

    @abc.abstractmethod
    def get_link_rows(
        self, src_id: "SrcTableID", dst_id: "DstTableID"
    ) -> Sequence["RowT"]:
        """
        Return every database row linking a source and a destination.


        :param src_id: ID of the source row.
        :param dst_id: ID of the destination row.
        :return: Link-table rows; empty if the rows are not linked.
        """

    @abc.abstractmethod
    def get_src_ids(
        self,
        dst_id: "DstTableID",
        require_ordering: bool = False,
        type_filter: Optional[str] = None,
    ) -> Sequence["SrcTableID"]:
        """
        Return the IDs of the sources linked to a destination.


        :param dst_id: ID of the destination row.
        :param require_ordering: Return results in link order. Tables with priorities
            are ordered, highest first, even when this is False.
        :param type_filter: Only consider links of this type; None allows every type. A
            table without link types has no match for any other value.
        :return: Source IDs; one per link, so an ID can appear twice.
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
    def get_src_rows(
        self,
        dst_id: "DstTableID",
        require_ordering: bool = False,
        type_filter: Optional[str] = None,
    ) -> Sequence["RowT"]:
        """
        Return the source rows linked to a destination.


        :param dst_id: ID of the destination row.
        :param require_ordering: Return results in link order. Tables with priorities
            are ordered, highest first, even when this is False.
        :param type_filter: Only consider links of this type; None allows every type. A
            table without link types has no match for any other value.
        :return: Source rows; one per link.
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
    def get_src_values(
        self,
        dst_id: "DstTableID",
        src_column: "TableColumnName",
        require_ordering: bool = False,
        type_filter: Optional[str] = None,
    ) -> Sequence[Any]:
        """
        Return one column of every source row linked to a destination.


        :param dst_id: ID of the destination row.
        :param src_column: Source column to read.
        :param require_ordering: Return results in link order. Tables with priorities
            are ordered, highest first, even when this is False.
        :param type_filter: Only consider links of this type; None allows every type. A
            table without link types has no match for any other value.
        :return: One value per link, including empty values.
        """

    @abc.abstractmethod
    def get_dst_ids(
        self,
        src_id: "SrcTableID",
        require_ordering: bool = False,
        type_filter: Optional[str] = None,
    ) -> Sequence["DstTableID"]:
        """
        Return the IDs of the destinations linked to a source.


        :param src_id: ID of the source row.
        :param require_ordering: Return results in link order. Tables with priorities
            are ordered, highest first, even when this is False.
        :param type_filter: Only consider links of this type; None allows every type. A
            table without link types has no match for any other value.
        :return: Destination IDs; one per link, so an ID can appear twice.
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
    def get_dst_rows(
        self,
        src_id: "SrcTableID",
        require_ordering: bool = False,
        type_filter: Optional[str] = None,
    ) -> Sequence["RowT"]:
        """
        Return the destination rows linked to a source.


        :param src_id: ID of the source row.
        :param require_ordering: Return results in link order. Tables with priorities
            are ordered, highest first, even when this is False.
        :param type_filter: Only consider links of this type; None allows every type. A
            table without link types has no match for any other value.
        :return: Destination rows; one per link.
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

    @abc.abstractmethod
    def get_dst_values(
        self,
        src_id: "SrcTableID",
        dst_column: "TableColumnName",
        require_ordering: bool = False,
        type_filter: Optional[str] = None,
    ) -> Sequence[Any]:
        """
        Return one column of every destination row linked to a source.


        :param src_id: ID of the source row.
        :param dst_column: Destination column to read.
        :param require_ordering: Return results in link order. Tables with priorities
            are ordered, highest first, even when this is False.
        :param type_filter: Only consider links of this type; None allows every type. A
            table without link types has no match for any other value.
        :return: One value per link, including empty values.
        """


StorageCacheManyManyGetterAPI = StorageCacheManyManyGetterBase


class StorageCacheManyToManyLinkTableBase(
    _StorageCacheManyToManyLinkTable[DatabaseT, RowT, InterlinkRowT],
    _DefaultStorageCacheLinkTableBaseAPI[Any, DatabaseT, RowT, InterlinkRowT],
    StorageCacheManyManyGetterAPI[DatabaseT, RowT, InterlinkRowT],
):
    """
    Cache a many-to-many link table and write changes to it.

    Sources and destinations can both have several links. The lookups and update steps
    are still abstract; this class combines the shared table state with the lookup
    interface.
    """

    @abc.abstractmethod
    def update(
        self, update: "ManyManyInterlinkTableUpdate"
    ) -> "ManyManyInterLinkTableUpdateResults[DatabaseT, RowT, InterlinkRowT]":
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
        self, update: "ManyManyInterlinkTableUpdate"
    ) -> "ManyManyInterlinkTableUpdate":
        """
        Prepare an update before it is checked and written.

        A backend can normalize IDs or fill in missing parts here.


        :param update: Link changes requested.
        :return: The update to continue with, which may be the same object.
        """

    @abc.abstractmethod
    def update_precheck(self, update: "ManyManyInterlinkTableUpdate") -> bool:
        """
        Check that a prepared update is acceptable.

        Raise an exception to stop a bad update. LiuXin's backends ignore the result of
        this method, so returning False does not stop the write.


        :param update: Prepared link changes.
        :return: True if the update may go ahead.
        """

    @abc.abstractmethod
    def update_db(self, update: "ManyManyInterlinkTableUpdate") -> bool:
        """
        Write a prepared update to the database.

        The cache is not touched; :meth:`update_cache` does that next.


        :param update: Prepared link changes.
        :return: True when the changes were written. LiuXin's backends ignore this
            value.
        """

    @abc.abstractmethod
    def update_cache(self, update: "ManyManyInterlinkTableUpdate") -> bool:
        """
        Bring the cached links up to date after a database write.

        A backend may reload the whole table instead of only the changed links.


        :param update: Link changes that were written.
        :return: True when the cache was refreshed. LiuXin's backends ignore this value.
        """


StorageCacheManyToManyLinkTable = StorageCacheManyToManyLinkTableBase
