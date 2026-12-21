"""
Define plugin preferences: their declarations, values and clients.

The classes that implement the client protocols are in
``LiuXin_alpha_plugins.preferences``.
"""

__stability__ = "stable"

from LiuXin_alpha_plugins.api.preferences.clients import (
    CapturedPluginPreferencesAPI,
    PluginPreferencesClientAPI,
    PreferenceTransport,
)
from LiuXin_alpha_plugins.api.preferences.models import (
    PreferenceError,
    PreferenceScope,
    PreferenceSnapshot,
)
from LiuXin_alpha_plugins.api.preferences.schema import PreferenceDeclaration

__all__ = [
    "CapturedPluginPreferencesAPI",
    "PluginPreferencesClientAPI",
    "PreferenceDeclaration",
    "PreferenceError",
    "PreferenceScope",
    "PreferenceSnapshot",
    "PreferenceTransport",
]
