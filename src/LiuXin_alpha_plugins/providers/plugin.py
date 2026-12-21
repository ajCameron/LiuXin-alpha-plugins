"""
Re-export the Provider plugin declaration from ``api.providers.plugin``.
"""

__stability__ = "stable"

from LiuXin_alpha_plugins.api.providers.plugin import ProviderFactory as ProviderFactory
from LiuXin_alpha_plugins.api.providers.plugin import ProviderPlugin as ProviderPlugin

__all__ = [
    "ProviderFactory",
    "ProviderPlugin",
]
