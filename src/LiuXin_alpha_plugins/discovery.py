"""
Default behaviour for discovery sources.
"""

from __future__ import annotations

__stability__ = "stable"

import abc

from LiuXin_alpha_plugins.api.discovery import DiscoverySourceAPI


class DiscoverySourceBase(DiscoverySourceAPI, abc.ABC):
    """
    Hold a discovery source's base URL; subclasses implement discovery.
    """

    _url: str

    def __init__(self, url: str) -> None:
        """
        Retain the discovery root as text without normalization or probing.

        Example:
            >>> super().__init__(url='https://example.test/books/')  # doctest: +SKIP


        :param url: Root selector converted using str; validation belongs to the concrete source.
        :return: None after assigning the private URL field.
        """
        self._url = str(url)

    @property
    def url(self) -> str:
        """
        Expose the stored discovery root without recomputing or validating it.

        Example:
            >>> source.url  # doctest: +SKIP
            'https://example.test/books/'


        :return: Root text recorded by the base initializer.
        """
        return self._url


__all__ = [
    "DiscoverySourceBase",
]
