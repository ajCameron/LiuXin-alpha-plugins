# Retired interfaces and migration sketches

> **PRE-ALPHA — EXPERIMENTAL SOFTWARE**
>
> These experimental contracts and examples are not suitable for production use or
> irreplaceable data. Use isolated environments and disposable copies. Experimental
> signatures may change within 0.2.x. SDK 0.2.0 is unreleased; publication remains
> deferred. Examples do not register plugins or activate missing hosts.

[Coverage/status overview](../contracts.md) · [Installation and runner](../../examples/contracts/README.md#run-every-contract-family)

The folder-store driver, generic abstract plugin ABCs and database-trigger family
remain retired. `FolderStoreBridge[LegacyLocationT, RowT]` is a read/identity migration
subset; its locations are deliberately different from modern Store locations.
`DatabaseTrigger[ConditionsT]` preserves historical hooks without a dispatcher.
RetiredPluginMigration records a decision rather than reviving another base class.

## Contracts

| Contract | Role |
| --- | --- |
| `RetiredPluginMigration` | Explicit replacement decision for a duplicate legacy abstract API. |
| `FolderStoreBridge` | Read/identity migration subset of the retired LocationDriver. |
| `DatabaseTrigger` | Historical author hooks only; SQL trigger ownership stays with database drivers. |

Import these names from `LiuXin_alpha_plugins.api.legacy`.
[Complete signatures and member docstrings](../../src/LiuXin_alpha_plugins/api/legacy.py)
are also available through Python `help()`; protocols have no default implementation.

## Ownership, failures and integration

The folder example maps a distinct LegacyPath through immutable LegacyRows and
returns caller-owned BytesIO streams. The caller's TemporaryDirectory owns scratch
cleanup. It rejects path components and foreign store rows; its root parent stays
root. It creates no modern Store and implements no mutating folder-driver API.

The trigger example expands a local condition dictionary and records explicitly
invoked events without SQL, database transactions or automatic dispatch. The generic
API example examines GENERIC_PLUGIN_MIGRATION and chooses lifecycle plus domain
contracts. Neither example reinstalls retired functionality.

## Folder store driver

Current host status: **retired**. SDK status: **experimental**.

```sh
python -m liuxin_api_example.contract_walkthrough folder-store-driver
```

Expected output: `folder-store-driver: OK`. After installing the example distribution, this
recipe can also be run directly:

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from liuxin_api_example.contract_retired import folder_demo

with TemporaryDirectory() as directory:
    folder_demo(Path(directory))  # Owns scratch copies; no modern Store is created.
```

Before host integration: Migrate legacy locations explicitly to api.storage; do not reactivate the old interface.

## Abstract plugin api

Current host status: **retired**. SDK status: **experimental**.

```sh
python -m liuxin_api_example.contract_walkthrough abstract-plugin-api
```

Expected output: `abstract-plugin-api: OK`. After installing the example distribution, this
recipe can also be run directly:

```python
from LiuXin_alpha_plugins.api.legacy import GENERIC_PLUGIN_MIGRATION

decision = GENERIC_PLUGIN_MIGRATION
assert decision.family == "abstract-plugin-api"
assert decision.replacement == "api.application.ApplicationPlugin"
# Select domain contracts instead of resurrecting the duplicate abstract ABCs.
```

Before host integration: Use application lifecycle and domain contracts; keep duplicate generic ABCs retired.

## Database trigger

Current host status: **retired**. SDK status: **experimental**.

```sh
python -m liuxin_api_example.contract_walkthrough database-trigger
```

Expected output: `database-trigger: OK`. After installing the example distribution, this
recipe can also be run directly:

```python
from liuxin_api_example.contract_retired import TriggerSimulation

trigger = TriggerSimulation()
trigger.process_trigger_conditions()
assert trigger.trigger_conditions == {"after update": {"book_title"}}
trigger.pull(7, "books")
assert trigger.events == [(7, "books")]  # Local simulation only, no SQL execution.
```

Before host integration: Keep SQL triggers driver-owned; any future dispatch host must define transaction/retry semantics.

## Implementation and checks

Read the [example implementation](../../examples/contracts/src/liuxin_api_example/contract_retired.py)
and [family runner](../../examples/contracts/src/liuxin_api_example/contract_walkthrough.py).
The installed-wheel suite executes every family and every Python recipe above.
Concrete implementations are structurally type-checked; protocols are not used
as a source of inherited placeholder methods. Run failures propagate with a nonzero
exit code; the runner removes its temporary directory even on failure.
