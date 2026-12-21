"""
Re-export the table change records from ``api``, with default result classes.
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
    Report the results of changing a many-to-one link table.

    The fields are those of :class:`OneManyInterLinkTableUpdateResults`.
    """


ManyOneInterLinkTableUpdateResults = ManyOneInterLinkTableUpdateResultsBase


class ManyManyInterLinkTableUpdateResultsBase(
    _ManyManyInterLinkTableUpdateResults[DatabaseT, RowT, InterlinkRowT],
    OneManyInterLinkTableUpdateResults,
):
    """
    Report the results of changing a many-to-many link table.

    The fields are those of :class:`OneManyInterLinkTableUpdateResults`.
    """


ManyManyInterLinkTableUpdateResults = ManyManyInterLinkTableUpdateResultsBase
