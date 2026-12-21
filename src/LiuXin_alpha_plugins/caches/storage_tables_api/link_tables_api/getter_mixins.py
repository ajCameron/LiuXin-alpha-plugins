"""
Look up linked rows in either direction, whatever kind of link joins them.

Every method starts from one side of a link and returns a list from the other.
"""

from __future__ import annotations

from LiuXin_alpha_plugins.api.cache_backends.types import InterlinkRowT, RowT

__stability__ = "experimental"
import abc
from typing import Any, Optional, Sequence

from LiuXin_alpha_plugins.api.cache_backends.storage_tables_api.link_tables_api.getter_mixins import (
    StorageCacheGetterMixinAPI as _StorageCacheGetterMixinAPI,
)
from LiuXin_alpha_plugins.api.cache_backends.types import (
    DatabaseT,
    DstTableID,
    SrcTableID,
    TableColumnName,
)


class StorageCacheGetterMixinBase(
    _StorageCacheGetterMixinAPI[DatabaseT, RowT, InterlinkRowT]
):
    """
    Look up linked rows, IDs and values from either side of a link table.

    "Source" and "destination" follow the direction of this view. The same database
    links can also be seen through a view in the opposite direction. All the methods are
    still abstract here.
    """

    @abc.abstractmethod
    def get_src_ids(
        self,
        dst_id: DstTableID,
        require_ordering: bool = False,
        type_filter: Optional[str] = None,
    ) -> Sequence[SrcTableID]:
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
        dst_column: TableColumnName,
        require_ordering: bool = False,
        type_filter: Optional[str] = None,
    ) -> Sequence[SrcTableID]:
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
        dst_id: DstTableID,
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
        dst_column: TableColumnName,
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
        dst_id: DstTableID,
        src_column: TableColumnName,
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
        src_id: SrcTableID,
        require_ordering: bool = False,
        type_filter: Optional[str] = None,
    ) -> Sequence[DstTableID]:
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
        src_column: TableColumnName,
        require_ordering: bool = False,
        type_filter: Optional[str] = None,
    ) -> Sequence[DstTableID]:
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
        src_id: SrcTableID,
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
        src_column: TableColumnName,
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
        src_id: SrcTableID,
        dst_column: TableColumnName,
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

    @abc.abstractmethod
    def get_link_row(
        self, src_id: SrcTableID, dst_id: DstTableID, insist_on_singular: bool = True
    ) -> Optional["InterlinkRowT"]:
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
        self, src_id: SrcTableID, dst_id: DstTableID
    ) -> Sequence["InterlinkRowT"]:
        """
        Return every database row linking a source and a destination.


        :param src_id: ID of the source row.
        :param dst_id: ID of the destination row.
        :return: Link-table rows; empty if the rows are not linked.
        """


StorageCacheGetterMixinAPI = StorageCacheGetterMixinBase
