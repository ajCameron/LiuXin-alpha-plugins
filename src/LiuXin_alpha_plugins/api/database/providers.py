"""
Passive contracts for selecting a complete database implementation.

A facade provider is independent of the driver selected by ``db_type``. Factories
own every resource they acquire until returning successfully, including cleanup
on failure. Native classes can explicitly register with ``DatabaseAPI`` without
inheriting a Python implementation; registration is a declaration of conformance,
not a substitute for the database behavior tests.
"""

from __future__ import annotations

__stability__ = "experimental"

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from typing import Any, Protocol

from LiuXin_alpha_plugins.api.database.driver import DatabaseDriverAPI
from LiuXin_alpha_plugins.api.maintenance.contracts import MaintenancePluginAPI


@dataclass(frozen=True)
class DatabaseProviderRegistration:
    """
    Retain a lazy factory import target and its immutable lookup aliases.

    :ivar canonical_name: Normalized provider selector.
    :ivar factory_module: Importable module containing the factory.
    :ivar factory_attr: Dotted attribute path to the factory in that module.
    :ivar aliases: Additional normalized lookup names.
    """

    canonical_name: str
    factory_module: str
    factory_attr: str = "Database"
    aliases: tuple[str, ...] = ()


class DatabaseFactoryAPI[DatabaseT](Protocol):
    """
    Construct one complete facade with independently selected driver options.

    Returning transfers ownership to the caller. ``existing_driver`` is borrowed
    until successful construction; implementations document and preserve the
    existing facade's failure/cleanup and pending-transaction guarantees.
    """

    def __call__(
        self,
        *,
        metadata: dict[str, Any] | None = None,
        db_type: str = "SQLite",
        create: bool = False,
        backup: bool = True,
        existing_driver: DatabaseDriverAPI[DatabaseT] | None = None,
        enable_storage_manager: bool = False,
        strict_storage_manager_bootstrap: bool = False,
        storage_startup_on_add: bool = False,
        repair_bootstrap_rows: bool = True,
        enable_maintenance: bool = False,
        application_preferences: Mapping[str, Any] | None = None,
    ) -> DatabaseT:
        """
        Open a facade; preserve driver selection and every explicit open option.

        :param metadata: Connection options retained by the new facade.
        :param db_type: Independent backend driver selector.
        :param create: Request a new catalogue; existing catalogues must be rejected.
        :param backup: Compatibility backup flag; ordinary opening does not replace a catalogue.
        :param existing_driver: Optional open driver, borrowed until construction succeeds.
        :param enable_storage_manager: Whether the standalone facade should attach storage.
        :param strict_storage_manager_bootstrap: Propagate storage bootstrap errors when true.
        :param storage_startup_on_add: Start stores when attaching them.
        :param repair_bootstrap_rows: Permit repair of required bootstrap records.
        :param enable_maintenance: Whether the standalone facade should attach maintenance.
        :param application_preferences: Captured application settings for this facade.
        :return: Complete independently owned database facade.
        """
        ...


class DatabaseRuntimeAPI(Protocol):
    """
    Optional public hook used when the library owns database maintenance.

    Disabling detaches callbacks after the library has stopped its owned service.
    Failed setup must unwind newly acquired resources and leave existing services
    usable. The library can omit maintenance for providers without this hook.
    """

    def configure_maintenance(self, *, enabled: bool) -> None:
        """
        Attach or detach the facade's maintenance collaborators.

        :param enabled: Attach maintenance when true; detach owned callbacks when false.
        :return: None after the requested runtime configuration.
        """
        ...


class DatabaseMaintenanceRuntimeAPI[RuntimeT](Protocol):
    """
    Optional provider-owned catalogue maintenance extension.

    The host Library retains the returned runtime without inspecting native driver
    internals. Resolving it must not migrate a catalogue or start background work.
    """

    def get_maintenance_runtime(
        self, plugins: Iterable[MaintenancePluginAPI] = ()
    ) -> RuntimeT:
        """
        Return this facade's catalogue maintenance extension.

        :param plugins: Domain implementations to attach when creating the runtime.
        :return: Provider-owned catalogue maintenance extension.
        """
        ...
