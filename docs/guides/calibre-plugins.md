# Calibre-style plugins

> **PRE-ALPHA — EXPERIMENTAL SOFTWARE.** This is not suitable for production use or
> irreplaceable data, and interfaces may change before 0.3.

LiuXin grew out of calibre and still runs plugins written in calibre's style. Use this
page to add a metadata reader that LiuXin uses today, or to bring over a calibre plugin.

**Status:** experimental in this SDK. For new work, use the newer contract where there is
one:

| Calibre plugin type | In LiuXin |
| --- | --- |
| Metadata reader | [Register it in code](#a-metadata-reader), as below |
| Metadata writer, conversion input or output | Works from a [ZIP file](#zip-plugins). The newer [format contracts](formats.md) aren't used by LiuXin yet |
| Metadata source (online) | Write a [Provider](providers.md). For identifying books and fetching covers, a calibre-style source works from a ZIP file |
| File type (runs on import or conversion) | Works from a ZIP file |
| Interface action, preferences page, viewer, store | No graphical interface to run them yet |
| Device driver, catalogue exporter | No host. See [contract coverage](../contracts.md) |

Most calibre plugins need changes, because they import from `calibre`. Replace those
imports with ones from `LiuXin_alpha` or this SDK.

## A metadata reader

This reader adds titles and authors from Markdown files. The parsing is separate from the
class, so that it can be tested without LiuXin.

`markdown_reader.py`:

```python
"""Read the title and authors from Markdown front matter."""

from typing import Any, BinaryIO

from LiuXin_alpha_plugins.file_hooks import MetadataReaderPluginBase


def read_front_matter(text: str) -> dict[str, str]:
    """Return the ``name: value`` lines between two ``---`` lines."""
    lines = text.splitlines()
    if lines[:1] != ["---"] or "---" not in lines[1:]:
        return {}
    found: dict[str, str] = {}
    for line in lines[1 : lines.index("---", 1)]:
        name, colon, value = line.partition(":")
        if colon and value.strip():
            found[name.strip().lower()] = value.strip()
    return found


class MarkdownReader(MetadataReaderPluginBase):
    name = "Read Markdown metadata"
    description = "Read the title and authors from Markdown front matter"
    author = "Your Name"
    version = (1, 0, 0)
    file_types = {"md"}

    def get_metadata(self, stream: BinaryIO, ftype: str) -> Any:
        from LiuXin_alpha.metadata.book.base import calibreMetaInformation

        found = read_front_matter(stream.read().decode("utf-8-sig", "replace"))
        authors = [name.strip() for name in found.get("author", "Unknown").split("&")]
        return calibreMetaInformation(found.get("title", "Unknown"), authors)
```

`test_markdown_reader.py`:

```python
import pytest

from markdown_reader import MarkdownReader, read_front_matter


def test_front_matter():
    text = "---\ntitle: Kindred\nauthor: Octavia E. Butler\n---\nText: here"
    assert read_front_matter(text) == {
        "title": "Kindred",
        "author": "Octavia E. Butler",
    }


@pytest.mark.parametrize("text", ["", "Just text", "---\ntitle: never closed"])
def test_no_front_matter(text):
    assert read_front_matter(text) == {}


def test_the_reader_says_what_it_is():
    reader = MarkdownReader(None)
    assert reader.plugin_type == "Metadata reader"
    assert reader.supported_platforms == ["windows", "osx", "linux"]
```

- `get_metadata` gets an open binary stream. Read it, but don't close it.
- Return LiuXin's metadata object. The reader needs LiuXin when it runs, so depend on
  `liuxin-alpha` if you publish it.
- `file_types` holds extensions in lower case without a dot.
- Set `author` and `version`. Otherwise you get calibre's.

Register it before LiuXin reads any files, in every process that reads them:

```python
# Inside LiuXin
from pathlib import Path

from markdown_reader import MarkdownReader

from LiuXin_alpha.metadata.file_sources import (
    get_metadata,
    register_metadata_reader_plugin,
)

register_metadata_reader_plugin(MarkdownReader)

Path("book.md").write_text("---\ntitle: Kindred\n---\n", encoding="utf-8")
print(get_metadata("book.md").title)
```

LiuXin then uses it for its own file inspection too. Installing the package, or a ZIP
file, does not register a reader by itself.

## ZIP plugins

A ZIP plugin is one `.zip` file with a class inside it. LiuXin unpacks and runs it, as
calibre does. LiuXin is moving to ordinary Python packages, so only use this for a type
that has no other way in.

The archive needs these at its top level:

- `__init__.py`, containing your plugin class;
- an empty file called `plugin-import-name-NAME.txt`. `NAME` is a Python name of your
  choice. With it, your files can import each other: `from .helper import thing`.

This one prints the name of each Markdown file that is imported:

```python
# Inside LiuXin
from zipfile import ZipFile

from LiuXin_alpha.file_formats.plugin_runtime import run_plugins_on_import
from LiuXin_alpha.plugins.application import add_plugin, remove_plugin

PLUGIN = """
from LiuXin_alpha.plugins.file_types import FileTypePlugin


class AnnounceMarkdown(FileTypePlugin):
    name = "Announce Markdown"
    description = "Print the name of each Markdown file that is imported"
    author = "Your Name"
    version = (1, 0, 0)
    supported_platforms = ["windows", "osx", "linux"]
    file_types = {"md"}
    on_import = True

    def run(self, path_to_ebook):
        print("Importing", path_to_ebook)
        return path_to_ebook
"""

with ZipFile("announce.zip", "w") as archive:
    archive.writestr("__init__.py", PLUGIN)
    archive.writestr("plugin-import-name-announce_markdown.txt", "")

add_plugin("announce.zip")
run_plugins_on_import("book.md")
remove_plugin("Announce Markdown")
```

- `add_plugin` copies the file and runs its code straight away. Only add plugins that you
  trust.
- In a ZIP plugin, inherit from LiuXin's class, as here, and not from the SDK's. Some
  versions of LiuXin don't recognise the SDK's.
- `run` returns the path to use from then on: the original, or a changed copy made with
  `self.temporary_file(".md")`. Don't change the original.
- The name must be unique. It is how people turn the plugin on and off.

## Contracts for each type

The SDK describes every calibre-style type, with an example of each. These pages are for
reference and don't cover installation:

- [File hooks, readers and writers](../contracts/file_hooks.md)
- [Conversion](../contracts/conversion.md)
- [Online metadata sources](../contracts/metadata_sources.md)
- [Interface actions, viewers and stores](../contracts/application_ui.md)
- [All the rest](../contracts.md#family-guides-and-runnable-examples)
