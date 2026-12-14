"""
Protocols for the preferences transport and the clients plugins receive.
"""

from __future__ import annotations

__stability__ = "stable"

from collections.abc import Mapping
from typing import Any, Protocol

from LiuXin_alpha_plugins.api.preferences.models import (
    PreferenceScope,
    PreferenceSnapshot,
)


class PreferenceTransport(Protocol):
    """The named operations supplied by a host, with its established authority."""

    def query(self, name: str, payload: dict[str, Any] | None = None) -> Any: ...
    def command(
        self,
        name: str,
        payload: dict[str, Any] | None = None,
        *,
        command_id: str | None = None,
    ) -> Any: ...


class CapturedPluginPreferencesAPI(Protocol):
    """
    Read-only preferences captured for one operation.

    ``CapturedPluginPreferences`` in ``LiuXin_alpha_plugins.preferences`` implements it.
    """

    @property
    def scope(self) -> PreferenceScope: ...

    @property
    def application(self) -> dict[str, Any]:
        """Return only the shared host settings declared for this contribution."""
        ...

    def snapshot(self) -> PreferenceSnapshot: ...

    def get(self, key: str, default: Any = None) -> Any: ...

    def update(
        self, values: Mapping[str, Any], *, command_id: str | None = None
    ) -> dict[str, Any]: ...

    def set(
        self, key: str, value: Any, *, command_id: str | None = None
    ) -> dict[str, Any]: ...

    def reset(
        self, keys: list[str] | None = None, *, command_id: str | None = None
    ) -> dict[str, Any]: ...

    def refresh(self) -> PreferenceSnapshot:
        """Return the retained snapshot without silently rereading another scope."""
        ...


class PluginPreferencesClientAPI(CapturedPluginPreferencesAPI, Protocol):
    """
    A plugin's live preferences client, backed by the host's transport.

    ``PluginPreferencesClient`` in ``LiuXin_alpha_plugins.preferences`` implements it.
    """

    def update(
        self, values: Mapping[str, Any], *, command_id: str | None = None
    ) -> dict[str, Any]: ...

    def reset(
        self, keys: list[str] | None = None, *, command_id: str | None = None
    ) -> dict[str, Any]: ...

    def refresh(self) -> PreferenceSnapshot: ...

    def for_operation(self, values: Mapping[str, Any]) -> CapturedPluginPreferencesAPI:
        """Validate temporary overrides through Core without persisting profile edits."""
        ...

    def profiles(self) -> dict[str, Any]: ...

    def with_profile(self, name: str) -> PluginPreferencesClientAPI: ...

    def create_profile(
        self, name: str, values: Mapping[str, Any], *, command_id: str | None = None
    ) -> dict[str, Any]: ...

    def select_profile(
        self, name: str, *, expected_revision: str | None, command_id: str | None = None
    ) -> dict[str, Any]:
        """Select the profile for future clients; this client's profile remains bound."""
        ...

    def delete_profile(self, *, command_id: str | None = None) -> dict[str, Any]:
        """Retire this inactive profile; retained worker snapshots stay readable."""
        ...


__all__ = [
    "CapturedPluginPreferencesAPI",
    "PluginPreferencesClientAPI",
    "PreferenceTransport",
]
