# Database drivers

> **PRE-ALPHA — EXPERIMENTAL SOFTWARE.** This is not suitable for production use or
> irreplaceable data, and interfaces may change before 0.3. Never test a database
> plugin on a catalogue you want to keep.

LiuXin keeps its catalogue in SQLite or PostgreSQL. A driver plugin adds another database,
or changes how an existing one is used.

**Status:** stable contracts, by decision, while the database layer settles.
[Register the driver in code](#register-it).

**This is by far the biggest kind of plugin.** A driver has about 150 operations, and
LiuXin relies on details of transactions, locks and schema that no short guide can cover.
Before starting, check that you need one:

| You want to | Do this instead |
| --- | --- |
| Read another program's database of books | Write a [Provider](providers.md) |
| Keep calculated data up to date | Write a [maintenance plugin](maintenance.md) |
| Tune SQLite or PostgreSQL | [Extend LiuXin's driver](#extend-an-existing-driver) |
| Replace LiuXin's whole database layer | See [database providers](../contracts/database_providers.md) |

## Extend an existing driver

Subclass one of LiuXin's drivers and change only what you need. This one waits longer for
locks:

`patient_sqlite.py`:

```python
# Inside LiuXin
"""LiuXin's SQLite driver, waiting up to a minute for a locked file."""

from LiuXin_alpha.databases.database_driver_plugins.SQLite.databasedriver import (
    DatabaseDriver as SQLiteDriver,
)


class DatabaseDriver(SQLiteDriver):
    def get_connection(self):
        connection = super().get_connection()
        connection.execute("PRAGMA busy_timeout = 60000")
        return connection
```

This imports LiuXin and depends on its internals. Pin the exact LiuXin version you tested.

## Register it

Register the driver by import path, before opening a catalogue. Do it in every process,
because LiuXin's workers open the catalogue too.

```python
# Inside LiuXin
from LiuXin_alpha.core.factory import create_core
from LiuXin_alpha.databases.database_driver_plugins.registry import (
    register_database_driver,
)

SQLITE = "LiuXin_alpha.databases.database_driver_plugins.SQLite.databasedriver"
register_database_driver(
    "patient-sqlite",
    driver_module="patient_sqlite",
    direct_access_module=SQLITE,
    builder_module=(
        "LiuXin_alpha.utils.calibre_compat.database_generator.database_generator"
    ),
)

core = create_core(
    database_path="test.sqlite",
    db_type="patient-sqlite",
    create=True,
    start_jobs=False,
)
print(core.query("health", {})["core_version"])
core.shutdown()
```

`driver_module` must have a class called `DatabaseDriver`, unless you give `driver_attr`.
`builder_module` creates new catalogues. Registering a name again replaces it, including
LiuXin's own, so choose a new name.

## Write one from scratch

1. **Read the contract.** Start with
   `help(LiuXin_alpha_plugins.api.database.DatabaseDriverAPI)`.
2. **Subclass `DatabaseDriverBase`** from `LiuXin_alpha_plugins.databases`. It leaves every
   real operation to you and lists the missing ones when you create it.
3. **Subclass the macros too.** LiuXin sends larger operations, such as deleting a tree,
   through the macros in the same contract, so that each database can do them well.
4. **Declare what works** in the driver's capabilities. LiuXin refuses an operation that
   isn't declared, which is much better than a wrong answer.
5. **Run LiuXin's own tests against it.** They cover SQLite and PostgreSQL and are the
   real definition of correct behaviour. Look in `tests/databases` in the LiuXin
   repository.

Rules that matter most:

- **Either a change happens completely or not at all.** A failure must undo everything
  since the start of the transaction.
- **Someone else may own the transaction.** Don't commit or close a connection that you
  were given.
- **Quote names and pass values separately.** Never build SQL from a value.
- **Raise the contract's errors** from `api.database.errors`, with the original as the
  cause.

`DatabaseDriverTemplate` in `examples/contracts` shows the shape. It is not a working
driver.
