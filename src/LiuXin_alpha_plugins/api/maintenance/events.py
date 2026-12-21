"""
Define the events that maintenance plugins receive.

An event cannot be changed after it is created. Each has an ID and a creation time,
which only makes sense in comparison with other events from the same run of the program.
"""

from __future__ import annotations

__stability__ = "stable"

import dataclasses
import time
import uuid
from collections.abc import Mapping
from types import MappingProxyType
from typing import Literal

MaintenanceEventKind = Literal[
    "dirty_row",
    "new_dirty_row",
    "dirty_interlink",
    "rename_request",
    "tick",
    "shutdown",
]


@dataclasses.dataclass(frozen=True, slots=True)
class MaintenanceEvent:
    """
    Hold what every maintenance event has.

    Example:
        >>> event = MaintenanceEvent("tick")
        >>> event.kind, bool(event.event_id)
        ('tick', True)


    :ivar kind: What kind of event this is.
    :ivar created_at: When it was created, on the :func:`time.monotonic` clock.
    :ivar event_id: Unique ID of the event.
    """

    kind: MaintenanceEventKind
    created_at: float = dataclasses.field(default_factory=time.monotonic)
    event_id: str = dataclasses.field(default_factory=lambda: str(uuid.uuid4()))


@dataclasses.dataclass(frozen=True, slots=True)
class DirtyRowEvent(MaintenanceEvent):
    """
    Say that a row was added or changed.

    Example:
        >>> event = DirtyRowEvent("creators", 7)
        >>> event.kind, event.row_id
        ('dirty_row', 7)


    :ivar table: Name of the row's table.
    :ivar row_id: ID of the row.
    """

    table: str = ""
    row_id: int = 0

    def __init__(
        self, table: str, row_id: int, *, kind: MaintenanceEventKind = "dirty_row"
    ) -> None:
        """
        Create the event.


        :param table: Name of the row's table.
        :param row_id: ID of the row.
        :param kind: ``"dirty_row"`` for a change or ``"new_dirty_row"`` for a new row.
        :return: None.
        """
        object.__setattr__(self, "kind", kind)
        object.__setattr__(self, "created_at", time.monotonic())
        object.__setattr__(self, "event_id", str(uuid.uuid4()))
        object.__setattr__(self, "table", str(table or ""))
        object.__setattr__(self, "row_id", int(row_id))


@dataclasses.dataclass(frozen=True, slots=True)
class RowChangeEvent(DirtyRowEvent):
    """
    Say exactly how a row changed, from the catalogue's record of changes.

    Other columns are not included; read them through the plugin's connection.


    :ivar change_id: Number of the change. It rises with each change and is never reused
        in this catalogue.
    :ivar operation: ``"insert"``, ``"update"``, ``"delete"`` or ``"manual"``.
    :ivar before: The row's ID columns before the change, including those that point to
        other rows, or None.
    :ivar after: The same columns after the change, or None.
    """

    change_id: int = 0
    operation: str = "update"
    before: Mapping[str, object] | None = None
    after: Mapping[str, object] | None = None

    def __init__(
        self,
        table: str,
        row_id: int,
        *,
        change_id: int,
        operation: str,
        before: Mapping[str, object] | None = None,
        after: Mapping[str, object] | None = None,
    ) -> None:
        """
        Create the event from a recorded change.


        :param table: Name of the row's table.
        :param row_id: ID of the row.
        :param change_id: Number of the change. It also becomes the event's ID, so a
            repeated delivery can be recognized.
        :param operation: What happened to the row.
        :param before: ID columns before the change, or None. They are copied.
        :param after: ID columns after the change, or None. They are copied.
        :return: None.
        """
        DirtyRowEvent.__init__(
            self,
            table,
            row_id,
            kind="new_dirty_row" if operation == "insert" else "dirty_row",
        )
        object.__setattr__(self, "change_id", int(change_id))
        object.__setattr__(self, "event_id", f"change:{int(change_id)}")
        object.__setattr__(self, "operation", operation)
        object.__setattr__(
            self, "before", None if before is None else MappingProxyType(dict(before))
        )
        object.__setattr__(
            self, "after", None if after is None else MappingProxyType(dict(after))
        )


