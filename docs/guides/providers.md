# Providers: sources of book records

> **PRE-ALPHA — EXPERIMENTAL SOFTWARE.** This is not suitable for production use or
> irreplaceable data, and interfaces may change before 0.3.

Write a Provider to let LiuXin read book records from somewhere else: a library's web
service, another program's catalogue, or a file someone sent you. A Provider can look up
and search records, and can offer files such as ebooks and covers.

A Provider only reads. It reports what the source says and never writes to the LiuXin
catalogue. Whether to use any of it is decided elsewhere.

**Status:** stable. LiuXin finds installed Providers by itself; a person then configures
one before use.

## Choose a starting point

| Your source | Start from |
| --- | --- |
| Small enough to hold in memory | `SnapshotProvider`; you only build the records |
| Large, and you can keep a local copy | `build_index` and `IndexedProvider` |
| A web service | `RemoteProvider`; you fetch pages, and it handles paging and files |
| None of these fit | `BaseProvider`; you implement each operation you support |

## A complete Provider

This one reads a CSV file with `id`, `title`, `author` and `isbn` columns.

`pyproject.toml`:

```toml
[build-system]
requires = ["setuptools>=77.0.3"]
build-backend = "setuptools.build_meta"

[project]
name = "liuxin-provider-reading-list"
version = "0.1.0"
description = "Read book records from a CSV file"
requires-python = ">=3.14"
dependencies = ["liuxin-alpha-plugins>=0.2.0,<0.3"]

[project.entry-points."liuxin.providers"]
reading-list = "liuxin_provider_reading_list:plugin"

[project.entry-points."liuxin.provider_descriptors"]
reading-list = "liuxin_provider_reading_list:descriptor.json"

[tool.setuptools.packages.find]
where = ["src"]

[tool.setuptools.package-data]
liuxin_provider_reading_list = ["descriptor.json"]
```

`src/liuxin_provider_reading_list/__init__.py`:

```python
"""Read book records from a CSV file."""

import csv
import hashlib
from collections.abc import Generator, Iterator, Mapping
from contextlib import contextmanager
from pathlib import Path

from LiuXin_alpha_plugins.api.providers import (
    ExternalIdentifier,
    MetadataClaim,
    ProviderAPI,
    ProviderPlugin,
    ProviderRecordRef,
    ProviderUnavailable,
    SourceRecord,
)
from LiuXin_alpha_plugins.providers.snapshot import SnapshotProvider


def read_records(provider_id: str, text: str) -> Iterator[SourceRecord]:
    """Turn each row into a record, leaving out anything the row does not say."""
    for row in csv.DictReader(text.splitlines()):
        claims = [
            MetadataClaim(field, row[field])
            for field in ("title", "author")
            if row.get(field)
        ]
        isbn = row.get("isbn")
        yield SourceRecord(
            ProviderRecordRef(provider_id, "book", row["id"]),
            claims=tuple(claims),
            identifiers=(ExternalIdentifier("isbn", isbn),) if isbn else (),
        )


@contextmanager
def open_provider(
    provider_id: str, options: Mapping[str, object]
) -> Generator[ProviderAPI]:
    """Read the file when LiuXin opens this source."""
    try:
        data = Path(str(options["path"])).read_bytes()
        records = list(read_records(provider_id, data.decode("utf-8-sig")))
    except (OSError, KeyError, ValueError) as error:
        raise ProviderUnavailable("The reading list could not be read.") from error
    yield SnapshotProvider(
        provider_id=provider_id,
        snapshot_id=hashlib.sha256(data).hexdigest(),
        records=records,
        kind="reading-list",
        label="Reading list",
    )


plugin = ProviderPlugin("reading-list", open_provider)
```

`src/liuxin_provider_reading_list/descriptor.json`:

```json
{
  "version": 1,
  "name": "reading-list",
  "fields": {
    "path": {
      "type": "string",
      "required": true,
      "description": "CSV file with id, title, author and isbn columns."
    }
  },
  "capabilities": ["get_record", "lookup", "search", "enumerate_records"]
}
```

How it fits together:

- **`plugin`** is what the entry point names. Creating it opens nothing. Its name must
  match the entry point's name.
- **`open_provider`** runs when LiuXin opens a source. Everything before `yield` is
  setup; put cleanup after it, in a `finally` block.
- **`provider_id`** is chosen by the person configuring the source, not by you. Someone
  may have two reading lists, so put this ID in every reference.
- **`snapshot_id`** must change whenever the data changes. A hash of the file does that.
- **`descriptor.json`** lets LiuXin show and check your options without importing your
  code. It's optional, but without it nobody can see which options exist.

## Say what the source says

Records hold *claims*: what the source asserts, unchanged.

