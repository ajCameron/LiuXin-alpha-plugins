# CLI commands and manual pages

> **PRE-ALPHA — EXPERIMENTAL SOFTWARE.** This is not suitable for production use or
> irreplaceable data, and interfaces may change before 0.3.

A command plugin adds commands to `liuxin`, such as `liuxin reading find`. This guide
covers what [Your first plugin](first-plugin.md) leaves out: groups, arguments, settings
and the catalogue.

**Status:** stable. LiuXin finds installed commands and manual pages by itself.

## A group with a command

Put related commands in a group, so that they share one name at the top level. This
package adds `liuxin reading find TEXT`, which searches the catalogue.

`pyproject.toml`:

```toml
[build-system]
requires = ["setuptools>=77.0.3"]
build-backend = "setuptools.build_meta"

[project]
name = "liuxin-reading"
version = "0.1.0"
description = "Reading tools for LiuXin"
requires-python = ">=3.14"
dependencies = ["liuxin-alpha-plugins>=0.2.0,<0.3"]

[project.entry-points."liuxin.extensions"]
reading = "liuxin_reading:extensions.json"

[tool.setuptools.packages.find]
where = ["src"]

[tool.setuptools.package-data]
liuxin_reading = ["extensions.json"]
```

`src/liuxin_reading/__init__.py`:

```python
"""Reading tools for LiuXin."""
```

`src/liuxin_reading/extensions.json`:

```json
{
  "version": 1,
  "contributions": [
    {
      "id": "reading",
      "point": "liuxin.cli.commands",
      "contract": "liuxin.cli.command.v1",
      "data": {"kind": "group", "name": "reading", "help": "Reading tools"},
      "provides": [
        {"id": "reading.commands", "contract": "liuxin.cli.command.v1"}
      ]
    },
    {
      "id": "find",
      "point": "reading.commands",
      "contract": "liuxin.cli.command.v1",
      "data": {
        "kind": "command",
        "name": "find",
        "help": "Find books by title",
        "context": "liuxin.cli.context.v1",
        "preferences": {
          "version": 1,
          "fields": {"limit": {"type": "integer", "default": 10, "minimum": 1}}
        },
        "arguments": [
          {"names": ["text"], "help": "Text to look for"},
          {"names": ["--limit", "-n"], "type": "integer", "help": "Most books to show"}
        ]
      },
      "implementation": "liuxin_reading.commands:find"
    }
  ]
}
```

`src/liuxin_reading/commands.py`:

```python
"""Commands in the ``liuxin reading`` group."""

import argparse

from LiuXin_alpha_plugins.api.cli import CliCommandContext


def find(args: argparse.Namespace, context: CliCommandContext) -> int:
    """Print matching titles. The exit code is 1 if there are none."""
    limit = args.limit or context.preferences.get("limit")
    core = context.open_core()
    works = core.query("browse.works", {"text": args.text, "limit": limit})["records"]
    for work in works:
        print(work["title"])
    context.logger.info("Found %d works", len(works))
    return 0 if works else 1
```

`tests/test_find.py`:

```python
import logging
from argparse import Namespace
from types import SimpleNamespace

from liuxin_reading.commands import find


class FakeCore:
    def __init__(self, titles):
        self.titles = titles
        self.asked = []

    def query(self, name, payload=None):
        self.asked.append((name, payload))
        return {"records": [{"title": title} for title in self.titles]}


def context(core):
    return SimpleNamespace(
        open_core=lambda: core,
        preferences={"limit": 10},
        logger=logging.getLogger("test"),
    )


def test_find_prints_titles_and_uses_the_saved_limit(capsys):
    core = FakeCore(["Kindred"])
    assert find(Namespace(text="kin", limit=None), context(core)) == 0
    assert capsys.readouterr().out == "Kindred\n"
    assert core.asked == [("browse.works", {"text": "kin", "limit": 10})]


def test_no_match_exits_with_1():
    assert find(Namespace(text="zzz", limit=5), context(FakeCore([]))) == 1
```

