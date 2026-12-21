"""
Conversion capabilities: importers, exporters, transforms and converters.

A conversion is a route through providers. An importer reads a source file
into an intermediate book, transforms change that book, and an exporter
writes it out in a target format. A converter does a whole conversion from
one file to another without an intermediate. There are two intermediates, the
OEB book and the HTML book, and each has its own importer, exporter and
transform class so that a provider's base class says exactly what it produces
or consumes.

One provider class may offer several of these capabilities. For that reason
every capability uses its own attribute and method names: a class that both
imports EPUB into OEB and exports OEB to EPUB declares ``oeb_source_formats``
and ``oeb_target_formats`` side by side, and the two never collide.

Nothing here runs a conversion. The classes are the contracts a runner will
call. The OEB and HTML book types are named for type checking only and are
not imported when this module is.
"""

from __future__ import annotations

__stability__ = "experimental"

import abc
from abc import abstractmethod
from pathlib import Path
from typing import TYPE_CHECKING, ClassVar, Self

from LiuXin_alpha_plugins.api.formats.base import (
    Provider,
    ProviderContext,
)
from LiuXin_alpha_plugins.api.formats.edges import (
    ConversionEdge,
)
from LiuXin_alpha_plugins.api.formats.stages import HTMLStage, OEBStage

if TYPE_CHECKING:
    from LiuXin_alpha_plugins.api.formats.html import HTMLBook


# Todo: Can some Providers be both Importer and Exporter? Such as Providers which transform html to pdf in one shot with no intermediary steps?
class Importer(Provider):
    """
    Group the providers that read a source file into an intermediate book.

    This class exists so that importers can be asked for as a family. A
    provider never subclasses it directly; it subclasses the class for the
    intermediate it produces, :class:`OEBImporter` or :class:`HTMLImporter`.

    Example:
        >>> issubclass(OEBImporter, Importer), issubclass(HTMLImporter, Importer)
        (True, True)
    """


class Exporter(Provider):
    """
    Group the providers that write an intermediate book out in a format.

    This class exists so that exporters can be asked for as a family. A
    provider never subclasses it directly; it subclasses the class for the
    intermediate it consumes, :class:`OEBExporter` or :class:`HTMLExporter`.

    Example:
        >>> issubclass(OEBExporter, Exporter), issubclass(HTMLExporter, Exporter)
        (True, True)
    """


class Transform(Provider):
    """
    Group the providers that change an intermediate book into itself.

    This class exists so that transforms can be asked for as a family. A
    provider never subclasses it directly; it subclasses the class for the
    intermediate it works on, :class:`OEBTransform` or :class:`HTMLTransform`.

    Example:
        >>> issubclass(OEBTransform, Transform), issubclass(HTMLTransform, Transform)
        (True, True)
    """


# Todo: Worth explaining - due to the calibre heritage - why this is it's own thing?
class OEBImporter[OEBBookT = object](Importer):
    """
    Read a source file into an OEB book.

    A subclass sets ``oeb_source_formats`` to the formats it can read and implements :meth:`import_oeb`.

    Example:
        >>> from LiuXin_alpha_plugins.formats.conversion import OEBImporterBase
        >>> class TextImporter(OEBImporterBase):
        ...     provider_id = "txt.oeb-importer.example"
        ...     version = "1"
        ...     licence = "GPL-3.0-only"
        ...     oeb_source_formats = frozenset({"txt"})
        ...     def import_oeb(self, source, source_format, context):
        ...         raise NotImplementedError
        >>> TextImporter.validate_declaration()
        >>> sorted(TextImporter.oeb_source_formats)
        ['txt']
    """

    oeb_source_formats: ClassVar[frozenset[str]]

    @abstractmethod
    def import_oeb(
        self: Self, source: Path, source_format: str, context: ProviderContext
    ) -> OEBBookT:
        """
        Read one source file and return it as an OEB book.

        Example:
            A runner calls this once per conversion::

                book = importer.import_oeb(Path("novel.txt"), "txt", context)


        :param source: The file to read. It must not be changed.
        :param source_format: Which of ``oeb_source_formats`` the file is in.
        :param context: Options, log, report and scratch folder for this call.
        :return: The book, with any files it needs under ``context.work_dir``.
        """


