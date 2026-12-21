"""
Provide default implementations of the storage cache interfaces.

Each ``...Base`` class here implements part of the matching interface in
``LiuXin_alpha_plugins.api.cache_backends`` and leaves the rest to the backend. The
older ``...API`` names are kept as aliases, so check which package a name was imported
from.
"""

__stability__ = "experimental"
from LiuXin_alpha_plugins.caches.storage_cache_api import (
    FieldKey,
    LinkTableKey,
    StorageCacheAPI,
    StorageCacheCapabilities,
)
from LiuXin_alpha_plugins.caches.storage_fields_api import (
    CacheOneOneInSameTableFieldAPI,
    CacheOneOneInSameTableFieldUniqueAPI,
    CacheOneOneInTwoTableFieldAPI,
    CacheOneOneInTwoTableFieldUniqueAPI,
    FieldBasicInterfaceAPI,
    ManyToManyFieldAPI,
    ManyToOneFieldAPI,
    OneOneInTwoTableFieldUpdate,
    OneToManyFieldAPI,
    RelationFieldBasicInterfaceAPI,
    ScalarFieldBasicInterfaceAPI,
)
from LiuXin_alpha_plugins.caches.storage_tables_api import (
    MANY_MANY,
    MANY_ONE,
    ONE_MANY,
    ONE_ONE,
    ManyManyLink,
    ManyOneLink,
    OneManyLink,
    OneOneLink,
    StorageCacheBaseTableAPI,
    StorageCacheItemCalibreUUIDTableAPI,
    StorageCacheLinkTableBaseAPI,
    StorageCacheManyManyGetterAPI,
    StorageCacheManyOneGetterAPI,
    StorageCacheManyToManyLinkTable,
    StorageCacheManyToOneLinkTable,
    StorageCacheOneManyGetterAPI,
    StorageCacheOneOneGetterAPI,
    StorageCacheOneToManyLinkTable,
    StorageCacheOneToOneLinkTable,
    StorageCacheOneToOneLinkTableAPI,
    StorageCacheSingleTableAPI,
    TableMetadata,
    TableTypes,
    null,
)

__all__ = [
    "CacheOneOneInSameTableFieldAPI",
    "CacheOneOneInSameTableFieldUniqueAPI",
    "CacheOneOneInTwoTableFieldAPI",
    "CacheOneOneInTwoTableFieldUniqueAPI",
    "FieldBasicInterfaceAPI",
    "FieldKey",
    "LinkTableKey",
    "MANY_MANY",
    "MANY_ONE",
    "ManyManyLink",
    "ManyOneLink",
    "ManyToManyFieldAPI",
    "ManyToOneFieldAPI",
    "ONE_MANY",
    "ONE_ONE",
    "OneManyLink",
    "OneOneLink",
    "OneOneInTwoTableFieldUpdate",
    "OneToManyFieldAPI",
    "RelationFieldBasicInterfaceAPI",
    "ScalarFieldBasicInterfaceAPI",
    "StorageCacheAPI",
    "StorageCacheBaseTableAPI",
    "StorageCacheCapabilities",
    "StorageCacheItemCalibreUUIDTableAPI",
    "StorageCacheLinkTableBaseAPI",
    "StorageCacheManyManyGetterAPI",
    "StorageCacheManyOneGetterAPI",
    "StorageCacheManyToManyLinkTable",
    "StorageCacheManyToOneLinkTable",
    "StorageCacheOneManyGetterAPI",
    "StorageCacheOneOneGetterAPI",
    "StorageCacheOneToManyLinkTable",
    "StorageCacheOneToOneLinkTable",
    "StorageCacheOneToOneLinkTableAPI",
    "StorageCacheSingleTableAPI",
    "TableMetadata",
    "TableTypes",
    "null",
]
