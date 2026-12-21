"""
Describe one step a conversion could take from one ebook format to another.

A :class:`ConversionEdge` is a plain record: "EPUB can become MOBI, by this route, at
this preference". It performs no conversion. Edges are collected and searched
by :class:`LiuXin_alpha_plugins.formats.edges.ConversionEdgeRegistry`.
"""

from __future__ import annotations

__stability__ = "experimental"

import typing as _typing
from dataclasses import dataclass
from enum import StrEnum

from LiuXin_alpha_plugins.api.formats.base import (
    _normalize_format_name as _normalize_format_name,  # re-export for existing imports
)


class ConversionEdgeKind(StrEnum):
    """
    Name the route a conversion edge takes.

    ``OEB`` goes through the Open eBook (OEB) representation inherited from calibre: an
    input plugin unpacks the source into an in-memory OEB book, shared transforms run on
    it, and an output plugin writes the target. ``DIRECT`` converts source to target
    without that intermediate book. ``EXTERNAL`` hands the work to a separate program.
    """

    # Todo: What does OEB do in this context?
    OEB = "oeb"
    DIRECT = "direct"
    EXTERNAL = "external"


@dataclass(frozen=True, slots=True)
class ConversionEdge:
    """
    Describe one available conversion from a source format to a target format.

    The record stores what it is given. Use the builders in
    ``LiuXin_alpha_plugins.formats.edges`` to get normalized format names and a
    conventional ``name``; :meth:`supports` normalizes only its arguments, so an edge
    constructed with ``".EPUB"`` never matches.

    Example:
        >>> edge = ConversionEdge("txt", "epub", ConversionEdgeKind.DIRECT, "demo")
        >>> edge.supports(".TXT", "EPUB")
        True


    :ivar source_format: Normalized name of the format read.
    :ivar target_format: Normalized name of the format written.
    :ivar kind: Route the conversion takes.
    :ivar name: Label for the edge. It also breaks ties between equal priorities.
    :ivar priority: Preference among edges for the same formats; the lowest number is
        tried first.
    :ivar intermediate_format: Format passed through on the way, such as ``"oeb"``, or
        None.
    :ivar input_plugin_name: Name of the plugin that reads the source, when known.
    :ivar output_plugin_name: Name of the plugin that writes the target, when known.
    :ivar external_tool: Program that does the work, for an ``EXTERNAL`` edge.
    :ivar external_tool_version: Version of that program, when known.
    :ivar lossless: Whether content survives intact; None means nobody has said.
    :ivar notes: Remarks for people reading the conversion graph.
    """

    source_format: str
    target_format: str
    kind: ConversionEdgeKind
    name: str
    priority: int = 100
    intermediate_format: str | None = None
    input_plugin_name: str | None = None
    output_plugin_name: str | None = None
    external_tool: str | None = None
    external_tool_version: str | None = None
    lossless: bool | None = None
    notes: tuple[str, ...] = ()

    def supports(self: _typing.Self, source_format: str, target_format: str) -> bool:
        """
        Return whether this edge converts exactly this pair of formats.


        :param source_format: Format or extension to convert from; case and one leading
            dot are ignored.
        :param target_format: Format or extension to convert to, normalized the same
            way.
        :return: True when both formats match.
        """
        source = _normalize_format_name(source_format)
        target = _normalize_format_name(target_format)
        return self.source_format == source and self.target_format == target

    def to_mapping(self: _typing.Self) -> dict[str, object]:
        """
        Return the edge as a dictionary of JSON-compatible values.


        :return: A new dictionary keyed by attribute name, with ``kind`` as its string
            value and ``notes`` as a list.
        """
        return {
            "name": self.name,
            "source_format": self.source_format,
            "target_format": self.target_format,
            "kind": self.kind.value,
            "priority": self.priority,
            "intermediate_format": self.intermediate_format,
            "input_plugin_name": self.input_plugin_name,
            "output_plugin_name": self.output_plugin_name,
            "external_tool": self.external_tool,
            "external_tool_version": self.external_tool_version,
            "lossless": self.lossless,
            "notes": list(self.notes),
        }
