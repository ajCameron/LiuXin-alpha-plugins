"""
Define how a driver reads database views.
"""

from __future__ import annotations

__stability__ = "stable"

import abc
from typing import Any

from LiuXin_alpha_plugins.api.database.driver_types import QueryConnection


# Todo: I suspect this is used EVERYWHERE. So let's try and dry out the code base.
class DriverViewMixinAPI(abc.ABC):
    """
    Read the columns and rows of a database view.

    The method notes describe how LiuXin's SQL drivers behave; where SQLite and
    PostgreSQL differ, they say so.
    """

    @abc.abstractmethod
    def direct_get_view_column_headings(self, view: str) -> list[str]:
        """
        Return a view's column names.


        :param view: Name of the view. A table also works.
        :return: Names in order; empty if there is no such view.
        """

    @abc.abstractmethod
    def direct_get_view_row_dict_from_id(
        self, view: str, row_id: int, *, connection: QueryConnection | None = None
    ) -> dict[str, Any] | None:
        """
        Return one row of a view by its ``id`` column.


        :param view: Name of the view.
        :param row_id: ID of the row.
        :param connection: Connection to use, or None to open one. A connection passed
            in is not closed.
        :return: The row, or None if it does not exist.
        :raises DatabaseIntegrityError: If several rows have the ID.
        """
