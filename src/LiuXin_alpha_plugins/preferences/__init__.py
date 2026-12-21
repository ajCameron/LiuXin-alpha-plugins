"""
Give plugins access to their preferences.

The host creates a client for each plugin. Reading does not contact the host; saving
does.
"""

__stability__ = "stable"

from LiuXin_alpha_plugins.preferences.client import (
    CapturedPluginPreferences,
    PluginPreferencesClient,
    PreferenceTransport,
)
from LiuXin_alpha_plugins.preferences.models import (
    PreferenceError,
    PreferenceScope,
    PreferenceSnapshot,
)
from LiuXin_alpha_plugins.preferences.schema import PreferenceDeclaration

__all__ = [
    "CapturedPluginPreferences",
    "PluginPreferencesClient",
    "PreferenceError",
    "PreferenceScope",
    "PreferenceSnapshot",
    "PreferenceDeclaration",
    "PreferenceTransport",
]