@dataclasses.dataclass(frozen=True, slots=True)
class DirtyInterlinkEvent(MaintenanceEvent):
    """
    Say that a link between two rows has changed.

    Example:
        >>> event = DirtyInterlinkEvent("UPDATE", "creators", "titles", 1, 2)
        >>> event.kind, event.table2_id
        ('dirty_interlink', 2)


    :ivar update_type: What happened to the link.
    :ivar table1: Name of the first row's table.
    :ivar table2: Name of the second row's table.
    :ivar table1_id: ID of the first row.
    :ivar table2_id: ID of the second row.
    """

    update_type: str = ""
    table1: str = ""
    table2: str = ""
    table1_id: int = 0
    table2_id: int = 0

    def __init__(
        self, update_type: str, table1: str, table2: str, table1_id: int, table2_id: int
    ) -> None:
        """
        Create the event.


        :param update_type: What happened to the link. The text is not checked.
        :param table1: Name of the first row's table.
        :param table2: Name of the second row's table.
        :param table1_id: ID of the first row.
        :param table2_id: ID of the second row.
        :return: None.
        """
        object.__setattr__(self, "kind", "dirty_interlink")
        object.__setattr__(self, "created_at", time.monotonic())
        object.__setattr__(self, "event_id", str(uuid.uuid4()))
        object.__setattr__(self, "update_type", str(update_type or ""))
        object.__setattr__(self, "table1", str(table1 or ""))
        object.__setattr__(self, "table2", str(table2 or ""))
        object.__setattr__(self, "table1_id", int(table1_id))
        object.__setattr__(self, "table2_id", int(table2_id))


@dataclasses.dataclass(frozen=True, slots=True)
class RenameRequestEvent(MaintenanceEvent):
    """
    Ask for a row to be given a new name.

    Example:
        >>> RenameRequestEvent(1, "creators", "Ann Leckie").value
        'Ann Leckie'


    :ivar item_id: ID of the row.
    :ivar table: Name of the row's table.
    :ivar value: The new name.
    """

    item_id: int = 0
    table: str = ""
    value: str = ""

    def __init__(self, item_id: int, table: str, value: str) -> None:
        """
        Create the event.


        :param item_id: ID of the row.
        :param table: Name of the row's table.
        :param value: The new name. None becomes empty text.
        :return: None.
        """
        object.__setattr__(self, "kind", "rename_request")
        object.__setattr__(self, "created_at", time.monotonic())
        object.__setattr__(self, "event_id", str(uuid.uuid4()))
        object.__setattr__(self, "item_id", int(item_id))
        object.__setattr__(self, "table", str(table or ""))
        object.__setattr__(self, "value", str(value or ""))


@dataclasses.dataclass(frozen=True, slots=True)
class TickEvent(MaintenanceEvent):
    """
    Give plugins a chance to run when nothing has changed.

    Example:
        >>> TickEvent().kind
        'tick'
    """

    def __init__(self) -> None:
        """
        Create the event.


        :return: None.
        """
        object.__setattr__(self, "kind", "tick")
        object.__setattr__(self, "created_at", time.monotonic())
        object.__setattr__(self, "event_id", str(uuid.uuid4()))


@dataclasses.dataclass(frozen=True, slots=True)
class ShutdownEvent(MaintenanceEvent):
    """
    Tell plugins that maintenance is stopping.

    Queuing this event does not itself stop anything.

    Example:
        >>> ShutdownEvent("done").reason
        'done'


    :ivar reason: Why maintenance is stopping.
    """

    reason: str = ""

    def __init__(self, reason: str = "") -> None:
        """
        Create the event.


        :param reason: Why maintenance is stopping.
        :return: None.
        """
        object.__setattr__(self, "kind", "shutdown")
        object.__setattr__(self, "created_at", time.monotonic())
        object.__setattr__(self, "event_id", str(uuid.uuid4()))
        object.__setattr__(self, "reason", str(reason or ""))
