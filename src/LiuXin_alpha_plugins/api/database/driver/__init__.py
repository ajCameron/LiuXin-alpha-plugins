"""
Export the composite low-level database driver contract.

DatabaseDriverAPI composes the driver mixin contracts. Importing this namespace does
not load a concrete backend or open a database.
"""

from __future__ import annotations

__stability__ = "stable"

from LiuXin_alpha_plugins.api.database.driver.driver_api import DatabaseDriverAPI

__all__ = [
    "DatabaseDriverAPI",
]
