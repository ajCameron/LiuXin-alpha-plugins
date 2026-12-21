"""
Define how a driver lists and removes triggers.
"""

__stability__ = "stable"

import abc
from typing import Iterable


class DriverTriggersMixinAPI(abc.ABC):
    """
    List and remove the triggers stored in the database.

    The method notes describe how LiuXin's SQL drivers behave; where SQLite and
    PostgreSQL differ, they say so.
    """

    @abc.abstractmethod
    def direct_drop_triggers(self, triggers: Iterable[str]) -> bool:
        """
        Remove triggers by name.

        Each removal is committed separately, so a failure leaves the earlier ones
        removed.


        :param triggers: Names of the triggers.
        :return: True.
        """

    @abc.abstractmethod
    def direct_get_triggers(self) -> list[str]:
        """
        List the triggers in the database. Temporary ones are left out.


        :return: Names of the triggers.
        """
