"""
Default behaviour for conversion providers.
"""

from __future__ import annotations

__stability__ = "experimental"

from typing import TYPE_CHECKING, Self, cast

from LiuXin_alpha_plugins.api.formats.base import (
    PROVIDER_ID_PATTERN,
    Provider,
    ProviderContext,
    ProviderDefinitionError,
)
from LiuXin_alpha_plugins.api.formats.conversion import (
    Converter,
    HTMLExporter,
    HTMLImporter,
    HTMLTransform,
    OEBExporter,
    OEBImporter,
    OEBTransform,
)
from LiuXin_alpha_plugins.api.formats.edges import ConversionEdge
from LiuXin_alpha_plugins.api.formats.stages import HTMLStage, OEBStage
from LiuXin_alpha_plugins.formats.base import (
    ProviderBase,
    declared,
    declared_formats,
    is_format_name,
)
from LiuXin_alpha_plugins.formats.edges import direct_edge, external_tool_edge

if TYPE_CHECKING:
    from LiuXin_alpha_plugins.api.formats.html import HTMLBook


def declared_provider_ids(provider: type[Provider], name: str) -> tuple[str, ...]:
    """
    Read a record attribute that must be a tuple of provider ids.

    Example:
        >>> class Demo(ProviderBase):
        ...     required_oeb_transforms = ("oeb.split.builtin",)
        >>> declared_provider_ids(Demo, "required_oeb_transforms")
        ('oeb.split.builtin',)


    :param provider: The provider class being checked.
    :param name: The attribute to read.
    :return: The declared ids, in the order given.
    :raises ProviderDefinitionError: If it is unset, not a tuple, or holds
        something that is not a provider id.
    """
    value = declared(provider, name)
    if isinstance(value, tuple):
        items = cast("tuple[object, ...]", value)
        ids = tuple(
            item
            for item in items
            if isinstance(item, str) and PROVIDER_ID_PATTERN.fullmatch(item)
        )
        if len(ids) == len(items):
            return ids
    raise ProviderDefinitionError(
        f"{provider.__name__}.{name} must be a tuple of provider ids, got {value!r}"
    )


def declared_conversions(provider: type[Provider]) -> frozenset[tuple[str, str]]:
    """
    Read the ``conversions`` a converter class declares.

    Example:
        >>> class Demo(ProviderBase):
        ...     conversions = frozenset({("pdf", "html"), ("pdf", "pdf")})
        >>> sorted(declared_conversions(Demo))
        [('pdf', 'html'), ('pdf', 'pdf')]


    :param provider: The provider class being checked.
    :return: The declared ``(source, target)`` pairs.
    :raises ProviderDefinitionError: If it is unset, not a frozen set, empty,
        or holds something that is not a pair of format names.
    """
    value = declared(provider, "conversions")
    if not isinstance(value, frozenset) or not value:
        raise ProviderDefinitionError(
            f"{provider.__name__}.conversions must be a non-empty frozenset of "
            f"(source, target) pairs, got {value!r}"
        )
    pairs: set[tuple[str, str]] = set()
    for item in cast("frozenset[object]", value):
        pair = _format_pair(item)
        if pair is None:
            raise ProviderDefinitionError(
                f"{provider.__name__}.conversions must hold (source, target) "
                f"pairs of lower-case format names, got {item!r}"
            )
        pairs.add(pair)
    return frozenset(pairs)


def _format_pair(value: object) -> tuple[str, str] | None:
    """
    Read a value as a pair of format names, if it is one.

    Example:
        >>> _format_pair(("pdf", "html")), _format_pair(("pdf",)), _format_pair("ab")
        (('pdf', 'html'), None, None)


    :param value: The candidate, of any type.
    :return: The pair, or ``None`` if the value is not two format names.
    """
    if not isinstance(value, tuple):
        return None
    items = cast("tuple[object, ...]", value)
    if len(items) != 2:
        return None
    source, target = items
    if not isinstance(source, str) or not isinstance(target, str):
        return None
    if not is_format_name(source) or not is_format_name(target):
        return None
    return source, target


class OEBImporterBase[OEBBookT = object](OEBImporter[OEBBookT], ProviderBase):
    """
    Implement ``OEBImporter``'s declaration checks; subclasses implement the conversion.
    """

    @classmethod
    def validate_declaration(cls: type[Self]) -> None:
        """
        Check the shared record and the formats this importer reads.

        Example:
            >>> class Bad(OEBImporterBase):
            ...     provider_id = "bad.example"
            ...     version = "1"
            ...     licence = "GPL-3.0-only"
            ...     oeb_source_formats = frozenset({".EPUB"})
            >>> try:
            ...     Bad.validate_declaration()
            ... except ProviderDefinitionError as error:
            ...     print(error)
            Bad.oeb_source_formats must hold lower-case format names with no leading dot, got '.EPUB'


        :return: ``None`` when the declaration is well formed.
        :raises ProviderDefinitionError: If an attribute is missing or malformed.
        """
        super().validate_declaration()
        declared_formats(cls, "oeb_source_formats")


