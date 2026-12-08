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
    """Proposed immutable description, not the legacy mutable recommendation class.

    Attributes:
        name identifies an option; help describes it. recommended_value is passive
        data and level is a recommendation priority (1, 2 or 3). Validation and
        conversion to the legacy recommendation class belong to an adapter.

    Example:
        Run ``python -m liuxin_api_example.draft_walkthrough legacy-input-conversion``
        for a standalone demonstration; see docs/drafts/conversion.md.
    """

    name: str
    help: str
    recommended_value: object = None
    level: Literal[1, 2, 3] = 1


class InputConversion[BookT, OptionsT, AcceleratorT, ImageT](Protocol):
    """Declare inherited input hooks with concrete book, options, helper and image types.

    The host's __call__ wrapper still owns workspace execution. Prefer api.formats
    for new native capabilities; this protocol does not install a converter.

    Example:
        Run ``python -m liuxin_api_example.draft_walkthrough legacy-input-conversion``
        for a standalone demonstration; see docs/drafts/conversion.md.
    """

    def convert(
        self,
        stream: BinaryIO,
        options: OptionsT,
        file_ext: str,
        log: SourceLog,
        accelerators: Mapping[str, AcceleratorT],
    ) -> BookT | str | Path:
        """Convert borrowed stream into BookT or an intermediate str/Path.

        options is host-owned; file_ext selects input format, log reports progress
        and accelerators contains optional injected helpers. Do not close stream.
        The host owns the working directory and lifetime of a returned intermediate.
        """
        ...

    def postprocess_book(self, oeb: BookT, opts: OptionsT, log: SourceLog) -> None:
        """Apply final input-side adjustments to oeb using opts and log.

        This may mutate the borrowed BookT in place; return None and do not close
        resources owned by the conversion host.
        """
        ...

    def specialize(
        self, oeb: BookT, opts: OptionsT, log: SourceLog, output_fmt: str
    ) -> None:
        """Adapt the input-side book for output_fmt using borrowed opts and log.

        Document any mutation. Output format names are routing hints, not proof
        that an exporter or planner is installed.
        """
        ...

    def get_images(self) -> Sequence[ImageT]:
        """Return ImageT items when this input is an image collection.

        ImageT and ordering belong to the conversion host. An empty sequence is
        appropriate for an input without image-collection support.
        """
        ...


class OutputConversion[BookT, InputT, OptionsT, ItemT, StylizerT](Protocol):
    """Declare output hooks using explicit BookT, InputT, OptionsT, ItemT and StylizerT.

    The application owns planning, book lifetime and output-error handling.

    Example:
        Run ``python -m liuxin_api_example.draft_walkthrough legacy-output-conversion``
        for a standalone demonstration; see docs/drafts/conversion.md.
    """

    def convert(
        self,
        oeb_book: BookT,
        output: BinaryIO | str | Path,
        input_plugin: InputT,
        opts: OptionsT,
        log: SourceLog,
    ) -> None:
        """Write oeb_book to output using input_plugin, opts and log from the host.

        Borrow stream outputs; own handles opened for paths. Preserve input book
        ownership and propagate encoding/write errors. The host defines rollback
        and cleanup of partial output.
        """
        ...

    @property
    def is_periodical(self) -> bool:
        """Report whether this output conversion is configured for periodical content.

        This is a property, not an invocation hook.
        """
        ...

    def specialize_css_for_output(
        self, log: SourceLog, opts: OptionsT, item: ItemT, stylizer: StylizerT
    ) -> None:
        """Adjust item/stylizer for this output using borrowed opts and log.

        The host owns those objects and defines when CSS mutation is legal; no
        stylesheet engine is supplied by the SDK.
        """
        ...


class ConversionConfiguration[ParentT, WidgetT, DatabaseT, OptionT](Protocol):
    """Declare optional GUI configuration without coupling the SDK to a widget toolkit.

    Generic parameters retain parent/widget/database/option types at the boundary.

    Example:
        Run ``python -m liuxin_api_example.draft_walkthrough legacy-input-conversion``
        for a standalone demonstration; see docs/drafts/conversion.md.
    """

    def gui_configuration_widget(
        self,
        parent: ParentT,
        get_option_by_name: Callable[[str], OptionT],
        get_option_help: Callable[[str], str],
        db: DatabaseT,
        book_id: int | None = None,
    ) -> WidgetT:
        """Build a WidgetT for parent, optionally scoped to book_id in borrowed db.

        Use get_option_by_name/get_option_help to read the host's option definitions.
        The GUI owns widget lifetime, validation and saving; construction must not
        start conversion or retain a database beyond its permitted lifetime.
        """
        ...


