"""
Declare which preferences a plugin has, and check their values.
"""

from __future__ import annotations

__stability__ = "stable"

from collections.abc import Mapping
from copy import deepcopy
from typing import Any
from urllib.parse import parse_qsl, urlsplit

from LiuXin_alpha_plugins.api.preferences.models import PreferenceError, _literal_copy


def _validate_secret_references(options: dict[str, Any]) -> None:
    """
    Refuse passwords and keys that are written out in settings.

    An option that holds a secret must have a name ending in ``_env`` and give the name
    of an environment variable. Web addresses must not contain a password, query or
    fragment, except for a ``search_url`` whose query holds only ``{searchTerms}``.


    :param options: Options to check, including any nested inside them.
    :return: None.
    :raises ValueError: If a secret is written out, or the name of a variable is not
        valid.
    """
    for key, value in options.items():
        if not isinstance(key, str):
            raise ValueError("Provider option names must be strings.")
        lowered = key.lower()
        secret = any(
            word in lowered
            for word in (
                "password",
                "secret",
                "api_key",
                "authorization",
                "access_token",
                "credential",
                "cookie",
                "token",
            )
        )
        if secret and not key.endswith("_env"):
            raise ValueError(
                "Managed provider credentials must use environment references."
            )
        if key.endswith("_env"):
            if (
                not isinstance(value, str)
                or not value
                or not value.replace("_", "a").isalnum()
                or value[0].isdigit()
            ):
                raise ValueError(
                    "Credential reference must name an environment variable."
                )
        elif isinstance(value, dict):
            _validate_secret_references(value)
        elif isinstance(value, list):
            for item in value:
                _validate_secret_references({"item": item})
        elif isinstance(value, str):
            # Match the URL parser used by consumers, including normalized
            # scheme casing and leading control/whitespace characters.
            parsed = urlsplit(value)
            if not parsed.netloc and parsed.scheme not in ("http", "https"):
                continue
            search_template = (
                key == "search_url"
                and value.count("{searchTerms}") == 1
                and all(
                    v == "{searchTerms}"
                    for _, v in parse_qsl(parsed.query, keep_blank_values=True)
                )
            )
            if (
                parsed.username is not None
                or parsed.password is not None
                or parsed.query
                and not search_template
                or parsed.fragment
            ):
                raise ValueError(
                    "Configured source URLs cannot contain credentials or queries."
                )


