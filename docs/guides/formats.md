# File formats: metadata, covers and conversion

> **PRE-ALPHA — EXPERIMENTAL SOFTWARE.** This is not suitable for production use or
> irreplaceable data, and interfaces may change before 0.3.

A format plugin works on one ebook file: it reads or writes the metadata inside it,
takes out the cover, or converts it to another format.

**Status:** you can write and test these today, but LiuXin does not call them yet. Its
own metadata reading and conversion still use the older calibre-style plugins. To add a
reader that LiuXin uses now, see [Calibre-style plugins](calibre-plugins.md).
The contracts for metadata and covers are stable; those for conversion are experimental.

These classes are called *providers* in the code, but they have nothing to do with the
[Providers](providers.md) that supply book records.

## Choose a base class

All are in `LiuXin_alpha_plugins.formats`.

| Your plugin | Base class | Implement |
| --- | --- | --- |
| Reads metadata, with calibre's field names | `CalibreMetadataReaderBase` | `read_calibre_metadata` |
| Reads metadata, sorted into Work, Expression, Manifestation and Item | `WEMIMetadataReaderBase` | `read_wemi_metadata` |
| Writes metadata into a file | `CalibreMetadataWriterBase`, `WEMIMetadataWriterBase` | `write_..._metadata` |
| Takes out the cover | `CoverExtractorBase` | `extract_cover` |
| Converts one format straight to another | `ConverterBase` | `convert` |
| Reads a format into an intermediate book | `HTMLImporterBase`, `OEBImporterBase` | `import_html`, `import_oeb` |
| Writes an intermediate book out | `HTMLExporterBase`, `OEBExporterBase` | `export_html`, `export_oeb` |
| Changes an intermediate book | `HTMLTransformBase`, `OEBTransformBase` | `transform_html`, `transform_oeb` |

One class can inherit from several, for example to read both metadata and covers.

Use a WEMI reader if you know which level each value belongs to; it takes priority over
a calibre reader for the same file. Otherwise use a calibre reader.

