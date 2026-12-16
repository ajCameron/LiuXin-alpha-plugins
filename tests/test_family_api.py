"""Exercise independently implemented experimental contracts with the installed wheel."""

import importlib
import json
import logging
import runpy
from importlib.resources import files
from io import BytesIO
from pathlib import Path
from queue import Queue
from threading import Event

import pytest

from LiuXin_alpha_plugins.api import CONTRACT_REVISION
from LiuXin_alpha_plugins.api.devices import DeviceIdentity
from liuxin_api_example.contract_cache import (
    MemoryCatalogue,
    ScalarCache,
    cache_factory,
)
from liuxin_api_example.family_examples import (
    CloseNotification,
    FixtureProbe,
    FixtureSource,
    Metadata,
    PreferencesExample,
    SimulatedDevice,
    TextCatalogue,
    TextMetadataHooks,
    authoring_examples,
)


def test_packaged_inventory_resolves_every_contract():
    data = json.loads(
        files("LiuXin_alpha_plugins.api").joinpath("coverage.json").read_text()
    )
    assert data["contract_revision"] == CONTRACT_REVISION
    families = {row["id"]: row for row in data["families"]}
    assert len(families) == len(data["families"])
    assert set(families) == {
        "library-closed-hooks",
        "preferences-pages",
        "archives",
        "standardization-selectors",
        "invocation-services",
        "database-trigger",
        "file-type-hooks",
        "legacy-metadata-writers",
        "application-lifecycle",
        "web-metadata-sources",
        "abstract-plugin-api",
        "legacy-metadata-readers",
        "ebook-store-ui",
        "legacy-output-conversion",
        "metadata-synthesis",
        "legacy-input-conversion",
        "cache-backends",
        "native-utilities",
        "catalog-exporters",
        "device-drivers",
        "viewer-plugins",
        "folder-store-driver",
        "interface-actions",
        "editor-tools",
        "database-output",
        "database-providers",
        "conversion-profiles",
        "library-operations",
    }
    for row in families.values():
        assert row["sdk_status"] == "experimental"
        assert row["integration_requirements"]
        if row.get("origin") == "new-design":
            assert row["source"] is None and row["host_status"] == "not-integrated"
        else:
            assert row["source"].startswith("src/")
        for target in row["contracts"]:
            module, name = target.rsplit(".", 1)
            assert getattr(importlib.import_module(module), name) is not None
    for name in ("device-drivers", "catalog-exporters"):
        assert families[name]["host_status"] == "unavailable"
    for name in ("folder-store-driver", "abstract-plugin-api", "database-trigger"):
        assert families[name]["host_status"] == "retired"


def test_cache_snapshot_refresh_and_borrowed_lifetime():
    db = MemoryCatalogue({1: "Before", 2: "Unchanged"})
    cache = cache_factory()(db)
    with pytest.raises(RuntimeError, match="ready"):
        cache.get_cached_value(1, "title")
    cache.read()
    child = cache.get_main_table("books")
    db.titles[1] = "After"
    db.titles[3] = "Inserted"
    del db.titles[2]
    assert cache.get_cached_value(1, "title") == "Before"
    cache.reload_ids("books", [1, 2, 3])
    assert cache.get_cached_row_values(1, ["title"]) == ("After",)
    assert cache.get_cached_value(2, "title", "missing") == "missing"
    assert cache.get_cached_value(3, "title") == "Inserted"
    assert child == {1: "Before", 2: "Unchanged"}  # held child remains a snapshot
    assert cache.query_view() is cache
    cache.close()
    cache.close()
    assert not db.closed
    assert not cache.is_loaded
    with pytest.raises(RuntimeError):
        cache.get_table("books")


def test_cache_invalidation_and_database_reattachment():
    first = MemoryCatalogue({1: "One", 2: "Two"})
    second = MemoryCatalogue({3: "Other"})
    cache = ScalarCache(first)
    cache.read()
    first.titles[1] = "Updated"
    cache.invalidate_ids("books", [1])
    assert cache.get_cached_value(1, "title") == "Updated"
    first.titles[2] = "Also updated"
    cache.invalidate_field("title")
    assert cache.get_cached_value(2, "title") == "Also updated"
    cache.reload_ids("books", [3], second)
    assert cache.get_table("books") == {3: "Other"}
    assert cache.detach_db() is second
    assert not first.closed and not second.closed
    with pytest.raises(RuntimeError):
        cache.reload()


def test_scalar_cache_does_not_claim_relationship_support():
    cache = ScalarCache(MemoryCatalogue({1: "Title"}))
    cache.read()
    assert not cache.has_link_table("books", "authors")
    assert tuple(cache.iter_link_tables()) == ()
    with pytest.raises(KeyError):
        cache.get_link_rows_for_source("books", 1, "authors", require_ordering=True)
    with pytest.raises(KeyError):
        cache.get_field("unknown")
    with pytest.raises(TypeError):
        cache.get_main_table("books")[1] = "Cannot mutate snapshot"


