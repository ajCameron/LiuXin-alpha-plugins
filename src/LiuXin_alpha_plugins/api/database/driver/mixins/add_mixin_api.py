"""
Define how a driver inserts rows.
"""

__stability__ = "stable"

import abc
from typing import Any, Iterable, Literal


class DriverAddMixinAPI(abc.ABC):
    """
    Insert rows given as dictionaries.

    The method notes describe how LiuXin's SQL drivers behave; where SQLite and
    PostgreSQL differ, they say so.
    """

    @abc.abstractmethod
    def direct_add_multiple_simple_row_dicts(
        self, row_dict_list: Iterable[dict[str, Any]]
    ) -> Literal[True] | None:
        """
        Insert several rows into one table; either all are added or none.


        :param row_dict_list: The rows as column-to-value dictionaries. They must all
            have the same columns and must not give an ID. The dictionaries are not
            changed.
        :return: No useful value: the drivers return True or None.
        """

    @abc.abstractmethod
    def direct_add_simple_row_dict(self, row_dict: dict[str, Any]) -> int:
        """
        Insert one row.

        Columns that hold normalized keys are filled in from the values they belong to.
        The change is committed.


        :param row_dict: Column values, optionally with a ``table`` entry naming the
            table. It is not changed.
        :return: ID of the new row.
        """
