"""
Provide the default parts of a database driver.
"""

from __future__ import annotations

__stability__ = "stable"

import abc

from LiuXin_alpha_plugins.api.database.driver.driver_api import DatabaseDriverAPI
from LiuXin_alpha_plugins.api.database.driver.mixins.properties_mixin_api import (
    DriverDatabasePropertiesMixinAPI,
)


class DriverDatabasePropertiesMixinBase(DriverDatabasePropertiesMixinAPI, abc.ABC):
    """
    Provide the two older method names for case sensitivity.
    """

    def direct_is_column_case_sensitive(self, table: str, column: str) -> bool:
        """
        Return whether capitals matter, by calling ``direct_get_case_sensitivity``.


        :param table: Name of an existing table.
        :param column: Name of a column in that table.
        :return: True if they matter.
        """

        return self.direct_get_case_sensitivity(table, column)

    def direct_set_column_case_sensitive(
        self,
        table: str,
        column: str,
        case_sensitive: bool,
    ) -> None:
        """
        Set whether capitals matter, by calling ``direct_set_case_sensitivity``.


        :param table: Name of an existing table.
        :param column: Name of a column in that table.
        :param case_sensitive: True if they matter.
        :return: None.
        """

        self.direct_set_case_sensitivity(table, column, case_sensitive)


class DatabaseDriverBase[DatabaseContextT = object](
    DriverDatabasePropertiesMixinBase,
    DatabaseDriverAPI[DatabaseContextT],
):
    """
    Provide the starting point for a database driver.

    Subclass this and implement the remaining abstract methods of ``DatabaseDriverAPI``.
    """


__all__ = [
    "DatabaseDriverBase",
    "DriverDatabasePropertiesMixinBase",
]
