"""
Default provider implementations and helpers built on ``api.formats``.

Subclass the family bases here (``OEBImporterBase``, ``CalibreMetadataReaderBase`` and
so on) to get declaration checks; ``api.formats`` holds the abstract contracts.
"""

__stability__ = "stable"

# Re-exported from experimental modules; these may change within 0.2.x.
__experimental__ = (
    # conversion
    "ConverterBase",
    "HTMLExporterBase",
    "HTMLImporterBase",
    "HTMLTransformBase",
    "OEBExporterBase",
    "OEBImporterBase",
    "OEBTransformBase",
    "declared_conversions",
    "declared_provider_ids",
    # edges
    "ConversionEdgeRegistry",
    "build_legacy_oeb_edges",
    "direct_edge",
    "external_tool_edge",
    "legacy_oeb_edge",
    "plugin_name",
    # html
    "checked_member_path",
    "has_visible_character",
    "member_path",
    # stages
    "stage_position",
)

from LiuXin_alpha_plugins.formats.base import (
    ProviderBase,
    declared,
    declared_formats,
    declared_text,
    is_format_name,
    normalize_format_name,
    provider_id_from_name,
    validate_provider_class,
)
from LiuXin_alpha_plugins.formats.conversion import (
    ConverterBase,
    HTMLExporterBase,
    HTMLImporterBase,
    HTMLTransformBase,
    OEBExporterBase,
    OEBImporterBase,
    OEBTransformBase,
    declared_conversions,
    declared_provider_ids,
)
from LiuXin_alpha_plugins.formats.edges import (
    ConversionEdgeRegistry,
    build_legacy_oeb_edges,
    direct_edge,
    external_tool_edge,
    legacy_oeb_edge,
    plugin_name,
)
from LiuXin_alpha_plugins.formats.html import (
    checked_member_path,
    has_visible_character,
    member_path,
)
from LiuXin_alpha_plugins.formats.metadata import (
    CalibreMetadataReaderBase,
    CalibreMetadataWriterBase,
    CoverExtractorBase,
    WEMIMetadataReaderBase,
    WEMIMetadataWriterBase,
    frozen_fields,
    frozen_json,
    thawed_json,
)
from LiuXin_alpha_plugins.formats.report import (
    ensure_conversion_report,
)
from LiuXin_alpha_plugins.formats.stages import (
    stage_position,
)

__all__ = [
    "CalibreMetadataReaderBase",
    "CalibreMetadataWriterBase",
    "ConversionEdgeRegistry",
    "ConverterBase",
    "CoverExtractorBase",
    "HTMLExporterBase",
    "HTMLImporterBase",
    "HTMLTransformBase",
    "OEBExporterBase",
    "OEBImporterBase",
    "OEBTransformBase",
    "ProviderBase",
    "WEMIMetadataReaderBase",
    "WEMIMetadataWriterBase",
    "build_legacy_oeb_edges",
    "checked_member_path",
    "declared",
    "declared_conversions",
    "declared_formats",
    "declared_provider_ids",
    "declared_text",
    "direct_edge",
    "ensure_conversion_report",
    "external_tool_edge",
    "frozen_fields",
    "frozen_json",
    "has_visible_character",
    "is_format_name",
    "legacy_oeb_edge",
    "member_path",
    "normalize_format_name",
    "plugin_name",
    "provider_id_from_name",
    "stage_position",
    "thawed_json",
    "validate_provider_class",
]
