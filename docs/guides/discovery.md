# Discovery sources: finding ebook addresses on a website

> **PRE-ALPHA — EXPERIMENTAL SOFTWARE.** This is not suitable for production use or
> irreplaceable data, and interfaces may change before 0.3.

A discovery source starts from one web address and returns the addresses of ebook files it
finds. It doesn't download them or add anything to the catalogue.

**Status:** stable contract. LiuXin uses it for its own two crawlers, but has no setting to
choose yours; you [call the import function](#use-it) yourself.

If the site describes its books, with titles and authors, write a
[Provider](providers.md) instead. A discovery source only gives addresses.

## A complete source

Many sites publish a list of their pages at `/sitemap.xml`. This source reads it and keeps
the ebook files.

`sitemap_source.py`:

```python
"""Find ebooks listed in a website's sitemap."""

from collections.abc import Callable
from urllib.parse import urljoin, urlsplit
from xml.etree import ElementTree

from LiuXin_alpha_plugins.api.discovery import (
    DiscoveredUrlCallback,
    LogLineCallback,
    ObservedUrlCallback,
)
from LiuXin_alpha_plugins.discovery import DiscoverySourceBase
from LiuXin_alpha_plugins.providers.http import HttpClient, origin

LOCATION = "{http://www.sitemaps.org/schemas/sitemap/0.9}loc"


class SitemapSource(DiscoverySourceBase):
    """Return the EPUB, MOBI and PDF files in ``/sitemap.xml``."""

    def __init__(self, url: str, read: Callable[[str], bytes] | None = None) -> None:
        super().__init__(url)
        self._read = read or HttpClient((url,)).read

    def startup(self) -> None:
        """Check the address. This doesn't contact the site."""
        origin(self.url)

    def discover_urls(
        self,
        *,
        force: bool = False,
        log_line_callback: LogLineCallback | None = None,
        discovered_url_callback: DiscoveredUrlCallback | None = None,
        observed_url_callback: ObservedUrlCallback | None = None,
    ) -> list[str]:
        sitemap = urljoin(self.url, "/sitemap.xml")
        if log_line_callback:
            log_line_callback(f"Reading {sitemap}")
        found: list[str] = []
        for element in ElementTree.fromstring(self._read(sitemap)).iter(LOCATION):
            url = (element.text or "").strip()
            path = urlsplit(url).path.lower()
            accepted = (
                url not in found
                and url.startswith(origin(self.url) + "/")
                and path.endswith((".epub", ".mobi", ".pdf"))
            )
            if observed_url_callback:
                details: dict[str, object] = {"url": url, "accepted": accepted}
                if not accepted:
                    details["reason"] = "not_an_ebook_here"
                observed_url_callback(details)
            if accepted:
                found.append(url)
                if discovered_url_callback:
                    discovered_url_callback(url)
        return found
```

`test_sitemap_source.py`:

```python
from sitemap_source import SitemapSource

SITEMAP = b"""<?xml version="1.0"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url><loc>https://books.example.org/kindred.epub</loc></url>
  <url><loc>https://books.example.org/kindred.epub</loc></url>
  <url><loc>https://books.example.org/about.html</loc></url>
  <url><loc>https://elsewhere.example.com/other.epub</loc></url>
</urlset>"""


def test_only_ebooks_on_the_same_site_are_returned():
    source = SitemapSource("https://books.example.org/", read=lambda url: SITEMAP)
    source.startup()
    told, seen = [], []
    found = source.discover_urls(
        discovered_url_callback=told.append, observed_url_callback=seen.append
    )
    assert found == told == ["https://books.example.org/kindred.epub"]
    assert [item["accepted"] for item in seen] == [True, False, False, False]
```

## Rules

- **Call `discovered_url_callback` as you find each address,** and return the full list at
  the end. LiuXin may use either.
- **Report what you skip** through `observed_url_callback`, with a short `reason`. LiuXin
  counts them, which helps when a site gives fewer books than expected.
- **Stay on the site you were given.** Don't return or follow addresses elsewhere.
- **Raise if you couldn't look.** An empty list means that you looked and found nothing.
- **Be polite.** `HttpClient` waits between requests and limits response sizes. Respect
  the site's `robots.txt` if you follow links.
- `startup` checks that you can run, for example that a program is installed. The caller
  must call it; `discover_urls` doesn't.
- `force=True` asks you to ignore anything you cached.

## Use it

The import function writes a file record for each address. It needs a Store that already
exists in the catalogue:

```python
from LiuXin_alpha.ingest.pipelines.remote_html import ingest_html_discovery_store_files
```

Pass your source as `discovery_source`. See that function's documentation for the rest; it
does not call `startup` for you.