The group `provides` a point, and the command attaches to it. The point's ID is yours to
choose; start it with a name that belongs to you. Another package can add commands to
your group by attaching to the same point and depending on your package.

A group has no code or arguments of its own.

## Arguments

Each argument has `names` and may have `type`, `help`, `default`, `choices` and
`required`.

| You want | Declare |
| --- | --- |
| A required value by position | `{"names": ["text"]}` |
| An option with a value | `{"names": ["--limit", "-n"], "type": "integer"}` |
| A flag, false unless given | `{"names": ["--verbose"], "type": "boolean"}` |
| A fixed set of values | `{"names": ["--sort"], "choices": ["title", "date"]}` |
| An option that must be given | `{"names": ["--output"], "required": true}` |

- Types are `string` (the default), `integer`, `number` and `boolean`.
- An option needs a long name first. `--start-date` arrives as `args.start_date`.
- An option without a default arrives as None.
- Optional positional arguments, repeated values and custom types are not available.
- LiuXin adds its own connection options, such as `--database`, to commands that ask for
  a context. You can't reuse those names.

A command name uses lower-case letters, digits and single hyphens. It can't replace a
built-in command. If two packages add the same name at the same place, LiuXin uses
neither and says so.

## What the context gives you

| Member | Use it for |
| --- | --- |
| `preferences` | The command's saved settings |
| `open_core()` | The catalogue |
| `logger` | Diagnostics; keep results for `print` |
| `data_dir` | Files to keep; create the folder before you write to it |
| `cache_dir` | Files you can make again; create it too |
| `distribution`, `distribution_version` | Your package's name and version |

The context ends when your function returns. Don't pass it to a thread that outlives the
command.

The function is called with `(args, context)` only if the manifest has `"context":
"liuxin.cli.context.v1"`. Without that line it is called with `(args)`.

## Settings

List each setting under `preferences.fields`, with a `type` and usually a `default`. You
can also give `enum`, `minimum`, `maximum` and `min_length`; LiuXin refuses values that
don't fit. Types are those of arguments, plus `array` and `object`.

```python
context.preferences.get("limit")
context.preferences.set("limit", 25)
context.preferences.refresh()  # get() returns the old value until you do this
```

- **Offer a way to change them.** LiuXin has no command that edits another command's
  settings. Add an option such as `--save`, or a small `configure` command.
- **Settings belong to one command,** not to the package. They are kept when the package
  is upgraded or removed.
- **Raise `version`** if the meaning of a stored value changes.
- **Don't store passwords or keys.** Store the name of an environment variable.

## The catalogue

`open_core()` connects to the catalogue chosen by `--database`, `--core-endpoint` or
the person's default. It never creates one. LiuXin closes the connection for you.

- `query(name, payload)` reads. `command(name, payload)` can change things.
- `liuxin core api --database library.sqlite` lists every operation with its arguments.
- A connection may be to another machine, so don't assume that file paths match.

If a command only needs its settings, don't open Core; it then works without a
catalogue.

## Manual pages

Ship help for longer explanations. A page is a Markdown file and an entry in the same
manifest, as in [Your first plugin](first-plugin.md#2-declare-the-command). People read
it with `liuxin manual show`, and `liuxin manual search` finds it.

- Attach to `liuxin.manual.plugins`, with a topic that starts with `plugins.`.
- The file must be UTF-8 and at most 256 KiB.
- Pages stay readable when the command is disabled, so they are a good place for
  troubleshooting.

For a chapter of several pages, add a contribution with `"kind": "section"` that
`provides` a point, and attach pages to that. Each page's topic must start with the
section's topic and a dot.

## See also

- [Packaging, testing and installing](packaging.md), including why an editable install
  doesn't work.
- `help(LiuXin_alpha_plugins.api.cli.CliCommandContext)`.