class HTMLImporter(Importer):
    """
    Read a source file into an HTML book.

    A subclass sets ``html_source_formats`` to the formats it can read and
    implements :meth:`import_html`.

    Example:
        >>> from LiuXin_alpha_plugins.formats.conversion import HTMLImporterBase
        >>> class PdfImporter(HTMLImporterBase):
        ...     provider_id = "pdf.html-importer.example"
        ...     version = "1"
        ...     licence = "GPL-3.0-only"
        ...     html_source_formats = frozenset({"pdf"})
        ...     def import_html(self, source, source_format, context):
        ...         raise NotImplementedError
        >>> PdfImporter.validate_declaration()
        >>> sorted(PdfImporter.html_source_formats)
        ['pdf']
    """

    html_source_formats: ClassVar[frozenset[str]]

    @abstractmethod
    def import_html(
        self: Self, source: Path, source_format: str, context: ProviderContext
    ) -> HTMLBook:
        """
        Read one source file and return it as an HTML book.

        Example:
            A runner calls this once per conversion::

                book = importer.import_html(Path("paper.pdf"), "pdf", context)


        :param source: The file to read. It must not be changed.
        :param source_format: Which of ``html_source_formats`` the file is in.
        :param context: Options, log, report and scratch folder for this call.
        :return: The book, whose root folder is under ``context.work_dir``.
        """


class OEBExporter[OEBBookT = object](Exporter):
    """
    Write an OEB book out in a target format.

    A subclass sets ``oeb_target_formats`` to the formats it can write and
    implements :meth:`export_oeb`. If the book must be shaped for this output
    first, the subclass names the transforms that do it in
    ``required_oeb_transforms``, by provider id and in the order to run, so
    that the runner applies them and the exporter does not call them itself.

    Example:
        >>> from LiuXin_alpha_plugins.formats.conversion import OEBExporterBase
        >>> class TextExporter(OEBExporterBase):
        ...     provider_id = "txt.oeb-exporter.example"
        ...     version = "1"
        ...     licence = "GPL-3.0-only"
        ...     oeb_target_formats = frozenset({"txt"})
        ...     def export_oeb(self, book, target, target_format, context):
        ...         raise NotImplementedError
        >>> TextExporter.validate_declaration()
        >>> TextExporter.required_oeb_transforms
        ()
    """

    oeb_target_formats: ClassVar[frozenset[str]]
    required_oeb_transforms: ClassVar[tuple[str, ...]] = ()

    @abstractmethod
    def export_oeb(
        self: Self,
        book: OEBBookT,
        target: Path,
        target_format: str,
        context: ProviderContext,
    ) -> None:
        """
        Write an OEB book to one target file.

        Example:
            A runner calls this once per conversion::

                exporter.export_oeb(book, Path("novel.txt"), "txt", context)


        :param book: The book to write, after every transform has run.
        :param target: Where to write. The exporter creates this file.
        :param target_format: Which of ``oeb_target_formats`` to write.
        :param context: Options, log, report and scratch folder for this call.
        :return: ``None``.
        """


# Todo: Okay, so we have HTML and OEB intermediary formats. This makes sense. Any others?
class HTMLExporter(Exporter):
    """
    Write an HTML book out in a target format.

    A subclass sets ``html_target_formats`` to the formats it can write and
    implements :meth:`export_html`. ``required_html_transforms`` names, by
    provider id and in the order to run, the transforms the runner must apply
    before this exporter is called.

    Example:
        >>> from LiuXin_alpha_plugins.formats.conversion import HTMLExporterBase
        >>> class PdfExporter(HTMLExporterBase):
        ...     provider_id = "pdf.html-exporter.example"
        ...     version = "1"
        ...     licence = "GPL-3.0-only"
        ...     html_target_formats = frozenset({"pdf"})
        ...     def export_html(self, book, target, target_format, context):
        ...         raise NotImplementedError
        >>> PdfExporter.validate_declaration()
        >>> PdfExporter.required_html_transforms
        ()
    """

    html_target_formats: ClassVar[frozenset[str]]
    required_html_transforms: ClassVar[tuple[str, ...]] = ()

    @abstractmethod
    def export_html(
        self: Self,
        book: HTMLBook,
        target: Path,
        target_format: str,
        context: ProviderContext,
    ) -> None:
        """
        Write an HTML book to one target file.

        Example:
            A runner calls this once per conversion::

                exporter.export_html(book, Path("paper.pdf"), "pdf", context)


        :param book: The book to write. Its folder must not be changed.
        :param target: Where to write. The exporter creates this file.
        :param target_format: Which of ``html_target_formats`` to write.
        :param context: Options, log, report and scratch folder for this call.
        :return: ``None``.
        """


