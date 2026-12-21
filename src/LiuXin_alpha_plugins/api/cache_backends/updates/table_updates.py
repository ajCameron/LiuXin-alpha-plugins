"""
Define the changes that can be made to cached tables, and their results.

The ``...Update`` records carry a request, and the ``...Results`` records say what was
done. Creating one changes nothing. In the link records, "deleted" IDs name rows whose
*links* are removed; the rows themselves stay. Pairs are always ``(source ID,
destination ID)``.
"""

from __future__ import annotations

from LiuXin_alpha_plugins.api.cache_backends.types import InterlinkRowT, RowT

__stability__ = "experimental"
import dataclasses
from typing import TYPE_CHECKING, Any, Generic

from LiuXin_alpha_plugins.api.cache_backends.types import DatabaseT

if TYPE_CHECKING:
    from LiuXin_alpha_plugins.api.cache_backends.types import (
        DstTableID,
        InterlinkTableID,
        InterLinkTableName,
        MainTableID,
        MainTableName,
        SrcTableID,
    )


@dataclasses.dataclass
class MainTableUpdate:
    """
    Ask for rows to be created, changed and deleted in one main table.

    Example:
        >>> request = MainTableUpdate("works", [{"work_title": "Dune"}], [], {7})
        >>> request.create_these_row_dicts
        [{'work_title': 'Dune'}]


    :ivar main_table: Name of the table.
    :ivar create_these_row_dicts: New rows, as column-to-value dictionaries.
    :ivar update_these_row_dicts: Changed rows, each including its ID.
    :ivar delete_these_ids: IDs of rows to delete.
    """

    main_table: MainTableName
    create_these_row_dicts: list[dict[str, Any]]
    update_these_row_dicts: list[dict[str, Any]]
    delete_these_ids: set[MainTableID]


@dataclasses.dataclass
class MainTableUpdateResults:
    """
    Report what changed in one main table.


    :ivar main_table: Name of the table.
    :ivar dirtied_ids: IDs of every row that may now differ from the cache.
    :ivar changed_row_dicts: The rows that changed, with their new values.
    """

    main_table: MainTableName
    dirtied_ids: set[MainTableID]
    changed_row_dicts: list[dict[str, Any]]


@dataclasses.dataclass
class OneOneInterLinkTableUpdate:
    """
    Ask for links to be created and removed in a one-to-one link table.


    :ivar interlink_table: Name of the link table.
    :ivar create_these_links: Links to make, as a mapping from source ID to destination
        ID.
    :ivar update_for_dst: Changes meant for the destination rows. LiuXin's backends
        ignore this.
    :ivar delete_these_src_ids: Sources whose links should be removed.
    :ivar delete_these_dst_ids: Destinations whose links should be removed.
    :ivar delete_these_link_ids: Link rows to remove, by their own IDs.
    :ivar delete_links_with_this_src_id: Another way to name sources whose links should
        be removed.
    :ivar delete_links_with_this_dst_id: Another way to name destinations whose links
        should be removed.
    :ivar dirtied_src_ids: Sources to refresh in the cache.
    :ivar dirtied_dst_ids: Destinations to refresh in the cache.
    """

    interlink_table: InterLinkTableName
    create_these_links: dict[SrcTableID, Any]
    update_for_dst: dict[str, Any]
    delete_these_src_ids: set[MainTableID]
    delete_these_dst_ids: set[MainTableID]
    delete_these_link_ids: set[InterlinkTableID]
    delete_links_with_this_src_id: set[SrcTableID]
    delete_links_with_this_dst_id: set[DstTableID]
    dirtied_src_ids: set[MainTableID]
    dirtied_dst_ids: set[MainTableID]


@dataclasses.dataclass
class OneOneInterLinkTableUpdateResults:
    """
    Report what changed in a one-to-one link table.


    :ivar interlink_table: Name of the link table.
    :ivar src_ids_deleted: Sources that lost their link.
    :ivar dst_ids_deleted: Destinations that lost their link.
    :ivar dst_ids_added: Destinations that gained a link.
    :ivar dst_ids_updated: Destinations whose link changed.
    :ivar src_values_changed: New destination ID for each source that changed.
    :ivar dirtied_src_ids: Sources that may now differ from the cache.
    :ivar dirtied_dst_ids: Destinations that may now differ from the cache.
    """

    interlink_table: InterLinkTableName
    src_ids_deleted: set[MainTableID]
    dst_ids_deleted: set[MainTableID]
    dst_ids_added: set[MainTableID]
    dst_ids_updated: set[MainTableID]
    src_values_changed: dict[SrcTableID, DstTableID]
    dirtied_src_ids: set[MainTableID]
    dirtied_dst_ids: set[MainTableID]


