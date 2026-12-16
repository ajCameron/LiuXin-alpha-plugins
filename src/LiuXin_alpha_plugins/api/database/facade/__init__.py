"""
Complete generic database-facade contracts, independent of host implementations.

Row, wrapper, SQL-helper and runtime-service types are supplied by the implementation.
The existing driver and macro contracts remain independently selectable below a facade.
"""

__stability__ = "experimental"

from LiuXin_alpha_plugins.api.database.facade.database_api import DatabaseAPI

__all__ = ["DatabaseAPI"]
