"""
Provide the default part of a discovery source.
"""

from __future__ import annotations

__stability__ = "stable"

import abc

from LiuXin_alpha_plugins.api.discovery import DiscoverySourceAPI


class DiscoverySourceBase(DiscoverySourceAPI, abc.ABC):
    """
    Provide the starting point for a discovery source.

    This stores the starting address. Subclasses implement ``startup`` and
    ``discover_urls``.
    """

    _url: str

    def __init__(self, url: str) -> None:
        """
        Store the starting address without checking it or contacting it.


        :param url: Address to start from.
        :return: None.
        """
        self._url = str(url)

    @property
    def url(self) -> str:
        """
        Return the address that discovery starts from.


        :return: The address, as it was given.
        """
        return self._url


__all__ = [
    "DiscoverySourceBase",
]