class InputProfile(Protocol):
    """Pre-initialization profile data, before the host expands font-size tables.

    Example:
        Run ``python -m liuxin_api_example.draft_walkthrough conversion-profiles``
        for a standalone demonstration; see docs/drafts/conversion.md.
    """

    @property
    def short_name(self) -> str:
        """Return a stable CLI selector, conventionally lowercase without spaces."""
        ...

    @property
    def fbase(self) -> float:
        """Return the base font size in points before host profile initialization."""
        ...

    @property
    def fsizes(self) -> Sequence[float]:
        """Return numeric font sizes before the host expands them into named tuples.

        Do not pass an already initialized legacy profile where this sequence is expected.
        """
        ...

    @property
    def screen_size(self) -> tuple[int, int]:
        """Return usable width and height in pixels; this is profile data, not a device probe."""
        ...

    @property
    def dpi(self) -> float:
        """Return positive dots per inch for pixel-to-point calculations."""
        ...


class OutputProfile(InputProfile, Protocol):
    """Extend input profile data with output-device layout and format preferences.

    All properties are pre-initialization declarations, not hardware probes. The
    host must adapt extra_css_modules to its own CSS descriptor schema.

    Example:
        Run ``python -m liuxin_api_example.draft_walkthrough conversion-profiles``
        for a standalone demonstration; see docs/drafts/conversion.md.
    """

    @property
    def comic_screen_size(self) -> tuple[int, int]:
        """Return the width/height in pixels used when scaling comic pages."""
        ...

    @property
    def supports_mobi_indexing(self) -> bool:
        """Report whether the output target supports the relevant MOBI index feature."""
        ...

    @property
    def touchscreen(self) -> bool:
        """Report whether the profile targets touch-based interaction."""
        ...

    @property
    def touchscreen_news_css(self) -> str:
        """Return additional news CSS for touch-based output; the host owns parsing."""
        ...

    @property
    def extra_css_modules(self) -> Sequence[object]:
        """Return host-specific CSS module descriptors.

        Their concrete schema remains outside this draft; an empty sequence requests none.
        """
        ...

    @property
    def periodical_date_in_title(self) -> bool:
        """Report whether the periodical title should include its date."""
        ...

    @property
    def ratings_char(self) -> str:
        """Return the glyph used for filled rating units."""
        ...

    @property
    def empty_ratings_char(self) -> str:
        """Return the glyph used for empty rating units."""
        ...

    @property
    def unsupported_unicode_chars(self) -> Sequence[str]:
        """Return characters the conversion host should substitute or remove."""
        ...

    @property
    def mobi_ems_per_blockquote(self) -> float:
        """Return the target MOBI blockquote indentation in em units."""
        ...

    @property
    def epub_periodical_format(self) -> str | None:
        """Return the host-specific EPUB periodical format selector, or None."""
        ...


@dataclass(frozen=True, slots=True)
class InputConversionDeclaration:
    """Proposed immutable author data; options need a legacy recommendation adapter.

    Attributes:
        file_types selects inputs. is_image_collection, core_usage and for_viewer
        describe scheduling/use; output_encoding is the proposed output encoding.
        options contains immutable option descriptions, not legacy recommendations.

    Example:
        Run ``python -m liuxin_api_example.draft_walkthrough legacy-input-conversion``
        for a standalone demonstration; see docs/drafts/conversion.md.
    """

    file_types: frozenset[str]
    is_image_collection: bool = False
    core_usage: int = 1
    for_viewer: bool = False
    output_encoding: str = "utf-8"
    options: tuple[ConversionOption, ...] = ()


@dataclass(frozen=True, slots=True)
class OutputConversionDeclaration:
    """Describe a proposed output format and its passive options.

    Attributes:
        file_type is the target extension/format selector. options contains
        immutable descriptions requiring adaptation to the legacy host.

    Example:
        Run ``python -m liuxin_api_example.draft_walkthrough legacy-output-conversion``
        for a standalone demonstration; see docs/drafts/conversion.md.
    """

    file_type: str
    options: tuple[ConversionOption, ...] = ()
