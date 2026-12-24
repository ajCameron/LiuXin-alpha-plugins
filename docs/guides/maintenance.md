# Maintenance plugins: keeping derived data up to date

> **PRE-ALPHA — EXPERIMENTAL SOFTWARE.** This is not suitable for production use or
> irreplaceable data, and interfaces may change before 0.3. Only install a maintenance
> plugin in a catalogue that you can throw away.

A maintenance plugin watches tables and updates something calculated from them, such as a
count, a summary or a search index. LiuXin records each change to a row and passes it to
your plugin.

**Status:** stable contract, but you must [attach the plugin in code](#connect-it-to-liuxin).
The normal LiuXin programs don't load extra maintenance plugins yet.

> **Installing one changes the catalogue.** If LiuXin later opens that catalogue without
> your plugin:
>
> - *lazy* work piles up, waiting for the plugin to return;
> - with a *prompt* plugin, **every change to the tables it watches is refused**.
>   Disabling the plugin does not help.
>
> To recover, [uninstall the plugin](#uninstalling). Use lazy mode unless you are
> certain, and test on a copy.

## A complete plugin

This one keeps the number of words in each Work's title.

`title_words.py`:

```python
"""Keep a word count for the title of every Work."""

import json
from collections.abc import Hashable, Iterable

from LiuXin_alpha_plugins.api.maintenance import (
    MaintenanceEvent,
    MaintenancePluginContext,
    MaintenancePluginResult,
    RowChangeEvent,
)
from LiuXin_alpha_plugins.maintenance import MaintenancePluginBase


class TitleWords(MaintenancePluginBase):
    """Store ``{"words": 3}`` for each Work, or remove it when the Work goes."""

    name = "example.title-words"
    version = "1"
    tables = ("works",)

    def coalesce_key(self, event: MaintenanceEvent) -> Hashable | None:
        # One recount covers every earlier change to the same Work.
        return event.row_id if isinstance(event, RowChangeEvent) else None

    def handle_events(
        self, context: MaintenancePluginContext, events: Iterable[MaintenanceEvent]
    ) -> MaintenancePluginResult:
        connection = context.connection
        assert connection is not None
        handled = 0
        for event in events:
            handled += 1
            if not isinstance(event, RowChangeEvent):
                continue
            key = (self.name, str(event.row_id))
            work = connection.execute(
                "SELECT work_title FROM works WHERE work_id = ?", (event.row_id,)
            ).fetchone()
            connection.execute(
                "DELETE FROM maintenance_projections "
                "WHERE plugin_id = ? AND projection_key = ?",
                key,
            )
            if work is not None:
                words = json.dumps({"words": len((work[0] or "").split())})
                connection.execute(
                    "INSERT INTO maintenance_projections "
                    "(plugin_id, projection_key, value_json, revision) "
                    "VALUES (?, ?, ?, ?)",
                    (*key, words, event.change_id),
                )
        return MaintenancePluginResult(handled=handled)
```

`test_title_words.py`:

```python
import sqlite3

import pytest

from LiuXin_alpha_plugins.api.maintenance import (
    MaintenancePluginContext,
    RowChangeEvent,
)
from title_words import TitleWords


@pytest.fixture
def connection():
    connection = sqlite3.connect(":memory:")
    connection.executescript("""
        CREATE TABLE works (work_id INTEGER PRIMARY KEY, work_title TEXT);
        CREATE TABLE maintenance_projections (
            plugin_id TEXT, projection_key TEXT, value_json TEXT, revision INTEGER,
            PRIMARY KEY (plugin_id, projection_key));
        INSERT INTO works VALUES (1, 'Parable of the Sower');
    """)
    yield connection
    connection.close()


def send(connection, *operations):
    events = [
        RowChangeEvent("works", 1, change_id=number, operation=operation)
        for number, operation in enumerate(operations, start=1)
    ]
    context = MaintenancePluginContext(db=None, connection=connection)
    result = TitleWords().handle_events(context, events)
    assert result.handled == len(events)
    return connection.execute(
        "SELECT value_json, revision FROM maintenance_projections"
    ).fetchall()


def test_counts_words(connection):
    assert send(connection, "insert") == [('{"words": 4}', 1)]


def test_repeating_a_delivery_changes_nothing(connection):
    assert send(connection, "insert") == send(connection, "insert")


def test_a_deleted_work_loses_its_count(connection):
    send(connection, "insert")
    connection.execute("DELETE FROM works")
    assert send(connection, "delete") == []


def test_changes_to_one_work_are_merged():
    plugin = TitleWords()
    first, second = (
        RowChangeEvent("works", 1, change_id=number, operation="update")
        for number in (1, 2)
    )
    assert plugin.coalesce_key(first) == plugin.coalesce_key(second)
```

## Rules for `handle_events`

- **Use only `context.connection`.** Don't commit, roll back, close it or open another.
  LiuXin commits your changes together with its record that the work is done.
- **Account for every event.** Set `handled` to the number you received, including any you
  ignored. Any other result undoes the whole batch.
- **Read the current row** and don't rely on the event. The event has only ID columns
  from before and after, and the row may have changed again or gone.
- **Expect the same event twice.** Recalculate a value; don't add to it.
- **Raise if you can't finish.** Lazy work is retried, `retry_limit` times.
- **Only read and change rows.** You can't create tables. Keep results in
  `maintenance_projections`, as here.
- **Don't touch files or the network.** Those effects can't be undone with the
  transaction. Start a [job](jobs.md) for slow work.

## Lazy or prompt

| | Lazy (default) | Prompt |
| --- | --- | --- |
| Runs | Later, in a worker | Inside the change itself |
| If it fails | Retried; the change stays | The change fails too |
| Until it runs | Your data may be out of date | Always up to date |
| Suits | Counts, summaries, indexes | Only what must never be wrong |

Keep prompt work tiny: someone is waiting for it. To show whether lazy data is current,
store `event.change_id` with it, as the example does.

## Other declarations

- `dependencies` names plugins that must run first.
- `priority` orders plugins that don't depend on each other; the highest goes first.
- `wants_event` drops events you don't need. It must be quick and return a real `bool`.
- `coalesce_key` marks events as duplicates; only the last one with each key is kept.

## Uninstalling

This needs a LiuXin built after 24 December 2026, but not your plugin's code. The first
command only shows what would be removed; the second removes it:

```console
liuxin maintenance uninstall example.title-words --database /path/catalog.sqlite
liuxin maintenance uninstall example.title-words --database /path/catalog.sqlite --yes
```

It permanently deletes the plugin's registration, waiting work and
`maintenance_projections` rows. Anything your plugin wrote to other tables stays. If
another installed plugin depends on this one, uninstall that one first.

## Changing an installed plugin

LiuXin refuses to run a plugin whose declaration differs from the one installed. If you
change its tables, mode, dependencies or meaning, raise `version` and list the versions
you can upgrade from:

```python
from LiuXin_alpha_plugins.api.maintenance import MaintenancePluginUpgrade

upgrades = (MaintenancePluginUpgrade(from_version="1", replay_pending=True),)
```

`replay_pending=True` says that the new version understands work recorded for the old one.
Pass `migrate` if stored values need changing. Someone then applies the upgrade
explicitly; it never happens by itself.

## Connect it to LiuXin

Attach your plugin before anything else opens the catalogue. Include LiuXin's own two
plugins, because a catalogue has only one set.

```python
# Inside LiuXin
from title_words import TitleWords

from LiuXin_alpha.catalog.maintenance import WorkRevisionPlugin, WorkSummaryPlugin
from LiuXin_alpha.core.factory import create_core
from LiuXin_alpha.databases.database import Database
from LiuXin_alpha.databases.maintenance.runtime import MaintenanceRuntime

database = Database({"database_path": "test.sqlite"}, create=True, backup=False)
runtime = MaintenanceRuntime(
    database, (WorkRevisionPlugin(), WorkSummaryPlugin(), TitleWords())
)
runtime.install()  # Changes the catalogue

core = create_core(database=database, start_jobs=False)
try:
    core.command("metadata.create", {"level": "work", "data": {"title": "Kindred"}})
    waiting = [
        work["obligation_id"]
        for work in runtime.status()["pending"]
        if work["plugin_id"] == TitleWords.name
    ]
    print(runtime.deliver(TitleWords.name, waiting))
finally:
    core.shutdown()
```

A Core built this way has no background worker, so the example delivers the work itself.