class HTMLImporterBase(HTMLImporter, ProviderBase):
    """
    Implement ``HTMLImporter``'s declaration checks; subclasses implement the conversion.
    """

    @classmethod
    def validate_declaration(cls: type[Self]) -> None:
        """
        Check the shared record and the formats this importer reads.

        Example:
            >>> class Bad(HTMLImporterBase):
            ...     provider_id = "bad.example"
            ...     version = "1"
            ...     licence = "GPL-3.0-only"
            >>> try:
            ...     Bad.validate_declaration()
            ... except ProviderDefinitionError as error:
            ...     print(error)
            Bad.html_source_formats must be set


        :return: ``None`` when the declaration is well formed.
        :raises ProviderDefinitionError: If an attribute is missing or malformed.
        """
        super().validate_declaration()
        declared_formats(cls, "html_source_formats")


class OEBExporterBase[OEBBookT = object](OEBExporter[OEBBookT], ProviderBase):
    """
    Implement ``OEBExporter``'s declaration checks; subclasses implement the conversion.
    """

    @classmethod
    def validate_declaration(cls: type[Self]) -> None:
        """
        Check the shared record, the target formats and the required transforms.

        Example:
            >>> class Bad(OEBExporterBase):
            ...     provider_id = "bad.example"
            ...     version = "1"
            ...     licence = "GPL-3.0-only"
            ...     oeb_target_formats = frozenset({"txt"})
            ...     required_oeb_transforms = ("Split Pages",)
            >>> try:
            ...     Bad.validate_declaration()
            ... except ProviderDefinitionError as error:
            ...     print(error)
            Bad.required_oeb_transforms must be a tuple of provider ids, got ('Split Pages',)


        :return: ``None`` when the declaration is well formed.
        :raises ProviderDefinitionError: If an attribute is missing or malformed.
        """
        super().validate_declaration()
        declared_formats(cls, "oeb_target_formats")
        declared_provider_ids(cls, "required_oeb_transforms")


class HTMLExporterBase(HTMLExporter, ProviderBase):
    """
    Implement ``HTMLExporter``'s declaration checks; subclasses implement the conversion.
    """

    @classmethod
    def validate_declaration(cls: type[Self]) -> None:
        """
        Check the shared record, the target formats and the required transforms.

        Example:
            >>> class Bad(HTMLExporterBase):
            ...     provider_id = "bad.example"
            ...     version = "1"
            ...     licence = "GPL-3.0-only"
            ...     html_target_formats = frozenset()
            >>> try:
            ...     Bad.validate_declaration()
            ... except ProviderDefinitionError as error:
            ...     print(error)
            Bad.html_target_formats must be a non-empty frozenset of format names, got frozenset()


        :return: ``None`` when the declaration is well formed.
        :raises ProviderDefinitionError: If an attribute is missing or malformed.
        """
        super().validate_declaration()
        declared_formats(cls, "html_target_formats")
        declared_provider_ids(cls, "required_html_transforms")


class OEBTransformBase[OEBBookT = object](OEBTransform[OEBBookT], ProviderBase):
    """
    Implement ``OEBTransform``'s declaration checks; subclasses implement the conversion.
    """

    @classmethod
    def validate_declaration(cls: type[Self]) -> None:
        """
        Check the shared record and the stage this transform runs in.

        Example:
            >>> class Bad(OEBTransformBase):
            ...     provider_id = "bad.example"
            ...     version = "1"
            ...     licence = "GPL-3.0-only"
            ...     oeb_stage = "structure"
            >>> try:
            ...     Bad.validate_declaration()
            ... except ProviderDefinitionError as error:
            ...     print(error)
            Bad.oeb_stage must be a member of OEBStage, got 'structure'


        :return: ``None`` when the declaration is well formed.
        :raises ProviderDefinitionError: If an attribute is missing or malformed.
        """
        super().validate_declaration()
        stage = declared(cls, "oeb_stage")
        if not isinstance(stage, OEBStage):
            raise ProviderDefinitionError(
                f"{cls.__name__}.oeb_stage must be a member of OEBStage, got {stage!r}"
            )

    def applies_to_oeb(self: Self, book: OEBBookT, context: ProviderContext) -> bool:
        """
        Decide whether this transform has anything to do for this call.

        The default says yes. A transform that an option switches on, or that
        only matters for some books, overrides this so that the runner can
        skip it and record that it was skipped.

        Example:
            A runner asks before calling the transform::

                if transform.applies_to_oeb(book, context):
                    book = transform.transform_oeb(book, context)


        :param book: The book as it stands when this transform's turn comes.
        :param context: Options, log, report and scratch folder for this call.
        :return: ``True`` if :meth:`transform_oeb` should be called.
        """
        return True


