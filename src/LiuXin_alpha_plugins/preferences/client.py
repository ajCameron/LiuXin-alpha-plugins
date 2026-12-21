"""
Implement the clients that plugins use for their preferences.
"""

from __future__ import annotations

__stability__ = "stable"

from collections.abc import Mapping
from typing import Any
from uuid import uuid4

from LiuXin_alpha_plugins.api.preferences.clients import PreferenceTransport
from LiuXin_alpha_plugins.api.preferences.models import (
    PreferenceError,
    PreferenceScope,
    PreferenceSnapshot,
    _literal_copy,
    _profile_name,
)


class CapturedPluginPreferences:
    """
    Hold a fixed, read-only copy of a plugin's preferences.

    Use this while an operation runs, so that a change made meanwhile does not affect
    it.


    :ivar durable_writes: Whether changes can be saved. Always False here.
    """

    durable_writes = False

    def __init__(self, snapshot: PreferenceSnapshot | Mapping[str, Any]) -> None:
        """
        Copy a snapshot.


        :param snapshot: Snapshot, or its dictionary form.
        :return: None.
        :raises PreferenceError: If the dictionary is not a valid snapshot.
        """
        self._snapshot = PreferenceSnapshot(
            snapshot.document()
            if isinstance(snapshot, PreferenceSnapshot)
            else snapshot
        )

    @property
    def scope(self) -> PreferenceScope:
        """
        Return which plugin, instance and profile the values belong to.


        :return: The scope.
        """
        return self._snapshot.scope

    @property
    def application(self) -> dict[str, Any]:
        """
        Return the application's own settings that this plugin asked to read.


        :return: A copy of the settings by name.
        """
        return self._snapshot.application

    def snapshot(self) -> PreferenceSnapshot:
        """
        Return all the values with their scope and revisions.


        :return: New snapshot, which also records whether this client can save.
        """
        return PreferenceSnapshot(
            {**self._snapshot.document(), "durable_writes": self.durable_writes}
        )

    def get(self, key: str, default: Any = None) -> Any:
        """
        Return the value of one preference.


        :param key: Name of the preference.
        :param default: Result if there is no such value. It must be plain JSON.
        :return: A copy of the value.
        """
        values = self._snapshot.values
        return values[key] if key in values else _literal_copy(default)

    def update(
        self, values: Mapping[str, Any], *, command_id: str | None = None
    ) -> dict[str, Any]:
        """
        Refuse to save, because this copy is read-only.


        :param values: Not used.
        :param command_id: Not used.
        :return: Never returns.
        :raises PreferenceError: Always, with the code ``preferences_read_only``.
        """
        raise PreferenceError(
            "Captured settings cannot persist changes; use an authorized Core client.",
            "preferences_read_only",
        )

    def set(
        self, key: str, value: Any, *, command_id: str | None = None
    ) -> dict[str, Any]:
        """
        Save one new value through :meth:`update`.

        This refuses here; in :class:`PluginPreferencesClient` it saves.


        :param key: Name of the preference.
        :param value: The new value.
        :param command_id: ID for this request, or None.
        :return: The result of :meth:`update`.
        """
        return self.update({key: value}, command_id=command_id)

    def reset(
        self, keys: list[str] | None = None, *, command_id: str | None = None
    ) -> dict[str, Any]:
        """
        Refuse to reset, because this copy is read-only.


        :param keys: Not used.
        :param command_id: Not used.
        :return: Never returns.
        :raises PreferenceError: Always, with the code ``preferences_read_only``.
        """
        raise PreferenceError(
            "Captured settings cannot reset persistent values.", "preferences_read_only"
        )

    def refresh(self) -> PreferenceSnapshot:
        """
        Return the same values again, without contacting the host.


        :return: The snapshot.
        """
        return self.snapshot()


