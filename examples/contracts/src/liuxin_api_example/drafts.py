"""Standalone draft author examples. None is registered with an application host."""

from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import BinaryIO, Protocol, Self

from LiuXin_alpha_plugins.api.drafts.application_ui import (
    LibraryClosed,
    PreferencesPage,
)
from LiuXin_alpha_plugins.api.drafts.catalogues import (
    CatalogueExporter,
    ExportNotification,
)
from LiuXin_alpha_plugins.api.drafts.devices import (
    DeviceCapabilities,
    DeviceDriver,
    DeviceIdentity,
    DeviceSession,
)
from LiuXin_alpha_plugins.api.drafts.file_hooks import MetadataReader, MetadataWriter
from LiuXin_alpha_plugins.api.drafts.metadata_sources import (
    Cancellation,
    MetadataSource,
    ResultQueue,
    SourceLog,
)
from LiuXin_alpha_plugins.api.drafts.utilities import UtilityProbe


@dataclass(frozen=True)
class Metadata:
    title: str


class TextMetadataHooks:
    def get_metadata(self, stream: BinaryIO, ftype: str) -> Metadata:
        if ftype != "txt":
            raise ValueError(ftype)
        return Metadata(stream.readline().decode("utf-8").strip())

    def get_metadata_inplace(self, file_path: Path | str, ftype: str) -> Metadata:
        with Path(file_path).open("rb") as stream:
            return self.get_metadata(stream, ftype)

    def set_metadata(self, stream: BinaryIO, mi: Metadata, type: str) -> None:
        if type != "txt":
            raise ValueError(type)
        stream.seek(0)
        stream.readline()
        rest = stream.read()
        stream.seek(0)
        stream.write(mi.title.encode("utf-8") + b"\n" + rest)
        stream.truncate()

    def set_metadata_inplace(
        self, file_path: str | Path, mi: Metadata, type: str
    ) -> None:
        with Path(file_path).open("r+b") as stream:
            self.set_metadata(stream, mi, type)


class FixtureSource:
    """Offline source exercising queue/cancellation hooks, without network access."""

    capabilities = frozenset({"identify", "cover"})
    touched_fields = frozenset({"title"})

    def identify(
        self,
        log: SourceLog,
        result_queue: ResultQueue[Metadata],
        abort: Cancellation,
        title: str | None = None,
        authors: Sequence[str] | None = None,
        identifiers: Mapping[str, str] | None = None,
        timeout: float = 30,
    ) -> None:
        if not abort.is_set():
            log.info("Emitting offline fixture")
            result_queue.put(Metadata(title or "Fixture title"))

    def download_cover(
        self,
        log: SourceLog,
        result_queue: ResultQueue[tuple[Self, bytes]],
        abort: Cancellation,
        title: str | None = None,
        authors: Sequence[str] | None = None,
        identifiers: Mapping[str, str] | None = None,
        timeout: float = 30,
        get_best_cover: bool = False,
    ) -> None:
        if not abort.is_set():
            result_queue.put((self, b"fixture bytes, not an actual cover"))

    def get_book_url(
        self, identifiers: Mapping[str, str]
    ) -> tuple[str, str, str] | None:
        return None

    def get_book_url_name(self, idtype: str, idval: str, url: str) -> str:
        return idtype

    def get_book_urls(
        self, identifiers: Mapping[str, str]
    ) -> Sequence[tuple[str, str, str]]:
        return ()

    def get_cached_cover_url(self, identifiers: Mapping[str, str]) -> str | None:
        return None

    def id_from_url(self, url: str) -> tuple[str, str] | None:
        return None

    def identify_results_keygen(
        self,
        title: str | None = None,
        authors: Sequence[str] | None = None,
        identifiers: Mapping[str, str] | None = None,
    ) -> Callable[[Metadata], str]:
        return lambda item: item.title.casefold()


class SimulatedSession:
    capabilities = DeviceCapabilities(enumerate_books=True)

    def __init__(self, identity: DeviceIdentity):
        self.identity = identity
        self.closed = False

    def books(self) -> Iterable[Metadata]:
        if self.closed:
            raise RuntimeError("Device session closed")
        return (Metadata("Simulated book"),)

    def close(self) -> None:
        self.closed = True


class SimulatedDevice:
    """In-memory example, not a hardware driver or recovery of removed device code."""

    identity = DeviceIdentity("draft-example", "simulated-1", "Simulated reader")

    def detect(self) -> Iterable[DeviceIdentity]:
        return (self.identity,)

    def open(self, identity: DeviceIdentity) -> DeviceSession[Metadata]:
        if identity != self.identity:
            raise ValueError("Device belongs to another driver/session")
        return SimulatedSession(identity)


class BorrowedCatalogue(Protocol):
    def title(self, record_id: str) -> str: ...


class TextCatalogue:
    """Standalone UTF-8 export example; not a host-installed catalogue plugin."""

    def run(
        self,
        path_to_output: str | Path,
        opts: None,
        db: BorrowedCatalogue,
        ids: Iterable[str],
        notification: ExportNotification | None = None,
    ) -> None:
        # Resolve all rows first; a row lookup failure leaves the destination alone.
        text = "\n".join(db.title(record_id) for record_id in ids)
        Path(path_to_output).write_text(text, encoding="utf-8")
        if notification is not None:
            notification(1.0, "Export complete")


class FixtureProbe:
    def __init__(self):
        self.calls = 0

    def __liuxin_plugin_probe__(self) -> tuple[bool, str]:
        self.calls += 1
        return True, "offline fixture"


class PreferenceWidget:
    def __init__(self, parent: object | None):
        self.parent = parent


class PreferencesExample:
    def create_widget(self, parent: object | None = None) -> PreferenceWidget:
        return PreferenceWidget(parent)


class CloseNotification:
    def __init__(self):
        self.seen: list[BorrowedCatalogue] = []

    def run(self, db: BorrowedCatalogue) -> None:
        self.seen.append(db)


def authoring_examples() -> tuple[
    MetadataReader[Metadata],
    MetadataWriter[Metadata],
    MetadataSource[Metadata, str],
    DeviceDriver[DeviceSession[Metadata]],
    CatalogueExporter[None, BorrowedCatalogue],
    UtilityProbe,
    PreferencesPage[object, PreferenceWidget],
    LibraryClosed[BorrowedCatalogue],
]:
    """Compile-time conformance without inheriting protocol stub implementations."""
    return (
        TextMetadataHooks(),
        TextMetadataHooks(),
        FixtureSource(),
        SimulatedDevice(),
        TextCatalogue(),
        FixtureProbe(),
        PreferencesExample(),
        CloseNotification(),
    )
