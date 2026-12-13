"""
Scoped plugin settings contracts and clients, independent of Core assembly.

The host supplies a client of Core's named preferences API. Reading a captured
view performs no I/O; persistent changes are explicit commands to that owner.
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
