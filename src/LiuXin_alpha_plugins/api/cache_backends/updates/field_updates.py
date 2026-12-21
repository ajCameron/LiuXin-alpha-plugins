"""
Define the changes that can be made through a cache field.

These records only carry the request; a field's ``update`` method carries it out. Sets
and dictionaries are kept as given, not copied. IDs always refer to the source rows, the
ones the field belongs to, and those rows are never deleted.
"""

from __future__ import annotations

__stability__ = "experimental"
import dataclasses
from typing import TYPE_CHECKING, Generic, Optional, Sequence, TypeVar

from LiuXin_alpha_plugins.api.cache_backends.types import (
    MainTableColumnName,
    MainTableID,
    MainTableName,
)

if TYPE_CHECKING:
    from LiuXin_alpha_plugins.api.cache_backends.storage_fields_api.util_mixins import (
        LinkDstUpdate,
    )
T = TypeVar("T")


@dataclasses.dataclass
class ManyManyInTwoTableFieldUpdate(Generic[T]):
    """
    Change a field whose sources can have several shared values, such as tags.

    ``added_maps`` and ``updated_maps`` change the text held by rows that are already
    linked. To link a source to different rows, use ``link_replacements``. A source may
    appear in only one of the two. Destination rows are shared here, so a changed value
    is seen by every source linked to that row.

    Example:
        >>> change = ManyManyInTwoTableFieldUpdate(
        ...     "books", "tags", "name", {}, {}, {1}, set()
        ... )
        >>> change.deleted_ids, change.unique
        ({1}, False)


    :ivar src_table: Name of the source table.
    :ivar dst_table: Name of the destination table.
    :ivar dst_table_target_column: Destination column that holds the values.
    :ivar added_maps: New values, as a mapping from source ID to sequence with one value
        per existing link.
    :ivar updated_maps: Changed values, in the same form. Backends treat both maps
        alike, and this one wins if a source is in both.
    :ivar deleted_ids: Sources whose links should be removed.
    :ivar dirtied: Sources to refresh without changing them.
    :ivar unique: Whether values are meant to be unique. This is a note, not a check.
    :ivar link_replacements: The complete set of links each listed source should have,
        in order. Its existing links are removed.
    """

    src_table: MainTableName
    dst_table: MainTableName
    dst_table_target_column: MainTableColumnName
    added_maps: dict[MainTableID, Sequence[Optional[T]]]
    updated_maps: dict[MainTableID, Sequence[Optional[T]]]
    deleted_ids: set[MainTableID]
    dirtied: set[MainTableID]
    unique: bool = False
    link_replacements: dict[MainTableID, Sequence[LinkDstUpdate[T]]] = (
        dataclasses.field(default_factory=dict)
    )


@dataclasses.dataclass
class ManyOneInTwoTableFieldUpdate(Generic[T]):
    """
    Change a field whose sources each have one shared value, such as a publisher.

    If a source already has a link, its new value is written into the linked row. Such
    rows are shared, so every other source linked to that row sees the change. A source
    without a link needs ``create_missing_links``; the backend then uses an existing row
    with that value, or creates one if ``create_missing_related_rows`` is also set.

    Example:
        >>> change = ManyOneInTwoTableFieldUpdate(
        ...     "books", "tags", "name", {}, {}, {1}, set()
        ... )
        >>> change.deleted_ids, change.unique
        ({1}, False)


    :ivar src_table: Name of the source table.
    :ivar dst_table: Name of the destination table.
    :ivar dst_table_target_column: Destination column that holds the values.
    :ivar added_maps: New values, as a mapping from source ID to value.
    :ivar updated_maps: Changed values, in the same form. Backends treat both maps
        alike, and this one wins if a source is in both.
    :ivar deleted_ids: Sources whose links should be removed.
    :ivar dirtied: Sources to refresh without changing them.
    :ivar unique: Whether values are meant to be unique. This is a note, not a check.
    :ivar create_missing_links: Allow new links for sources that have none.
    :ivar create_missing_related_rows: Allow new destination rows when none holds the
        value. This needs ``create_missing_links`` as well.
    """

    src_table: MainTableName
    dst_table: MainTableName
    dst_table_target_column: MainTableColumnName
    added_maps: dict[MainTableID, Optional[T]]
    updated_maps: dict[MainTableID, Optional[T]]
    deleted_ids: set[MainTableID]
    dirtied: set[MainTableID]
    unique: bool = False
    create_missing_links: bool = False
    create_missing_related_rows: bool = False


@dataclasses.dataclass
class OneManyInTwoTableFieldUpdate(Generic[T]):
    """
    Change a field whose sources can have several values of their own.

    ``added_maps`` and ``updated_maps`` change the text held by rows that are already
    linked. To link a source to different rows, use ``link_replacements``. A source may
    appear in only one of the two.

    Example:
        >>> change = OneManyInTwoTableFieldUpdate(
        ...     "books", "tags", "name", {}, {}, {1}, set()
        ... )
        >>> change.deleted_ids, change.unique
        ({1}, False)


    :ivar src_table: Name of the source table.
    :ivar dst_table: Name of the destination table.
    :ivar dst_table_target_column: Destination column that holds the values.
    :ivar added_maps: New values, as a mapping from source ID to sequence with one value
        per existing link.
    :ivar updated_maps: Changed values, in the same form. Backends treat both maps
        alike, and this one wins if a source is in both.
    :ivar deleted_ids: Sources whose links should be removed.
    :ivar dirtied: Sources to refresh without changing them.
    :ivar unique: Whether values are meant to be unique. This is a note, not a check.
    :ivar link_replacements: The complete set of links each listed source should have,
        in order. Its existing links are removed.
    """

    src_table: MainTableName
    dst_table: MainTableName
    dst_table_target_column: MainTableColumnName
    added_maps: dict[MainTableID, Sequence[Optional[T]]]
    updated_maps: dict[MainTableID, Sequence[Optional[T]]]
    deleted_ids: set[MainTableID]
    dirtied: set[MainTableID]
    unique: bool = False
    link_replacements: dict[MainTableID, Sequence[LinkDstUpdate[T]]] = (
        dataclasses.field(default_factory=dict)
    )


@dataclasses.dataclass
class OneOneInOneTableFieldUpdate(Generic[T]):
    """
    Change a field stored in the rows it belongs to.

    Example:
        >>> change = OneOneInOneTableFieldUpdate({}, {}, {7}, set())
        >>> change.deleted_ids
        {7}


    :ivar added_maps: New values, keyed by row ID.
    :ivar updated_maps: Changed values, keyed by row ID.
    :ivar deleted_ids: Rows whose value should be emptied. The rows themselves stay.
    :ivar dirtied: Rows to refresh without changing them.
    :ivar unique: Whether values are meant to be unique. This is a note, not a check.
    """

    added_maps: dict[MainTableID, Optional[T]]
    updated_maps: dict[MainTableID, Optional[T]]
    deleted_ids: set[MainTableID]
    dirtied: set[MainTableID]
    unique: bool = False
