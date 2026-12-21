"""
Provide the default behaviour of maintenance plugins.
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
    Provide the starting point for a maintenance plugin.

    Set ``name``, ``version`` and ``tables``, and implement :meth:`handle_events`. By
    default a plugin works in lazy mode, receives every change to its tables and handles
    each one separately.


    :ivar upgrades: How to upgrade from each older version. The other attributes are
        described on ``MaintenancePluginAPI``.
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
        Do nothing. Override this to prepare resources.


        :param context: The plugin's database access and logger.
        :return: None.
        """
        return None

    def shutdown(self, context: MaintenancePluginContext) -> None:
        """
        Do nothing. Override this to release resources.


        :param context: The plugin's database access and logger.
        :return: None.
        """
        return None

    def wants_event(self, event: MaintenanceEvent) -> bool:
        """
        Accept every event. Override this to be told about fewer.


        :param event: Event to consider.
        :return: True.
        """
        return True

    def coalesce_key(self, event: MaintenanceEvent) -> Hashable | None:
        """
        Keep every event. Override this to merge duplicates.


        :param event: Event that the plugin wants.
        :return: None, meaning that the event is not a duplicate of any other.
        """
        return None

    @abc.abstractmethod
    def handle_events(
        self,
        context: MaintenancePluginContext,
        events: Iterable[MaintenanceEvent],
    ) -> MaintenancePluginResult:
        """
        Bring the derived data up to date for a batch of events.

        Subclasses must override this, as described on
        ``MaintenancePluginAPI.handle_events``.


        :param context: The plugin's database access and logger.
        :param events: Events to handle.
        :return: How many events were handled.
        :raises NotImplementedError: Unless a subclass overrides this.
        """
        raise NotImplementedError


__all__ = [
    "MaintenancePluginBase",
]
