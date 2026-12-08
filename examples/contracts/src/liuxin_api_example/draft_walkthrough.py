"""
Run any or all of the 24 draft-family examples without the LiuXin application.

Usage: python -m liuxin_api_example.draft_walkthrough --list
       python -m liuxin_api_example.draft_walkthrough archives
       python -m liuxin_api_example.draft_walkthrough --all

Each family uses an owned temporary directory. No network, native library,
GUI, device, real database or host plugin registration is used by these examples.
"""

import argparse
import logging
from collections.abc import Callable
from io import BytesIO
from pathlib import Path
from queue import Queue
from tempfile import TemporaryDirectory
from threading import Event
from types import ModuleType

from LiuXin_alpha_plugins.api.drafts.caches import (
    CacheCapabilitiesView,
    CacheRegistration,
)
from LiuXin_alpha_plugins.api.drafts.metadata_sources import (
    Cancellation,
    ResultQueue,
    SourceLog,
    SourceOption,
)
from LiuXin_alpha_plugins.api.drafts.utilities import (
    UtilityDeclaration,
    UtilityProbe,
    UtilityResolver,
)

from .draft_application import LXReader, Synthesize, file_hook_demo, lifecycle_demo
from .draft_archives import archive_demo
from .draft_cache import MemoryCatalogue, cache_factory
from .draft_cache_children import child_demo
from .draft_conversion import conversion_demo, profile_demo
from .draft_retired import folder_demo, migration_demo, trigger_demo
from .draft_standardization import standardization_demo
from .draft_ui import action_demo, editor_demo, shop_demo, viewer_demo
from .drafts import (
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


def cache_backends(root: Path) -> None:
    """Attach, read, refresh and close a complete scalar backend; exercise child ports."""
    registration = CacheRegistration(
        "draft-example", "liuxin_api_example.draft_cache", "ScalarCache"
    )
    db = MemoryCatalogue({1: "Before"})
    cache = cache_factory()(db)
    flags: CacheCapabilitiesView = cache.capabilities
    assert registration.cache_attr == "ScalarCache" and not flags.live_reads
    cache.read()
    child = cache.get_main_table("books")
    db.titles[1] = "After"
    assert cache.get_cached_value(1, "title") == "Before"
    cache.invalidate_ids("books", [1])
    assert cache.get_cached_value(1, "title") == "After" and child[1] == "Before"
    cache.close()
    assert not db.closed
    child_demo()


def application_lifecycle(root: Path) -> None:
    lifecycle_demo()


def file_type_hooks(root: Path) -> None:
    file_hook_demo(root)


def legacy_metadata_readers(root: Path) -> None:
    """Read using both borrowed streams and path-owned handles, including LX naming."""
    reader, *_ = authoring_examples()
    path = root / "reader.txt"
    path.write_bytes(b"Example title\nBody")
    with path.open("rb") as stream:
        assert reader.get_metadata(stream, "txt") == Metadata("Example title")
        assert not stream.closed
    assert reader.get_metadata_inplace(path, "txt") == Metadata("Example title")
    legacy = LXReader()
    assert legacy.standardize_type("txt") == "TXT"
    assert legacy.get_metadata(path, "txt") == Metadata("Example title")


def legacy_metadata_writers(root: Path) -> None:
    _, writer, *_ = authoring_examples()
    with BytesIO(b"Old title\nBody") as stream:
        writer.set_metadata(stream, Metadata("New"), "txt")
        assert not stream.closed and stream.getvalue() == b"New\nBody"
    path = root / "writer.txt"
    path.write_bytes(b"Old\nBody")
    writer.set_metadata_inplace(path, Metadata("New"), "txt")
    assert TextMetadataHooks().get_metadata_inplace(path, "txt") == Metadata("New")


def metadata_synthesis(root: Path) -> None:
    first, second = Metadata(" "), Metadata(" Selected ")
    assert Synthesize().transform_metadata(first, second) == Metadata("Selected")
    assert second.title == " Selected "  # Immutable inputs are not changed.


def web_metadata_sources(root: Path) -> None:
    """Exercise queue payloads, ranking and cooperative cancellation without HTTP."""
    _, _, source, *_ = authoring_examples()
    flag = Event()
    abort: Cancellation = flag
    results: Queue[Metadata] = Queue()
    sink: ResultQueue[Metadata] = results
    log: SourceLog = logging.getLogger(__name__)
    option = SourceOption(
        "language", "text", "en", "Language", "Preferred language", {"en": "English"}
    )
    assert option.choices == {"en": "English"}
    source.identify(log, sink, abort, title="Example")
    item = results.get_nowait()
    assert (
        item == Metadata("Example")
        and source.identify_results_keygen()(item) == "example"
    )
    fixture = FixtureSource()
    covers: Queue[tuple[FixtureSource, bytes]] = Queue()
    fixture.download_cover(log, covers, abort)
    producer, payload = covers.get_nowait()
    assert producer is fixture and payload
    flag.set()
    source.identify(log, sink, abort)
    assert results.empty() and source.get_book_urls({}) == ()


def archives(root: Path) -> None:
    archive_demo(root)


def legacy_input_conversion(root: Path) -> None:
    conversion_demo(root, logging.getLogger(__name__))


def legacy_output_conversion(root: Path) -> None:
    conversion_demo(root, logging.getLogger(__name__))


def conversion_profiles(root: Path) -> None:
    profile_demo()


def interface_actions(root: Path) -> None:
    action_demo()


def preferences_pages(root: Path) -> None:
    parent = object()
    assert PreferencesExample().create_widget(parent).parent is parent


def ebook_store_ui(root: Path) -> None:
    shop_demo()


def viewer_plugins(root: Path) -> None:
    viewer_demo()


class Catalogue:
    """An in-memory borrowed source with no close/commit operation."""

    def title(self, record_id: str) -> str:
        return {"1": "First", "2": "Second"}[record_id]


def library_closed_hooks(root: Path) -> None:
    db = Catalogue()
    notification = CloseNotification()
    notification.run(db)
    assert notification.seen == [db] and db.title("1") == "First"


def editor_tools(root: Path) -> None:
    editor_demo()


def standardization_selectors(root: Path) -> None:
    standardization_demo()


class Resolver:
    """Explicit fake resolver: one allowlisted module, no imports or native execution."""

    def __init__(self, probe: UtilityProbe):
        self.probe = probe
        self.cached: ModuleType | None = None

    def __getitem__(self, name: str) -> tuple[ModuleType | None, str | None]:
        if name != "example":
            raise KeyError(name)
        if self.cached is None:
            ok, reason = self.probe.__liuxin_plugin_probe__()
            if not ok:
                return None, reason
            self.cached = ModuleType("example")
            setattr(self.cached, "description", "Offline module fixture")
        return self.cached, None


def native_utilities(root: Path) -> None:
    declaration = UtilityDeclaration("example", ("description",), ("alpha",))
    probe = FixtureProbe()
    resolver: UtilityResolver = Resolver(probe)
    assert probe.calls == 0
    module, error = resolver[declaration.name]
    assert module is not None and error is None and probe.calls == 1
    assert all(hasattr(module, name) for name in declaration.exports)
    assert resolver[declaration.name][0] is module and probe.calls == 1


def catalog_exporters(root: Path) -> None:
    db = Catalogue()
    progress: list[float] = []
    target = root / "catalogue.txt"
    TextCatalogue().run(
        target,
        None,
        db,
        ["2", "1"],
        lambda fraction, message="": progress.append(fraction),
    )
    assert target.read_text(encoding="utf-8") == "Second\nFirst" and progress == [1.0]


def device_drivers(root: Path) -> None:
    driver = SimulatedDevice()
    (identity,) = driver.detect()
    session = driver.open(identity)
    try:
        assert tuple(session.books()) == (Metadata("Simulated book"),)
    finally:
        session.close()


def folder_store_driver(root: Path) -> None:
    folder_demo(root)


def abstract_plugin_api(root: Path) -> None:
    migration_demo()


def database_trigger(root: Path) -> None:
    trigger_demo()


EXAMPLES: dict[str, Callable[[Path], None]] = {
    "cache-backends": cache_backends,
    "application-lifecycle": application_lifecycle,
    "file-type-hooks": file_type_hooks,
    "legacy-metadata-readers": legacy_metadata_readers,
    "legacy-metadata-writers": legacy_metadata_writers,
    "metadata-synthesis": metadata_synthesis,
    "web-metadata-sources": web_metadata_sources,
    "archives": archives,
    "legacy-input-conversion": legacy_input_conversion,
    "legacy-output-conversion": legacy_output_conversion,
    "conversion-profiles": conversion_profiles,
    "interface-actions": interface_actions,
    "preferences-pages": preferences_pages,
    "ebook-store-ui": ebook_store_ui,
    "viewer-plugins": viewer_plugins,
    "library-closed-hooks": library_closed_hooks,
    "editor-tools": editor_tools,
    "standardization-selectors": standardization_selectors,
    "native-utilities": native_utilities,
    "catalog-exporters": catalog_exporters,
    "device-drivers": device_drivers,
    "folder-store-driver": folder_store_driver,
    "abstract-plugin-api": abstract_plugin_api,
    "database-trigger": database_trigger,
}


def run(family: str) -> None:
    """Run one family using an owned temporary directory removed on success or failure."""
    with TemporaryDirectory(prefix="liuxin-draft-example-") as temporary:
        EXAMPLES[family](Path(temporary))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("family", nargs="?", choices=sorted(EXAMPLES))
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--list", action="store_true", help="List the family selectors")
    group.add_argument("--all", action="store_true", help="Run all draft examples")
    args = parser.parse_args()
    if args.family and (args.list or args.all):
        parser.error("Choose one family or one flag")
    if args.list:
        print("\n".join(EXAMPLES))
    elif args.all or args.family:
        for name in EXAMPLES if args.all else (args.family,):
            run(name)
            print(f"{name}: OK")
    else:
        parser.error("Select a family, --list or --all")


if __name__ == "__main__":
    main()
