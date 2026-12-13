"""
Experimental shops contracts; no host execution or registration.
"""

from __future__ import annotations

__stability__ = "experimental"

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Protocol

from LiuXin_alpha_plugins.api.metadata_sources import SourceContext


@dataclass(frozen=True, slots=True)
class ShopQuery:
    """
    Captured search request.


    :ivar text: Search text.
    :ivar limit: Positive maximum number of offers.
    """

    text: str
    limit: int


@dataclass(frozen=True, slots=True)
class ShopOffer:
    """
    Detached offer; never a purchase authorization.


    :ivar shop_id: Owning shop identifier.
    :ivar offer_id: Opaque shop-local identifier.
    :ivar title: Offer title.
    :ivar url: Absolute offer URL.
    :ivar price_text: Display price including currency, or None if unknown.
    :ivar formats: Advertised format names.
    """

    shop_id: str
    offer_id: str
    title: str
    url: str
    price_text: str | None
    formats: tuple[str, ...]


class ShopContext(Protocol):
    """
    Borrowed source and UI services; separate from storage StoreAPI.
    """

    @property
    def source(self) -> SourceContext:
        """
        Return source transport/settings services.


        :return: Borrowed source context.
        """
        ...

    def open_url(self, url: str) -> None:
        """
        Ask the host to open an offer; this must not authorize a purchase.


        :param url: Offer URL subject to host policy.
        :return: None.
        """
        ...


class EbookShop(Protocol):
    """
    Operational shop contract complementary to the legacy widget loader.
    """

    def search(self, query: ShopQuery, context: ShopContext) -> Sequence[ShopOffer]:
        """
        Find at most the requested number of offers; check cancellation during lookup.


        :param query: Captured search request.
        :param context: Borrowed shop services.
        :return: Detached offers.
        """
        ...

    def open(self, offer: ShopOffer, context: ShopContext) -> None:
        """
        Open a selected offer through the host without purchasing it.


        :param offer: Offer from this shop; foreign offers must be rejected.
        :param context: Borrowed shop services.
        :return: None.
        """
        ...
