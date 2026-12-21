"""
Define how a driver changes existing rows.
"""

__stability__ = "stable"

import abc
from typing import Any


class DriverUpdateMixinAPI(abc.ABC):
    """
    Change existing rows.

    Each call either succeeds completely or changes nothing. Columns that hold
    normalized keys are recalculated from the values they belong to; a key cannot be set
    to something else. The method notes describe how LiuXin's SQL drivers behave; where
    SQLite and PostgreSQL differ, they say so.
    """

    @abc.abstractmethod
    def direct_update_columns(
        self,
        id_values_map: dict[int, Any],
        field: str | None = None,
        table: str | None = None,
    ) -> bool | None:
        """
        Set one column in several rows.


        :param id_values_map: New values by row ID.
        :param field: Name of the column.
        :param table: Name of the table, or None to find it from the column. If the two
            disagree, SQLite uses the column's own table and logs a warning.
        :return: No useful value: the drivers return True or None.
        """

    @abc.abstractmethod
    def direct_update_row_dict(self, row_dict: dict[str, Any]) -> bool | None:
        """
        Set several columns in one row.


        :param row_dict: New column values, including the row's ID and optionally a
            ``table`` entry. None empties a column. The dictionary is not changed.
        :return: No useful value: the drivers return True or None.
        :raises InputIntegrityError: If the ID is missing.
        """
