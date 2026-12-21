"""
Collect conversion edges and build them with normalized names.

:class:`ConversionEdgeRegistry` answers "how can I get from this format to that one?" in
a single step. It does not chain edges into longer paths. The ``*_edge`` functions
build :class:`ConversionEdge` records with normalized formats, a default priority and a
conventional name.
"""

from __future__ import annotations

__stability__ = "experimental"

import typing as _typing
from collections.abc import Iterable
from dataclasses import dataclass, field

from LiuXin_alpha_plugins.api.formats.edges import (
    ConversionEdge,
    ConversionEdgeKind,
)
from LiuXin_alpha_plugins.formats.base import normalize_format_name

# Todo: We need a way to precheck that we have the right tool installed - a external tool startup called once


# Todo: This should be a singleton?
@dataclass(slots=True)
class ConversionEdgeRegistry:
    """
    Hold conversion edges in preference order.

    Edges stay sorted by priority, then by name, so the first match is the preferred
    one. The registry does not remove duplicates and does not check that an edge's
    plugin or external tool is installed.

    Example:
        >>> registry = ConversionEdgeRegistry()
        >>> registry.extend(
        ...     [legacy_oeb_edge("txt", "epub"), direct_edge("txt", "epub")]
        ... )
        >>> [edge.name for edge in registry.edges]
        ['direct:txt->epub', 'legacy-oeb:txt->epub']


    :ivar edges: The registered edges. A list passed to the constructor is kept as given
        and is sorted only when the next edge is registered.
    """

    edges: list[ConversionEdge] = field(default_factory=list)

    def register(self: _typing.Self, edge: ConversionEdge) -> ConversionEdge:
        """
        Add one edge and put the registry back into preference order.


        :param edge: Edge to add. An equal edge that is already present is kept as well.
        :return: The same edge, so a call can be nested in another expression.
        """
        self.edges.append(edge)
        self.edges.sort(key=lambda item: (item.priority, item.name))
        return edge

    def extend(self: _typing.Self, edges: Iterable[ConversionEdge]) -> None:
        """
        Add all edges in an iterable to the registry - extending it with them.


        :param edges: Edges to register, in any order.
        :return: None.
        """
        for edge in edges:
            self.register(edge)

    def edges_for(
        self: _typing.Self,
        *,
        source_format: str | None = None,
        target_format: str | None = None,
        kind: ConversionEdgeKind | str | None = None,
    ) -> list[ConversionEdge]:
        """
        List the edges that match every filter given.

        An omitted filter matches everything, so calling this without arguments returns
        all edges.

        Example:
            >>> registry = build_legacy_oeb_edges(["txt", "epub"], ["mobi"])
            >>> matches = registry.edges_for(target_format=".MOBI")
            >>> [edge.source_format for edge in matches]
            ['epub', 'txt']


        :param source_format: src format - this format will be converted. None matches
            any source.
        :param target_format: dst format - this format will be converted to. None
            matches any target.
        :param kind: Route to allow, as a :class:`ConversionEdgeKind` or its string
            value, or None for any route.
        :return: A new list of matching edges, preferred first.
        :raises ValueError: If ``kind`` is a string that names no edge kind.
        """
        source = (
            normalize_format_name(source_format) if source_format is not None else None
        )
        target = (
            normalize_format_name(target_format) if target_format is not None else None
        )
        edge_kind = ConversionEdgeKind(kind) if kind is not None else None
        return [
            edge
            for edge in self.edges
            if (source is None or edge.source_format == source)
            and (target is None or edge.target_format == target)
            and (edge_kind is None or edge.kind == edge_kind)
        ]

    def preferred_edge(
        self: _typing.Self, source_format: str, target_format: str
    ) -> ConversionEdge | None:
        """
        Get the preferred edge for conversion from the source format to the target format.


        :param source_format: Format to convert from.
        :param target_format: Format to convert to.
        :return: The matching edge with the lowest priority number, or None if no single
            edge joins the two formats.
        """
        matches = self.edges_for(
            source_format=source_format, target_format=target_format
        )
        return matches[0] if matches else None

    def to_mapping(self: _typing.Self) -> dict[str, object]:
        """
        Return the registry as a dictionary of JSON-compatible values.


        :return: A dictionary whose ``"edges"`` entry lists every edge's mapping,
            preferred first.
        """
        return {"edges": [edge.to_mapping() for edge in self.edges]}


def plugin_name(plugin: object | None) -> str | None:
    """
    Read a plugin's ``name``, tolerating a missing plugin.


    :param plugin: Plugin class or instance, or None.
    :return: Its ``name`` attribute, or None when there is no plugin or no such
        attribute.
    """
    return getattr(plugin, "name", None)


