"""Public authoring contracts. Importing performs no discovery or assembly."""

__stability__ = "stable"

from LiuXin_alpha_plugins.preferences.extensions import extension_declaration
from LiuXin_alpha_plugins.registry.extensions import (
    GROUP,
    ExtensionBinding,
    ExtensionPoint,
    bind_extensions,
    discover_extensions,
)

__all__ = [
    "ExtensionBinding",
    "ExtensionPoint",
    "GROUP",
    "bind_extensions",
    "discover_extensions",
    "extension_declaration",
]
