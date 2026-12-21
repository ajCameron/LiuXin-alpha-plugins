"""
Provide the starting point for fields whose values come from a many-to-many link.

Sources and destinations can both have several links.
"""

from __future__ import annotations

from LiuXin_alpha_plugins.api.cache_backends.types import InterlinkRowT, RowT

__stability__ = "experimental"
import abc
from typing import TYPE_CHECKING, Optional, Sequence, TypeVar, Union

from LiuXin_alpha_plugins.api.cache_backends.storage_fields_api.many_many_field_api import (
    ManyToManyFieldAPI as _ManyToManyFieldAPI,
)
from LiuXin_alpha_plugins.api.cache_backends.types import DatabaseT
from LiuXin_alpha_plugins.api.cache_backends.updates.field_updates import (
    ManyManyInTwoTableFieldUpdate as ManyManyInTwoTableFieldUpdate,
)
from LiuXin_alpha_plugins.caches.storage_fields_api.base_field_api import (
    RelationFieldBasicInterfaceAPI as _DefaultRelationFieldBasicInterfaceAPI,
)
from LiuXin_alpha_plugins.caches.storage_fields_api.util_mixins import (
    IndividualLinkProperties as IndividualLinkProperties,
)

if TYPE_CHECKING:
    from LiuXin_alpha_plugins.api.cache_backends.storage_tables_api.link_tables_api.many_many_tables_api import (
        StorageCacheManyToManyLinkTable,
    )
    from LiuXin_alpha_plugins.api.cache_backends.storage_tables_api.single_table_api import (
        StorageCacheSingleTableAPI,
    )
    from LiuXin_alpha_plugins.api.cache_backends.types import (
        DatabaseT,
        InterlinkExtraTypes,
        MainTableColumnName,
        MainTableID,
        MainTableName,
    )
T = TypeVar("T")


