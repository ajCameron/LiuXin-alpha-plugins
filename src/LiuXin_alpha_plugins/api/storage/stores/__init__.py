"""
Publish the configured-Store facade, its constituent contracts, and driver adapter.

A Store owns durable identity, Location routing, lifecycle, and transactional
byte operations for one configured endpoint. StorageDriverAPI owns backend
mechanics below that boundary; StorageManagerAPI owns cross-Store routing and
placement policy above it. Optional ingest and native-operation protocols
describe additional behavior without requiring every Store to implement it.

These exports are eager aliases of their defining modules. Structural protocol
membership alone does not establish the advertised operational guarantees.

Example:
    >>> StoreAPI.__name__
    'StoreAPI'
"""

__stability__ = "stable"

from LiuXin_alpha_plugins.api.storage.characteristics_api import (
    StorageCharacteristics,
    StorageLimitation,
    StoragePublicationModel,
    StorageTemporarySpaceRequirement,
    StorageWriteUsage,
    StoreCharacteristicsAPI,
)
from LiuXin_alpha_plugins.api.storage.stores.convenience_api import (
    StoreConvenienceAPI,
    StoreConvenienceBase,
    StoreFileIdentifier,
    StoreSource,
)
from LiuXin_alpha_plugins.api.storage.stores.facade_api import StoreAPI
from LiuXin_alpha_plugins.api.storage.stores.file_api import (
    DigestingStoreAPI,
    NativeCopyStoreAPI,
    NativeImportStoreAPI,
    NativeMoveStoreAPI,
    StoreCoreAPI,
    StoreFileAPI,
    StoreFileBase,
    WriteSessionAPI,
)
from LiuXin_alpha_plugins.api.storage.stores.identity_api import (
    StoreConfigurationAPI,
    StoreIdentityAPI,
)
from LiuXin_alpha_plugins.api.storage.stores.ingest_source_api import (
    IngestInventoryResume,
    IngestMetadataAvailability,
    IngestObjectDelivery,
    IngestObjectResume,
    IngestReadConsistency,
    IngestSourceCapabilities,
    IngestSourceStoreAPI,
    PreparedIngestObject,
)
from LiuXin_alpha_plugins.api.storage.stores.lifecycle_api import StoreLifecycleAPI

__all__ = [
    "DigestingStoreAPI",
    "IngestInventoryResume",
    "IngestMetadataAvailability",
    "IngestObjectDelivery",
    "IngestObjectResume",
    "IngestReadConsistency",
    "IngestSourceCapabilities",
    "IngestSourceStoreAPI",
    "PreparedIngestObject",
    "StoreCoreAPI",
    "StoreConvenienceBase",
    "StoreConvenienceAPI",
    "StoreFileIdentifier",
    "StoreFileBase",
    "StoreSource",
    "NativeCopyStoreAPI",
    "NativeImportStoreAPI",
    "NativeMoveStoreAPI",
    "StoreAPI",
    "StoreFileAPI",
    "StoreIdentityAPI",
    "StoreLifecycleAPI",
    "StoreConfigurationAPI",
    "StorageCharacteristics",
    "StorageLimitation",
    "StoragePublicationModel",
    "StorageTemporarySpaceRequirement",
    "StorageWriteUsage",
    "StoreCharacteristicsAPI",
    "WriteSessionAPI",
]

from LiuXin_alpha_plugins.api.storage.backends import (
    BackendBuilder,
    StorageBackendDescriptor,
    StoreConstructionContext,
)
from LiuXin_alpha_plugins.api.storage.configuration import (
    StoreBackingReference,
    StoreConfiguration,
)

__all__ = [
    "BackendBuilder",
    "DigestingStoreAPI",
    "IngestInventoryResume",
    "IngestMetadataAvailability",
    "IngestObjectDelivery",
    "IngestObjectResume",
    "IngestReadConsistency",
    "IngestSourceCapabilities",
    "IngestSourceStoreAPI",
    "NativeCopyStoreAPI",
    "NativeImportStoreAPI",
    "NativeMoveStoreAPI",
    "PreparedIngestObject",
    "StorageBackendDescriptor",
    "StorageCharacteristics",
    "StorageLimitation",
    "StoragePublicationModel",
    "StorageTemporarySpaceRequirement",
    "StorageWriteUsage",
    "StoreAPI",
    "StoreBackingReference",
    "StoreCharacteristicsAPI",
    "StoreConfiguration",
    "StoreConfigurationAPI",
    "StoreConstructionContext",
    "StoreConvenienceAPI",
    "StoreConvenienceBase",
    "StoreCoreAPI",
    "StoreFileAPI",
    "StoreFileBase",
    "StoreFileIdentifier",
    "StoreIdentityAPI",
    "StoreLifecycleAPI",
    "StoreSource",
    "WriteSessionAPI",
]
