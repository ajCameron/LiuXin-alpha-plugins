"""Public authoring contracts. Importing performs no discovery or assembly."""

from LiuXin_alpha_plugins.preferences import (
    CapturedPluginPreferences,
    PluginPreferencesClient,
    PreferenceDeclaration,
    PreferenceError,
    PreferenceScope,
    PreferenceSnapshot,
    PreferenceTransport,
)

__all__ = [
    "CapturedPluginPreferences",
    "PluginPreferencesClient",
    "PreferenceDeclaration",
    "PreferenceError",
    "PreferenceScope",
    "PreferenceSnapshot",
    "PreferenceTransport",
]
