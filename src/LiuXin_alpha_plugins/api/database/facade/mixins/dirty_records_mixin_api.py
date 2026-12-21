"""
Define how the facade keeps track of changed rows.
"""

from __future__ import annotations

__stability__ = "experimental"
import abc
from typing import Any, Optional


class DatabaseDirtiedRecordsMixinAPI(abc.ABC):
    """
    Queue notices about changed rows, for maintenance to act on later.

    A notice names a table, a row and a reason. The same row can be queued many times.
    Notices wait in memory and can be saved to a table; some can be lost if saving
    fails, so do not rely on them as a full history.

    The method notes describe LiuXin's own ``Database`` class.
    """

    @property
    @abc.abstractmethod
    def metadata_dirtied_table(self) -> str:
        """
        Return the name of the table that stores saved notices.


        :return: The name, normally ``metadata_dirtied_books``.
        """

    @abc.abstractmethod
    def get_dirtied_count(self, *, include_persisted: bool = False) -> int:
        """
        Count the waiting notices.


        :param include_persisted: Count the saved ones as well as those in memory.
        :return: Number of notices, not of different rows.
        """

    @abc.abstractmethod
    def dirty_record(self, table: str, row_id: int, reason: str = "") -> None:
        """
        Queue a notice that a row has changed.


        :param table: Name of the row's table. Tables that are not tracked are ignored,
            with a warning in the log.
        :param row_id: ID of the row.
        :param reason: Why the row changed.
        :return: None.
        """

    @abc.abstractmethod
    def get_persisted_dirtied_count(self) -> int:
        """
        Count the saved notices.


        :return: Number of notices. This is also 0 if they cannot be read.
        """

    @abc.abstractmethod
    def persist_dirtied_records(self, *, limit: Optional[int] = None) -> int:
        """
        Move waiting notices from memory to the database.

        Call this on the thread that owns the database. The caller must commit. If
        saving fails, the notices are put back in the queue where possible.


        :param limit: Largest number to move, or None for all of them.
        :return: Number moved; 0 if there were none or saving failed.
        """

    @abc.abstractmethod
    def get_write_telemetry_snapshot(self, *, recent_limit: int = 8) -> dict[str, Any]:
        """
        Return recent figures about database writes and waiting notices.


        :param recent_limit: How many recent events to include.
        :return: The figures by name.
        """
