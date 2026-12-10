# Cache backends and child ports

> **PRE-ALPHA — EXPERIMENTAL SOFTWARE**
>
> These experimental contracts and examples are not suitable for production use or
> irreplaceable data. Use isolated environments and disposable copies. Experimental
> signatures may change within 0.2.x. SDK 0.2.0 is unreleased; publication remains
> deferred. Examples do not register plugins or activate missing hosts.

[Coverage/status overview](../contracts.md) · [Installation and runner](../../examples/contracts/README.md#run-every-contract-family)

`StorageCache[DatabaseT, TableT, LinkT, FieldT, TableKindT]` covers the public backend
surface, not the composed application CacheAPI. Supply actual host types for the
borrowed database, table/field children and cardinality enum. TableT must cover all
returned base/main tables; LinkT can cover multiple cardinalities. Factory and
registration records are passive and do not change the explicit host registry.

## Contracts

| Contract | Role |
| --- | --- |
| `CacheCapabilitiesView` | Read-only freshness declarations compatible with capability records. |
| `CacheCapabilities` | Defaults describe snapshots. Flags are declarations, not verified guarantees. |
| `CacheRegistration` | Passive counterpart of the existing registry record; registration is explicit. |
| `CacheFactory` | Declare construction with a borrowed DatabaseT and a concrete CacheT. |
| `StorageCache` | Complete public backend method surface, excluding constructor/private helpers. |
| `CacheTable` | Common child loading port. The borrowed catalog may be detached by its parent. |
| `MainTable` | Declare scalar main-table access with explicit database/value types. |
| `CacheField` | Common child refresh port; cardinality-specific getters/updates remain generic. |
| `LinkTable` | Link identity port. Cardinality-specific update batches are not redefined. |

Import these names from `LiuXin_alpha_plugins.api.caches`.
[Complete signatures and member docstrings](../../src/LiuXin_alpha_plugins/api/caches.py)
are also available through Python `help()`; protocols have no default implementation.

## Ownership, failures and integration

Construction, initialization, loading and readiness are distinct. Ordinary live
reads and live held children are separate capabilities. Snapshot children may
retain old data after a parent refresh; callers must reacquire them when required.
Invalidate dependencies when rows or links change; link-row IDs are not book IDs.
Never close the borrowed database through close, detach_db or query_view.

`ScalarCache` is a complete scalar-only backend example with mapping children and
no links: unsupported relationship operations raise KeyError. `Titles`, `TitleField`
and `OneLink` separately demonstrate the common child protocols, including detached
row snapshots and cached removal without database deletion. They are not a complete
cardinality mutation system. The host still owns update batches, coordination and
transactions; capability/registration records need adaptation before promotion.

## Cache backends

Current host status: **active**. SDK status: **experimental**.

```sh
python -m liuxin_api_example.contract_walkthrough cache-backends
```

Expected output: `cache-backends: OK`. After installing the example distribution, this
recipe can also be run directly:

```python
from liuxin_api_example.contract_cache import MemoryCatalogue, cache_factory

db = MemoryCatalogue({1: "Before"})
cache = cache_factory()(db)
cache.read()
child = cache.get_main_table("books")
db.titles[1] = "After"
cache.invalidate_ids("books", [1])
assert cache.get_cached_value(1, "title") == "After"
assert child[1] == "Before"
cache.close()
assert not db.closed
```

Before host integration: Adapt the three builtin backends; verify child cardinalities, reload/invalidation and borrowed database ownership.

## Implementation and checks

Read the [example implementation](../../examples/contracts/src/liuxin_api_example/contract_cache.py)
and [family runner](../../examples/contracts/src/liuxin_api_example/contract_walkthrough.py).
The installed-wheel suite executes every family and every Python recipe above.
Concrete implementations are structurally type-checked; protocols are not used
as a source of inherited placeholder methods. Run failures propagate with a nonzero
exit code; the runner removes its temporary directory even on failure.
