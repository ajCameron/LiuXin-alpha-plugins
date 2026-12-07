# Contracts adapted from calibre customize/conversion.py and customize/profiles.py via LiuXin-alpha.
# Copyright Kovid Goyal and calibre contributors. GPL-3.0-only.

"""Draft inherited conversion hooks; generic books/options remain owned by their host."""

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import BinaryIO, Literal, Protocol

from .metadata_sources import SourceLog


@dataclass(frozen=True, slots=True)
class ConversionOption:
    """Proposed immutable description, not the legacy mutable recommendation class."""

    name: str
    help: str
    recommended_value: object = None
    level: Literal[1, 2, 3] = 1


class InputConversion[BookT, OptionsT, AcceleratorT, ImageT](Protocol):
    def convert(
        self,
        stream: BinaryIO,
        options: OptionsT,
        file_ext: str,
        log: SourceLog,
        accelerators: Mapping[str, AcceleratorT],
    ) -> BookT | str | Path: ...
    def postprocess_book(self, oeb: BookT, opts: OptionsT, log: SourceLog) -> None: ...
    def specialize(
        self, oeb: BookT, opts: OptionsT, log: SourceLog, output_fmt: str
    ) -> None: ...
    def get_images(self) -> Sequence[ImageT]: ...


class OutputConversion[BookT, InputT, OptionsT, ItemT, StylizerT](Protocol):
    def convert(
        self,
        oeb_book: BookT,
        output: BinaryIO | str | Path,
        input_plugin: InputT,
        opts: OptionsT,
        log: SourceLog,
    ) -> None: ...
    @property
    def is_periodical(self) -> bool: ...
    def specialize_css_for_output(
        self, log: SourceLog, opts: OptionsT, item: ItemT, stylizer: StylizerT
    ) -> None: ...


class ConversionConfiguration[ParentT, WidgetT, DatabaseT, OptionT](Protocol):
    def gui_configuration_widget(
        self,
        parent: ParentT,
        get_option_by_name: Callable[[str], OptionT],
        get_option_help: Callable[[str], str],
        db: DatabaseT,
        book_id: int | None = None,
    ) -> WidgetT: ...


class InputProfile(Protocol):
    """Pre-initialization profile data, before the host expands font-size tables."""

    @property
    def short_name(self) -> str: ...
    @property
    def fbase(self) -> float: ...
    @property
    def fsizes(self) -> Sequence[float]: ...
    @property
    def screen_size(self) -> tuple[int, int]: ...
    @property
    def dpi(self) -> float: ...


class OutputProfile(InputProfile, Protocol):
    @property
    def comic_screen_size(self) -> tuple[int, int]: ...
    @property
    def supports_mobi_indexing(self) -> bool: ...
    @property
    def touchscreen(self) -> bool: ...
    @property
    def touchscreen_news_css(self) -> str: ...
    @property
    def extra_css_modules(self) -> Sequence[object]: ...
    @property
    def periodical_date_in_title(self) -> bool: ...
    @property
    def ratings_char(self) -> str: ...
    @property
    def empty_ratings_char(self) -> str: ...
    @property
    def unsupported_unicode_chars(self) -> Sequence[str]: ...
    @property
    def mobi_ems_per_blockquote(self) -> float: ...
    @property
    def epub_periodical_format(self) -> str | None: ...


@dataclass(frozen=True, slots=True)
class InputConversionDeclaration:
    """Proposed immutable author data; options need a legacy recommendation adapter."""

    file_types: frozenset[str]
    is_image_collection: bool = False
    core_usage: int = 1
    for_viewer: bool = False
    output_encoding: str = "utf-8"
    options: tuple[ConversionOption, ...] = ()


@dataclass(frozen=True, slots=True)
class OutputConversionDeclaration:
    file_type: str
    options: tuple[ConversionOption, ...] = ()
