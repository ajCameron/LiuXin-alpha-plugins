"""
Define how a source lists the ebook addresses it can find on a website.

Finding an address does not download it, check that it is an ebook or add it to the
catalogue.
"""

from __future__ import annotations

__stability__ = "stable"

import abc
from typing import Callable

LogLineCallback = Callable[[str], None]
DiscoveredUrlCallback = Callable[[str], None]
ObservedUrlCallback = Callable[[dict[str, object]], None]


class DiscoverySourceAPI(abc.ABC):
    """
    List the ebook addresses found under one starting address.

    ``DiscoverySourceBase`` in ``LiuXin_alpha_plugins.discovery`` stores the starting
    address, leaving the two other methods to implement. The list is not guaranteed to
    be complete.
    """

    @property
    @abc.abstractmethod
    def url(self) -> str:
        """
        Return the address that discovery starts from.


        :return: The address, as it was given.
        """
        ...

    @abc.abstractmethod
    def startup(self) -> None:
        """
        Check that discovery can work, for example that a program it needs is installed.

        Each source decides what to check, and may not contact the website. Callers do
        this themselves; :meth:`discover_urls` does not.


        :return: None. An implementation raises an exception if it cannot work.
        """

    @abc.abstractmethod
    def discover_urls(
        self,
        *,
        force: bool = False,
        log_line_callback: LogLineCallback | None = None,
        discovered_url_callback: DiscoveredUrlCallback | None = None,
        observed_url_callback: ObservedUrlCallback | None = None,
    ) -> list[str]:
        """
        Find ebook addresses.

        The callbacks report progress while this runs. What happens if one of them
        raises depends on the source.


        :param force: Look again instead of returning a cached list.
        :param log_line_callback: Function called with lines of progress text, or None.
        :param discovered_url_callback: Function called with each address accepted, or
            None.
        :param observed_url_callback: Function called with details of each address seen,
            accepted or not, or None.
        :return: The accepted addresses.
        """