def test_metadata_streams_remain_borrowed_and_paths_close_their_handles(tmp_path):
    hooks = TextMetadataHooks()
    stream = BytesIO(b"A long original title\nBody\n")
    assert hooks.get_metadata(stream, "txt") == Metadata("A long original title")
    hooks.set_metadata(stream, Metadata("Short"), "txt")
    assert not stream.closed
    assert stream.getvalue() == b"Short\nBody\n"
    path = tmp_path / "book.txt"
    path.write_bytes(stream.getvalue())
    hooks.set_metadata_inplace(path, Metadata("Changed"), "txt")
    assert hooks.get_metadata_inplace(path, "txt") == Metadata("Changed")
    before = path.read_bytes()
    with pytest.raises(ValueError):
        hooks.set_metadata_inplace(path, Metadata("Bad"), "epub")
    assert path.read_bytes() == before


def test_source_queue_payload_and_cancellation():
    source = FixtureSource()
    metadata_queue, cover_queue = Queue(), Queue()
    abort = Event()
    log = logging.getLogger(__name__)
    source.identify(log, metadata_queue, abort, title="Example")
    source.download_cover(log, cover_queue, abort)
    assert metadata_queue.get_nowait() == Metadata("Example")
    producer, cover = cover_queue.get_nowait()
    assert producer is source and isinstance(cover, bytes)
    abort.set()
    source.identify(log, metadata_queue, abort)
    source.download_cover(log, cover_queue, abort)
    assert metadata_queue.empty() and cover_queue.empty()


def test_simulated_device_scopes_identity_and_session_lifetime():
    driver = SimulatedDevice()
    (identity,) = driver.detect()
    with pytest.raises(ValueError):
        driver.open(DeviceIdentity("other", identity.device_id, identity.label))
    session = driver.open(identity)
    assert session.capabilities.enumerate_books and not session.capabilities.write_books
    assert tuple(session.books()) == (Metadata("Simulated book"),)
    session.close()
    session.close()
    with pytest.raises(RuntimeError, match="closed"):
        tuple(session.books())


class Catalogue:
    def __init__(self):
        self.rows = {"one": "First", "two": "Second"}

    def title(self, record_id):
        return self.rows[record_id]


def test_catalogue_export_has_explicit_output_and_failure_behavior(tmp_path):
    db, notifications = Catalogue(), []
    target = tmp_path / "catalogue.txt"
    TextCatalogue().run(
        target,
        None,
        db,
        ["two", "one"],
        lambda fraction, message: notifications.append((fraction, message)),
    )
    assert target.read_text() == "Second\nFirst"
    assert notifications == [(1.0, "Export complete")]
    with pytest.raises(KeyError):
        TextCatalogue().run(target, None, db, ["missing"])
    assert target.read_text() == "Second\nFirst"
    assert db.title("one") == "First"


def test_ui_ports_borrow_host_objects_and_probes_are_explicit():
    parent, db = object(), Catalogue()
    assert PreferencesExample().create_widget(parent).parent is parent
    hook = CloseNotification()
    hook.run(db)
    assert hook.seen == [db] and db.title("one") == "First"
    examples = authoring_examples()
    probe = next(item for item in examples if isinstance(item, FixtureProbe))
    assert probe.calls == 0
    assert probe.__liuxin_plugin_probe__() == (True, "offline fixture")
    assert probe.calls == 1


@pytest.mark.parametrize(
    "mutation,expected",
    [
        ("none", []),
        ("argument", ["call shape differs"]),
        ("property", ["call shape differs"]),
        ("new-method", ["unaccounted method"]),
        ("removed-method", ["unaccounted method"]),
        ("retired-status", ["management status not covered"]),
        ("stale-omission", ["stale omission"]),
    ],
)
def test_source_audit_detects_drift_without_importing_host(
    tmp_path, mutation, expected
):
    script = Path(__file__).resolve().parents[1] / "scripts/check_contract_coverage.py"
    audit = runpy.run_path(str(script))["audit"]
    host, api = tmp_path / "host", tmp_path / "api"
    host.mkdir()
    api.mkdir()
    source = "raise AssertionError('Host must never execute')\nclass Host:\n    def run(self, value, *, retry=False): ...\n"
    if mutation == "argument":
        source = source.replace("retry=False", "retries=False")
    elif mutation == "property":
        source = source.replace("    def run", "    @property\n    def run")
    elif mutation == "new-method":
        source += "    def added(self): ...\n"
    elif mutation == "removed-method":
        source = "class Host:\n    pass\n"
    (host / "source.py").write_text(source)
    (api / "sample.py").write_text(
        "class Contract:\n    def run(self, value, *, retry=False): ...\n"
    )
    inventory = {
        "families": [
            {
                "id": "device-drivers",
                "source": "source.py",
                "host_status": "unavailable",
            }
        ],
        "bindings": [
            {
                "contract": "sample.Contract",
                "source": "source.py",
                "class": "Host",
                "omitted_methods": {},
            }
        ],
    }
    if mutation == "stale-omission":
        inventory["bindings"][0]["omitted_methods"] = {"removed": "host helper"}
    (api / "coverage.json").write_text(json.dumps(inventory))
    management = host / "src/LiuXin_alpha/plugins/management"
    management.mkdir(parents=True)
    status = "retired" if mutation == "retired-status" else "unavailable"
    (management / "legacy_families.json").write_text(
        json.dumps([{"name": "device-drivers", "status": status}])
    )
    errors = audit(host, api)
    if not expected:
        assert errors == []
    else:
        assert all(any(fragment in error for error in errors) for fragment in expected)
