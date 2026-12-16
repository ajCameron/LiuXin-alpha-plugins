"""Borrowed attachment types and physical cache values; no database ownership."""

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
    """Borrowed physical row; the host retains mutation and transaction ownership."""

    @property
    def row_id(self) -> int | None: ...
    @property
    def row_dict(self) -> Mapping[str, Any] | Literal[False] | None: ...


InterlinkRowAPI = RowAPI

RowT = TypeVar("RowT", bound=RowAPI, default=RowAPI)
InterlinkRowT = TypeVar("InterlinkRowT", bound=RowAPI, default=RowT)
