"""
Define many-to-one link tables in a cache.

Each source has one destination, which several sources can share.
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
        ManyOneInterlinkTableUpdate,
        ManyOneInterLinkTableUpdateResults,
    )


@dataclasses.dataclass(slots=True)
class ManyOneLink:
    """
    Describe one many-to-one link.

    Example:
        >>> ManyOneLink(src_id=1, dst_id=7).dst_id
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


class StorageCacheManyOneGetterAPI(abc.ABC, Generic[DatabaseT, RowT, InterlinkRowT]):
    """
    Look up linked rows, IDs and values in a many-to-one link table.

    Each source has one destination, which several sources can share. "Source" and
    "destination" follow the direction of this view. The same database links can also be
    seen through a view in the opposite direction.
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
    def has_dst(self, src_id: "SrcTableID", type_filter: Optional[str] = None) -> bool:
        """
        Return whether a source has a destination.


        :param src_id: ID of the source row.
        :param type_filter: Only consider links of this type; None allows every type. A
            table without link types has no match for any other value.
        :return: True if a matching link exists.
        """
        ...

    @abc.abstractmethod
    def has_srcs(self, dst_id: "DstTableID", type_filter: Optional[str] = None) -> bool:
        """
        Return whether a destination has any sources.


        :param dst_id: ID of the destination row.
        :param type_filter: Only consider links of this type; None allows every type. A
            table without link types has no match for any other value.
        :return: True if at least one matching link exists.
        """
        ...

    @abc.abstractmethod
    def get_link(
        self, src_id: "SrcTableID", dst_id: "DstTableID"
    ) -> Optional[ManyOneLink]:
        """
        Return the link between a source and a destination.


        :param src_id: ID of the source row.
        :param dst_id: ID of the destination row.
        :return: Link object, or None if the rows are not linked.
        """
        ...

    @abc.abstractmethod
    def get_link_for_src(
        self, src_id: "SrcTableID", type_filter: Optional[str] = None
    ) -> Optional[ManyOneLink]:
        """
        Return a source's link.


        :param src_id: ID of the source row.
        :param type_filter: Only consider links of this type; None allows every type. A
            table without link types has no match for any other value.
        :return: Link object, or None if the source has no link.
        """
        ...

    @abc.abstractmethod
    def get_links_for_dst(
        self,
        dst_id: "DstTableID",
        require_ordering: bool = False,
        type_filter: Optional[str] = None,
    ) -> Sequence[ManyOneLink]:
        """
        Return all links to a destination.


        :param dst_id: ID of the destination row.
        :param require_ordering: Return results in link order. Tables with priorities
            are ordered, highest first, even when this is False.
        :param type_filter: Only consider links of this type; None allows every type. A
            table without link types has no match for any other value.
        :return: Link objects; empty if there are none.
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
        ...

    @abc.abstractmethod
    def get_link_rows_for_dst(
        self,
        dst_id: "DstTableID",
        require_ordering: bool = False,
        type_filter: Optional[str] = None,
    ) -> Sequence["RowT"]:
        """
        Return the database rows for all links to a destination.


        :param dst_id: ID of the destination row.
        :param require_ordering: Return results in link order. Tables with priorities
            are ordered, highest first, even when this is False.
        :param type_filter: Only consider links of this type; None allows every type. A
            table without link types has no match for any other value.
        :return: Link-table rows; empty if there are none.
        """
        ...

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
        ...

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
        ...


class StorageCacheManyToOneLinkTable(
    StorageCacheLinkTableBaseAPI[Any, DatabaseT, RowT, InterlinkRowT],
    StorageCacheManyOneGetterAPI[DatabaseT, RowT, InterlinkRowT],
    Generic[DatabaseT, RowT, InterlinkRowT],
):
    """
    Cache a many-to-one link table and write changes to it.

    Each source has one destination, which several sources can share.

    A backend implements the lookups, and the update steps that write links to the
    database and refresh the cached copy.
    """

    @abc.abstractmethod
    def update(
        self, update: "ManyOneInterlinkTableUpdate"
    ) -> "ManyOneInterLinkTableUpdateResults[DatabaseT, RowT, InterlinkRowT]":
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
        self, update: "ManyOneInterlinkTableUpdate"
    ) -> "ManyOneInterlinkTableUpdate":
        """
        Prepare an update before it is checked and written.

        A backend can normalize IDs or fill in missing parts here.


        :param update: Link changes requested.
        :return: The update to continue with, which may be the same object.
        """
        ...

    @abc.abstractmethod
    def update_precheck(self, update: "ManyOneInterlinkTableUpdate") -> bool:
        """
        Check that a prepared update is acceptable.

        Raise an exception to stop a bad update. LiuXin's backends ignore the result of
        this method, so returning False does not stop the write.


        :param update: Prepared link changes.
        :return: True if the update may go ahead.
        """
        ...

    @abc.abstractmethod
    def update_db(self, update: "ManyOneInterlinkTableUpdate") -> bool:
        """
        Write a prepared update to the database.

        The cache is not touched; :meth:`update_cache` does that next.


        :param update: Prepared link changes.
        :return: True when the changes were written. LiuXin's backends ignore this
            value.
        """
        ...

    @abc.abstractmethod
    def update_cache(self, update: "ManyOneInterlinkTableUpdate") -> bool:
        """
        Bring the cached links up to date after a database write.

        A backend may reload the whole table instead of only the changed links.


        :param update: Link changes that were written.
        :return: True when the cache was refreshed. LiuXin's backends ignore this value.
        """
        ...
