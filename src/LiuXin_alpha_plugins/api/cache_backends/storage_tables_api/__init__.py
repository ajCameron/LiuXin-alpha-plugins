"""
Define the interfaces for cached tables: main tables and link tables.
"""

__stability__ = "experimental"

from LiuXin_alpha_plugins.api.cache_backends.storage_tables_api.base_table_api import (
    MANY_MANY,
    MANY_ONE,
    ONE_MANY,
    ONE_ONE,
    StorageCacheBaseTableAPI,
    TableMetadata,
    TableTypes,
    null,
)
from LiuXin_alpha_plugins.api.cache_backends.storage_tables_api.link_tables_api import (
    ManyManyLink,
    ManyOneLink,
    OneManyLink,
    OneOneLink,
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
)
from LiuXin_alpha_plugins.api.cache_backends.storage_tables_api.single_table_api import (
    StorageCacheSingleTableAPI,
)

__all__ = [
    "MANY_MANY",
    "MANY_ONE",
    "ONE_MANY",
    "ONE_ONE",
    "ManyManyLink",
    "ManyOneLink",
    "OneManyLink",
    "OneOneLink",
    "StorageCacheBaseTableAPI",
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
