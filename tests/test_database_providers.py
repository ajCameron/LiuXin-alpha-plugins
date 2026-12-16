"""Keep whole-database authoring contracts independent of the host runtime."""

import inspect
from dataclasses import FrozenInstanceError

import pytest

from LiuXin_alpha_plugins.api.database.facade import DatabaseAPI
from LiuXin_alpha_plugins.api.database.providers import (
    DatabaseFactoryAPI,
    DatabaseMaintenanceRuntimeAPI,
    DatabaseProviderRegistration,
    DatabaseRuntimeAPI,
)


def test_native_class_can_declare_virtual_conformance_without_inheritance():
    """Nominal conformance is explicit and preserves the native class hierarchy."""

    class Native:
        """Stand in for an extension type; this is not a complete database."""

        __slots__ = ()

    assert inspect.isabstract(DatabaseAPI)
    assert not issubclass(Native, DatabaseAPI)
    DatabaseAPI.register(Native)
    assert isinstance(Native(), DatabaseAPI)
    assert Native.__bases__ == (object,)
    assert "get_tables" in DatabaseAPI.__abstractmethods__
    assert "close" in DatabaseAPI.__abstractmethods__
    assert "is_column_case_sensitive" in DatabaseAPI.__abstractmethods__


def test_facade_contract_keeps_independent_child_types():
    """Rows, wrappers, SQL helpers and optional runtime services are type parameters."""
    assert len(DatabaseAPI.__type_params__) == 6
    assert len(DatabaseFactoryAPI.__type_params__) == 1
    assert len(DatabaseMaintenanceRuntimeAPI.__type_params__) == 1
    assert "configure_maintenance" not in DatabaseAPI.__abstractmethods__
    assert hasattr(DatabaseRuntimeAPI, "configure_maintenance")


def test_registration_is_a_passive_frozen_value():
    """A declaration does not import its factory or mutate after publication."""
    registration = DatabaseProviderRegistration("native", "not_installed.factory")
    assert registration.factory_attr == "Database"
    with pytest.raises(FrozenInstanceError):
        registration.factory_module = "changed"
