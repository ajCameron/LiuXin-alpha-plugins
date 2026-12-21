"""
Re-export the link property records from ``api.cache_backends``.
"""

from __future__ import annotations

__stability__ = "experimental"
from typing import TYPE_CHECKING, TypeVar

from LiuXin_alpha_plugins.api.cache_backends.storage_fields_api.util_mixins import (
    IndividualLinkProperties as IndividualLinkProperties,
)
from LiuXin_alpha_plugins.api.cache_backends.storage_fields_api.util_mixins import (
    LinkDstUpdate as LinkDstUpdate,
)
from LiuXin_alpha_plugins.api.cache_backends.storage_fields_api.util_mixins import (
    LinkDstUpdateMixin as LinkDstUpdateMixin,
)
from LiuXin_alpha_plugins.api.cache_backends.storage_fields_api.util_mixins import (
    LinkPropertiesMixin as LinkPropertiesMixin,
)
from LiuXin_alpha_plugins.api.cache_backends.storage_fields_api.util_mixins import (
    SrcDstIDMixin as SrcDstIDMixin,
)

if TYPE_CHECKING:
    pass
T = TypeVar("T")
