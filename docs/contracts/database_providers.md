# Complete database replacement

> **PRE-ALPHA — EXPERIMENTAL SOFTWARE**
>
> These experimental contracts and examples are not suitable for production use or
> irreplaceable data. Use isolated environments and disposable copies. Experimental
> signatures may change within 0.2.x. SDK 0.2.0 is unreleased; publication remains
> deferred. Examples do not register plugins or activate missing hosts.

## Database providers

Current host status: **active**. SDK status: **experimental**.

Validate whole-facade semantics and native object/value compatibility; entry points must be installed in every worker environment.

A database provider replaces the complete `Database` facade. The `database_provider`
selector chooses the facade; `db_type` still chooses its underlying driver.
The builtin `python` provider uses LiuXin's existing Database, including SQLite,
APSW and PostgreSQL driver selection. Importing the SDK does not load the host,
select a provider or open a database.

The experimental contracts are:

- `api.database.facade.DatabaseAPI`: the complete facade ABC and its operation mixins.
- `api.database.providers.DatabaseFactoryAPI`: constructor keyword contract.
- `DatabaseProviderRegistration`: immutable lazy factory declaration.
- `DatabaseRuntimeAPI`: optional `configure_maintenance(enabled=...)` hook.
- `DatabaseMaintenanceRuntimeAPI`: optional `get_maintenance_runtime(plugins=...)` hook.

## Authoring

Implement the facade in Python, Rust or another language. Its six type parameters
are the row, driver-wrapper, metadata-SQL-helper, storage, maintenance and storage
bootstrap-report types. They keep the SDK independent of host implementations.
Driver and macro interfaces remain the separate existing SDK contracts. The
host's old `databases.api.database_api` paths re-export these canonical contracts
with host type bindings for static consumers.

A native type need not inherit the Python `Database`. It may explicitly declare
conformance with `DatabaseAPI.register(NativeDatabase)` for nominal checks, after
passing the relevant facade/driver/row behavior tests. ABC registration does not
implement or validate any operations. Host consumers still need all the public
operations and compatible values they use, including transaction, schema, row,
error and resource-ownership semantics. Matching method names alone is insufficient.
The case-sensitivity aliases are abstract in the pure contract; the Python host
supplies their implementations.

Publish a small Python factory accepting every `DatabaseFactoryAPI` keyword. It
must reject unsupported driver/create/repair options explicitly. Do not silently
ignore requested behavior. A plugin can bundle multiple driver implementations;
`db_type` and `existing_driver` retain their independent meaning.

```toml
[project.entry-points."liuxin.database_providers"]
rust = "my_rust_bridge:open_database"
```

Only the selected factory is imported. Unknown selectors, duplicate installed
names, import failures and constructor failures propagate without Python fallback.
In the host:

```python-console
from LiuXin_alpha.core.library_services import LibraryServices

with LibraryServices.open(
    database_path="catalogue.sqlite",
    database_provider="rust",
    db_type="SQLite",
    enable_storage_manager=False,
    enable_maintenance=False,
    repair_bootstrap_rows=False,
) as services:
    database = services.database
```

`create_core` and `databases.providers.open_database` accept the same selector.
Calling `databases.database.Database(...)` directly remains an explicit request
for the Python implementation. The hook does not require changing legacy direct
callers or replacing that class with a global proxy.

For application-controlled registration use
`register_database_provider("rust", factory_module="my_rust_bridge",
factory_attr="open_database", aliases=("native",))`. Registrations are immutable,
atomic and process-local. Install entry points for workers in fresh processes;
otherwise repeat application registrations in every worker before opening a graph.
Names are trimmed and case-folded. An existing name cannot be redirected.

## Lifetime and workers

The factory owns resources acquired during construction and unwinds them on
failure. An injected `existing_driver` stays caller-owned if construction fails.
After a successful return the caller owns the facade. `LibraryServices` closes
an owned database after its dependent services, and never closes a borrowed one.
Its selected object is retained without an identity-changing wrapper or a forced
attribute assignment; slotted extension classes are supported.

Core captures the provider with its connection metadata and gives workers fresh
copies. For a separately opened, borrowed database, pass `database_provider` to
`LibraryServices.open`, `create_core` or `CoreServices`, or expose a
`database_provider` attribute on the facade. Without either, borrowed connections
use the historical `python` default. Provider selection is captured for the
session; changing object attributes later does not redirect queued work.

The library composes storage separately and requires writable `storage` and
`storage_bootstrap_report` attributes when that service is enabled. Maintenance
is optional: supply the public hook, inject an existing service, or open with
`enable_maintenance=False`. `configure_maintenance(enabled=False)` detaches the
owned callbacks during cleanup. Catalogue maintenance extensions use
`get_maintenance_runtime(plugins=...)`; the host does not inspect native driver internals to
attach them. The host supplies its catalogue plugins to this hook; the provider
owns the returned runtime. Further optional features must satisfy their own service contracts.

## Rust prototype

The sibling `LiuXin-alpha-rust` project currently documents an independent
`liuxin_alpha_rust.database_provider.open_database(path)` with native Database and
Row objects. Its documented surface opens existing SQLite catalogues, does not
create/migrate/seed them or attach maintenance, and is not the complete host
facade. It therefore needs a factory adapter and remaining contract work before
advertising this entry point. The host does not automatically register it.
Consult that project's `docs/DATABASE_PROVIDER.md` and generated contract
inventory for its evolving implementation status and SQLite integration limits.

## Offline declaration example

```python
from LiuXin_alpha_plugins.api.database.providers import DatabaseProviderRegistration

registration = DatabaseProviderRegistration("rust", "my_rust_bridge", "open_database")
assert registration.canonical_name == "rust"
```

Run the installed offline example with `python -m liuxin_api_example.contract_walkthrough database-providers`.
