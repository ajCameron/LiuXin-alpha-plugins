"""Shared database facade mixin contracts."""

__stability__ = "experimental"

from LiuXin_alpha_plugins.api.database.facade.mixins.common import (
    DatabaseNullRowsMixinAPI,
    DatabaseRatingMixinAPI,
)

__all__ = ["DatabaseNullRowsMixinAPI", "DatabaseRatingMixinAPI"]
