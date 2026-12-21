"""
Define the records that describe a link and the properties stored on it.

They only carry values. Nothing here checks them or touches the database.
"""

from __future__ import annotations

__stability__ = "experimental"
import dataclasses
from typing import TYPE_CHECKING, Generic, Optional, TypeVar

if TYPE_CHECKING:
    from LiuXin_alpha_plugins.api.cache_backends.types import (
        MainTableColumnName,
        MainTableID,
        MainTableName,
    )
T = TypeVar("T")


@dataclasses.dataclass
class SrcDstIDMixin:
    """
    Identify the two rows at the ends of a link.

    Example:
        >>> SrcDstIDMixin("books", 1, "tags", 7).dst_table_id
        7


    :ivar src_table: Name of the source table.
    :ivar src_table_id: ID of the source row.
    :ivar dst_table: Name of the destination table.
    :ivar dst_table_id: ID of the destination row.
    """

    src_table: MainTableName
    src_table_id: MainTableID
    dst_table: MainTableName
    dst_table_id: MainTableID


@dataclasses.dataclass
class LinkPropertiesMixin:
    """
    Hold the optional properties of a link.

    None means that a property is empty when reading, and "do not change it" when
    writing. Few link tables have a column for every property.

    Example:
        >>> LinkPropertiesMixin(priority=0).primary is None
        True


    :ivar priority: Position among related links, highest first.
    :ivar primary: Whether this is the main link of its kind.
    :ivar type: Type of the link, such as an author's role.
    :ivar origin: Where the link came from, such as an import.
    :ivar policy: Rule that controls how the link may be changed.
    :ivar data: Extra text.
    :ivar index: Position within the linked thing, such as a number in a series.
    """

    priority: Optional[int] = None
    primary: Optional[bool] = None
    type: Optional[str] = None
    origin: Optional[str] = None
    policy: Optional[str] = None
    data: Optional[str] = None
    index: Optional[int] = None


@dataclasses.dataclass
class IndividualLinkProperties(LinkPropertiesMixin, SrcDstIDMixin):
    """
    Describe one existing link: the rows it joins and its properties.

    Example:
        >>> props = IndividualLinkProperties("books", 1, "tags", 7, priority=3)
        >>> props.src_table_id, props.priority
        (1, 3)
    """


@dataclasses.dataclass
class LinkDstUpdateMixin(Generic[T]):
    """
    Say which destination row a link should lead to.

    With an ID, that row is used. Without one, LiuXin's backends look for a row that
    already holds the value and otherwise create it.

    Example:
        >>> LinkDstUpdateMixin("tags", "name", "Science Fiction").dst_table_id is None
        True


    :ivar dst_table: Name of the destination table.
    :ivar dst_table_target_column: Destination column that holds the value.
    :ivar dst_col_val: Value the destination row should have. It is written to the row
        even when the row is chosen by ID.
    :ivar dst_table_id: ID of an existing destination row, or None to go by value.
    """

    dst_table: MainTableName
    dst_table_target_column: MainTableColumnName
    dst_col_val: Optional[T]
    dst_table_id: Optional[MainTableID] = None


@dataclasses.dataclass
class LinkDstUpdate(LinkPropertiesMixin, LinkDstUpdateMixin[T]):
    """
    Describe one wanted link: the destination row and the link's properties.

    Example:
        >>> update = LinkDstUpdate("tags", "name", "Science Fiction", priority=2)
        >>> update.dst_col_val, update.priority
        ('Science Fiction', 2)
    """
