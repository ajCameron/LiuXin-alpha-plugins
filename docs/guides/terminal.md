# Terminal browser commands

> **PRE-ALPHA — EXPERIMENTAL SOFTWARE.** This is not suitable for production use or
> irreplaceable data, and interfaces may change before 0.3.

LiuXin's terminal browser is the interactive program where you type commands such as
`tables` or `show`. You can add commands to it.

**Status:** commands are stable; session hooks are experimental. The browser doesn't look
for installed plugins, so you start it from [a small script of your own](#use-it).

To add a command to `liuxin` itself, write a [CLI command](cli-commands.md) instead. That
is easier to share, because installing the package is enough.

## A complete command

`find_command.py`:

```python
"""Add ``find TEXT`` to the terminal browser."""

from typing import Any, Protocol

from LiuXin_alpha_plugins.api.terminal import TerminalCommandAPI


class Core(Protocol):
    def query(self, name: str, payload: dict[str, Any] | None = None) -> Any: ...


class Browser(Protocol):
    """The parts of the browser that this command uses."""

    @property
    def core(self) -> Core: ...

    def emit(self, text: str) -> None: ...


class FindCommand(TerminalCommandAPI[Browser]):
    name = "find"
    aliases = ("f",)
    summary = "Find books by title"
    usage = "find TEXT"

    def execute(self, browser: Browser, args: list[str]) -> bool:
        if not args:
            browser.emit(f"Usage: {self.usage}")
            return True
        found = browser.core.query("browse.works", {"text": " ".join(args)})
        for work in found["records"]:
            browser.emit(work["title"])
        if not found["records"]:
            browser.emit("Nothing found")
        return True
```

`test_find_command.py`:

```python
from types import SimpleNamespace

from find_command import FindCommand


def run(*args, titles=()):
    lines = []
    records = [{"title": title} for title in titles]
    browser = SimpleNamespace(
        emit=lines.append,
        core=SimpleNamespace(query=lambda name, payload: {"records": records}),
    )
    assert FindCommand().execute(browser, list(args)) is True
    return lines


def test_find():
    assert run("kin", titles=["Kindred"]) == ["Kindred"]
    assert run("zzz") == ["Nothing found"]
    assert run() == ["Usage: find TEXT"]
```

- `args` holds the words typed after the command's name.
- **Return True to keep the session open.** False ends it, and so does returning nothing.
- Write with `browser.emit`, not `print`, so that output reaches the windowed interface.
- If something goes wrong, raise an exception. An interactive session shows it and
  carries on; `run_commands` stops.
- Set `mutates_data = True` if the command changes the catalogue, so that the browser
  refreshes afterwards.
- Set `group = "add"` to make it `add NAME`. With `expose_direct = False` it only works
  with its group.
- Names and aliases must be free; adding one that exists is an error.

Describe only the parts of the browser you use, as `Browser` does here. Your plugin then
needs neither LiuXin's code nor its types.

## Session hooks

Subclass `TerminalLifecyclePluginBase` from `LiuXin_alpha_plugins.terminal` to act when a
session starts (`on_startup`) or ends (`on_shutdown`, with a `reason`). Override only the
one you need.

## Use it

```python
# Inside LiuXin
from find_command import FindCommand

from LiuXin_alpha.core.factory import create_core
from LiuXin_alpha.surfaces.terminal.browser import TextDatabaseBrowser

core = create_core(database_path="test.sqlite", create=True, start_jobs=False)
try:
    browser = TextDatabaseBrowser(core)
    browser.register_command(FindCommand())
    browser.run_commands(["find Kindred"])  # or browser.run() to type commands
finally:
    core.shutdown()
```

Pass session hooks as `TextDatabaseBrowser(core, lifecycle_plugins=[...])`.
