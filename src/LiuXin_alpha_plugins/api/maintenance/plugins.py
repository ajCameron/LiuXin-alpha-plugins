"""
Define maintenance plugin context, telemetry and lifecycle hooks.

Plugins share a database and optional logger. The base supplies inert lifecycle
hooks and accepts every event; subclasses must implement handle_events().
Mode declarations distinguish lazy work from required transactional prompt work.
MaintenanceRuntime supplies transaction-bound prompt and durable lazy execution.
The historical queue engine remains an explicit compatibility route only.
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
    Carry the database and optional logger passed to a plugin.

    Durable handlers receive connection, plugin_id and mode; db is None to prevent
    accidental use of a facade that opens another write connection. The borrowed
    connection permits row SQL only and expires when the handler returns. The old
    queue adapter still supplies db/logger without a transaction guarantee.

    Example:
        >>> context = MaintenancePluginContext(db=None)
        >>> context.logger is None
        True
    """

    db: DatabaseContextT | None
    logger: object | None = None
    connection: RowSQLConnection | None = None
    plugin_id: str | None = None
    mode: MaintenanceMode = MaintenanceMode.LAZY


@dataclasses.dataclass(slots=True)
class MaintenancePluginResult:
    """
    Report handled, deferred and error counts for a plugin batch.

    Counts default to zero and are not range-validated or aggregated by this record.
    The durable runtime requires nonnegative integers, no deferred/errors, and
    handled equal to the selected/coalesced event count. Anything else rolls back
    the batch; lazy failures retain their obligation and retry evidence.

    Example:
        >>> result = MaintenancePluginResult(handled=2)
        >>> result.handled, result.errors
        (2, 0)
    """

    handled: int = 0
    deferred: int = 0
    errors: int = 0


@dataclasses.dataclass(frozen=True, slots=True)
class MaintenancePluginUpgrade:
    """
    Authorize one old version's explicit migration into this implementation.

    replay_pending asserts that the new handler understands the captured old
    events. Otherwise the old implementation must drain them first. A migration
    callback receives a borrowed database-only context and the old declaration.
    It must execute synchronously and return None; deferred work is rejected.
    Its writes share the declaration/receipt transaction; external effects are
    outside this contract. Projections of this plugin and its dependents are
    invalidated before the callback and must be rebuilt under the new policy.
    """

    from_version: str
    replay_pending: bool = False
    migrate: (
        Callable[[MaintenancePluginContext, MaintenanceDeclarationAPI], None] | None
    ) = None
