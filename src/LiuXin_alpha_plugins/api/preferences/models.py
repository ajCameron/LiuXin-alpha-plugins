"""
Define preference values, the errors about them and what they belong to.

Values are limited to what JSON can hold and to a fixed size, so that they can be sent
to other processes and stored with jobs.
"""

from __future__ import annotations

__stability__ = "stable"

import hashlib
import json
import re
from collections.abc import Mapping
from copy import deepcopy
from dataclasses import dataclass
from typing import Any


class PreferenceError(ValueError):
    """
    Report a problem with preferences.

    The message never contains a preference's value, so it is safe to show.


    :ivar code: Short stable identifier for the problem, for programs to match on.
    """

    def __init__(self, message: str, code: str = "invalid_preferences") -> None:
        """
        Describe the problem.


        :param message: Explanation for people, without any values.
        :param code: Short stable identifier.
        :return: None.
        """
        super().__init__(message)
        self.code = code


def _literal_copy(value: Any, *, limit: int = 32768) -> Any:
    """
    Copy a value, checking that it is plain JSON of a reasonable size.


    :param value: Value to copy.
    :param limit: Largest size allowed, in bytes of JSON.
    :return: A copy that shares nothing with the original.
    :raises PreferenceError: If the value is too large, too deeply nested or not JSON.
        Values that would need converting, such as tuples, are refused.
    """

    def check(item: Any, depth: int = 0) -> Any:
        """
        Copy one value and everything inside it.


        :param item: Value to copy.
        :param depth: How deeply it is nested.
        :return: The copy.
        :raises ValueError: If the value is not allowed.
        """
        if depth > 24:
            raise ValueError()
        if item is None or type(item) in (str, int, float, bool):
            return item
        if type(item) is list:
            return [check(child, depth + 1) for child in item]
        if isinstance(item, Mapping) and all(type(key) is str for key in item):
            return {key: check(child, depth + 1) for key, child in item.items()}
        raise ValueError()

    try:
        raw = json.dumps(check(value), allow_nan=False, sort_keys=True)
        if len(raw.encode()) > limit:
            raise ValueError()
        return json.loads(raw)
    except ValueError, TypeError, RecursionError, OverflowError:
        raise PreferenceError(
            "Settings must contain bounded literal JSON values."
        ) from None


def _profile_name(value: object) -> str:
    """
    Check the name of a profile.


    :param value: Name to check.
    :return: The same name.
    :raises PreferenceError: Unless it is 1 to 80 ASCII letters, digits, ``.``, ``_`` or
        ``-``, starting with a letter or digit.
    """
    if not isinstance(value, str) or not re.fullmatch(
        r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}", value
    ):
        raise PreferenceError("Invalid settings profile name.")
    return value


@dataclass(frozen=True, slots=True)
class PreferenceScope:
    """
    Say which plugin a set of preferences belongs to.


    :ivar contribution: ID of the plugin.
    :ivar instance: Name of one configured copy of the plugin, or None for the plugin
        itself.
    :ivar profile: Name of a profile, or None for the selected one.
    """

    contribution: str
    instance: str | None = None
    profile: str | None = None

    def __post_init__(self) -> None:
        """
        Check the names.


        :return: None.
        :raises PreferenceError: If a name is empty, too long or contains a NUL
            character.
        """
        if (
            not isinstance(self.contribution, str)
            or not self.contribution.strip()
            or len(self.contribution) > 200
            or "\x00" in self.contribution
        ):
            raise PreferenceError("Invalid plugin contribution identity.")
        if self.instance is not None and (
            not isinstance(self.instance, str)
            or not self.instance.strip()
            or len(self.instance) > 200
            or "\x00" in self.instance
        ):
            raise PreferenceError("Invalid plugin instance identity.")
        if self.profile is not None:
            _profile_name(self.profile)

    def payload(self) -> dict[str, Any]:
        """
        Return the scope as arguments for a preference request.

        This only says which preferences are meant. The host decides whether the caller
        may use them.


        :return: New dictionary.
        """
        return {
            "scope": "plugin",
            "contribution": self.contribution,
            "instance": self.instance,
            "profile": self.profile,
        }


class PreferenceSnapshot:
    """
    Hold a plugin's preferences as they were at one moment.

    It cannot be changed, and everything it returns is a copy.
    """

    def __init__(self, document: Mapping[str, Any]) -> None:
        """
        Check and copy a snapshot that came from the host.


        :param document: Dictionary form of the snapshot, as returned by
            :meth:`document`.
        :return: None.
        :raises PreferenceError: If a part is missing or not valid.
        """
        self._document = _literal_copy(dict(document), limit=262144)
        try:
            self._scope = PreferenceScope(**self._document["target"])
            if self._scope.profile is None:
                raise ValueError()
            for key in ("values", "application"):
                if not isinstance(self._document.get(key), dict):
                    raise ValueError()
            for key in (
                "revision",
                "selection_revision",
                "schema_revision",
                "application_revision",
            ):
                if (
                    key not in self._document
                    or self._document[key] is not None
                    and not isinstance(self._document[key], str)
                ):
                    raise ValueError()
        except KeyError, ValueError, TypeError:
            raise PreferenceError("Invalid captured plugin settings.") from None

    @property
    def scope(self) -> PreferenceScope:
        """
        Return which plugin, instance and profile the values belong to.


        :return: The scope. Its profile is always named.
        """
        return self._scope

    @property
    def revision(self) -> str | None:
        """
        Return the revision of the values, for noticing changes by others.


        :return: The revision, or None if nothing has been saved yet.
        """
        return self._document["revision"]

    @property
    def selection_revision(self) -> str | None:
        """
        Return the revision of the choice of profile.


        :return: The revision, or None if no choice has been saved yet.
        """
        return self._document["selection_revision"]

    @property
    def values(self) -> dict[str, Any]:
        """
        Return the preferences, with defaults filled in.


        :return: A copy of the values by name.
        """
        return deepcopy(self._document["values"])

    @property
    def application(self) -> dict[str, Any]:
        """
        Return the application's own settings that the plugin asked to read.


        :return: A copy of the settings by name.
        """
        return deepcopy(self._document.get("application", {}))

    def fingerprint(self) -> str:
        """
        Return a hash of the whole snapshot.

        Two operations with the same fingerprint ran with the same preferences.


        :return: SHA-256 as hexadecimal text.
        """
        return hashlib.sha256(
            json.dumps(self._document, sort_keys=True, allow_nan=False).encode()
        ).hexdigest()

    def document(self) -> dict[str, Any]:
        """
        Return the snapshot as a dictionary that can be stored as JSON.


        :return: A copy, which can be turned back into a snapshot.
        """
        return deepcopy(self._document)
