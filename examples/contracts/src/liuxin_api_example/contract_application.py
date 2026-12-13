"""Offline application/file hooks with explicit borrowed resource lifetimes."""

from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from pathlib import Path
from typing import BinaryIO, Self

from LiuXin_alpha_plugins.api.application import (
    ApplicationPlugin,
    ApplicationPluginDeclaration,
    PluginResources,
    PluginSettings,
)
from LiuXin_alpha_plugins.api.file_hooks import (
    FileHookDeclaration,
    FileTypePlugin,
    LXMetadataReader,
    MetadataTransform,
)
from liuxin_api_example.family_examples import Metadata, TextMetadataHooks


class Lifecycle:
    """Small plugin whose activation and cleanup are explicitly driven by its caller."""

    def __init__(self) -> None:
        self.active = False
        self.messages: list[str] = []

    def initialize(self) -> None:
        self.active = True

    def shutdown(self) -> None:
        self.active = False

    def customization_help(self, gui: bool = False) -> str:
        return "Choose a greeting."

    def cli_main(self, args: Sequence[str]) -> None:
        if not self.active:
            raise RuntimeError("Initialize before invoking the plugin")
        self.messages.append(" ".join(args))


class ResourceScope:
    """Toy host service showing attribute restoration, not a ZIP loader or lock."""

    def __init__(self) -> None:
        self.attributes: dict[str, object] = {}
        self.resources = {"help.txt": b"Offline help"}

    def load_resources(self, names: list[str]) -> dict[str, bytes]:
        return {name: self.resources[name] for name in names}

    @contextmanager
    def operation(self, **attributes: object) -> Iterator[Self]:
        previous = self.attributes.copy()
        self.attributes.update(attributes)
        try:
            yield self
        finally:
            self.attributes = previous


class Settings:
    """Plain dictionary widget fixture; the example owns its saved copy."""

    def __init__(self) -> None:
        self.saved = {"greeting": "Hello"}

    def config_widget(self) -> dict[str, str]:
        return dict(self.saved)

    def save_settings(self, config_widget: dict[str, str]) -> None:
        if not config_widget.get("greeting", "").strip():
            raise ValueError("A greeting is required")
        self.saved = dict(config_widget)


class FileHook:
    """Identity file hook recording post-import notifications in a borrowed list."""

    def run(self, path_to_ebook: str) -> str:
        if not Path(path_to_ebook).is_file():
            raise FileNotFoundError(path_to_ebook)
        return path_to_ebook

    def postimport(
        self, book_id: int, book_format: str, db: list[tuple[int, str]]
    ) -> None:
        db.append((book_id, book_format))


class LXReader:
    """Uppercase legacy type normalization over the independent UTF-8 reader."""

    @staticmethod
    def standardize_type(file_type: str) -> str:
        return file_type.upper()

    def get_metadata(self, stream: BinaryIO | str | Path, file_type: str) -> Metadata:
        kind = self.standardize_type(file_type).lower()
        reader = TextMetadataHooks()
        if isinstance(stream, (str, Path)):
            return reader.get_metadata_inplace(stream, kind)
        return reader.get_metadata(stream, kind)


class Synthesize:
    """Choose the first non-empty title, leaving immutable inputs unchanged."""

    def transform_metadata(self, first: Metadata, /, *rest: Metadata) -> Metadata:
        for item in (first, *rest):
            if item.title.strip():
                return Metadata(item.title.strip())
        return Metadata("")


def implementations() -> tuple[
    ApplicationPlugin,
    PluginResources,
    PluginSettings[dict[str, str]],
    FileTypePlugin[list[tuple[int, str]]],
    LXMetadataReader[Metadata],
    MetadataTransform[Metadata],
]:
    """Have the type checker verify every implemented author port."""
    return (
        Lifecycle(),
        ResourceScope(),
        Settings(),
        FileHook(),
        LXReader(),
        Synthesize(),
    )


def lifecycle_demo() -> None:
    """Exercise lifecycle, resource restoration, settings and a passive declaration."""
    declaration = ApplicationPluginDeclaration("offline-greeting")
    plugin, resources, settings, *_ = implementations()
    assert declaration.name == "offline-greeting"
    plugin.initialize()
    try:
        plugin.cli_main(["Hello", "reader"])
        assert plugin.customization_help()
        assert resources.load_resources(["help.txt"])["help.txt"] == b"Offline help"
        with resources.operation(book_id=1):
            widget = settings.config_widget()
            widget["greeting"] = "Welcome"
            settings.save_settings(widget)
        assert settings.config_widget()["greeting"] == "Welcome"
    finally:
        plugin.shutdown()


def file_hook_demo(root: Path) -> None:
    """Invoke an explicitly selected file hook without registering an extension."""
    declaration = FileHookDeclaration(
        frozenset({"txt"}), on_import=True, on_postimport=True
    )
    hook: FileTypePlugin[list[tuple[int, str]]] = FileHook()
    path = root / "book.txt"
    path.write_text("Example\n", encoding="utf-8")
    events: list[tuple[int, str]] = []
    assert declaration.on_import and hook.run(str(path)) == str(path)
    hook.postimport(7, "txt", events)
    assert events == [(7, "txt")]
