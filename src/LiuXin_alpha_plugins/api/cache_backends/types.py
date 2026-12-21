"""
Name the types shared by the storage cache interfaces.

IDs and table names are plain ``int`` and ``str``; the separate names only show which
table an ID belongs to. The type variables let a host use its own database and row
classes.
"""

from __future__ import annotations

__stability__ = "experimental"
from collections.abc import Mapping
from typing import Any, Literal, Protocol, TypeVar

DatabaseT = TypeVar("DatabaseT", default=Any)
MainTableID = int
SrcTableID = int
DstTableID = int
InterlinkTableID = int
MainTableName = str
MainTableColumnName = str
TableColumnName = str
InterLinkTableName = str
InterlinkExtraTypes = Literal[
    "priority",
    "primary",
    "type",
    "origin",
    "policy",
    "data",
    "index",
    "sequence_number",
    "is_required",
]


class RowAPI(Protocol):
    """
    Describe what the cache needs from a database row. The host owns the row.
    """

    @property
    def row_id(self) -> int | None:
        """
        Return the row's ID.


        :return: The ID, or None for a row that has not been saved.
        """
        ...

    @property
    def row_dict(self) -> Mapping[str, Any] | Literal[False] | None:
        """
        Return the row's columns and values.


        :return: Mapping from column name to value. None or False means that the row
            holds no data.
        """
        ...


InterlinkRowAPI = RowAPI

RowT = TypeVar("RowT", bound=RowAPI, default=RowAPI)
InterlinkRowT = TypeVar("InterlinkRowT", bound=RowAPI, default=RowT)