class PreferenceDeclaration:
    """
    Describe a plugin's preferences: their types, defaults and limits.

    Each field is a dictionary with a ``type`` (``string``, ``boolean``, ``integer``,
    ``number``, ``array`` or ``object``). It can also have ``default``, ``required``,
    ``enum``, ``minimum``, ``maximum``, ``min_length``, ``items``,
    ``operation_override`` and ``application_default``. The last names an application
    setting whose value is used as the default.

    Example:
        >>> declaration = PreferenceDeclaration(
        ...     "demo", {"limit": {"type": "integer", "default": 10, "minimum": 1}}
        ... )
        >>> declaration.validate({"limit": 5}, {})
        ({'limit': 5}, {'limit': 10})


    :ivar contribution: ID of the plugin.
    :ivar application_keys: Application settings the plugin asks to read.
    :ivar version: Version of this declaration.
    """

    def __init__(
        self,
        contribution: str,
        fields: Mapping[str, Any],
        *,
        application_keys: tuple[str, ...] = (),
        version: int = 1,
    ) -> None:
        """
        Check and copy a declaration.


        :param contribution: ID of the plugin.
        :param fields: Field descriptions by preference name; at most 128.
        :param application_keys: Names of the application settings the plugin asks to
            read.
        :param version: Version of the declaration, from 1. Raise it when the meaning of
            stored values changes.
        :return: None.
        :raises PreferenceError: If any part of the declaration is not valid.
        """
        from LiuXin_alpha_plugins.api.preferences.models import PreferenceScope

        PreferenceScope(contribution)
        self.contribution = contribution
        self._fields = _literal_copy(dict(fields))
        self.application_keys = tuple(application_keys)
        self.version = version
        if type(version) is not int or version < 1:
            raise PreferenceError("Invalid preference schema version.")
        if (
            len(self._fields) > 128
            or len(set(self.application_keys)) != len(self.application_keys)
            or any(not isinstance(key, str) or not key for key in self.application_keys)
        ):
            raise PreferenceError("Invalid preference declaration.")
        for name, spec in self._fields.items():
            if (
                not name
                or len(name) > 200
                or not isinstance(spec, dict)
                or spec.get("type")
                not in ("string", "boolean", "integer", "number", "array", "object")
            ):
                raise PreferenceError("Invalid preference field declaration.")
            if (
                "application_default" in spec
                and spec["application_default"] not in self.application_keys
            ):
                raise PreferenceError(
                    "Inherited host setting must be explicitly declared."
                )
            if "items" in spec and (
                spec["type"] != "array" or spec["items"] != {"type": "string"}
            ):
                raise PreferenceError("Only string array items are supported.")
            if (
                "operation_override" in spec
                and type(spec["operation_override"]) is not bool
            ):
                raise PreferenceError(
                    "Operation override permission must be a boolean."
                )
            if "required" in spec and type(spec["required"]) is not bool:
                raise PreferenceError("Required must be a boolean.")
            for bound in ("minimum", "maximum"):
                if bound in spec and (
                    type(spec[bound]) not in (int, float)
                    or spec["type"] not in ("integer", "number")
                ):
                    raise PreferenceError("Invalid preference numeric constraint.")
            if "enum" in spec and not isinstance(spec["enum"], list):
                raise PreferenceError("Preference enum must be an array.")
            if "min_length" in spec and (
                spec["type"] != "string"
                or type(spec["min_length"]) is not int
                or spec["min_length"] < 0
            ):
                raise PreferenceError("Invalid preference string constraint.")
            if (
                "minimum" in spec
                and "maximum" in spec
                and spec["minimum"] > spec["maximum"]
            ):
                raise PreferenceError("Invalid preference numeric range.")
            if "default" in spec:
                self._validate_value(name, spec["default"])

    def document(self) -> dict[str, Any]:
        """
        Return the declaration as a dictionary that can be stored as JSON.


        :return: A copy of the declaration.
        """
        return {
            "version": self.version,
            "fields": deepcopy(self._fields),
            "application_keys": list(self.application_keys),
        }

    def _validate_value(self, key: str, value: Any) -> None:
        """
        Check one value against its field.


        :param key: Name of the preference.
        :param value: Value to check.
        :return: None.
        :raises PreferenceError: If the value has the wrong type or is outside its
            limits.
        """
        spec = self._fields[key]
        kind = spec["type"]
        valid = (
            kind == "string"
            and type(value) is str
            or kind == "boolean"
            and type(value) is bool
            or kind == "integer"
            and type(value) is int
            or kind == "number"
            and type(value) in (int, float)
            or kind == "array"
            and type(value) is list
            or kind == "object"
            and type(value) is dict
        )
        if (
            kind == "string"
            and isinstance(value, str)
            and len(value) < spec.get("min_length", 0)
        ):
            raise PreferenceError(
                "Preference string is shorter than its declared minimum."
            )
        if not valid or ("enum" in spec and value not in spec["enum"]):
            raise PreferenceError("Invalid value for a declared preference field.")
        if (
            "minimum" in spec
            and value < spec["minimum"]
            or "maximum" in spec
            and value > spec["maximum"]
        ):
            raise PreferenceError("Preference value is outside its declared range.")
        if (
            kind == "array"
            and isinstance(value, list)
            and spec.get("items", {}).get("type") == "string"
            and any(type(item) is not str for item in value)
        ):
            raise PreferenceError("Preference array must contain strings.")

    def validate(
        self,
        overrides: Mapping[str, Any],
        application: Mapping[str, Any],
        *,
        complete: bool = True,
    ) -> tuple[dict[str, Any], dict[str, Any]]:
        """
        Check saved values and fill in the defaults.


        :param overrides: Values that differ from the defaults.
        :param application: Current application settings, for fields that take their
            default from one.
        :param complete: Require every field marked as required to have a value.
        :return: The complete values, and the defaults on their own.
        :raises PreferenceError: If a name is unknown, a value is not valid, a required
            one is missing or a secret is written out.
        """
        copied = _literal_copy(dict(overrides))
        if copied.keys() - self._fields.keys():
            raise PreferenceError("Unknown plugin preference field.")
        defaults: dict[str, Any] = {}
        for key, spec in self._fields.items():
            if "default" in spec:
                defaults[key] = deepcopy(spec["default"])
            inherited = spec.get("application_default")
            if inherited is not None and inherited in application:
                defaults[key] = _literal_copy(application[inherited])
        values = {**defaults, **copied}
        for key, spec in self._fields.items():
            if key not in values:
                if complete and spec.get("required"):
                    raise PreferenceError("A required plugin preference is missing.")
                continue
            self._validate_value(key, values[key])
        # Reuse the managed-source credential/reference rules at the validation
        # boundary.
        try:
            _validate_secret_references(values)
        except TypeError, ValueError:
            raise PreferenceError(
                "Plugin credentials require environment references."
            ) from None
        return _literal_copy(values), _literal_copy(defaults)
