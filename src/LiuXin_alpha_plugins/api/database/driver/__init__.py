"""
Define the interface of a database driver.

A driver is the lowest layer of database access: it runs SQL and works with plain
dictionaries. Importing this package does not load a driver or open a database.
"""

from __future__ import annotations

__stability__ = "stable"

from LiuXin_alpha_plugins.api.database.driver.driver_api import DatabaseDriverAPI

__all__ = [
    "DatabaseDriverAPI",
]
