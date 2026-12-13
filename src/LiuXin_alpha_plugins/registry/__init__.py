"""Explicit, passive plugin registrations; domain hosts own execution."""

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
