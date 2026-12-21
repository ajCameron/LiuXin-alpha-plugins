"""
Describe an installed maintenance plugin to the code that upgrades it.
"""

__stability__ = "stable"

from typing import Protocol

from LiuXin_alpha_plugins.api.maintenance.modes import MaintenanceMode


class MaintenanceDeclarationAPI(Protocol):
    """
    Give the settings that an older version of a maintenance plugin was installed with.

    A plugin's upgrade function receives this. The attributes mean the same as
    on :class:`~LiuXin_alpha_plugins.api.maintenance.contracts.MaintenancePluginAPI`.
    """

    @property
    def name(self) -> str:
        """
        Return the plugin's name.


        :return: The name.
        """
        ...

    @property
    def version(self) -> str:
        """
        Return the version that was installed.


        :return: The version.
        """
        ...

    @property
    def mode(self) -> MaintenanceMode:
        """
        Return when the plugin's work had to be finished.


        :return: The mode.
        """
        ...

    @property
    def tables(self) -> tuple[str, ...]:
        """
        Return the tables whose changes the plugin was told about.


        :return: Names of the tables.
        """
        ...

    @property
    def dependencies(self) -> tuple[str, ...]:
        """
        Return the plugins that had to run before it.


        :return: Names of the plugins.
        """
        ...

    @property
    def priority(self) -> int:
        """
        Return the plugin's place among those that could run in any order.


        :return: The priority; the highest runs first.
        """
        ...

    @property
    def retry_limit(self) -> int:
        """
        Return how many times failed work was retried.


        :return: Number of retries.
        """
        ...

    @property
    def retry_backoff_s(self) -> float:
        """
        Return the delay before failed work was retried.


        :return: Delay in seconds.
        """
        ...
