"""
Define how the facade lists and removes triggers.
"""

from __future__ import annotations

__stability__ = "experimental"
import abc
from typing import Any


class DatabaseTriggerHelpersAPI(abc.ABC):
    """
    List and remove the triggers stored in the database.

    LiuXin relies on triggers, for example to record changes. Removing them stops that.
    Each removal is committed separately, so a failure leaves the earlier ones removed.

    The method notes describe LiuXin's own ``Database`` class.
    """

    @abc.abstractmethod
    def get_triggers(self) -> list[str]:
        """
        List the triggers in the database.


        :return: Names of the triggers.
        """

    @abc.abstractmethod
    def drop_triggers(self, triggers: list[str]) -> bool:
        """
        Remove triggers by name.


        :param triggers: Names of the triggers. They go straight into the SQL, so they
            must be trusted.
        :return: True when they have been removed.
        """

    @abc.abstractmethod
    def drop_all_triggers(self) -> Any:
        """
        Remove every trigger in the database.


        :return: True when they have been removed.
        """