@dataclasses.dataclass
class OneManyInterlinkTableUpdate:
    """
    Ask for changes to the links in a one-to-many link table.


    :ivar interlink_table: Name of the link table.
    :ivar src_ids_deleted: Sources whose links should all be removed.
    :ivar dst_ids_deleted: Destinations whose links should all be removed.
    :ivar dirtied_src_ids: Sources to refresh in the cache.
    :ivar dirtied_dst_ids: Destinations to refresh in the cache.
    :ivar src_dst_priority_update: Destinations to link to each source, best first.
        Priorities are assigned to match; links to other destinations stay.
    :ivar set_link_priority: Priority to store for each pair.
    :ivar src_dst_type_update: Links to make, as source ID, then link type, then
        destination IDs.
    :ivar set_link_type: Type to store for each pair.
    :ivar src_dst_priority_type_update: The same as ``src_dst_type_update``, with the
        destinations in priority order.
    :ivar set_these_dst_as_primary: Destinations whose link should be marked as primary.
    :ivar set_link_origin: Origin to store for each pair.
    :ivar set_link_policy: Policy to store for each pair.
    :ivar set_link_data: Extra text to store for each pair, or None for no changes.
    :ivar set_link_index: Index to store for each pair, or None for no changes.
    """

    interlink_table: InterLinkTableName
    src_ids_deleted: set[MainTableID]
    dst_ids_deleted: set[MainTableID]
    dirtied_src_ids: set[MainTableID]
    dirtied_dst_ids: set[MainTableID]
    src_dst_priority_update: dict[SrcTableID, list[DstTableID]]
    set_link_priority: dict[tuple[SrcTableID, DstTableID], int]
    src_dst_type_update: dict[SrcTableID, dict[str, set[DstTableID]]]
    set_link_type: dict[tuple[SrcTableID, DstTableID], str]
    src_dst_priority_type_update: dict[SrcTableID, dict[str, list[DstTableID]]]
    set_these_dst_as_primary: set[DstTableID]
    set_link_origin: dict[tuple[SrcTableID, DstTableID], str]
    set_link_policy: dict[tuple[SrcTableID, DstTableID], str]
    set_link_data: dict[tuple[SrcTableID, DstTableID], str] | None = None
    set_link_index: dict[tuple[SrcTableID, DstTableID], int | float | None] | None = (
        None
    )


@dataclasses.dataclass
class OneManyInterLinkTableUpdateResults:
    """
    Report what changed in a one-to-many link table.


    :ivar interlink_table: Name of the link table.
    :ivar src_ids_deleted: Sources that lost links.
    :ivar dst_ids_deleted: Destinations that lost links.
    :ivar dst_ids_added: Destinations that gained a link.
    :ivar dst_ids_updated: Destinations whose link changed.
    :ivar dirtied_src_ids: Sources that may now differ from the cache.
    :ivar dirtied_dst_ids: Destinations that may now differ from the cache.
    :ivar src_values_changed: New destination ID for each source that changed. This
        holds one ID per source, even though a source can have several.
    :ivar priority_updates: New priority for each pair.
    :ivar type_updates: New type for each pair.
    :ivar primary_updates: New primary flag for each pair.
    :ivar origin_updates: New origin for each pair.
    :ivar policy_updates: New policy for each pair.
    :ivar data_updates: New extra text for each pair.
    :ivar index_updates: New index for each pair.
    """

    interlink_table: InterLinkTableName
    src_ids_deleted: set[MainTableID]
    dst_ids_deleted: set[MainTableID]
    dst_ids_added: set[MainTableID]
    dst_ids_updated: set[MainTableID]
    dirtied_src_ids: set[MainTableID]
    dirtied_dst_ids: set[MainTableID]
    src_values_changed: dict[SrcTableID, DstTableID]
    priority_updates: dict[tuple[SrcTableID, DstTableID], int]
    type_updates: dict[tuple[SrcTableID, DstTableID], str]
    primary_updates: dict[tuple[SrcTableID, DstTableID], bool]
    origin_updates: dict[tuple[SrcTableID, DstTableID], str]
    policy_updates: dict[tuple[SrcTableID, DstTableID], str]
    data_updates: dict[tuple[SrcTableID, DstTableID], str]
    index_updates: dict[tuple[SrcTableID, DstTableID], int | float]