class PluginPreferencesClient(CapturedPluginPreferences):
    """
    Read and save one plugin's preferences through the host.

    Reading uses the values from the last :meth:`refresh`. Saving does not change them,
    so refresh to see the result. A save is refused if the preferences changed since the
    last refresh.


    :ivar durable_writes: Whether the host allows this client to save.
    """

    durable_writes = True

    def __init__(self, transport: PreferenceTransport, scope: PreferenceScope) -> None:
        """
        Read the plugin's preferences from the host.


        :param transport: Connection to the host.
        :param scope: Plugin, instance and profile to read. If no profile is named, the
            client uses the selected one and stays with it.
        :return: None.
        :raises PreferenceError: If the host answers for a different scope.
        """
        self._transport = transport
        super().__init__(transport.query("preferences.describe", scope.payload()))
        if (
            self.scope.contribution != scope.contribution
            or self.scope.instance != scope.instance
            or scope.profile is not None
            and self.scope.profile != scope.profile
        ):
            raise PreferenceError(
                "Host returned settings for a different scope.",
                "configuration_conflict",
            )
        self.durable_writes = self._snapshot.document().get("durable_writes") is True

    def _change(
        self, operation: str, values: dict[str, Any], command_id: str | None
    ) -> dict[str, Any]:
        """
        Send a change to the host, together with the revisions it is based on.


        :param operation: Name of the operation, without ``preferences.``.
        :param values: Its arguments.
        :param command_id: ID for this request, or None to generate one.
        :return: The host's result.
        :raises PreferenceError: If the host does not allow this client to save.
        """
        # Callers cannot replace scope by smuggling selector fields into values.
        if not self.durable_writes:
            raise PreferenceError(
                "This host client cannot persist settings.", "preferences_read_only"
            )
        return self._transport.command(
            "preferences." + operation,
            {
                **self.scope.payload(),
                "schema_revision": self._snapshot.document()["schema_revision"],
                "application_revision": self._snapshot.document()[
                    "application_revision"
                ],
                **values,
            },
            command_id=command_id or str(uuid4()),
        )

    def update(
        self, values: Mapping[str, Any], *, command_id: str | None = None
    ) -> dict[str, Any]:
        """
        Save new values.


        :param values: New values by name. Preferences that are not named keep theirs.
        :param command_id: ID for this request, or None to generate one.
        :return: The host's result.
        :raises PreferenceError: If this client cannot save or a value is not plain
            JSON.
        """
        return self._change(
            "update",
            {
                "values": _literal_copy(dict(values)),
                "expected_revision": self._snapshot.revision,
            },
            command_id,
        )

    def reset(
        self, keys: list[str] | None = None, *, command_id: str | None = None
    ) -> dict[str, Any]:
        """
        Go back to the default values.


        :param keys: Names of the preferences, or None for all of them.
        :param command_id: ID for this request, or None to generate one.
        :return: The host's result.
        :raises PreferenceError: If this client cannot save.
        """
        return self._change(
            "reset",
            {"keys": _literal_copy(keys), "expected_revision": self._snapshot.revision},
            command_id,
        )

    def refresh(self) -> PreferenceSnapshot:
        """
        Read the current values from the host.


        :return: The new snapshot, which this client uses from now on.
        :raises PreferenceError: If the host answers for a different scope.
        """
        refreshed = PreferenceSnapshot(
            self._transport.query("preferences.describe", self.scope.payload())
        )
        if refreshed.scope != self.scope:
            raise PreferenceError(
                "Host returned settings for a different scope.",
                "configuration_conflict",
            )
        self._snapshot = refreshed
        self.durable_writes = refreshed.document().get("durable_writes") is True
        return self.snapshot()

    def for_operation(self, values: Mapping[str, Any]) -> CapturedPluginPreferences:
        """
        Return a fixed copy of the preferences, with some values replaced.

        The host checks the replacements but does not save them.


        :param values: Replacement values by name.
        :return: Read-only copy to use for one operation.
        :raises PreferenceError: If the host answers for a different scope.
        """
        document = self._transport.query(
            "preferences.capture",
            {
                **self.scope.payload(),
                "values": _literal_copy(dict(values)),
                "expected_revision": self._snapshot.revision,
                "schema_revision": self._snapshot.document()["schema_revision"],
                "application_revision": self._snapshot.document()[
                    "application_revision"
                ],
            },
        )
        captured = CapturedPluginPreferences(document)
        if captured.scope != self.scope:
            raise PreferenceError(
                "Host returned settings for a different scope.",
                "configuration_conflict",
            )
        return captured

    def profiles(self) -> dict[str, Any]:
        """
        List the plugin's profiles.


        :return: The host's description of the profiles.
        """
        return self._transport.query("preferences.profiles.list", self.scope.payload())

    def with_profile(self, name: str) -> PluginPreferencesClient:
        """
        Return another client for one of the plugin's profiles.


        :param name: Name of the profile.
        :return: New client. This one keeps its own profile.
        :raises PreferenceError: If the name is not valid.
        """
        return PluginPreferencesClient(
            self._transport,
            PreferenceScope(
                self.scope.contribution, self.scope.instance, _profile_name(name)
            ),
        )

    def create_profile(
        self, name: str, values: Mapping[str, Any], *, command_id: str | None = None
    ) -> dict[str, Any]:
        """
        Create a profile without selecting it.


        :param name: Name for the profile.
        :param values: Its values by name; the rest use their defaults.
        :param command_id: ID for this request, or None to generate one.
        :return: The host's result.
        :raises PreferenceError: If the name is not valid or this client cannot save.
        """
        return self._change(
            "profiles.create",
            {
                "profile": _profile_name(name),
                "values": _literal_copy(dict(values)),
                "expected_revision": None,
            },
            command_id,
        )

    def select_profile(
        self, name: str, *, expected_revision: str | None, command_id: str | None = None
    ) -> dict[str, Any]:
        """
        Choose the profile that clients created from now on will use.

        This client keeps its own profile.


        :param name: Name of the profile.
        :param expected_revision: The ``selection_revision`` that the choice is based
            on.
        :param command_id: ID for this request, or None to generate one.
        :return: The host's result.
        :raises PreferenceError: If the name is not valid or this client cannot save.
        """
        return self._change(
            "profiles.select",
            {"profile": _profile_name(name), "expected_revision": expected_revision},
            command_id,
        )

    def delete_profile(self, *, command_id: str | None = None) -> dict[str, Any]:
        """
        Delete the profile this client is for. It must not be the selected one.


        :param command_id: ID for this request, or None to generate one.
        :return: The host's result.
        :raises PreferenceError: If this client cannot save.
        """
        return self._change(
            "profiles.delete",
            {"expected_revision": self._snapshot.revision},
            command_id,
        )
