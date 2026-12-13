"""Offline source, HTTP-response lifetime, cache and ebook-shop examples."""

from __future__ import annotations

import json
import math
from collections.abc import Iterator, Mapping, Sequence
from contextlib import contextmanager
from dataclasses import dataclass
from io import BytesIO
from pathlib import Path
from types import MappingProxyType
from typing import BinaryIO

from LiuXin_alpha_plugins.api.execution import InvocationContext
from LiuXin_alpha_plugins.api.metadata_sources import (
    ContextMetadataSource,
    SourceCache,
    SourceContext,
    SourceMatch,
    SourceQuery,
    SourceResponse,
    SourceTransport,
)
from LiuXin_alpha_plugins.api.shops import (
    EbookShop,
    ShopContext,
    ShopOffer,
    ShopQuery,
)
from liuxin_api_example.tier_execution import Context


@dataclass
class Response:
    """Response fixture whose body is owned by its transport context."""

    status: int
    headers: Mapping[str, str]
    body: BinaryIO


class Transport:
    """Serve fixed local fixtures; never connect to a remote service."""

    def __init__(self, payload: bytes = b'[{"title": "Example", "rank": 1}]') -> None:
        self.payload = payload
        self.streams: list[BytesIO] = []

    @contextmanager
    def open(self, url: str, *, timeout: float) -> Iterator[SourceResponse]:
        """Acquire a response and close it even if parsing raises."""
        if url != "https://example.invalid/search":
            raise OSError("unknown fixture URL")
        if not math.isfinite(timeout) or timeout <= 0:
            raise ValueError("timeout")
        with BytesIO(self.payload) as stream:
            self.streams.append(stream)
            yield Response(
                200, MappingProxyType({"content-type": "application/json"}), stream
            )


class Cache:
    """Deterministic cache with an explicitly advanced fixture clock."""

    def __init__(self) -> None:
        self.now = 0.0
        self.values: dict[str, tuple[bytes, float]] = {}

    def get(self, key: str) -> bytes | None:
        """Return bytes only while the fixture TTL has not expired."""
        entry = self.values.get(key)
        return entry[0] if entry and entry[1] > self.now else None

    def put(self, key: str, value: bytes, *, ttl: float) -> None:
        """Store detached bytes with a finite positive lifetime."""
        if not math.isfinite(ttl) or ttl <= 0:
            raise ValueError("ttl")
        self.values[key] = (value, self.now + ttl)


@dataclass
class Sources:
    """Compose borrowed fixture source capabilities."""

    invocation: InvocationContext
    transport: SourceTransport
    cache: SourceCache


class Source:
    """Read synthetic title results and demonstrate ranking; no real site support."""

    def identify(
        self, query: SourceQuery, context: SourceContext
    ) -> Sequence[SourceMatch[str]]:
        """Consume a bounded fixture response, close it, and return detached matches."""
        context.invocation.check_cancelled()
        with context.transport.open(
            "https://example.invalid/search", timeout=5
        ) as response:
            if response.status != 200:
                raise OSError(f"HTTP {response.status}")
            content = response.body.read(65537)
            if len(content) > 65536:
                raise ValueError("fixture response too large")
            rows = json.loads(content)
        matches: list[SourceMatch[str]] = []
        for row in rows:
            context.invocation.check_cancelled()
            rank = float(row["rank"])
            if not math.isfinite(rank):
                raise ValueError("nonfinite rank")
            title = str(row["title"])
            if not query.title or query.title.casefold() in title.casefold():
                matches.append(SourceMatch(title, rank, "fixture"))
        context.cache.put("last-response", content, ttl=30)
        return tuple(sorted(matches, key=lambda result: result.rank))

    def cover(self, match: SourceMatch[str], context: SourceContext) -> bytes | None:
        """Acknowledge cancellation and report that this fixture has no cover."""
        context.invocation.check_cancelled()
        if match.source_id != "fixture":
            raise ValueError("foreign source")
        return None


@dataclass
class ShopServices:
    """Record explicit offer-opening requests without launching a browser."""

    source: SourceContext
    opened: list[str]

    def open_url(self, url: str) -> None:
        """Record one host-approved fixture URL."""
        if not url.startswith("https://example.invalid/offer/"):
            raise ValueError("foreign URL")
        self.opened.append(url)


class Shop:
    """A fixed synthetic ebook shop; no purchases are possible."""

    def search(self, query: ShopQuery, context: ShopContext) -> Sequence[ShopOffer]:
        """Return a bounded list of matching fixture offers."""
        context.source.invocation.check_cancelled()
        if query.limit <= 0:
            raise ValueError("limit")
        if query.text.casefold() not in "example":
            return ()
        return (
            ShopOffer(
                "fixture",
                "one",
                "Example",
                "https://example.invalid/offer/one",
                None,
                ("EPUB",),
            ),
        )

    def open(self, offer: ShopOffer, context: ShopContext) -> None:
        """Request opening a fixture offer without authorizing a purchase."""
        context.source.invocation.check_cancelled()
        if offer.shop_id != "fixture":
            raise ValueError("foreign shop")
        context.open_url(offer.url)


def source_demo(root: Path) -> None:
    """Exercise source conformance, response closure and result ordering."""
    transport = Transport(b'[{"title":"Later","rank":2},{"title":"First","rank":1}]')
    services = Sources(Context(root), transport, Cache())
    source: ContextMetadataSource[str] = Source()
    matches = source.identify(SourceQuery(None, (), {}), services)
    assert [m.metadata for m in matches] == ["First", "Later"]
    assert all(stream.closed for stream in transport.streams)
    assert source.cover(matches[0], services) is None


def shop_demo(root: Path) -> None:
    """Search and explicitly open an offer using a fake host."""
    services = ShopServices(Sources(Context(root), Transport(), Cache()), [])
    shop: EbookShop = Shop()
    offers = shop.search(ShopQuery("example", 1), services)
    shop.open(offers[0], services)
    assert services.opened == [offers[0].url]
