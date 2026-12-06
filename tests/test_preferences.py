"""Settings declarations and captured values work without application services."""

import pytest

from LiuXin_alpha_plugins.preferences import (
    CapturedPluginPreferences,
    PreferenceDeclaration,
    PreferenceError,
)
from LiuXin_alpha_plugins.preferences.extensions import extension_declaration


def test_schema_defaults_inheritance_and_secret_references():
    schema = PreferenceDeclaration(
        "extension:example",
        {
            "count": {"type": "integer", "default": 2, "minimum": 0},
            "language": {"type": "string", "application_default": "language"},
            "api_key_env": {"type": "string"},
        },
        application_keys=("language",),
    )
    values, defaults = schema.validate(
        {"api_key_env": "EXAMPLE_TOKEN"}, {"language": "en"}
    )
    assert defaults == {"count": 2, "language": "en"}
    assert values == {**defaults, "api_key_env": "EXAMPLE_TOKEN"}
    for invalid in (
        {"count": True},
        {"count": -1},
        {"api_key_env": "not a variable"},
        {"unknown": 1},
    ):
        with pytest.raises(PreferenceError):
            schema.validate(invalid, {})
    with pytest.raises(PreferenceError):
        PreferenceDeclaration(
            "extension:example", {"password": {"type": "string"}}
        ).validate({"password": "literal"}, {})


def test_captured_settings_detach_values_and_preserve_identity():
    document = {
        "target": {
            "contribution": "extension:example",
            "instance": None,
            "profile": "default",
        },
        "values": {"nested": [1]},
        "application": {},
        "revision": "r1",
        "selection_revision": None,
        "schema_revision": "s1",
        "application_revision": None,
    }
    captured = CapturedPluginPreferences(document)
    document["values"]["nested"].append(2)
    assert captured.get("nested") == [1]
    assert captured.scope.contribution == "extension:example"
    assert not captured.durable_writes


def test_extension_schema_is_passive_and_legacy_commands_cannot_claim_context():
    spec = {
        "contract": "liuxin.cli.command.v1",
        "implementation": "example:run",
        "data": {
            "kind": "command",
            "context": "liuxin.cli.context.v1",
            "preferences": {
                "fields": {"count": {"type": "integer", "default": 3}},
            },
        },
    }
    assert extension_declaration("extension:example", spec).validate({}, {})[0] == {
        "count": 3
    }
    del spec["data"]["context"]
    with pytest.raises(PreferenceError):
        extension_declaration("extension:example", spec)
