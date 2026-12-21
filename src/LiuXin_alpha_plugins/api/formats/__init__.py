"""
Define plugins that read, write and convert ebook formats.

Start with :class:`Provider`, which every format plugin builds on. The matching
``...Base`` classes to subclass are in ``LiuXin_alpha_plugins.formats``.
"""

__stability__ = "stable"

# Re-exported from experimental modules; these may change within 0.2.x.
__experimental__ = (
    # conversion
    "Converter",
    "Exporter",
    "HTMLExporter",
    "HTMLImporter",
    "HTMLTransform",
    "Importer",
    "OEBExporter",
    "OEBImporter",
    "OEBTransform",
    "Transform",
    # edges
    "ConversionEdge",
    "ConversionEdgeKind",
    # html
    "HTMLBook",
    "HTMLBookError",
    "HTMLBookPathError",
    "HTMLBookStructureError",
    "HTMLPage",
    "HTMLTocEntry",
    # stages
    "HTMLStage",
    "OEBStage",
)

from LiuXin_alpha_plugins.api.formats.base import (
    PROVIDER_ID_PATTERN,
    Provider,
    ProviderAvailability,
    ProviderContext,
    ProviderDefinitionError,
)
from LiuXin_alpha_plugins.api.formats.conversion import (
    Converter,
    Exporter,
    HTMLExporter,
    HTMLImporter,
    HTMLTransform,
    Importer,
    OEBExporter,
    OEBImporter,
    OEBTransform,
    Transform,
)
from LiuXin_alpha_plugins.api.formats.edges import (
    ConversionEdge,
    ConversionEdgeKind,
)
from LiuXin_alpha_plugins.api.formats.html import (
    HTMLBook,
    HTMLBookError,
    HTMLBookPathError,
    HTMLBookStructureError,
    HTMLPage,
    HTMLTocEntry,
)
from LiuXin_alpha_plugins.api.formats.metadata import (
    WEMI_LEVELS,
    CalibreFields,
    CalibreMetadataReader,
    CalibreMetadataWriter,
    CoverExtractor,
    CoverImage,
    JSONValue,
    MetadataFieldsError,
    MetadataReader,
    MetadataWriter,
    WEMIFields,
    WEMILevel,
    WEMIMetadataReader,
    WEMIMetadataWriter,
)
from LiuXin_alpha_plugins.api.formats.report import (
    ConversionLossEvent,
    ConversionLossSample,
    ConversionReport,
)
from LiuXin_alpha_plugins.api.formats.stages import HTMLStage, OEBStage

__all__ = [
    "CalibreFields",
    "CalibreMetadataReader",
    "CalibreMetadataWriter",
    "ConversionEdge",
    "ConversionEdgeKind",
    "ConversionLossEvent",
    "ConversionLossSample",
    "ConversionReport",
    "Converter",
    "CoverExtractor",
    "CoverImage",
    "Exporter",
    "HTMLBook",
    "HTMLBookError",
    "HTMLBookPathError",
    "HTMLBookStructureError",
    "HTMLExporter",
    "HTMLImporter",
    "HTMLPage",
    "HTMLStage",
    "HTMLTocEntry",
    "HTMLTransform",
    "Importer",
    "JSONValue",
    "MetadataFieldsError",
    "MetadataReader",
    "MetadataWriter",
    "OEBExporter",
    "OEBImporter",
    "OEBStage",
    "OEBTransform",
    "PROVIDER_ID_PATTERN",
    "Provider",
    "ProviderAvailability",
    "ProviderContext",
    "ProviderDefinitionError",
    "Transform",
    "WEMIFields",
    "WEMILevel",
    "WEMIMetadataReader",
    "WEMIMetadataWriter",
    "WEMI_LEVELS",
]
