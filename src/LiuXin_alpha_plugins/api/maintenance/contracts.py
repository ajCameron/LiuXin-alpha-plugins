"""
Define what a maintenance plugin implements, and how it is told about changes.
"""

from __future__ import annotations

__stability__ = "stable"

import abc
from collections.abc import Hashable, Iterable
from typing import Protocol

from LiuXin_alpha_plugins.api.maintenance.events import MaintenanceEvent
from LiuXin_alpha_plugins.api.maintenance.modes import MaintenanceMode
from LiuXin_alpha_plugins.api.maintenance.plugins import (
    MaintenancePluginContext,
    MaintenancePluginResult,
)


class MaintenanceCallbackSinkAPI(Protocol):
    """
    Receive notices of changed rows from the database's triggers.

    Each method only queues a notice and returns. It does not check that the table or
    row exists.
    """

    @abc.abstractmethod
    def dirty_record(self, table: str, row_id: int) -> None:
        """
        Queue a notice that an existing row has changed.


        :param table: Name of the row's table.
        :param row_id: ID of the row.
        :return: None.
        """

        ...

    @abc.abstractmethod
    def new_dirty_record(self, table: str, row_id: int) -> None:
        """
        Queue a notice that a row has been added.


        :param table: Name of the row's table.
        :param row_id: ID of the row.
        :return: None.
        """

        ...

    @abc.abstractmethod
    def dirty_interlink_record(
        self, update_type: str, table1: str, table2: str, table1_id: int, table2_id: int
    ) -> None:
        """
        Queue a notice that a link between two rows has changed.


        :param update_type: What happened to the link. The text is not checked.
        :param table1: Name of the first row's table.
        :param table2: Name of the second row's table.
        :param table1_id: ID of the first row.
        :param table2_id: ID of the second row.
        :return: None.
        """

        ...


class MaintenancePluginAPI(Protocol):
    """
    Keep some derived data up to date when rows change.

    LiuXin collects changes to the plugin's tables, drops the ones it does not want,
    merges duplicates and passes the rest to :meth:`handle_events` in batches.
    ``MaintenancePluginBase`` in ``LiuXin_alpha_plugins.maintenance`` provides defaults
    for the optional methods, so most plugins implement only ``handle_events``.


    :ivar name: Unique name, under which the plugin is installed.
    :ivar version: Version of the plugin. Changing it makes an installed plugin go
        through an upgrade.
    :ivar tables: Names of the tables to watch.
    :ivar dependencies: Names of plugins that must run before this one.
    :ivar mode: Whether work must finish with the change itself or can follow later.
    :ivar priority: Order among plugins that do not depend on each other; the highest
        runs first.
    :ivar enabled_by_default: Whether the plugin is on when first installed.
    :ivar retry_limit: How many times to retry failed work.
    :ivar retry_backoff_s: Seconds to wait before retrying.
    """

    name: str = "maintenance-plugin"
    version: str = "1"
    tables: tuple[str, ...] = ()
    dependencies: tuple[str, ...] = ()
    mode: MaintenanceMode = MaintenanceMode.LAZY
    priority: int = 0
    enabled_by_default: bool = True
    retry_limit: int = 5
    retry_backoff_s: float = 1.0

    def startup(self, context: MaintenancePluginContext) -> None:
        """
        Prepare the plugin before background maintenance starts.

        Running maintenance by hand does not call this.


        :param context: The plugin's database access and logger.
        :return: None.
        """
        ...

    def shutdown(self, context: MaintenancePluginContext) -> None:
        """
        Release what the plugin holds when background maintenance stops.

        Plugins are shut down in the reverse of their starting order. Running
        maintenance by hand does not call this.


        :param context: The plugin's database access and logger.
        :return: None.
        """
        ...

    def wants_event(self, event: MaintenanceEvent) -> bool:
        """
        Return whether the plugin needs to know about an event.


        :param event: Event to consider. Other plugins may receive it too, so do not
            change it.
        :return: True to receive it. This must be a real ``bool``.
        """
        ...

    def coalesce_key(self, event: MaintenanceEvent) -> Hashable | None:
        """
        Return a key that marks events as duplicates of each other.

        Within a batch, only the last event with a given key is kept. Use this when
        handling a row once covers all of its changes.


        :param event: Event that the plugin wants.
        :return: Hashable key, or None to keep the event whatever the others are.
        """
        ...

    @abc.abstractmethod
    def handle_events(
        self, context: MaintenancePluginContext, events: Iterable[MaintenanceEvent]
    ) -> MaintenancePluginResult:
        """
        Bring the derived data up to date for a batch of events.

        Make every database change through ``context.connection``, and do not commit,
        roll back or close it. If this raises, or the result does not account for every
        event, the changes are undone. Work in lazy mode is then retried later.


        :param context: The plugin's database access and logger.
        :param events: Events to handle, already filtered and merged.
        :return: How many events were handled.
        :raises NotImplementedError: Unless a subclass overrides this.
        """

        raise NotImplementedError
