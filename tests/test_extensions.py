"""Passive package manifests and extension point ownership across distributions."""

import json
from dataclasses import replace
from importlib import metadata
from pathlib import PurePosixPath
from types import SimpleNamespace

import pytest

from liuxin_alpha_plugins.registry import PluginRegistry, RegistrySnapshot
from liuxin_alpha_plugins.registry.extensions import (
    GROUP,
    ExtensionPoint,
    bind_extensions,
    discover_extensions,
)

ROOT = ExtensionPoint("test.commands", "test.command.v1")


def declaration(name="example", *, point=ROOT.id, contract=ROOT.contract, provides=()):
    return {
        "id": name,
        "point": point,
        "contract": contract,
        "data": {},
        "provides": list(provides),
    }


def install_manifest(tmp_path, monkeypatch, specs, *, name="example-package", raw=None):
    """Supply distribution metadata without putting any Python package on sys.path."""
    path = tmp_path / "example" / "extensions.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        raw if raw is not None else json.dumps({"version": 1, "contributions": specs})
    )
    dist = SimpleNamespace(
        metadata={"Name": name},
        version="1.0",
        files=[PurePosixPath("example/extensions.json")],
        locate_file=lambda path: tmp_path / str(path),
    )
    entry = SimpleNamespace(
        name="commands",
        value="example:extensions.json",
        dist=dist,
        load=lambda: pytest.fail("Loaded a manifest as Python"),
    )
    monkeypatch.setattr(
        metadata, "entry_points", lambda *, group: (entry,) if group == GROUP else ()
    )
    return entry


def capture():
    return PluginRegistry((discover_extensions,)).refresh()


def test_discovery_never_loads_implementation_and_retains_distribution(
    tmp_path, monkeypatch
):
    spec = declaration()
    spec["implementation"] = "absent_package.commands:run"
    install_manifest(tmp_path, monkeypatch, [spec], name="Example_Package")
    snapshot = capture()
    row = snapshot.list(family="extension")[0]
    assert row.id == "extension:example-package%2Fexample"
    assert row.parent_id == "distribution:Example_Package"
    assert row.available is None
    assert snapshot.resolve(row.id).location == spec["implementation"]
    assert len(snapshot.list(family="package")) == 1
    assert bind_extensions(snapshot, (ROOT,))[0].reason is None


@pytest.mark.parametrize(
    "raw",
    [
        "[]",
        '{"version":true,"contributions":[]}',
        '{"version":1,"version":2,"contributions":[]}',
        '{"version":1,"contributions":[{"id":"x","point":"test.commands","contract":"test.command.v1","data":{"value":NaN}}]}',
        json.dumps({"version": 1, "contributions": [declaration(point="bad point")]}),
        json.dumps({"version": 2, "contributions": []}),
        json.dumps(
            {
                "version": 1,
                "contributions": [
                    {**declaration(), "implementation": "package:handler()"}
                ],
            }
        ),
        " " * 65537,
    ],
)
def test_invalid_manifest_is_bounded_unavailable_evidence(tmp_path, monkeypatch, raw):
    install_manifest(tmp_path, monkeypatch, [], raw=raw)
    row = capture().list(family="extension")[0]
    assert row.available is False
    assert row.id.startswith("extension-manifest:")
    assert row.actions == ()
    assert len(row.reason) < 300


@pytest.mark.parametrize(
    "location",
    [
        "example:../outside.json",
        "example:/outside.json",
        "example:missing.json",
        "example:extensions.py",
        "example:..\\outside.json",
    ],
)
def test_manifest_must_belong_to_distribution(tmp_path, monkeypatch, location):
    entry = install_manifest(tmp_path, monkeypatch, [declaration()])
    entry.value = location
    assert capture().list(family="extension")[0].available is False


def test_nested_points_bind_parent_first_and_disabled_owner_blocks_child(
    tmp_path, monkeypatch
):
    parent = declaration(
        "z-parent", provides=[{"id": "example.children", "contract": ROOT.contract}]
    )
    child = declaration("a-child", point="example.children")
    install_manifest(tmp_path, monkeypatch, [child, parent])
    snapshot = capture()
    bindings = bind_extensions(snapshot, (ROOT,))
    assert [binding.registration.description.name for binding in bindings] == [
        "z-parent",
        "a-child",
    ]
    assert bindings[1].owner_id == bindings[0].registration.description.id
    assert all(binding.reason is None for binding in bindings)
    disabled = RegistrySnapshot(
        registrations=tuple(
            replace(row, description=replace(row.description, enabled=False))
            if row.description.name == "z-parent"
            else row
            for row in snapshot.registrations
        )
    )
    assert all(binding.reason for binding in bind_extensions(disabled, (ROOT,)))


@pytest.mark.parametrize(
    "specs, reason",
    [
        ([declaration(point="missing.point")], "Missing"),
        ([declaration(contract="test.command.v2")], "contract"),
        (
            [
                declaration(
                    point="own.point",
                    provides=[{"id": "own.point", "contract": ROOT.contract}],
                )
            ],
            "cycle",
        ),
        (
            [
                declaration(
                    "one",
                    point="two.point",
                    provides=[{"id": "one.point", "contract": ROOT.contract}],
                ),
                declaration(
                    "two",
                    point="one.point",
                    provides=[{"id": "two.point", "contract": ROOT.contract}],
                ),
            ],
            "cycle",
        ),
        ([declaration(), declaration()], "Duplicate"),
        (
            [
                declaration(
                    "one", provides=[{"id": "other.point", "contract": ROOT.contract}]
                ),
                declaration(
                    "two", provides=[{"id": "other.point", "contract": ROOT.contract}]
                ),
            ],
            "Ambiguous",
        ),
        (
            [declaration(provides=[{"id": ROOT.id, "contract": ROOT.contract}])],
            "Ambiguous",
        ),
    ],
)
def test_unresolvable_graphs_fail_closed(tmp_path, monkeypatch, specs, reason):
    install_manifest(tmp_path, monkeypatch, specs)
    assert all(
        reason in binding.reason for binding in bind_extensions(capture(), (ROOT,))
    )


def test_depth_limit_is_independent_of_discovery_and_identity_order(
    tmp_path, monkeypatch
):
    specs = [
        declaration(
            f"level-{index:03}",
            point=ROOT.id if index == 0 else f"point-{index - 1}",
            provides=[{"id": f"point-{index}", "contract": ROOT.contract}],
        )
        for index in range(70)
    ]
    install_manifest(tmp_path, monkeypatch, list(reversed(specs)))
    bindings = bind_extensions(capture(), (ROOT,))
    assert len([binding for binding in bindings if binding.reason is None]) == 64
    assert "depth" in bindings[64].reason
    assert all(binding.reason for binding in bindings[64:])


def test_provider_and_extensions_share_distribution_row(tmp_path, monkeypatch):
    from liuxin_alpha_plugins.registry.packages import discover_packages

    entry = install_manifest(tmp_path, monkeypatch, [declaration()])
    provider = SimpleNamespace(
        name="example",
        value="absent_package:provider",
        dist=entry.dist,
        load=lambda: pytest.fail("loaded"),
    )
    monkeypatch.setattr(
        metadata,
        "entry_points",
        lambda *, group: (
            (entry,)
            if group == GROUP
            else (provider,)
            if group == "liuxin.providers"
            else ()
        ),
    )
    snapshot = PluginRegistry((discover_packages,)).refresh()
    assert len(snapshot.list(family="package")) == 1
    assert snapshot.list(family="package")[0].available is None
    assert len(snapshot.list(family="extension")) == 1
    assert len(snapshot.list(family="provider")) == 1
