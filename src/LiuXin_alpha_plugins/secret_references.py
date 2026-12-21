"""
Re-export the check that refuses secrets written out in settings.
"""

__stability__ = "stable"


from LiuXin_alpha_plugins.api.preferences.schema import (
    _validate_secret_references as validate_secret_references,
)

__all__ = ["validate_secret_references"]
