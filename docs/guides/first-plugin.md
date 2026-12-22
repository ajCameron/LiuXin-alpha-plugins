# Your first plugin

> **PRE-ALPHA — EXPERIMENTAL SOFTWARE.** This is not suitable for production use or
> irreplaceable data, and interfaces may change before 0.3.

In this tutorial you add a `liuxin isbn` command that checks an ISBN. You write four
small files, build a package, and install it into LiuXin. It needs no catalogue and no
network.

You need Python 3.14, LiuXin, and a wheel of this SDK. Until the SDK is on PyPI, build
the wheel from a checkout with `python -m build --wheel`.

## 1. Lay out the package

A LiuXin plugin is an ordinary Python package:

```text
liuxin-isbn-check/
├── pyproject.toml
├── src/liuxin_isbn_check/
│   ├── __init__.py
│   ├── commands.py
│   ├── extensions.json
│   └── manual.md
└── tests/test_isbn.py
```

`pyproject.toml`:

```toml
[build-system]
requires = ["setuptools>=77.0.3"]
build-backend = "setuptools.build_meta"

[project]
name = "liuxin-isbn-check"
version = "0.1.0"
description = "Check ISBNs from the LiuXin command line"
requires-python = ">=3.14"
dependencies = ["liuxin-alpha-plugins>=0.2.0,<0.3"]

[project.entry-points."liuxin.extensions"]
isbn-check = "liuxin_isbn_check:extensions.json"

[tool.setuptools.packages.find]
where = ["src"]

[tool.setuptools.package-data]
liuxin_isbn_check = ["extensions.json", "manual.md"]
```

Two parts matter to LiuXin:

- **The entry point** tells LiuXin where your manifest is. Although it looks like a
  Python import, it names a data file: `package:file.json`.
- **`package-data`** puts the manifest and the manual page into the wheel. If you leave
  it out, the package installs but LiuXin can't find the command.

`src/liuxin_isbn_check/__init__.py`:

```python
"""Check ISBNs from the LiuXin command line."""
```

## 2. Declare the command

The manifest says what the package adds. LiuXin reads it to build help and tab
completion, and does not import your code until someone runs the command.

`src/liuxin_isbn_check/extensions.json`:

```json
{
  "version": 1,
  "contributions": [
    {
      "id": "isbn",
      "point": "liuxin.cli.commands",
      "contract": "liuxin.cli.command.v1",
      "data": {
        "kind": "command",
        "name": "isbn",
        "help": "Check an ISBN",
        "context": "liuxin.cli.context.v1",
        "preferences": {
          "version": 1,
          "fields": {
            "show": {
              "type": "string",
              "enum": ["isbn13", "original"],
              "default": "isbn13"
            }
          }
        },
        "arguments": [
          {"names": ["number"], "help": "ISBN to check; hyphens are ignored"},
          {
            "names": ["--show"],
            "choices": ["isbn13", "original"],
            "help": "Which form of the number to print"
          },
          {
            "names": ["--save"],
            "type": "boolean",
            "help": "Remember --show for next time"
          }
        ]
      },
      "implementation": "liuxin_isbn_check.commands:run"
    },
    {
      "id": "isbn-manual",
      "point": "liuxin.manual.plugins",
      "contract": "liuxin.manual.topic.v1",
      "data": {
        "kind": "page",
        "topic": "plugins.isbn-check",
        "title": "Checking ISBNs",
        "summary": "Check the last digit of an ISBN",
        "file": "liuxin_isbn_check:manual.md"
      }
    }
  ]
}
```

There are two contributions: a command and a page for `liuxin manual`. Each has an `id`
of your choosing, the `point` it attaches to, and the `contract` it follows.

`src/liuxin_isbn_check/manual.md`:

```markdown
# Checking ISBNs

`liuxin isbn 0-306-40615-2` says whether the last digit is right. It accepts ISBN-10
and ISBN-13, with or without hyphens.
```

## 3. Write the command

LiuXin calls your function with the parsed arguments and a *context*, which holds the
command's settings, a logger, folders for its files and access to the catalogue. Return
0 for success; any other number becomes the exit code.