- **Repeat a claim** for repeated values. Two authors are two `author` claims.
- **Leave out what the source doesn't say.** Don't add "Unknown" or guess a date.
- **Keep the precision of dates.** Use `PartialDate(1965, 8)` for August 1965, never the
  first of the month. `date_claim` in `providers.json_values` does this for ISO text.
- **Keep spelling as it is.** If you tidy an identifier in order to match it, do so when
  comparing, not in the record.
- **Use familiar field names.** Existing Providers use `title`, `subtitle`, `author`,
  `publisher`, `publication-date`, `language`, `description`, `subject` and
  `page-count`. Field names, record kinds and Provider names are lower case.

Give every record a stable identity. `ProviderRecordRef` has a `kind` as well as an ID,
so that work 42 and edition 42 stay separate. Any reference you return must work with
`get_record`.

## Test it

`tests/test_reading_list.py`:

```python
import pytest

from LiuXin_alpha_plugins.api.providers import (
    ExternalIdentifier,
    ProviderRecordNotFound,
    ProviderRecordRef,
    ProviderUnavailable,
)
from LiuXin_alpha_plugins.providers.registry import ProviderRegistry
from liuxin_provider_reading_list import plugin

ROWS = """id,title,author,isbn
1,Kindred,Octavia E. Butler,9780807083697
2,The Dispossessed,Ursula K. Le Guin,
"""


@pytest.fixture
def source(tmp_path):
    path = tmp_path / "books.csv"
    path.write_text(ROWS, encoding="utf-8")
    with plugin.factory("my-list", {"path": str(path)}) as provider:
        yield ProviderRegistry([provider])


def test_search_and_lookup(source):
    found = source.search("my-list", "le guin").items
    assert [record.ref.external_id for record in found] == ["2"]
    found = source.lookup("my-list", ExternalIdentifier("isbn", "9780807083697")).items
    assert found[0].claims[0].value == "Kindred"


def test_every_listed_record_can_be_fetched(source):
    for record in source.enumerate_records("my-list").items:
        assert source.get_record(record.ref) == record


def test_missing_values_are_left_out(source):
    record = source.get_record(ProviderRecordRef("my-list", "book", "2"))
    assert record.identifiers == ()


def test_unknown_records_and_unreadable_files(source, tmp_path):
    with pytest.raises(ProviderRecordNotFound):
        source.get_record(ProviderRecordRef("my-list", "book", "99"))
    with pytest.raises(ProviderUnavailable):
        with plugin.factory("my-list", {"path": str(tmp_path / "none.csv")}):
            pass
```

Test through `ProviderRegistry`, as here. It's what LiuXin uses, and it checks that your
answers match what you advertise.

## Configure it in LiuXin

[Build and install the wheel](packaging.md), then describe a source in a JSON file:

```json
{
  "plugin": "reading-list",
  "expected_revision": null,
  "options": {"path": "/home/me/books.csv"}
}
```

```sh
liuxin plugins configure source:my-list --configuration-file my-list.json
liuxin plugins list --family provider
```

`expected_revision` is null for a new source. To change one, use the revision that
`liuxin plugins configuration get source:my-list --json` prints.

There is no command to browse a Provider yet. From Python:

```python
# Inside LiuXin
from pathlib import Path

from LiuXin_alpha.plugins.provider_sources import ProviderSources

sources = ProviderSources(Path("providers"))
sources.configure("my-list", "reading-list", {"path": "books.csv"})
with sources.open("my-list") as provider:
    for record in provider.search("Kindred").items:
        print(record.claims)
```

To offer the source to a running LiuXin, pass opened Providers to
`create_core(..., providers=...)`. They then answer `providers.search`,
`providers.lookup` and the other `providers.` queries.

## An online source

`RemoteProvider` handles cursors, pages and file downloads. You write `load`, which
fetches one record, and `search_page`. Add `lookup_page` if the service can find a book
by identifier.

`library.py`:

```python
"""Read books from an imaginary library's JSON service."""

from typing import Any
from urllib.parse import quote, urlencode

from LiuXin_alpha_plugins.api.providers import (
    ExternalAssetDescriptor,
    ProviderRecordNotFound,
    ProviderRecordRef,
    SourceRecord,
)
from LiuXin_alpha_plugins.providers.http import HttpClient
from LiuXin_alpha_plugins.providers.json_values import mapping, sequence, string
from LiuXin_alpha_plugins.providers.remote import RemoteProvider, asset, claims

BASE = "https://library.example.org"


class LibraryProvider(RemoteProvider):
    """Search the library, and offer the EPUB of each book that has one."""

    def __init__(self, provider_id: str, client: HttpClient | None = None) -> None:
        super().__init__(provider_id, "example-library", client or HttpClient((BASE,)))

    def _record(self, data: dict[str, Any]) -> SourceRecord:
        return SourceRecord(
            ProviderRecordRef(
                self.description.provider_id, "book", string(data.get("id"))
            ),
            claims=(
                *claims("title", data.get("title")),
                *claims("author", data.get("authors")),
            ),
        )

    def load(
        self, kind: str, external_id: str
    ) -> tuple[SourceRecord, tuple[ExternalAssetDescriptor, ...]]:
        if kind != "book":
            raise ProviderRecordNotFound("The library only has books.")
        data = self.client.json(f"{BASE}/books/{quote(external_id, safe='')}")
        record = self._record(data)
        files = ()
        if data.get("epub"):
            files = (
                asset(
                    record.ref,
                    "epub",
                    string(data["epub"]),
                    media_type="application/epub+zip",
                ),
            )
        return record, files

    def search_page(
        self, query: str, offset: int, limit: int
    ) -> tuple[tuple[SourceRecord, ...], int | None]:
        count = min(limit, 50)
        params = urlencode({"q": query, "offset": offset, "limit": count})
        data = self.client.json(f"{BASE}/search?{params}")
        books = sequence(data.get("books"))
        records = tuple(self._record(mapping(book)) for book in books)
        return records, offset + count if len(records) == count else None
```

`test_library.py`:

```python
import pytest

from LiuXin_alpha_plugins.api.providers import (
    ProviderAssetNotFound,
    ProviderRecordNotFound,
    ProviderRecordRef,
)
from library import BASE, LibraryProvider

BOOK = {
    "id": "7",
    "title": "Kindred",
    "authors": ["Octavia E. Butler"],
    "epub": f"{BASE}/files/7.epub",
}


class FakeClient:
    """Answer from a dictionary, as the service would."""

    def __init__(self, answers):
        self.answers = answers

    def json(self, url):
        if url not in self.answers:
            raise ProviderAssetNotFound("Source resource is unavailable.")
        return self.answers[url]


def test_search_continues_until_a_short_page():
    pages = {
        f"{BASE}/search?q=kindred&offset=0&limit=1": {"books": [BOOK]},
        f"{BASE}/search?q=kindred&offset=1&limit=1": {"books": []},
    }
    provider = LibraryProvider("library", FakeClient(pages))
    first = provider.search("kindred", limit=1)
    assert first.status == "more"
    second = provider.search("kindred", cursor=first.next_cursor, limit=1)
    assert (second.items, second.status) == ((), "complete")


def test_files_are_advertised_but_not_downloaded():
    provider = LibraryProvider("library", FakeClient({f"{BASE}/books/7": BOOK}))
    files = provider.assets(ProviderRecordRef("library", "book", "7")).items
    assert files[0].media_type == "application/epub+zip"


def test_a_missing_book_is_reported_as_missing():
    provider = LibraryProvider("library", FakeClient({}))
    with pytest.raises(ProviderRecordNotFound):
        provider.get_record(ProviderRecordRef("library", "book", "8"))
```

Be a good guest on someone else's service:

- **Use `HttpClient`.** It waits between requests, limits response sizes, doesn't retry
  behind your back, and only contacts the origins you list. If files are served from
  another host, add it to the list.
- **Take API keys from the environment.** Name an option such as `api_key_env`, mark it
  `"secret_reference": true` in the descriptor, and let the person give the *name* of an
  environment variable. LiuXin resolves it and passes your factory `api_key`. Saving a
  key itself is refused.
- **Don't put addresses, keys or search text in error messages.** They may be shown to
  other users. Raise `ProviderUnavailable("...")` with a general message and chain the
  original error.
- **Don't claim to list everything.** `RemoteProvider` doesn't advertise
  `enumerate_records`, because a live service can change between pages.

## A large source you can copy

If the source publishes a data dump, build a local index once and search that. Give
`ProviderPlugin` a `refresh` function: it receives the Provider ID, options, a
destination file and a `check` function, and returns the revision of the data.

- Pass your records to `build_index(destination, records, kind=...)` as a generator, so
  that you never hold them all in memory. It returns a suitable revision.
- Call `check()` regularly, such as once per record. It raises if the person cancels.
- In the factory, open the finished file with `IndexedProvider` and close it afterwards.
  LiuXin passes its path to your factory as the option `catalogue`.

LiuXin runs `refresh` only when asked, and keeps using the old copy if it fails.

## Rules that are easy to miss

- `description` must not contact the source. LiuXin reads it just to list Providers.
- Advertise a capability only if it works. Unsupported operations raise
  `ProviderUnsupported`, which `BaseProvider` does for you.
- A page must say whether it is `complete`, `more` or `truncated`. An empty result is
  `complete`. If you stop early and can't continue, say `truncated`.
- Check cursors with `check_cursor`. Never restart from the beginning on a bad one.
- Page sizes run from 1 to 1000.

## See also

- `help(LiuXin_alpha_plugins.api.providers.ProviderAPI)` for every operation.
- [Packaging, testing and installing](packaging.md).