class OEBTransform[OEBBookT = object](Transform):
    """
    Change an OEB book.

    A subclass sets ``oeb_stage`` to the stage it runs in and implements
    :meth:`transform_oeb`. Stages run in the order :class:`OEBStage` defines
    them; within a stage, the transform with the higher ``priority`` runs
    first.

    Example:
        >>> from LiuXin_alpha_plugins.formats.conversion import OEBTransformBase
        >>> class Tidy(OEBTransformBase):
        ...     provider_id = "oeb.tidy.example"
        ...     version = "1"
        ...     licence = "GPL-3.0-only"
        ...     oeb_stage = OEBStage.NORMALISE
        ...     def transform_oeb(self, book, context):
        ...         return book
        >>> Tidy.validate_declaration()
        >>> Tidy().applies_to_oeb(object(), object())
        True
    """

    oeb_stage: ClassVar[OEBStage]

    @abc.abstractmethod
    def applies_to_oeb(self: Self, book: OEBBookT, context: ProviderContext) -> bool:
        """
        Decide whether this transform has anything to do for this call.

        A transform that depends on an option, or that only matters for some books,
        returns False when it is not needed. The runner then skips it and records that.
        ``OEBTransformBase`` always returns True.

        Example:
            A runner asks before calling the transform::

                if transform.applies_to_oeb(book, context):
                    book = transform.transform_oeb(book, context)


        :param book: The book as it stands when this transform's turn comes.
        :param context: Options, log, report and scratch folder for this call.
        :return: True if :meth:`transform_oeb` should be called.
        """
        ...

    @abstractmethod
    def transform_oeb(self: Self, book: OEBBookT, context: ProviderContext) -> OEBBookT:
        """
        Change an OEB book and return the book to carry on with.

        The transform may alter the book it is given and return it, or build
        and return another. The caller uses only what is returned.

        Example:
            A runner threads the book through each transform in turn::

                book = transform.transform_oeb(book, context)


        :param book: The book as it stands when this transform's turn comes.
        :param context: Options, log, report and scratch folder for this call.
        :return: The book to pass to the next step.
        """


class HTMLTransform(Transform):
    """
    Change an HTML book.

    A subclass sets ``html_stage`` to the stage it runs in and implements
    :meth:`transform_html`. Stages run in the order :class:`HTMLStage` defines
    them; within a stage, the transform with the higher ``priority`` runs
    first.

    Example:
        >>> from LiuXin_alpha_plugins.formats.conversion import HTMLTransformBase
        >>> class Reencode(HTMLTransformBase):
        ...     provider_id = "html.reencode.example"
        ...     version = "1"
        ...     licence = "GPL-3.0-only"
        ...     html_stage = HTMLStage.NORMALISE
        ...     def transform_html(self, book, context):
        ...         return book
        >>> Reencode.validate_declaration()
        >>> Reencode().applies_to_html(object(), object())
        True
    """

    html_stage: ClassVar[HTMLStage]

    @abc.abstractmethod
    def applies_to_html(self: Self, book: HTMLBook, context: ProviderContext) -> bool:
        """
        Decide whether this transform has anything to do for this call.

        A transform that depends on an option, or that only matters for some books,
        returns False when it is not needed. The runner then skips it and records that.
        ``HTMLTransformBase`` always returns True.

        Example:
            A runner asks before calling the transform::

                if transform.applies_to_html(book, context):
                    book = transform.transform_html(book, context)


        :param book: The book as it stands when this transform's turn comes.
        :param context: Options, log, report and scratch folder for this call.
        :return: True if :meth:`transform_html` should be called.
        """
        ...

    @abstractmethod
    def transform_html(
        self: Self, book: HTMLBook, context: ProviderContext
    ) -> HTMLBook:
        """
        Produce a changed HTML book without touching the one given.

        An HTML book describes a folder and never changes it. A transform that
        alters anything writes a new folder under ``context.work_dir`` and
        returns a book that describes it. A transform with nothing to change
        returns the book it was given.

        Example:
            A runner threads the book through each transform in turn::

                book = transform.transform_html(book, context)


        :param book: The book as it stands when this transform's turn comes.
        :param context: Options, log, report and scratch folder for this call.
        :return: The book to pass to the next step.
        """


