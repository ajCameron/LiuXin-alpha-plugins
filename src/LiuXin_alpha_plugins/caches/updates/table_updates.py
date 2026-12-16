"""
Describe legacy main-table and association update requests and result payloads.

These mutable payloads describe intentions/results only. They retain
supplied containers, add no validation or normalization, and neither execute
writes nor certify that a database transaction succeeded.

Database identity aliases are imported only during type checking. Postponed
annotations keep these passive requests importable without loading database
implementations. Persistence and cache reconciliation belong to their consumers.
"""

from __future__ import annotations

from LiuXin_alpha_plugins.api.cache_backends.types import InterlinkRowT, RowT

__stability__ = "experimental"
from typing import TYPE_CHECKING

from LiuXin_alpha_plugins.api.cache_backends.types import DatabaseT
from LiuXin_alpha_plugins.api.cache_backends.updates.table_updates import (
    ManyManyInterlinkTableUpdate as ManyManyInterlinkTableUpdate,
)
from LiuXin_alpha_plugins.api.cache_backends.updates.table_updates import (
    ManyManyInterLinkTableUpdateResults as _ManyManyInterLinkTableUpdateResults,
)
from LiuXin_alpha_plugins.api.cache_backends.updates.table_updates import (
    ManyOneInterLinkTableUpdateResults as _ManyOneInterLinkTableUpdateResults,
)

if TYPE_CHECKING:
    pass
from LiuXin_alpha_plugins.api.cache_backends.updates.table_updates import (
    MainTableUpdate as MainTableUpdate,
)
from LiuXin_alpha_plugins.api.cache_backends.updates.table_updates import (
    MainTableUpdateResults as MainTableUpdateResults,
)
from LiuXin_alpha_plugins.api.cache_backends.updates.table_updates import (
    ManyOneInterlinkTableUpdate as ManyOneInterlinkTableUpdate,
)
from LiuXin_alpha_plugins.api.cache_backends.updates.table_updates import (
    OneManyInterlinkTableUpdate as OneManyInterlinkTableUpdate,
)
from LiuXin_alpha_plugins.api.cache_backends.updates.table_updates import (
    OneManyInterLinkTableUpdateResults as OneManyInterLinkTableUpdateResults,
)
from LiuXin_alpha_plugins.api.cache_backends.updates.table_updates import (
    OneOneInterLinkTableUpdate as OneOneInterLinkTableUpdate,
)
from LiuXin_alpha_plugins.api.cache_backends.updates.table_updates import (
    OneOneInterLinkTableUpdateResults as OneOneInterLinkTableUpdateResults,
)


class ManyOneInterLinkTableUpdateResultsBase(
    _ManyOneInterLinkTableUpdateResults[DatabaseT, RowT, InterlinkRowT],
    OneManyInterLinkTableUpdateResults,
):
    """
    Reuse the one-to-many result payload shape for a many-to-one operation.

    This distinct subclass inherits the dataclass constructor and fields
    without adding fields, converting orientation or validating cardinality.
    Callers must populate inherited endpoint/property maps consistently with
    their operation; the class is not an assignment alias.

    Example:
        Construct this result with the same required endpoint and property
        arguments as OneManyInterLinkTableUpdateResults.
    """


ManyOneInterLinkTableUpdateResults = ManyOneInterLinkTableUpdateResultsBase


class ManyManyInterLinkTableUpdateResultsBase(
    _ManyManyInterLinkTableUpdateResults[DatabaseT, RowT, InterlinkRowT],
    OneManyInterLinkTableUpdateResults,
):
    """
    Reuse the one-to-many result payload shape for a many-to-many operation.

    This distinct subclass inherits the dataclass constructor and fields
    without adding fields, converting orientation or validating cardinality.
    Callers must populate inherited endpoint/property maps consistently with
    their operation; the class is not an assignment alias.

    Example:
        Construct this result with the same required endpoint and property
        arguments as OneManyInterLinkTableUpdateResults.
    """


ManyManyInterLinkTableUpdateResults = ManyManyInterLinkTableUpdateResultsBase
