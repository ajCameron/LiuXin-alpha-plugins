"""
Define how a plugin reads and changes its preferences.

A *captured* client is a fixed copy, used while an operation runs. A *live* client can
also save changes through the host.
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
    """
    Carry preference requests to the host.

    LiuXin's Core clients fit this protocol, whether Core runs in the same process or
    elsewhere.
    """

    def query(self, name: str, payload: dict[str, Any] | None = None) -> Any:
        """
        Run a preference operation that only reads.


        :param name: Name of the operation, such as ``preferences.describe``.
        :param payload: Its arguments, or None.
        :return: The operation's result.
        """
        ...

    def command(
        self,
        name: str,
        payload: dict[str, Any] | None = None,
        *,
        command_id: str | None = None,
    ) -> Any:
        """
        Run a preference operation that changes something.


        :param name: Name of the operation, such as ``preferences.update``.
        :param payload: Its arguments, or None.
        :param command_id: ID for this request, so that a retry can be recognized, or
            None.
        :return: The operation's result.
        """
        ...


class CapturedPluginPreferencesAPI(Protocol):
    """
    Read a fixed copy of a plugin's preferences.

    The values cannot change while an operation is running, and the write methods
    refuse. ``CapturedPluginPreferences`` in ``LiuXin_alpha_plugins.preferences``
    implements this.
    """

    @property
    def scope(self) -> PreferenceScope:
        """
        Return which plugin, instance and profile the values belong to.


        :return: The scope.
        """
        ...

    @property
    def application(self) -> dict[str, Any]:
        """
        Return the application's own settings that this plugin asked to read.


        :return: A copy of the settings that the plugin declared, by name.
        """
        ...

    def snapshot(self) -> PreferenceSnapshot:
        """
        Return all the values with their scope and revisions.


        :return: The snapshot, which can be stored with a job.
        """
        ...

    def get(self, key: str, default: Any = None) -> Any:
        """
        Return the value of one preference.


        :param key: Name of the preference.
        :param default: Result if there is no such value.
        :return: A copy of the value.
        """
        ...

    def update(
        self, values: Mapping[str, Any], *, command_id: str | None = None
    ) -> dict[str, Any]:
        """
        Save new values. A captured copy always refuses.


        :param values: New values by name.
        :param command_id: ID for this request, or None.
        :return: Defined by a live client.
        :raises PreferenceError: If this copy cannot save.
        """
        ...

    def set(
        self, key: str, value: Any, *, command_id: str | None = None
    ) -> dict[str, Any]:
        """
        Save one new value. A captured copy always refuses.


        :param key: Name of the preference.
        :param value: The new value.
        :param command_id: ID for this request, or None.
        :return: Defined by a live client.
        :raises PreferenceError: If this copy cannot save.
        """
        ...

    def reset(
        self, keys: list[str] | None = None, *, command_id: str | None = None
    ) -> dict[str, Any]:
        """
        Go back to the default values. A captured copy always refuses.


        :param keys: Names of the preferences, or None for all of them.
        :param command_id: ID for this request, or None.
        :return: Defined by a live client.
        :raises PreferenceError: If this copy cannot save.
        """
        ...

    def refresh(self) -> PreferenceSnapshot:
        """
        Return the values again. For a captured copy, they are the same ones.


        :return: The snapshot.
        """
        ...


class PluginPreferencesClientAPI(CapturedPluginPreferencesAPI, Protocol):
    """
    Read and change a plugin's preferences.

    Reading uses the values from the last :meth:`refresh`, so it is quick. A change is
    refused if someone else changed the preferences since then; refresh and try again.
    Saving a change does not update this client either, so refresh to see it.
    ``PluginPreferencesClient`` in ``LiuXin_alpha_plugins.preferences`` implements this.
    """

    def update(
        self, values: Mapping[str, Any], *, command_id: str | None = None
    ) -> dict[str, Any]:
        """
        Save new values.


        :param values: New values by name. Preferences that are not named keep theirs.
        :param command_id: ID for this request, or None to generate one.
        :return: The host's result.
        :raises PreferenceError: If the host does not allow saving.
        """
        ...

    def reset(
        self, keys: list[str] | None = None, *, command_id: str | None = None
    ) -> dict[str, Any]:
        """
        Go back to the default values.


        :param keys: Names of the preferences, or None for all of them.
        :param command_id: ID for this request, or None to generate one.
        :return: The host's result.
        :raises PreferenceError: If the host does not allow saving.
        """
        ...

    def refresh(self) -> PreferenceSnapshot:
        """
        Read the current values from the host.


        :return: The new snapshot, which this client uses from now on.
        """
        ...

    def for_operation(self, values: Mapping[str, Any]) -> CapturedPluginPreferencesAPI:
        """
        Return a fixed copy of the preferences, with some values replaced.

        The replacements are checked but not saved. Only preferences declared with
        ``operation_override`` can be replaced this way.


        :param values: Replacement values by name.
        :return: Copy to use for one operation.
        """
        ...

    def profiles(self) -> dict[str, Any]:
        """
        List the plugin's preference profiles.

        A profile is a named set of values, and one of them is selected.


        :return: The host's description of the profiles.
        """
        ...

    def with_profile(self, name: str) -> PluginPreferencesClientAPI:
        """
        Return another client for one of the plugin's profiles.


        :param name: Name of the profile.
        :return: New client. This one keeps its own profile.
        """
        ...

    def create_profile(
        self, name: str, values: Mapping[str, Any], *, command_id: str | None = None
    ) -> dict[str, Any]:
        """
        Create a profile without selecting it.


        :param name: Name for the profile.
        :param values: Its values by name; the rest use their defaults.
        :param command_id: ID for this request, or None to generate one.
        :return: The host's result.
        :raises PreferenceError: If the name is not valid or the host does not allow
            saving.
        """
        ...

    def select_profile(
        self, name: str, *, expected_revision: str | None, command_id: str | None = None
    ) -> dict[str, Any]:
        """
        Choose the profile that clients created from now on will use.

        This client keeps its own profile.


        :param name: Name of the profile.
        :param expected_revision: The ``selection_revision`` that the choice is based
            on. The change is refused if it is out of date.
        :param command_id: ID for this request, or None to generate one.
        :return: The host's result.
        :raises PreferenceError: If the name is not valid or the host does not allow
            saving.
        """
        ...

    def delete_profile(self, *, command_id: str | None = None) -> dict[str, Any]:
        """
        Delete the profile this client is for. It must not be the selected one.

        Copies already captured from it can still be read.


        :param command_id: ID for this request, or None to generate one.
        :return: The host's result.
        :raises PreferenceError: If the host does not allow saving.
        """
        ...


__all__ = [
    "CapturedPluginPreferencesAPI",
    "PluginPreferencesClientAPI",
    "PreferenceTransport",
]
