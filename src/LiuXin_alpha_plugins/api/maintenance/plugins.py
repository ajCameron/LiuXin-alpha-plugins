"""
Define what a maintenance plugin is given and what it reports back.
"""

from __future__ import annotations

__stability__ = "stable"

import dataclasses
from collections.abc import Callable
from typing import TYPE_CHECKING

from LiuXin_alpha_plugins.api.maintenance.modes import MaintenanceMode

if TYPE_CHECKING:
    from LiuXin_alpha_plugins.api.database.driver_types import RowSQLConnection
    from LiuXin_alpha_plugins.api.maintenance.declarations import (
        MaintenanceDeclarationAPI,
    )


@dataclasses.dataclass(slots=True)
class MaintenancePluginContext[DatabaseContextT = object]:
    """
    Give a maintenance plugin its database access and logger.

    Normally ``connection`` is set and ``db`` is None. Only the older queue-based engine
    sets ``db``, and it gives no protection if the work fails partway.

    Example:
        >>> context = MaintenancePluginContext(db=None)
        >>> context.logger is None
        True


    :ivar db: Database facade, under the older engine only.
    :ivar logger: Logger to use, or None.
    :ivar connection: Connection for all of the plugin's changes. It accepts SQL that
        reads or changes rows, and stops working when the call returns.
    :ivar plugin_id: Name of the plugin.
    :ivar mode: When the work must be finished.
    """

    db: DatabaseContextT | None
    logger: object | None = None
    connection: RowSQLConnection | None = None
    plugin_id: str | None = None
    mode: MaintenanceMode = MaintenanceMode.LAZY


@dataclasses.dataclass(slots=True)
class MaintenancePluginResult:
    """
    Report what happened to a batch of events.

    ``handled`` must equal the number of events received, and the others must be zero.
    Otherwise the whole batch is undone.

    Example:
        >>> result = MaintenancePluginResult(handled=2)
        >>> result.handled, result.errors
        (2, 0)


    :ivar handled: Number of events dealt with.
    :ivar deferred: Number of events left for later.
    :ivar errors: Number of events that failed.
    """

    handled: int = 0
    deferred: int = 0
    errors: int = 0


@dataclasses.dataclass(frozen=True, slots=True)
class MaintenancePluginUpgrade:
    """
    Describe how to move from one older version of a plugin to this one.

    The plugin's derived data is treated as out of date after an upgrade and must be
    rebuilt.


    :ivar from_version: Version to upgrade from.
    :ivar replay_pending: Whether this version can handle events recorded for the old
        one. If not, the old version must finish them first.
    :ivar migrate: Function that changes stored data, or None. It is given a context and
        the old declaration. It must use only the context's connection, and return None.
    """

    from_version: str
    replay_pending: bool = False
    migrate: (
        Callable[[MaintenancePluginContext, MaintenanceDeclarationAPI], None] | None
    ) = None
