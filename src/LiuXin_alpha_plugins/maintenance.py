"""
Default behaviour for maintenance plugins.
"""

from __future__ import annotations

__stability__ = "stable"

import abc
from collections.abc import Hashable, Iterable

from LiuXin_alpha_plugins.api.maintenance.contracts import MaintenancePluginAPI
from LiuXin_alpha_plugins.api.maintenance.events import MaintenanceEvent
from LiuXin_alpha_plugins.api.maintenance.modes import MaintenanceMode
from LiuXin_alpha_plugins.api.maintenance.plugins import (
    MaintenancePluginContext,
    MaintenancePluginResult,
    MaintenancePluginUpgrade,
)


class MaintenancePluginBase(MaintenancePluginAPI, abc.ABC):
    """
    Supply default lifecycle, selection and coalescing behavior for plugins.

    Declare a stable name/version, physical tables and optional dependencies.
    Installation persists the declaration and enabled_by_default. Dependencies
    precede priority ordering. mode defaults to LAZY; PROMPT runs in the source
    write unit. Implement database-only effects through context.connection.

    Example:
        >>> import inspect
        >>> inspect.isabstract(MaintenancePluginBase)
        True
    """

    name = "maintenance-plugin"
    version = "1"
    tables: tuple[str, ...] = ()
    dependencies: tuple[str, ...] = ()
    mode: MaintenanceMode = MaintenanceMode.LAZY
    priority = 0
    enabled_by_default = True
    retry_limit = 5
    retry_backoff_s = 1.0
    upgrades: tuple[MaintenancePluginUpgrade, ...] = ()

    def startup(self, context: MaintenancePluginContext) -> None:
        """
        Provide a lifecycle hook that ignores the context and performs no work.

        Example:
            >>> worker.startup(context)  # doctest: +SKIP


        :param context: Database and logger context for this invocation.
        :return: None.
        """
        return None

    def shutdown(self, context: MaintenancePluginContext) -> None:
        """
        Provide a lifecycle hook that ignores the context and performs no work.

        Example:
            >>> worker.shutdown(context)  # doctest: +SKIP


        :param context: Database and logger context for this invocation.
        :return: None.
        """
        return None

    def wants_event(self, event: MaintenanceEvent) -> bool:
        """
        Accept every event unless a subclass narrows selection.

        Durable execution requires an actual bool; False deliberately skips an
        event, while None and other truthy/falsey values fail the whole invocation.

        Example:
            >>> worker.wants_event(event)  # doctest: +SKIP


        :param event: Maintenance event to inspect or enqueue.
        :return: True for every supplied event.
        """
        return True

    def coalesce_key(self, event: MaintenanceEvent) -> Hashable | None:
        """
        Keep an event independent of every other event in the batch.

        Overrides must return a hashable key or None synchronously. Deferred
        coroutine/generator results fail rather than silently acknowledging work.

        Example:
            >>> worker.coalesce_key(event)  # doctest: +SKIP


        :param event: Maintenance event to inspect or enqueue.
        :return: None, requesting passthrough rather than coalescing.
        """
        return None

    @abc.abstractmethod
    def handle_events(
        self,
        context: MaintenancePluginContext,
        events: Iterable[MaintenanceEvent],
    ) -> MaintenancePluginResult:
        """
        Require subclasses to implement batch processing.

        The abstract base body raises NotImplementedError if called directly.

        Example:
            >>> worker.handle_events(context, events)  # doctest: +SKIP


        :param context: Database and logger context for this invocation.
        :param events: Iterable of events to process.
        :return: No normal return from the base; implementations should return
            MaintenancePluginResult.
        """
        raise NotImplementedError


__all__ = [
    "MaintenancePluginBase",
]