`src/liuxin_isbn_check/commands.py`:

```python
"""The ``liuxin isbn`` command."""

import argparse

from LiuXin_alpha_plugins.api.cli import CliCommandContext


def to_isbn13(number: str) -> str | None:
    """Return a valid ISBN as 13 digits, or None if it is not valid."""
    text = number.replace("-", "").replace(" ", "").upper()
    body, last = text[:-1], text[-1:]
    if not text.isascii() or not body.isdecimal() or last not in "0123456789X":
        return None
    if len(text) == 10:
        total = sum(int(digit) * (10 - i) for i, digit in enumerate(body))
        if "0123456789X"[-total % 11] != last:
            return None
        body = "978" + body
    elif len(text) != 13 or body[:3] not in ("978", "979"):
        return None
    check = str(-sum(int(d) * (3 if i % 2 else 1) for i, d in enumerate(body)) % 10)
    if len(text) == 13 and check != last:
        return None
    return body + check


def run(args: argparse.Namespace, context: CliCommandContext) -> int:
    """Check one ISBN. The exit code is 0 if it is valid and 1 if it is not."""
    show = args.show or context.preferences.get("show")
    if args.save:
        context.preferences.set("show", show)
    isbn = to_isbn13(args.number)
    if isbn is None:
        print(f"{args.number} is not a valid ISBN")
        return 1
    print(f"{isbn if show == 'isbn13' else args.number} is valid")
    return 0
```

The command only imports the SDK, never LiuXin itself. That keeps it testable on its
own.

## 4. Test it without LiuXin

The context can be a small stand-in, because the command only uses part of it. Here a
dictionary plays the role of the settings.

`tests/test_isbn.py`:

```python
from argparse import Namespace
from types import SimpleNamespace

import pytest

from liuxin_isbn_check.commands import run, to_isbn13


def context(show="isbn13"):
    return SimpleNamespace(preferences={"show": show})


@pytest.mark.parametrize(
    ("number", "expected"),
    [
        ("0-306-40615-2", "9780306406157"),
        ("080442957X", "9780804429573"),
        ("978-0-306-40615-7", "9780306406157"),
        ("0-306-40615-3", None),
        ("X", None),
        ("", None),
    ],
)
def test_to_isbn13(number, expected):
    assert to_isbn13(number) == expected


def test_the_saved_setting_is_used_unless_an_option_overrides_it(capsys):
    args = Namespace(number="0-306-40615-2", show=None, save=False)
    assert run(args, context("original")) == 0
    assert capsys.readouterr().out == "0-306-40615-2 is valid\n"
    args.show = "isbn13"
    assert run(args, context("original")) == 0
    assert capsys.readouterr().out == "9780306406157 is valid\n"


def test_a_bad_number_exits_with_1():
    args = Namespace(number="123", show=None, save=False)
    assert run(args, context()) == 1
```

Run it with `PYTHONPATH=src python -m pytest` in an environment that has the SDK.

## 5. Build and install it

```sh
python -m build --wheel
python -m pip install dist/liuxin_isbn_check-0.1.0-py3-none-any.whl
```

Install into the environment that runs LiuXin. Then:

```console
$ liuxin isbn 0-306-40615-2
9780306406157 is valid
$ liuxin isbn 0-306-40615-2 --show original --save
0-306-40615-2 is valid
$ liuxin isbn 0-306-40615-2
0-306-40615-2 is valid
$ liuxin manual show plugins.isbn-check
```

> **Don't use `pip install -e`.** LiuXin only reads manifests that belong to the
> installed package, and an editable install doesn't include them. The command is
> missing with no error message. Rebuild and reinstall the wheel after each change.

If the command doesn't appear, ask LiuXin why:

```sh
liuxin plugins list --family extension --json
```

A manifest it could not use is listed with a `reason`.

## Where next

- [CLI commands](cli-commands.md): groups, all argument types, settings, and reaching
  the catalogue.
- [Packaging, testing and installing](packaging.md): LiuXin's own installer, upgrades
  and rollback.
- [Choose a plugin type](README.md): everything else you can write.
