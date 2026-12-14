"""
Validate literal credential references shared by settings and source owners.

This helper performs no environment lookup, plugin loading or file access.
"""

__stability__ = "stable"


from LiuXin_alpha_plugins.api.preferences.schema import (
    _validate_secret_references as validate_secret_references,
)

__all__ = ["validate_secret_references"]