For conversion, prefer `ConverterBase` when a tool does the whole job. Use an importer or
exporter to combine with others. An intermediate book is either HTML (pages in a folder,
defined in this SDK) or OEB (calibre's model, which needs LiuXin installed).

## A complete example

This module reads the front matter of Markdown files and converts them to EPUB with
[pandoc](https://pandoc.org/).

`markdown_book.py`:

```python
"""Read metadata from Markdown front matter, and convert Markdown to EPUB."""

import shutil
import subprocess
from pathlib import Path

from LiuXin_alpha_plugins.api.formats import (
    CalibreFields,
    JSONValue,
    ProviderAvailability,
    ProviderContext,
)
from LiuXin_alpha_plugins.formats import CalibreMetadataReaderBase, ConverterBase


class MarkdownMetadata(CalibreMetadataReaderBase):
    """Read ``title``, ``author`` and ``tags`` between the opening ``---`` lines."""

    provider_id = "example.markdown.metadata"
    version = "1"
    licence = "GPL-3.0-only"
    calibre_read_formats = frozenset({"md"})

    def read_calibre_metadata(
        self, source: Path, source_format: str, context: ProviderContext
    ) -> CalibreFields:
        lines = source.read_text(encoding="utf-8-sig").splitlines()
        found: dict[str, str] = {}
        if lines[:1] == ["---"]:
            for line in lines[1:]:
                if line == "---":
                    break
                name, colon, value = line.partition(":")
                if colon and value.strip():
                    found[name.strip().lower()] = value.strip().strip("\"'")
            else:
                context.report.add_warning("The front matter has no closing line")
        fields: dict[str, JSONValue] = {}
        if "title" in found:
            fields["title"] = found["title"]
        if "author" in found:
            names = found["author"].split("&")
            fields["authors"] = tuple(name.strip() for name in names)
        if "tags" in found:
            fields["tags"] = tuple(tag.strip() for tag in found["tags"].split(","))
        return CalibreFields(fields)


class PandocConverter(ConverterBase):
    """Convert Markdown to EPUB with an installed pandoc."""

    provider_id = "example.markdown.pandoc"
    version = "1"
    licence = "GPL-3.0-only"
    requires = ("pandoc",)
    external_tool = "pandoc"
    conversions = frozenset({("md", "epub")})

    @classmethod
    def availability(cls) -> ProviderAvailability:
        if shutil.which("pandoc") is None:
            return ProviderAvailability.missing("pandoc is not installed")
        return ProviderAvailability.ready()

    def convert(
        self,
        source: Path,
        source_format: str,
        target: Path,
        target_format: str,
        context: ProviderContext,
    ) -> None:
        result = subprocess.run(
            [
                "pandoc",
                "--from=markdown",
                "--to=epub",
                f"--output={target.resolve()}",
                source.resolve(),
            ],
            cwd=context.work_dir,
            capture_output=True,
            text=True,
            check=False,
        )
        if result.returncode:
            raise RuntimeError(f"pandoc failed: {result.stderr.strip()}")
        for line in result.stderr.splitlines():
            context.report.add_warning(line)
```

`test_markdown_book.py`:

```python
import logging
import shutil

import pytest

from LiuXin_alpha_plugins.api.formats import ConversionReport, ProviderContext
from LiuXin_alpha_plugins.formats.base import validate_provider_class
from markdown_book import MarkdownMetadata, PandocConverter

BOOK = """---
title: Kindred
author: Octavia E. Butler
tags: fiction, time travel
---
The trouble began long before June 9, 1976.
"""


@pytest.fixture
def context(tmp_path):
    work = tmp_path / "work"
    work.mkdir()
    return ProviderContext(work, {}, logging.getLogger("test"), ConversionReport())


@pytest.fixture
def book(tmp_path):
    path = tmp_path / "book.md"
    path.write_text(BOOK, encoding="utf-8")
    return path


@pytest.mark.parametrize("provider", [MarkdownMetadata, PandocConverter])
def test_the_declaration_is_complete(provider):
    validate_provider_class(provider)


def test_reads_front_matter(book, context):
    fields = MarkdownMetadata().read_calibre_metadata(book, "md", context)
    assert fields.values["authors"] == ("Octavia E. Butler",)
    assert fields.values["tags"] == ("fiction", "time travel")


def test_a_file_without_front_matter_says_nothing(book, context):
    book.write_text("Just text", encoding="utf-8")
    assert not MarkdownMetadata().read_calibre_metadata(book, "md", context).values


def test_unfinished_front_matter_is_reported(book, context):
    book.write_text("---\ntitle: Kindred\n", encoding="utf-8")
    MarkdownMetadata().read_calibre_metadata(book, "md", context)
    assert context.report.warnings


def test_a_missing_tool_is_explained(monkeypatch):
    monkeypatch.setattr(shutil, "which", lambda name: None)
    assert PandocConverter.availability().reason == "pandoc is not installed"


@pytest.mark.skipif(shutil.which("pandoc") is None, reason="needs pandoc")
def test_converts(book, context, tmp_path):
    target = tmp_path / "book.epub"
    PandocConverter().convert(book, "md", target, "epub", context)
    assert target.read_bytes().startswith(b"PK")
    assert BOOK == book.read_text(encoding="utf-8")
```

## The declaration

Each class describes itself with class attributes, so that LiuXin can list and compare
plugins without creating them.

| Attribute | Meaning |
| --- | --- |
| `provider_id` | Unique lower-case name with dots. Keep it for good; it identifies the source of stored metadata |
| `version` | Your version. Raise it when results change |
| `licence` | The licence of the code |
| `priority` | Higher is preferred when several plugins do the same job; 0 by default |
| `requires` | Names of optional packages or programs, for people to read |

Each base class adds the formats it handles, such as `calibre_read_formats`. Format names
are lower case without a dot, in a `frozenset`. Check a class with
`validate_provider_class` in your tests; registering an incomplete one fails.

Override `availability` if you need a program or package that may be missing. Return the
reason, so that "not installed" is never mistaken for "found nothing".

## Work with the file safely

- **Don't change the source file.** Readers and converters only read it. Writers are the
  exception: they change the file they are given, which is always a copy.
- **Keep scratch files in `context.work_dir`.** Never depend on or change the current
  directory; two conversions may run at once.
- **Report everything the file says**, including values you doubt. LiuXin decides what
  to accept.
- **Leave out what the file doesn't say.** A missing field means "the file says nothing".
  None means "the file says it is empty".
- **Write dates as ISO 8601 text.** Fields hold only values that JSON can represent.
- **Leave covers out of the fields.** Return them from `extract_cover`, or None if there
  is no cover.

## Report what was lost

Conversions often lose something. Record it on `context.report` instead of hiding it:

- `add_warning(message)` for a remark that is not about lost content;
- `add_loss_event(phase=..., code=..., message=..., count=...)` for content that did not
  survive. Use a stable `code`, such as `"dropped-footnote"`, so that programs can count
  them.

Raise an exception if the conversion failed. Don't leave a partial target file that looks
finished.

## Register it

LiuXin has a registry for these classes. Nothing in the main program consults it yet, but
you can use it to check that yours are found and in which order:

```python
# Inside LiuXin
import markdown_book

from LiuXin_alpha.file_formats.providers.registry import ProviderRegistry

registry = ProviderRegistry()
registry.register_module(markdown_book)
print(registry.metadata_readers("md"))
print(registry.converters("md", "epub"))
```

## Transforms

A transform changes an intermediate book between import and export. Set `oeb_stage` or
`html_stage` to the stage it belongs to; stages run in a fixed order. Override
`applies_to_oeb` or `applies_to_html` to skip books that don't need it.

An HTML transform returns a new book and leaves the one it was given alone.

## See also

- `help(LiuXin_alpha_plugins.api.formats.CalibreMetadataReader)`, and likewise for each
  class above.
- [Plugin authoring API](../api.md#format-intermediates) for the two intermediates.
