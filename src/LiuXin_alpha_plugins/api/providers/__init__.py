"""
The Provider contract: protocols, values and errors, version one.

External Provider packages import from here. The contract depends on no other
LiuXin package, so a Provider can be built and tested on its own. Default
implementations, such as ``BaseProvider``, are in ``LiuXin_alpha_plugins.providers``.

Example:
    >>> from LiuXin_alpha_plugins.api.providers import API_VERSION, ProviderRecordRef
    >>> API_VERSION, ProviderRecordRef("openlibrary", "work", "OL45883W").kind
    (1, 'work')
"""

__stability__ = "stable"

from LiuXin_alpha_plugins.api.providers.errors import (
    ProviderAssetNotFound,
    ProviderContractError,
    ProviderCursorError,
    ProviderError,
    ProviderNotFound,
    ProviderRecordNotFound,
    ProviderUnavailable,
    ProviderUnsupported,
)
from LiuXin_alpha_plugins.api.providers.models import (
    API_VERSION,
    MAX_PAGE_SIZE,
    ClaimValue,
    ExternalAssetDescriptor,
    ExternalDigest,
    ExternalIdentifier,
    ExternalLocation,
    MetadataClaim,
    Operation,
    PageStatus,
    PartialDate,
    ProviderAssetRef,
    ProviderCapabilities,
    ProviderCursor,
    ProviderDescription,
    ProviderPage,
    ProviderRecordRef,
    RecordRelation,
    SourceRecord,
)
from LiuXin_alpha_plugins.api.providers.plugin import (
    ProviderFactory,
    ProviderPlugin,
)
from LiuXin_alpha_plugins.api.providers.provider_api import (
    ProviderAPI,
    ProviderBrowseAPI,
)
from LiuXin_alpha_plugins.api.providers.streams import (
    AssetProviderAPI,
    ProviderAssetStream,
    ProviderByteReader,
)

__all__ = [
    "API_VERSION",
    "AssetProviderAPI",
    "ClaimValue",
    "ExternalAssetDescriptor",
    "ExternalDigest",
    "ExternalIdentifier",
    "ExternalLocation",
    "MAX_PAGE_SIZE",
    "MetadataClaim",
    "Operation",
    "PageStatus",
    "PartialDate",
    "ProviderAPI",
    "ProviderAssetNotFound",
    "ProviderAssetRef",
    "ProviderAssetStream",
    "ProviderBrowseAPI",
    "ProviderByteReader",
    "ProviderCapabilities",
    "ProviderContractError",
    "ProviderCursor",
    "ProviderCursorError",
    "ProviderDescription",
    "ProviderError",
    "ProviderFactory",
    "ProviderNotFound",
    "ProviderPage",
    "ProviderPlugin",
    "ProviderRecordNotFound",
    "ProviderRecordRef",
    "ProviderUnavailable",
    "ProviderUnsupported",
    "RecordRelation",
    "SourceRecord",
]
