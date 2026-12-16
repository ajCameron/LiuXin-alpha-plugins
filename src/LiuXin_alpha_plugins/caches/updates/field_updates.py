"""
Carry mutable field-value and relation replacement intentions for cache backends.

These dataclasses preserve supplied dictionaries, sets and sequences
without copying, validation or ID normalization. Field deletion means clearing
values or detaching relationships, while owner-row lifecycle stays with
table/database APIs. Consumers apply creation, uniqueness and refresh policy.
"""

from __future__ import annotations

__stability__ = "experimental"
from typing import TYPE_CHECKING, TypeVar

from LiuXin_alpha_plugins.api.cache_backends.updates.field_updates import (
    ManyManyInTwoTableFieldUpdate as ManyManyInTwoTableFieldUpdate,
)
from LiuXin_alpha_plugins.api.cache_backends.updates.field_updates import (
    ManyOneInTwoTableFieldUpdate as ManyOneInTwoTableFieldUpdate,
)
from LiuXin_alpha_plugins.api.cache_backends.updates.field_updates import (
    OneManyInTwoTableFieldUpdate as OneManyInTwoTableFieldUpdate,
)
from LiuXin_alpha_plugins.api.cache_backends.updates.field_updates import (
    OneOneInOneTableFieldUpdate as OneOneInOneTableFieldUpdate,
)

if TYPE_CHECKING:
    pass
T = TypeVar("T")
