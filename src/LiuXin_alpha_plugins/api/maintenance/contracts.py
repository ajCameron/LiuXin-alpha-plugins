"""Shared plugin contract values; no host assembly."""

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
    Specify the lightweight dirty-event callbacks invoked by driver hooks.

    Callbacks enqueue maintenance notifications; they do not synchronously repair rows.
    The concrete sink uses legacy row/interlink queues plus a manual event queue for new
    rows. This contract does not register SQL functions or guarantee their arity;
    registration belongs to the driver.

    Example:
        sink: MaintenanceCallbackSinkAPI = callback_sink
        sink.dirty_record("works", work_id)
    """

    @abc.abstractmethod
    def dirty_record(self, table: str, row_id: int) -> None:
        """
        Enqueue a notification that an existing row needs maintenance.

        Concrete dispatch places a (table, row_id) tuple on the engine’s main-row queue
        without checking table eligibility or changing the database. This queue is
        separate from Database.dirty_records_queue.

        Example:
            sink.dirty_record("works", work_id)


        :param table: Table name converted to text by the concrete callback sink.
        :param row_id: Row ID converted to int by the concrete callback sink.
        :return: None; the abstract method supplies no operational default.
        """

        ...

    @abc.abstractmethod
    def new_dirty_record(self, table: str, row_id: int) -> None:
        """
        Enqueue a typed new-row notification for maintenance plugins.

        The concrete sink adds a DirtyRowEvent with kind=new_dirty_row to the manual
        event queue, not the legacy main-row queue. No row is created by this
        notification.

        Example:
            sink.new_dirty_record("works", work_id)


        :param table: Table name converted to text.
        :param row_id: New row ID converted to int.
        :return: None; the abstract method supplies no operational default.
        """

        ...

    @abc.abstractmethod
    def dirty_interlink_record(
        self, update_type: str, table1: str, table2: str, table1_id: int, table2_id: int
    ) -> None:
        """
        Enqueue a notification describing a changed relation between two rows.

        The concrete sink queues a five-item tuple for later DirtyInterlinkEvent
        conversion. It neither writes the relation nor verifies that either row exists.

        Example:
            sink.dirty_interlink_record("update", "works", "agents", work_id, agent_id)


        :param update_type: Update label preserved as text without validating a fixed
            vocabulary.
        :param table1: First endpoint table name.
        :param table2: Second endpoint table name.
        :param table1_id: First endpoint ID converted to int.
        :param table2_id: Second endpoint ID converted to int.
        :return: None; the abstract method supplies no operational default.
        """

        ...


class MaintenancePluginAPI(Protocol):
    """
    Define optional lifecycle/filter hooks and the required maintenance batch handler.

    name identifies the installed implementation, dependencies precede priority,
    and enabled_by_default supplies its initial persisted setting. The legacy
    queue adapter treats that setting as advisory. Plugins may implement this shape
    without subclassing this protocol. ``MaintenancePluginBase`` in
    ``LiuXin_alpha_plugins.maintenance`` supplies default hooks that do nothing, accept
    every event and preserve every event separately.

    mode declares LAZY or PROMPT consistency independently of priority. Install
    physical-table subscriptions with MaintenanceRuntime for transactional prompt
    effects and durable lazy obligations. The old queue engine is a transient
    compatibility adapter; now=True there is not a consistency guarantee.

    Example::

        class MyPlugin(MaintenancePluginAPI):
            name = "my-maintenance"
            def handle_events(self, context, events):
                return process_events(context.db, events)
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
        Provide a no-op default for plugin initialization.

        The engine calls startup when its background loop begins, and for a plugin
        registered while the thread is alive. Manual run_once does not automatically
        invoke startup.

        Example:
            plugin.startup(context)


        :param context: Maintenance context containing the database and optional logger.
        :return: None; this default creates no resources.
        """
        ...

    def shutdown(self, context: MaintenancePluginContext) -> None:
        """
        Provide a no-op default for plugin resource cleanup.

        The background engine calls shutdown in reverse plugin order when leaving its
        loop. Manual run_once does not supply a shutdown lifecycle.

        Example:
            plugin.shutdown(context)


        :param context: Maintenance context containing the database and optional logger.
        :return: None; this default releases no resources.
        """
        ...

    def wants_event(self, event: MaintenanceEvent) -> bool:
        """
        Accept every maintenance event unless a plugin overrides this filter.

        The engine evaluates interest before coalescing. Override to limit kinds/tables
        without consuming or mutating the shared event list.

        Example:
            if plugin.wants_event(event):
                selected.append(event)


        :param event: Event considered for this plugin’s batch.
        :return: True in this default implementation.
        """
        ...

    def coalesce_key(self, event: MaintenanceEvent) -> Hashable | None:
        """
        Disable event coalescing by returning None by default.

        The engine keeps only the last interested event per non-None key within one
        dispatch batch, independently for each plugin. Unkeyed events precede collapsed
        groups in the dispatched list. A key must be hashable; returning an unhashable
        object fails during grouping outside the hook’s exception handler.

        Example:
            key = plugin.coalesce_key(event)  # None preserves this event independently.


        :param event: Interested event being considered for duplicate collapse.
        :return: None to preserve this event, or an override’s hashable grouping key.
        """
        ...

    @abc.abstractmethod
    def handle_events(
        self, context: MaintenancePluginContext, events: Iterable[MaintenanceEvent]
    ) -> MaintenancePluginResult:
        """
        Require a plugin to process its selected, coalesced event batch.

        The base body raises NotImplementedError. The engine records results by plugin
        name. MaintenanceRuntime rolls back a failed/incomplete batch and retains
        lazy retry evidence. Use context.connection for all database effects;
        commit, rollback, close and a second connection are forbidden.

        Example:
            result = plugin.handle_events(context, selected_events)


        :param context: Maintenance context containing the database and optional logger.
        :param events: Iterable of events accepted by this plugin; the engine currently
            supplies a list.
        :return: MaintenancePluginResult with
            handled/deferred/errors counts.
        :raises NotImplementedError: The abstract base implementation is called
            directly.
        """

        raise NotImplementedError