class ManyToManyFieldBase(
    _ManyToManyFieldAPI[T, DatabaseT, RowT, InterlinkRowT],
    _DefaultRelationFieldBasicInterfaceAPI[T, DatabaseT, RowT, InterlinkRowT],
):
    """
    Expose a column of a linked table as a field of the source rows.

    Sources and destinations can both have several links. For example, books and their
    tags. The values are read from the destination column ``dst_table_cache_col``. This
    class finds the tables; subclasses load and look up the values.

    Because destinations are shared, changing a value through one source changes it for
    all of them.
    """

    src_table: "StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT]"
    dst_table: "StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT]"
    src_table_id_col: MainTableColumnName
    dst_table_cache_col: MainTableColumnName
    link_table: "StorageCacheManyToManyLinkTable[DatabaseT, RowT, InterlinkRowT]"
    _db: "DatabaseT | None"

    def __init__(
        self,
        src_table: Union[
            "StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT]", MainTableName
        ],
        src_table_id_col: MainTableColumnName,
        dst_table: Union[
            "StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT]", MainTableName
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
    ) -> "StorageCacheManyToManyLinkTable[DatabaseT, RowT, InterlinkRowT]":
        """
        Find the link table that joins the source and destination tables.


        :param src_table: Source table, or its name.
        :param dst_table: Destination table, or its name.
        :return: Link table for this direction. The backend raises an error if the cache
            has none of the right kind.
        """

    @abc.abstractmethod
    def update(self, update: ManyManyInTwoTableFieldUpdate[T]) -> None:
        """
        Write new values or new links and bring the field up to date.

        ``added_maps`` and ``updated_maps`` rewrite the values in rows that are *already
        linked*, and must give one value for each existing link. To change which rows
        are linked, use ``link_replacements``. ``deleted_ids`` removes those sources'
        links; the rows on both sides stay.

        The value lives in the destination row, so editing it for one source also
        changes it for every other source linked to that row.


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
    def ids_values_map(self) -> dict[MainTableID, Sequence[Optional[T]]]:
        """
        Return the field as a mapping from source row ID to values.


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
    def get_values_from_src_id(
        self,
        src_id: MainTableID,
        require_ordering: bool = False,
        type_filter: Optional[str] = None,
    ) -> Sequence[Optional[T]]:
        """
        Return the values for one source row.


        :param src_id: ID of the source row.
        :param require_ordering: Return results in link order. Tables with priorities
            are ordered, highest first, even when this is False.
        :param type_filter: Only consider links of this type; None allows every type. A
            table without link types has no match for any other value.
        :return: One value per link; empty if the source has no links.
        """

    def get_values_from_id(
        self,
        table_id: MainTableID,
        require_ordering: bool = False,
        type_filter: Optional[str] = None,
    ) -> Sequence[Optional[T]]:
        """
        Return the values for one source row, using the name shared by all fields.

        This is another name for :meth:`get_values_from_src_id`.


        :param table_id: ID of the source row.
        :param require_ordering: Return results in link order. Tables with priorities
            are ordered, highest first, even when this is False.
        :param type_filter: Only consider links of this type; None allows every type. A
            table without link types has no match for any other value.
        :return: One value per link; empty if the source has no links.
        """
        return self.get_values_from_src_id(
            table_id, require_ordering=require_ordering, type_filter=type_filter
        )

    @abc.abstractmethod
    def get_value_from_dst_id(self, dst_id: MainTableID) -> Optional[T]:
        """
        Return the value held by one destination row.


        :param dst_id: ID of the destination row.
        :return: The value, or None if it is empty or the row is unknown.
        """

    @abc.abstractmethod
    def get_dst_ids_from_src_id(
        self,
        src_id: MainTableID,
        require_ordering: bool = False,
        type_filter: Optional[str] = None,
    ) -> Sequence[MainTableID]:
        """
        Return the IDs of the destinations linked to a source.


        :param src_id: ID of the source row.
        :param require_ordering: Return results in link order. Tables with priorities
            are ordered, highest first, even when this is False.
        :param type_filter: Only consider links of this type; None allows every type. A
            table without link types has no match for any other value.
        :return: Destination IDs; empty if there are none.
        """

    @abc.abstractmethod
    def get_src_ids_from_dst_id(
        self,
        dst_id: MainTableID,
        require_ordering: bool = False,
        type_filter: Optional[str] = None,
    ) -> Sequence[MainTableID]:
        """
        Return the IDs of the sources linked to a destination.


        :param dst_id: ID of the destination row.
        :param require_ordering: Return results in link order. Tables with priorities
            are ordered, highest first, even when this is False.
        :param type_filter: Only consider links of this type; None allows every type. A
            table without link types has no match for any other value.
        :return: Source IDs; empty if there are none.
        """

    @abc.abstractmethod
    def get_src_ids_from_value(self, value: T) -> list[MainTableID]:
        """
        Return the IDs of the sources that have a value.


        :param value: Value to look for.
        :return: List of source IDs; empty if the value is not found. An ID can appear
            more than once.
        """

    @abc.abstractmethod
    def get_dst_ids_from_value(self, value: T) -> list[MainTableID]:
        """
        Return the IDs of the destination rows that hold a value.


        :param value: Value to look for.
        :return: List of destination IDs; empty if the value is not found.
        """

    @abc.abstractmethod
    def get_link_properties(
        self, src_id: MainTableID, dst_id: MainTableID
    ) -> IndividualLinkProperties:
        """
        Return the details stored on one link.

        LiuXin's backends raise :class:`KeyError` if the rows are not linked.


        :param src_id: ID of the source row.
        :param dst_id: ID of the destination row.
        :return: The link's properties. A property that the link table has no column for
            is None.
        """

    @abc.abstractmethod
    def set_link_properties(
        self, updated_link_properties: IndividualLinkProperties
    ) -> None:
        """
        Change the details stored on one link.

        A property left as None is not changed. To clear one, use :meth:`set_extra`.


        :param updated_link_properties: The two row IDs and the new properties.
        :return: None.
        """

    @abc.abstractmethod
    def get_extra(
        self, src_id: MainTableID, dst_id: MainTableID, extra_type: InterlinkExtraTypes
    ) -> Optional[str | bool | int]:
        """
        Return one property of a link.


        :param src_id: ID of the source row.
        :param dst_id: ID of the destination row.
        :param extra_type: Property to use, such as ``"origin"``.
        :return: The value, or None if it is empty or the link table has no such column.
        """

    @abc.abstractmethod
    def set_extra(
        self,
        src_id: MainTableID,
        dst_id: MainTableID,
        extra_type: InterlinkExtraTypes,
        new_extra_value: Optional[str | bool | int],
    ) -> None:
        """
        Set or clear one property of a link.

        Unlike :meth:`set_link_properties`, None here clears the property. LiuXin's
        backends raise :class:`KeyError` if the link table has no such column.


        :param src_id: ID of the source row.
        :param dst_id: ID of the destination row.
        :param extra_type: Property to use, such as ``"origin"``.
        :param new_extra_value: New value; None clears the property.
        :return: None.
        """


ManyToManyFieldAPI = ManyToManyFieldBase
