"""
Version one of the Provider contract, re-exported from ``api.providers``.

External Provider packages import from here. The contract depends on no other
LiuXin package, so a Provider can be built and tested on its own.

Example:
    >>> from LiuXin_alpha_plugins.providers.api import API_VERSION, ProviderRecordRef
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
from LiuXin_alpha_plugins.api.providers.streams import (
    AssetProviderAPI,
    ProviderAssetStream,
    ProviderByteReader,
)
from LiuXin_alpha_plugins.providers.api.provider_api import (
    BaseProvider,
    ProviderAPI,
    ProviderBrowseAPI,
)

__all__ = [
    "API_VERSION",
    "AssetProviderAPI",
    "ProviderAssetNotFound",
    "ProviderAssetStream",
    "ProviderByteReader",
    "MAX_PAGE_SIZE",
    "BaseProvider",
    "ClaimValue",
    "ExternalAssetDescriptor",
    "ExternalDigest",
    "ExternalIdentifier",
    "ExternalLocation",
    "MetadataClaim",
    "Operation",
    "PageStatus",
    "PartialDate",
    "ProviderAPI",
    "ProviderBrowseAPI",
    "ProviderAssetRef",
    "ProviderCapabilities",
    "ProviderContractError",
    "ProviderCursor",
    "ProviderCursorError",
    "ProviderDescription",
    "ProviderError",
    "ProviderNotFound",
    "ProviderPage",
    "ProviderRecordNotFound",
    "ProviderRecordRef",
    "ProviderUnavailable",
    "ProviderUnsupported",
    "RecordRelation",
    "SourceRecord",
]
