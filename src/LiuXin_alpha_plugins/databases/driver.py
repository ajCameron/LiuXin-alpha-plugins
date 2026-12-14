"""
Default behaviour for database drivers.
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
    Implement the per-column case-sensitivity aliases over the table-level primitives.
    """

    def direct_is_column_case_sensitive(self, table: str, column: str) -> bool:
        """
        Forward to the canonical case-sensitivity getter.

        This concrete compatibility method forwards arguments unchanged and performs no
        validation. Backend errors propagate. Return the canonical getter result
        unchanged.

        Example:
            >>> from types import SimpleNamespace
            >>> host = SimpleNamespace(
            ...     direct_get_case_sensitivity=lambda table, column: False
            ... )
            >>> DriverDatabasePropertiesMixinBase.direct_is_column_case_sensitive(
            ...     host, "works", "work_title"
            ... )
            False


        :param table: Existing table name, canonicalized by the driver.
        :param column: Physical column name, converted to text and checked against
            headings.
        :return: The case-sensitivity boolean from the resolved policy.
        """

        return self.direct_get_case_sensitivity(table, column)

    def direct_set_column_case_sensitive(
        self,
        table: str,
        column: str,
        case_sensitive: bool,
    ) -> None:
        """
        Forward to the canonical case-sensitivity setter.

        This concrete compatibility method forwards arguments unchanged and performs no
        validation. Backend errors propagate. Discard the canonical setter result and
        return None.

        Example:
            >>> from types import SimpleNamespace
            >>> calls = []
            >>> host = SimpleNamespace(
            ...     direct_set_case_sensitivity=lambda *args: calls.append(args)
            ... )
            >>> DriverDatabasePropertiesMixinBase.direct_set_column_case_sensitive(
            ...     host, "works", "work_title", False
            ... )
            >>> calls
            [('works', 'work_title', False)]


        :param table: Existing table name, canonicalized by the driver.
        :param column: Physical column name, converted to text and checked against
            headings.
        :param case_sensitive: Exact bool controlling case-sensitive equality.
        :return: None after the delegated write commits.
        """

        self.direct_set_case_sensitivity(table, column, case_sensitive)


class DatabaseDriverBase[DatabaseContextT = object](
    DriverDatabasePropertiesMixinBase,
    DatabaseDriverAPI[DatabaseContextT],
):
    """
    Compose the database driver API with the default implementations it offers.

    Concrete drivers subclass this and implement the remaining abstract methods.
    """


__all__ = [
    "DatabaseDriverBase",
    "DriverDatabasePropertiesMixinBase",
]
