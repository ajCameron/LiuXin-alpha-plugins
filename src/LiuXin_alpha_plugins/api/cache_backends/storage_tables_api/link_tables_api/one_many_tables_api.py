"""
Define one-to-many link tables in a cache.

A source can have several destinations, but each destination has only one source.
"""

from __future__ import annotations

from LiuXin_alpha_plugins.api.cache_backends.types import InterlinkRowT, RowT

__stability__ = "experimental"
import abc
import dataclasses
from typing import TYPE_CHECKING, Any, Generic, Optional, Sequence

from LiuXin_alpha_plugins.api.cache_backends.storage_tables_api.link_tables_api.link_table_base_api import (
    StorageCacheLinkTableBaseAPI,
)
from LiuXin_alpha_plugins.api.cache_backends.types import DatabaseT

if TYPE_CHECKING:
    from LiuXin_alpha_plugins.api.cache_backends.types import (
        DstTableID,
        InterlinkTableID,
        SrcTableID,
        TableColumnName,
    )
    from LiuXin_alpha_plugins.api.cache_backends.updates.table_updates import (
        OneManyInterlinkTableUpdate,
        OneManyInterLinkTableUpdateResults,
    )


@dataclasses.dataclass(slots=True)
class OneManyLink:
    """
    Describe one one-to-many link.

    Example:
        >>> OneManyLink(src_id=1, dst_id=7).dst_id
        7


    :ivar src_id: ID of the source row.
    :ivar dst_id: ID of the destination row.
    :ivar link_row_id: ID of the row in the link table, or None if not known.
    :ivar link_type: Type of the link, or None if the table has no types.
    :ivar priority: Position among related links, highest first, or None if the table
        has no priorities.
    """

    src_id: "SrcTableID"
    dst_id: "DstTableID"
    link_row_id: Optional["InterlinkTableID"] = None
    link_type: Optional[str] = None
    priority: Optional[int | float] = None


class StorageCacheOneManyGetterAPI(abc.ABC, Generic[DatabaseT, RowT, InterlinkRowT]):
    """
    Look up linked rows, IDs and values in a one-to-many link table.

    A source can have several destinations, but each destination has only one source.
    "Source" and "destination" follow the direction of this view. The same database
    links can also be seen through a view in the opposite direction.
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
        ...

    @abc.abstractmethod
    def has_src(self, dst_id: "DstTableID", type_filter: Optional[str] = None) -> bool:
        """
        Return whether a destination has a source.


        :param dst_id: ID of the destination row.
        :param type_filter: Only consider links of this type; None allows every type. A
            table without link types has no match for any other value.
        :return: True if a matching link exists.
        """
        ...

    @abc.abstractmethod
    def has_dsts(self, src_id: "SrcTableID", type_filter: Optional[str] = None) -> bool:
        """
        Return whether a source has any destinations.


        :param src_id: ID of the source row.
        :param type_filter: Only consider links of this type; None allows every type. A
            table without link types has no match for any other value.
        :return: True if at least one matching link exists.
        """
        ...

    @abc.abstractmethod
    def get_link(
        self, src_id: "SrcTableID", dst_id: "DstTableID"
    ) -> Optional[OneManyLink]:
        """
        Return the link between a source and a destination.


        :param src_id: ID of the source row.
        :param dst_id: ID of the destination row.
        :return: Link object, or None if the rows are not linked.
        """
        ...

    @abc.abstractmethod
    def get_links_for_src(
        self,
        src_id: "SrcTableID",
        require_ordering: bool = False,
        type_filter: Optional[str] = None,
    ) -> Sequence[OneManyLink]:
        """
        Return all links from a source.


        :param src_id: ID of the source row.
        :param require_ordering: Return results in link order. Tables with priorities
            are ordered, highest first, even when this is False.
        :param type_filter: Only consider links of this type; None allows every type. A
            table without link types has no match for any other value.
        :return: Link objects; empty if there are none.
        """
        ...

    @abc.abstractmethod
    def get_link_for_dst(
        self, dst_id: "DstTableID", type_filter: Optional[str] = None
    ) -> Optional[OneManyLink]:
        """
        Return a destination's link.


        :param dst_id: ID of the destination row.
        :param type_filter: Only consider links of this type; None allows every type. A
            table without link types has no match for any other value.
        :return: Link object, or None if the destination has no link.
        """
        ...

    @abc.abstractmethod
    def get_link_row(
        self, src_id: "SrcTableID", dst_id: "DstTableID"
    ) -> Optional["RowT"]:
        """
        Return the database row that links a source and a destination.

        Use this when you need columns of the link table itself.


        :param src_id: ID of the source row.
        :param dst_id: ID of the destination row.
        :return: Link-table row, or None if the rows are not linked.
        """
        ...

    @abc.abstractmethod
    def get_link_rows_for_src(
        self,
        src_id: "SrcTableID",
        require_ordering: bool = False,
        type_filter: Optional[str] = None,
    ) -> Sequence["RowT"]:
        """
        Return the database rows for all links from a source.


        :param src_id: ID of the source row.
        :param require_ordering: Return results in link order. Tables with priorities
            are ordered, highest first, even when this is False.
        :param type_filter: Only consider links of this type; None allows every type. A
            table without link types has no match for any other value.
        :return: Link-table rows; empty if there are none.
        """
        ...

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
        ...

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
        ...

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
        ...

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
        ...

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
        ...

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
        ...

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
        ...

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
        ...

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
        ...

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
        ...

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
        ...


class StorageCacheOneToManyLinkTable(
    StorageCacheLinkTableBaseAPI[Any, DatabaseT, RowT, InterlinkRowT],
    StorageCacheOneManyGetterAPI[DatabaseT, RowT, InterlinkRowT],
    Generic[DatabaseT, RowT, InterlinkRowT],
):
    """
    Cache a one-to-many link table and write changes to it.

    A source can have several destinations, but each destination has only one source.

    A backend implements the lookups, and the update steps that write links to the
    database and refresh the cached copy.
    """

    @abc.abstractmethod
    def update(
        self, update: "OneManyInterlinkTableUpdate"
    ) -> "OneManyInterLinkTableUpdateResults":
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
        ...

    @abc.abstractmethod
    def update_preflight(
        self, update: "OneManyInterlinkTableUpdate"
    ) -> "OneManyInterlinkTableUpdate":
        """
        Prepare an update before it is checked and written.

        A backend can normalize IDs or fill in missing parts here.


        :param update: Link changes requested.
        :return: The update to continue with, which may be the same object.
        """
        ...

    @abc.abstractmethod
    def update_precheck(self, update: "OneManyInterlinkTableUpdate") -> bool:
        """
        Check that a prepared update is acceptable.

        Raise an exception to stop a bad update. LiuXin's backends ignore the result of
        this method, so returning False does not stop the write.


        :param update: Prepared link changes.
        :return: True if the update may go ahead.
        """
        ...

    @abc.abstractmethod
    def update_db(self, update: "OneManyInterlinkTableUpdate") -> bool:
        """
        Write a prepared update to the database.

        The cache is not touched; :meth:`update_cache` does that next.


        :param update: Prepared link changes.
        :return: True when the changes were written. LiuXin's backends ignore this
            value.
        """
        ...

    @abc.abstractmethod
    def update_cache(self, update: "OneManyInterlinkTableUpdate") -> bool:
        """
        Bring the cached links up to date after a database write.

        A backend may reload the whole table instead of only the changed links.


        :param update: Link changes that were written.
        :return: True when the cache was refreshed. LiuXin's backends ignore this value.
        """
        ...
