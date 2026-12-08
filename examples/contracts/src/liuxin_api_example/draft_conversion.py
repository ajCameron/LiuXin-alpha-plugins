"""Tiny UTF-8 conversion, configuration and profile examples; no OEB implementation."""

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from io import BytesIO
from pathlib import Path
from typing import BinaryIO

from LiuXin_alpha_plugins.api.drafts.conversion import (
    ConversionConfiguration,
    ConversionOption,
    InputConversion,
    InputConversionDeclaration,
    InputProfile,
    OutputConversion,
    OutputConversionDeclaration,
    OutputProfile,
)
from LiuXin_alpha_plugins.api.drafts.metadata_sources import SourceLog


@dataclass
class Book:
    """An example intermediate model; real integrations specialize with their host book."""

    text: str
    target: str = ""


@dataclass(frozen=True)
class Options:
    uppercase: bool = False


class TextInput:
    """Borrow a stream, decode UTF-8, and leave ownership with the caller."""

    def convert(
        self,
        stream: BinaryIO,
        options: Options,
        file_ext: str,
        log: SourceLog,
        accelerators: Mapping[str, object],
    ) -> Book:
        if file_ext != "txt":
            raise ValueError(file_ext)
        log.debug("Reading text")
        return Book(stream.read().decode("utf-8"))

    def postprocess_book(self, oeb: Book, opts: Options, log: SourceLog) -> None:
        oeb.text = oeb.text.strip()

    def specialize(
        self, oeb: Book, opts: Options, log: SourceLog, output_fmt: str
    ) -> None:
        oeb.target = output_fmt

    def get_images(self) -> Sequence[Path]:
        return ()


class TextOutput:
    """Write a toy book, closing only handles opened for path outputs."""

    @property
    def is_periodical(self) -> bool:
        return False

    def convert(
        self,
        oeb_book: Book,
        output: BinaryIO | str | Path,
        input_plugin: TextInput,
        opts: Options,
        log: SourceLog,
    ) -> None:
        text = oeb_book.text.upper() if opts.uppercase else oeb_book.text
        data = text.encode("utf-8")
        if isinstance(output, (str, Path)):
            Path(output).write_bytes(data)
        else:
            output.write(data)

    def specialize_css_for_output(
        self,
        log: SourceLog,
        opts: Options,
        item: dict[str, str],
        stylizer: dict[str, str],
    ) -> None:
        item.update(stylizer)


class Configuration:
    """Dictionary configuration page with injected option lookup callbacks."""

    def gui_configuration_widget(
        self,
        parent: object,
        get_option_by_name: Callable[[str], ConversionOption],
        get_option_help: Callable[[str], str],
        db: object,
        book_id: int | None = None,
    ) -> dict[str, object]:
        option = get_option_by_name("uppercase")
        return {
            "parent": parent,
            "book_id": book_id,
            "value": option.recommended_value,
            "help": get_option_help(option.name),
        }


@dataclass(frozen=True)
class Profile:
    """Pre-initialization data only; no mutable legacy font-size expansion."""

    short_name: str = "example"
    fbase: float = 12.0
    fsizes: Sequence[float] = (5.0, 7.0, 9.0, 12.0, 13.5, 17.0, 20.0, 22.0, 24.0)
    screen_size: tuple[int, int] = (800, 600)
    dpi: float = 100.0
    comic_screen_size: tuple[int, int] = (760, 560)
    supports_mobi_indexing: bool = False
    touchscreen: bool = False
    touchscreen_news_css: str = ""
    extra_css_modules: Sequence[object] = field(default_factory=tuple)
    periodical_date_in_title: bool = True
    ratings_char: str = "*"
    empty_ratings_char: str = " "
    unsupported_unicode_chars: Sequence[str] = ()
    mobi_ems_per_blockquote: float = 1.0
    epub_periodical_format: str | None = None


def implementations() -> tuple[
    InputConversion[Book, Options, object, Path],
    OutputConversion[Book, TextInput, Options, dict[str, str], dict[str, str]],
    ConversionConfiguration[object, dict[str, object], object, ConversionOption],
    InputProfile,
    OutputProfile,
]:
    """Check structural conformance of every conversion/profile hook."""
    return TextInput(), TextOutput(), Configuration(), Profile(), Profile()


def conversion_demo(root: Path, log: SourceLog) -> None:
    """Exercise input/output hooks, stream ownership, options and CSS customization."""
    reader, writer, configuration, *_ = implementations()
    input_info = InputConversionDeclaration(frozenset({"txt"}))
    option = ConversionOption("uppercase", "Capitalize text", False)
    output_info = OutputConversionDeclaration("txt", (option,))
    options = Options(uppercase=True)
    with BytesIO(b"  Hello reader  ") as source:
        book = reader.convert(source, options, "txt", log, {})
        assert isinstance(book, Book) and not source.closed
        reader.postprocess_book(book, options, log)
        reader.specialize(book, options, log, output_info.file_type)
    assert not reader.get_images() and "txt" in input_info.file_types
    output = root / "converted.txt"
    writer.convert(book, output, TextInput(), options, log)
    assert output.read_text(encoding="utf-8") == "HELLO READER"
    with BytesIO() as target:
        writer.convert(book, target, TextInput(), options, log)
        assert not target.closed and target.getvalue() == b"HELLO READER"
    item: dict[str, str] = {}
    writer.specialize_css_for_output(log, options, item, {"color": "black"})
    assert item == {"color": "black"} and not writer.is_periodical
    page = configuration.gui_configuration_widget(
        object(), lambda name: option, lambda name: option.help, object(), 1
    )
    assert page["value"] is False


def profile_demo() -> None:
    """Consume input/output profile declarations before any host initialization."""
    *_, source, target = implementations()
    assert source.screen_size[0] * 72 / source.dpi == 576.0
    assert target.comic_screen_size == (760, 560)
    assert len(source.fsizes) == 9 and not target.extra_css_modules
