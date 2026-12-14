"""Provide small dependency-free validators shared by storage value layers."""

from __future__ import annotations

__stability__ = "stable"


from LiuXin_alpha_plugins.api.storage.drivers.models import (
    _require_unique_metadata as require_unique_metadata,
)

__all__ = ["require_unique_metadata"]
