"""Passive publication, failure isolation and registry attachment ownership."""

from concurrent.futures import ThreadPoolExecutor
from dataclasses import FrozenInstanceError, replace
from threading import Event

import pytest

from liuxin_alpha_plugins.registry import (
    ImplementationReference,
    PluginDescription,
    PluginRegistration,
    PluginRegistry,
    PluginRegistryError,
)


def declaration(name="test", family="example", scope="deployment", loader=None):
    return PluginRegistration(
        PluginDescription(
            f"{family}:{name}", name, family, scope=scope, capabilities=("read",)
        ),
        ImplementationReference("example:plugin", loader) if loader else None,
    )


def test_construction_lookup_and_filters_are_passive():
    calls = []
    item = declaration(loader=lambda: calls.append("load"))
    registry = PluginRegistry((lambda: calls.append("discover") or (item,),))
    assert registry.list() == () and calls == []
    snapshot = registry.refresh()
    assert calls == ["discover"]
    assert snapshot.list(family="example", capability="read", scope="deployment") == (
        item.description,
    )
    assert not snapshot.list(capability="write")
    assert snapshot.resolve("example:test").location == "example:plugin"
    assert registry.describe("example:test") == item.description
    assert calls == ["discover"]
    with pytest.raises(FrozenInstanceError):
        snapshot.generation = 10
    with pytest.raises(PluginRegistryError, match="Filters"):
        snapshot.list(scope=42)


@pytest.mark.parametrize(
    "failure", [OSError("private path"), KeyboardInterrupt(), SystemExit()]
)
def test_failed_refresh_keeps_previous_publication_and_recovers(failure):
    registry = PluginRegistry((lambda: (declaration(),),))
    preceding = registry.refresh()

    def fail():
        raise failure

    attachment = registry.attach(fail)
    with pytest.raises(
        PluginRegistryError if isinstance(failure, Exception) else type(failure)
    ) as error:
        registry.refresh()
    assert registry.snapshot() is preceding
    assert "private path" not in str(error.value)
    attachment.close()
    assert registry.refresh().generation == preceding.generation + 1


def test_duplicates_remain_visible_but_never_resolve():
    registry = PluginRegistry(
        (lambda: (declaration(), declaration(), declaration("test:duplicate:2")),)
    )
    snapshot = registry.refresh()
    rows = snapshot.list()
    assert len({row.id for row in rows}) == 3
    assert snapshot.describe("example:test").available is False
    with pytest.raises(PluginRegistryError, match="ambiguous"):
        snapshot.resolve("example:test")
    with pytest.raises(PluginRegistryError, match="Unknown"):
        snapshot.describe("missing")


def test_detachment_during_discovery_cannot_publish_obsolete_rows():
    started, finish = Event(), Event()
    registry = PluginRegistry()
    preceding = registry.refresh()

    def source():
        started.set()
        assert finish.wait(5)
        return (declaration(),)

    handle = registry.attach(source)
    with ThreadPoolExecutor() as pool:
        future = pool.submit(registry.refresh)
        assert started.wait(5)
        # Reading and detaching do not wait for the callback.
        assert registry.snapshot() is preceding
        handle.close()
        finish.set()
        with pytest.raises(PluginRegistryError) as error:
            future.result(5)
        assert error.value.code == "registry_conflict"
    assert registry.refresh().list() == ()
    handle.close()


def test_concurrent_refreshes_publish_in_order():
    started, finish = Event(), Event()
    calls = []

    def source():
        calls.append(len(calls))
        if len(calls) == 1:
            started.set()
            assert finish.wait(5)
        return (declaration(str(len(calls))),)

    registry = PluginRegistry((source,))
    with ThreadPoolExecutor() as pool:
        first = pool.submit(registry.refresh)
        assert started.wait(5)
        second = pool.submit(registry.refresh)
        finish.set()
        old, new = first.result(5), second.result(5)
    assert (old.generation, new.generation) == (1, 2)
    assert old.list()[0].name == "1" and registry.list()[0].name == "2"


def test_invalid_projection_and_recursive_refresh_preserve_snapshot():
    registry = PluginRegistry((lambda: (declaration(),),))
    old = registry.refresh()
    with registry.attach_projection(lambda snapshot: (object(),)):
        with pytest.raises(PluginRegistryError, match="invalid registration"):
            registry.refresh()
    assert registry.snapshot() is old
    with registry.attach(lambda: registry.refresh().registrations):
        with pytest.raises(PluginRegistryError, match="Recursive"):
            registry.refresh()
    assert registry.refresh().list() == old.list()


def test_scopes_and_registries_do_not_share_sources_or_own_implementations():
    first, second = PluginRegistry(), PluginRegistry()
    item = declaration(scope="session:a", loader=lambda: pytest.fail("executed"))
    handle = first.attach(lambda: (item,))
    old = first.refresh()
    assert second.refresh().list() == ()
    handle.close()
    assert first.refresh().list() == ()
    assert old.list(scope="session:a") == (item.description,)


def test_exclusive_projection_owner_and_old_detach_handle():
    registry = PluginRegistry()

    def project(snapshot):
        return snapshot.registrations

    first = registry.attach_projection(project, key="owner")
    with pytest.raises(PluginRegistryError, match="owner"):
        registry.attach_projection(project, key="owner")
    first.close()
    second = registry.attach_projection(project, key="owner")
    first.close()
    with pytest.raises(PluginRegistryError):
        registry.attach_projection(project, key="owner")
    second.close()


@pytest.mark.parametrize(
    "changes", [{"id": 12}, {"capabilities": ["read"]}, {"actions": (object(),)}]
)
def test_invalid_description_never_replaces_valid_snapshot(changes):
    registry = PluginRegistry((lambda: (declaration(),),))
    previous = registry.refresh()
    bad = replace(
        declaration(), description=replace(declaration().description, **changes)
    )
    with registry.attach(lambda: (bad,)):
        with pytest.raises(PluginRegistryError):
            registry.refresh()
    assert registry.snapshot() is previous
