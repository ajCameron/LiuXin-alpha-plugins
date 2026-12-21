"""
Define how files are stored.

A *driver* reads and writes objects at one place, such as a folder or a bucket. A
*Store* adds an identity and rules on top of a driver. A *Digital Asset* is a sequence
of bytes that LiuXin keeps, and a *Replica* is one copy of it in a Store.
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
from LiuXin_alpha_plugins.api.storage.drivers import StorageDriverAPI
from LiuXin_alpha_plugins.api.storage.errors import (
    StorageAlreadyExists,
    StorageAuthenticationFailed,
    StorageError,
    StorageIntegrityError,
    StorageInvalidAddress,
    StorageNoSpace,
    StorageNotFound,
    StoragePermissionDenied,
    StoragePreconditionFailed,
    StorageReadOnly,
    StorageTimeout,
    StorageUnavailable,
    StorageUnsupportedOperation,
    StoreAlreadyExists,
    StoreError,
    StoreIntegrityError,
    StoreInvalidLocation,
    StoreNoSpace,
    StoreNotFound,
    StorePreconditionFailed,
    StoreReadOnly,
    StoreUnavailable,
    StoreUnsupportedOperation,
)
from LiuXin_alpha_plugins.api.storage.models import (
    Digest,
    EnumerationCompleteness,
    FileHints,
    FileInfo,
    Location,
    StoreCapabilities,
    StoreConcurrencyCapabilities,
    StoreInventoryEntry,
    StoreInventoryPage,
    StoreStatus,
    StoreUUID,
    WriteMode,
)
from LiuXin_alpha_plugins.api.storage.stores import StoreAPI

__all__ = [
    "Digest",
    "EnumerationCompleteness",
    "FileHints",
    "FileInfo",
    "Location",
    "StorageAlreadyExists",
    "StorageAuthenticationFailed",
    "StorageCharacteristics",
    "StorageDriverAPI",
    "StorageError",
    "StorageIntegrityError",
    "StorageInvalidAddress",
    "StorageLimitation",
    "StorageNoSpace",
    "StorageNotFound",
    "StoragePermissionDenied",
    "StoragePreconditionFailed",
    "StoragePublicationModel",
    "StorageReadOnly",
    "StorageTemporarySpaceRequirement",
    "StorageTimeout",
    "StorageUnavailable",
    "StorageUnsupportedOperation",
    "StorageWriteUsage",
    "StoreAPI",
    "StoreAlreadyExists",
    "StoreCapabilities",
    "StoreCharacteristicsAPI",
    "StoreConcurrencyCapabilities",
    "StoreError",
    "StoreIntegrityError",
    "StoreInvalidLocation",
    "StoreInventoryEntry",
    "StoreInventoryPage",
    "StoreNoSpace",
    "StoreNotFound",
    "StorePreconditionFailed",
    "StoreReadOnly",
    "StoreStatus",
    "StoreUUID",
    "StoreUnavailable",
    "StoreUnsupportedOperation",
    "WriteMode",
]