# Todo: Should this be here? This feels like a testing problem...
def legacy_oeb_edge(
    source_format: str,
    target_format: str,
    *,
    input_plugin: object | None = None,
    output_plugin: object | None = None,
    priority: int = 100,
) -> ConversionEdge:
    """
    Build an edge for the calibre-style route through an OEB book.

    The source is read by an input plugin, transformed as OEB and written by an output
    plugin. Such edges default to a higher priority number than direct or external ones,
    so they are the fallback.


    :param source_format: Format the input plugin reads.
    :param target_format: Format the output plugin writes.
    :param input_plugin: Plugin that reads the source. Only its name is recorded.
    :param output_plugin: Plugin that writes the target. Only its name is recorded.
    :param priority: Preference among matching edges; lower is preferred.
    :return: An ``OEB`` edge named ``legacy-oeb:<source>-><target>``.
    """
    source = normalize_format_name(source_format)
    target = normalize_format_name(target_format)
    return ConversionEdge(
        source_format=source,
        target_format=target,
        kind=ConversionEdgeKind.OEB,
        name="legacy-oeb:%s->%s" % (source, target),
        priority=priority,
        intermediate_format="oeb",
        input_plugin_name=plugin_name(input_plugin),
        output_plugin_name=plugin_name(output_plugin),
        lossless=None,
        notes=("Legacy input plugin -> OEB transforms -> output plugin path.",),
    )


def direct_edge(
    source_format: str,
    target_format: str,
    *,
    name: str | None = None,
    priority: int = 50,
    lossless: bool | None = None,
    notes: Iterable[str] = (),
) -> ConversionEdge:
    """
    Build an edge for code that converts source to target without an OEB book.

    Example:
        >>> direct_edge(".TXT", "EPUB").name
        'direct:txt->epub'


    :param source_format: Format to convert from.
    :param target_format: Format to convert to.
    :param name: Label for the edge; defaults to ``direct:<source>-><target>``.
    :param priority: Preference among matching edges; lower is preferred.
    :param lossless: Whether content survives intact, or None if unknown.
    :param notes: Remarks to keep with the edge.
    :return: A ``DIRECT`` edge.
    """
    source = normalize_format_name(source_format)
    target = normalize_format_name(target_format)
    return ConversionEdge(
        source_format=source,
        target_format=target,
        kind=ConversionEdgeKind.DIRECT,
        name=name or "direct:%s->%s" % (source, target),
        priority=priority,
        lossless=lossless,
        notes=tuple(notes),
    )


def external_tool_edge(
    source_format: str,
    target_format: str,
    *,
    external_tool: str,
    external_tool_version: str | None = None,
    name: str | None = None,
    priority: int = 75,
    lossless: bool | None = None,
    notes: Iterable[str] = (),
) -> ConversionEdge:
    """
    Build an edge for a conversion done by a separate program.

    This records the tool's name only. It does not look for the program or run it.

    Example:
        >>> external_tool_edge("djvu", "pdf", external_tool="ddjvu").name
        'external:ddjvu:djvu->pdf'


    :param source_format: Format to convert from.
    :param target_format: Format to convert to.
    :param external_tool: Name of the program that performs the conversion.
    :param external_tool_version: Version of that program, when known.
    :param name: Label for the edge; defaults to ``external:<tool>:<source>-><target>``.
    :param priority: Preference among matching edges; lower is preferred.
    :param lossless: Whether content survives intact, or None if unknown.
    :param notes: Remarks to keep with the edge.
    :return: An ``EXTERNAL`` edge.
    """
    source = normalize_format_name(source_format)
    target = normalize_format_name(target_format)
    return ConversionEdge(
        source_format=source,
        target_format=target,
        kind=ConversionEdgeKind.EXTERNAL,
        name=name or "external:%s:%s->%s" % (external_tool, source, target),
        priority=priority,
        external_tool=external_tool,
        external_tool_version=external_tool_version,
        lossless=lossless,
        notes=tuple(notes),
    )


def build_legacy_oeb_edges(
    input_formats: Iterable[str],
    output_formats: Iterable[str],
) -> ConversionEdgeRegistry:
    """
    Build a registry joining every input format to every output format through OEB.

    In calibre's design any input plugin can feed any output plugin, so the edges are
    the full product of the two lists. Same-format pairs such as EPUB to EPUB are
    included.


    :param input_formats: Formats that have an input plugin; duplicates are ignored.
    :param output_formats: Formats that have an output plugin; duplicates are ignored.
    :return: A new registry. Its edges do not record plugin names.
    """
    registry = ConversionEdgeRegistry()
    for source in sorted(
        {normalize_format_name(format_name) for format_name in input_formats}
    ):
        for target in sorted(
            {normalize_format_name(format_name) for format_name in output_formats}
        ):
            registry.register(legacy_oeb_edge(source, target))
    return registry


__all__ = [
    "ConversionEdgeRegistry",
    "build_legacy_oeb_edges",
    "direct_edge",
    "external_tool_edge",
    "legacy_oeb_edge",
    "plugin_name",
]