class HTMLTransformBase(HTMLTransform, ProviderBase):
    """
    Implement ``HTMLTransform``'s declaration checks; subclasses implement the conversion.
    """

    @classmethod
    def validate_declaration(cls: type[Self]) -> None:
        """
        Check the shared record and the stage this transform runs in.

        Example:
            >>> class Bad(HTMLTransformBase):
            ...     provider_id = "bad.example"
            ...     version = "1"
            ...     licence = "GPL-3.0-only"
            ...     html_stage = OEBStage.NORMALISE
            >>> try:
            ...     Bad.validate_declaration()
            ... except ProviderDefinitionError as error:
            ...     print(error)
            Bad.html_stage must be a member of HTMLStage, got <OEBStage.NORMALISE: 'normalise'>


        :return: ``None`` when the declaration is well formed.
        :raises ProviderDefinitionError: If an attribute is missing or malformed.
        """
        super().validate_declaration()
        stage = declared(cls, "html_stage")
        if not isinstance(stage, HTMLStage):
            raise ProviderDefinitionError(
                f"{cls.__name__}.html_stage must be a member of HTMLStage, "
                f"got {stage!r}"
            )

    def applies_to_html(self: Self, book: HTMLBook, context: ProviderContext) -> bool:
        """
        Decide whether this transform has anything to do for this call.

        The default says yes. A transform that an option switches on, or that
        only matters for some books, overrides this so that the runner can
        skip it and record that it was skipped.

        Example:
            A runner asks before calling the transform::

                if transform.applies_to_html(book, context):
                    book = transform.transform_html(book, context)


        :param book: The book as it stands when this transform's turn comes.
        :param context: Options, log, report and scratch folder for this call.
        :return: ``True`` if :meth:`transform_html` should be called.
        """
        return True


class ConverterBase(Converter, ProviderBase):
    """
    Implement ``Converter``'s declaration checks; subclasses implement the conversion.
    """

    @classmethod
    def validate_declaration(cls: type[Self]) -> None:
        """
        Check the shared record and the conversions this converter offers.

        Example:
            >>> class Bad(ConverterBase):
            ...     provider_id = "bad.example"
            ...     version = "1"
            ...     licence = "GPL-3.0-only"
            ...     conversions = frozenset({("pdf", "HTML")})
            >>> try:
            ...     Bad.validate_declaration()
            ... except ProviderDefinitionError as error:
            ...     print(error)
            Bad.conversions must hold (source, target) pairs of lower-case format names, got ('pdf', 'HTML')


        :return: ``None`` when the declaration is well formed.
        :raises ProviderDefinitionError: If an attribute is missing or malformed.
        """
        super().validate_declaration()
        declared_conversions(cls)
        tool = declared(cls, "external_tool")
        if tool is not None and not (isinstance(tool, str) and tool.strip()):
            raise ProviderDefinitionError(
                f"{cls.__name__}.external_tool must be None or a non-empty "
                f"string, got {tool!r}"
            )
        lossless = declared(cls, "lossless")
        if lossless is not None and not isinstance(lossless, bool):
            raise ProviderDefinitionError(
                f"{cls.__name__}.lossless must be None, True or False, got {lossless!r}"
            )

    @classmethod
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
        cls.validate_declaration()
        provider_id = cls.provider_id
        found: list[ConversionEdge] = []
        for source, target in sorted(cls.conversions):
            name = f"{provider_id}:{source}->{target}"
            if cls.external_tool is None:
                found.append(
                    direct_edge(source, target, name=name, lossless=cls.lossless)
                )
            else:
                found.append(
                    external_tool_edge(
                        source,
                        target,
                        external_tool=cls.external_tool,
                        name=name,
                        lossless=cls.lossless,
                    )
                )
        return tuple(found)


__all__ = [
    "ConverterBase",
    "HTMLExporterBase",
    "HTMLImporterBase",
    "HTMLTransformBase",
    "OEBExporterBase",
    "OEBImporterBase",
    "OEBTransformBase",
    "declared_conversions",
    "declared_provider_ids",
]
