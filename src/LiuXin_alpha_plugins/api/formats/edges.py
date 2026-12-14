"""
Model legal input/output format edges in the conversion graph.

The module keeps compatibility policy, normalization and resource ownership explicit
for callers.

Example:
    Exercise edges through a regression in the LiuXin-alpha repository::

        python -m pytest -q tests/file_formats/conversion/test_conversion_top_level_smoke.py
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
    Provide the ConversionEdgeKind contract for validated ebook processing.

    Example:
        Exercise ConversionEdgeKind through a regression in the LiuXin-alpha repository::

            python -m pytest -q tests/file_formats/conversion/test_conversion_top_level_smoke.py
    """

    # Todo: What does OEB do in this context?
    OEB = "oeb"
    DIRECT = "direct"
    EXTERNAL = "external"


@dataclass(frozen=True, slots=True)
class ConversionEdge:
    """
    Carry normalized ConversionEdge data across the conversion pipeline.

    Example:
        Exercise ConversionEdge through a regression in the LiuXin-alpha repository::

            python -m pytest -q tests/file_formats/conversion/test_conversion_top_level_smoke.py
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
        Perform the supports operation under explicit file-format and conversion rules.

        Example:
            Exercise ConversionEdge.supports through a regression in the LiuXin-alpha repository::

                python -m pytest -q tests/file_formats/conversion/test_conversion_top_level_smoke.py


        :param source_format: Value supplied for source format under the utility contract.
        :param target_format: Value supplied for target format under the utility contract.
        :return: The normalized value, metadata record, path, stream result or collection
            described above.
        """
        source = _normalize_format_name(source_format)
        target = _normalize_format_name(target_format)
        return self.source_format == source and self.target_format == target

    def to_mapping(self: _typing.Self) -> dict[str, object]:
        """
        Perform the to mapping operation under explicit file-format and conversion rules.

        Example:
            Exercise ConversionEdge.to mapping through a regression in the LiuXin-alpha repository::

                python -m pytest -q tests/file_formats/conversion/test_conversion_top_level_smoke.py


        :return: The normalized value, metadata record, path, stream result or collection
            described above.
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
