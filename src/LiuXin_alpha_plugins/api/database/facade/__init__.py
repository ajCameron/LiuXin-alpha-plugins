"""
Define the interface of the database facade.

The facade sits above a driver: it works with row objects, where a driver works with
dictionaries, and it owns the connections and helper services. It is defined without
depending on the host's own classes.
"""

__stability__ = "experimental"

from LiuXin_alpha_plugins.api.database.facade.database_api import DatabaseAPI

__all__ = ["DatabaseAPI"]
