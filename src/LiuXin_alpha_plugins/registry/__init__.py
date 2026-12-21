"""
List the plugins that are available, without running them.

A :class:`PluginRegistry` collects declarations from its sources and publishes them as
a :class:`RegistrySnapshot`. Deciding which plugins to load, and loading them, is up to
the host.
"""

__stability__ = "stable"

from LiuXin_alpha_plugins.registry.models import PluginDescription, plugin_id
from LiuXin_alpha_plugins.registry.registry import (
    ImplementationReference,
    PluginRegistration,
    PluginRegistry,
    PluginRegistryError,
    RegistryAttachment,
    RegistrySnapshot,
)

__all__ = (
    "ImplementationReference",
    "PluginDescription",
    "PluginRegistration",
    "PluginRegistry",
    "PluginRegistryError",
    "RegistryAttachment",
    "RegistrySnapshot",
    "plugin_id",
)
