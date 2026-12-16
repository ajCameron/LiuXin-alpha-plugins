"""
Define mutable endpoint, property and destination-replacement payloads.

Dataclass mixins compose association identities, optional metadata and
destination-value intentions. They preserve supplied objects without
validation or copying; concrete field setters interpret supported properties
and decide whether None means no update or an explicit clear.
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