@dataclasses.dataclass
class ManyOneInterlinkTableUpdate:
    """
    Ask for changes to the links in a many-to-one link table.

    The three ``src_dst_...`` maps are declared the other way round from their namesakes
    in :class:`OneManyInterlinkTableUpdate`: a *group of sources* is the key and a
    single destination is the value. LiuXin's ``schema_backed`` cache reads those maps
    by source ID, so it cannot use this form. Use the per-pair maps instead.


    :ivar interlink_table: Name of the link table.
    :ivar src_ids_deleted: Sources whose links should all be removed.
    :ivar dst_ids_deleted: Destinations whose links should all be removed.
    :ivar dirtied_src_ids: Sources to refresh in the cache.
    :ivar dirtied_dst_ids: Destinations to refresh in the cache.
    :ivar src_dst_priority_update: Destination for each group of sources, best source
        first.
    :ivar set_link_priority: Priority to store for each pair.
    :ivar src_dst_type_update: Destination for each link type and group of sources.
    :ivar set_link_type: Type to store for each pair.
    :ivar src_dst_priority_type_update: The same as ``src_dst_type_update``, with the
        sources in priority order.
    :ivar set_these_src_as_primary: Sources whose link should be marked as primary.
    :ivar set_link_origin: Origin to store for each pair.
    :ivar set_link_policy: Policy to store for each pair.
    :ivar set_link_data: Extra text to store for each pair, or None for no changes.
    :ivar set_link_index: Index to store for each pair, or None for no changes.
    """

    interlink_table: InterLinkTableName
    src_ids_deleted: set[MainTableID]
    dst_ids_deleted: set[MainTableID]
    dirtied_src_ids: set[MainTableID]
    dirtied_dst_ids: set[MainTableID]
    src_dst_priority_update: dict[tuple[SrcTableID, ...], DstTableID]
    set_link_priority: dict[tuple[SrcTableID, DstTableID], int]
    src_dst_type_update: dict[tuple[str, tuple[SrcTableID, ...]], DstTableID]
    set_link_type: dict[tuple[SrcTableID, DstTableID], str]
    src_dst_priority_type_update: dict[tuple[str, tuple[SrcTableID, ...]], DstTableID]
    set_these_src_as_primary: set[SrcTableID]
    set_link_origin: dict[tuple[SrcTableID, DstTableID], str]
    set_link_policy: dict[tuple[SrcTableID, DstTableID], str]
    set_link_data: dict[tuple[SrcTableID, DstTableID], str] | None = None
    set_link_index: dict[tuple[SrcTableID, DstTableID], int | float | None] | None = (
        None
    )


class ManyOneInterLinkTableUpdateResults(
    OneManyInterLinkTableUpdateResults, Generic[DatabaseT, RowT, InterlinkRowT]
):
    """
    Report what changed in a many-to-one link table.

    The fields are those of :class:`OneManyInterLinkTableUpdateResults`.
    """


@dataclasses.dataclass
class ManyManyInterlinkTableUpdate:
    """
    Ask for changes to the links in a many-to-many link table.

    Links can be given from either end. The ``src_dst_...`` maps are keyed by one
    source. The ``dst_src_...`` maps are keyed by a tuple of sources, with one
    destination as the value.


    :ivar interlink_table: Name of the link table.
    :ivar dirtied_src_ids: Sources to refresh in the cache.
    :ivar dirtied_dst_ids: Destinations to refresh in the cache.
    :ivar src_ids_deleted: Sources whose links should all be removed.
    :ivar dst_ids_deleted: Destinations whose links should all be removed.
    :ivar src_dst_priority_update: Destinations to link to each source, best first.
        Priorities are assigned to match; links to other destinations stay.
    :ivar dst_src_priority_update: Destination for each tuple of sources.
    :ivar set_link_priority: Priority to store for each pair.
    :ivar src_dst_type_update: Links to make, as source ID, then link type, then
        destination IDs.
    :ivar dst_src_type_update: Destination for each link type and tuple of sources.
    :ivar set_link_type: Type to store for each pair.
    :ivar src_dst_priority_type_update: The same as ``src_dst_type_update``, with the
        destinations in priority order.
    :ivar dst_src_priority_type_update: The same as ``dst_src_type_update``, with the
        sources in priority order.
    :ivar set_these_src_as_primary: Sources whose links should be marked as primary.
    :ivar set_these_dst_as_primary: Destinations whose links should be marked as
        primary.
    :ivar set_link_origin: Origin to store for each pair.
    :ivar set_link_policy: Policy to store for each pair.
    :ivar set_link_data: Extra text to store for each pair, or None for no changes.
    :ivar set_link_index: Index to store for each pair, or None for no changes.
    """

    interlink_table: InterLinkTableName
    dirtied_src_ids: set[MainTableID]
    dirtied_dst_ids: set[MainTableID]
    src_ids_deleted: set[MainTableID]
    dst_ids_deleted: set[MainTableID]
    src_dst_priority_update: dict[SrcTableID, list[DstTableID]]
    dst_src_priority_update: dict[tuple[SrcTableID], DstTableID]
    set_link_priority: dict[tuple[SrcTableID, DstTableID], int]
    src_dst_type_update: dict[SrcTableID, dict[str, set[DstTableID]]]
    dst_src_type_update: dict[tuple[str, tuple[SrcTableID]], DstTableID]
    set_link_type: dict[tuple[SrcTableID, DstTableID], str]
    src_dst_priority_type_update: dict[SrcTableID, dict[str, list[DstTableID]]]
    dst_src_priority_type_update: dict[tuple[str, tuple[SrcTableID]], DstTableID]
    set_these_src_as_primary: set[SrcTableID]
    set_these_dst_as_primary: set[DstTableID]
    set_link_origin: dict[tuple[SrcTableID, DstTableID], str]
    set_link_policy: dict[tuple[SrcTableID, DstTableID], str]
    set_link_data: dict[tuple[SrcTableID, DstTableID], str] | None = None
    set_link_index: dict[tuple[SrcTableID, DstTableID], int | float | None] | None = (
        None
    )


class ManyManyInterLinkTableUpdateResults(
    OneManyInterLinkTableUpdateResults, Generic[DatabaseT, RowT, InterlinkRowT]
):
    """
    Report what changed in a many-to-many link table.

    The fields are those of :class:`OneManyInterLinkTableUpdateResults`.
    """
