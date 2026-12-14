"""Read CLI preference schemas without importing a surface or plugin code."""

__stability__ = "stable"

from typing import Any

from LiuXin_alpha_plugins.api.cli import CONTEXT_API
from LiuXin_alpha_plugins.api.preferences.models import PreferenceError
from LiuXin_alpha_plugins.api.preferences.schema import PreferenceDeclaration


def extension_declaration(
    contribution: str, spec: dict[str, Any]
) -> PreferenceDeclaration:
    """Bind a passive context command's schema to its registry-assigned identity."""
    data = spec.get("data", {})
    if (
        spec.get("contract") != "liuxin.cli.command.v1"
        or not isinstance(data, dict)
        or data.get("kind") != "command"
        or data.get("context") != CONTEXT_API
        or not spec.get("implementation")
        or spec.get("provides")
    ):
        raise PreferenceError("Preferences require a supported CLI command context.")
    schema = data.get("preferences", {})
    if (
        not isinstance(schema, dict)
        or schema.keys() - {"version", "fields", "application_keys"}
        or not isinstance(schema.get("fields", {}), dict)
        or not isinstance(schema.get("application_keys", []), list)
        or any(
            not isinstance(key, str) or not key
            for key in schema.get("application_keys", [])
        )
    ):
        raise PreferenceError("Invalid CLI preference declaration.")
    return PreferenceDeclaration(
        contribution,
        schema.get("fields", {}),
        version=schema.get("version", 1),
        application_keys=tuple(schema.get("application_keys", [])),
    )