class Converter(Provider):
    """
    Convert a file in one format straight to a file in another.

    A subclass sets ``conversions`` to the exact ``(source, target)`` format
    pairs it handles and implements :meth:`convert`. Pairs are listed one by
    one because a converter rarely handles every combination of the formats
    it knows: a compressor may turn PDF into PDF and EPUB into EPUB without
    turning either into the other. A pair whose two formats are the same is
    allowed, and is how a same-format route such as compression is declared.

    A converter that drives a program outside Python names it in
    ``external_tool``. ``lossless`` says whether the result keeps everything
    the source held; leave it ``None`` when that is not known.

    Example:
        >>> from LiuXin_alpha_plugins.formats.conversion import ConverterBase
        >>> class Compress(ConverterBase):
        ...     provider_id = "pdf.compress.example"
        ...     version = "1"
        ...     licence = "GPL-3.0-only"
        ...     conversions = frozenset({("pdf", "pdf")})
        ...     lossless = True
        ...     def convert(self, source, source_format, target, target_format, context):
        ...         raise NotImplementedError
        >>> Compress.validate_declaration()
        >>> [(edge.name, edge.kind.value) for edge in Compress.edges()]
        [('pdf.compress.example:pdf->pdf', 'direct')]
    """

    conversions: ClassVar[frozenset[tuple[str, str]]]
    external_tool: ClassVar[str | None] = None
    lossless: ClassVar[bool | None] = None

    @classmethod
    @abc.abstractmethod
    def edges(cls: type[Self]) -> tuple[ConversionEdge, ...]:
        """
        Describe each conversion this converter offers as a conversion edge.

        The edges are in the form the existing edge registry stores, so a
        converter can be listed beside the routes that go through OEB. Each is
        named after the provider and the pair, and is an external edge when
        ``external_tool`` is set and a direct edge otherwise. Edge priority is
        left at the default for its kind: an edge says that a step exists,
        and choosing between the providers able to perform it is done by
        provider priority.

        Example:
            >>> from LiuXin_alpha_plugins.formats.conversion import ConverterBase
            >>> class Tool(ConverterBase):
            ...     provider_id = "pdf.pdftohtml.example"
            ...     version = "1"
            ...     licence = "GPL-3.0-only"
            ...     conversions = frozenset({("pdf", "html")})
            ...     external_tool = "pdftohtml"
            ...     def convert(self, source, source_format, target, target_format, context):
            ...         raise NotImplementedError
            >>> edge, = Tool.edges()
            >>> edge.kind.value, edge.external_tool, edge.source_format
            ('external', 'pdftohtml', 'pdf')


        :return: One edge per declared pair, ordered by source then target.
        :raises ProviderDefinitionError: If the declaration is malformed.
        """
        ...

    @abstractmethod
    def convert(
        self: Self,
        source: Path,
        source_format: str,
        target: Path,
        target_format: str,
        context: ProviderContext,
    ) -> None:
        """
        Convert one source file into one target file.

        Example:
            A runner calls this once for a step of a route::

                converter.convert(
                    Path("in.pdf"), "pdf", Path("out.pdf"), "pdf", context
                )


        :param source: The file to read. It must not be changed.
        :param source_format: The format of ``source``.
        :param target: Where to write. The converter creates this file, and
            it is never the same path as ``source``.
        :param target_format: The format to write; with ``source_format`` it
            is one of ``conversions``.
        :param context: Options, log, report and scratch folder for this call.
        :return: ``None``.
        """
