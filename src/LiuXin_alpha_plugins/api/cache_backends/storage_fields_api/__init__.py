"""
Define the interfaces for cache fields, one per kind of link.
"""

__stability__ = "experimental"

from LiuXin_alpha_plugins.api.cache_backends.storage_fields_api.base_field_api import (
    FieldBasicInterfaceAPI,
    RelationFieldBasicInterfaceAPI,
    ScalarFieldBasicInterfaceAPI,
)
from LiuXin_alpha_plugins.api.cache_backends.storage_fields_api.many_many_field_api import (
    ManyToManyFieldAPI,
)
from LiuXin_alpha_plugins.api.cache_backends.storage_fields_api.many_one_field_api import (
    ManyToOneFieldAPI,
)
from LiuXin_alpha_plugins.api.cache_backends.storage_fields_api.one_many_field_api import (
    OneToManyFieldAPI,
)
from LiuXin_alpha_plugins.api.cache_backends.storage_fields_api.one_one_field_api import (
    CacheOneOneInSameTableFieldAPI,
    CacheOneOneInSameTableFieldUniqueAPI,
    CacheOneOneInTwoTableFieldAPI,
    CacheOneOneInTwoTableFieldUniqueAPI,
    OneOneInTwoTableFieldUpdate,
)

__all__ = [
    "CacheOneOneInSameTableFieldAPI",
    "CacheOneOneInSameTableFieldUniqueAPI",
    "CacheOneOneInTwoTableFieldAPI",
    "CacheOneOneInTwoTableFieldUniqueAPI",
    "FieldBasicInterfaceAPI",
    "ManyToManyFieldAPI",
    "ManyToOneFieldAPI",
    "OneOneInTwoTableFieldUpdate",
    "OneToManyFieldAPI",
    "RelationFieldBasicInterfaceAPI",
    "ScalarFieldBasicInterfaceAPI",
]
