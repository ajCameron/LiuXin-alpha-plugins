# Catalogue export proposals

> **PRE-ALPHA — EXPERIMENTAL SOFTWARE**
>
> These experimental contracts and examples are not suitable for production use or
> irreplaceable data. Use isolated environments and disposable copies. Experimental
> signatures may change within 0.2.x. SDK 0.2.0 is unreleased; publication remains
> deferred. Examples do not register plugins or activate missing hosts.

[Coverage/status overview](../contracts.md) · [Installation and runner](../../examples/contracts/README.md#run-every-contract-family)

`CatalogueExporter[OptionsT, DatabaseT]` preserves the retained run hook, with
string selection IDs and an optional ExportNotification callback. Catalogue
implementations are unavailable in the host; this is not a working exporter service.

## Contracts

| Contract | Role |
| --- | --- |
| `ExportNotification` | Describe a borrowed export progress callback with a fractional completion value. |
| `CatalogueExporter` | Retained CatalogPlugin.run shape, not a working export service. |

Import these names from `LiuXin_alpha_plugins.api.catalogues`.
[Complete signatures and member docstrings](../../src/LiuXin_alpha_plugins/api/catalogues.py)
are also available through Python `help()`; protocols have no default implementation.

## Ownership, failures and integration

The caller owns the output path and borrowed database. The example resolves
selected rows first, writes UTF-8 in requested order, then reports fraction 1.0.
A missing selection leaves the existing destination untouched; filesystem write
failure can still partially replace it. A progress callback is not a transaction
commit acknowledgment. Real hosts must define selection schema, cancellation,
atomicity, retries and notification failures before this experimental can be promoted.

## Catalog exporters

Current host status: **unavailable**. SDK status: **experimental**.

```sh
python -m liuxin_api_example.contract_walkthrough catalog-exporters
```

Expected output: `catalog-exporters: OK`. After installing the example distribution, this
recipe can also be run directly:

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from liuxin_api_example.contract_walkthrough import Catalogue
from liuxin_api_example.family_examples import TextCatalogue

with TemporaryDirectory() as directory:
    target = Path(directory) / "catalogue.txt"
    TextCatalogue().run(target, None, Catalogue(), ["2", "1"])
    assert target.read_text(encoding="utf-8") == "Second\nFirst"
```

Before host integration: Implement a catalogue host, selection schema and exporters before claiming working export support.

## Implementation and checks

Read the [example implementation](../../examples/contracts/src/liuxin_api_example/family_examples.py)
and [family runner](../../examples/contracts/src/liuxin_api_example/contract_walkthrough.py).
The installed-wheel suite executes every family and every Python recipe above.
Concrete implementations are structurally type-checked; protocols are not used
as a source of inherited placeholder methods. Run failures propagate with a nonzero
exit code; the runner removes its temporary directory even on failure.
