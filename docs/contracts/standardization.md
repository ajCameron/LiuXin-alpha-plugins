# Creator, fingerprint and naming selectors

> **PRE-ALPHA — EXPERIMENTAL SOFTWARE**
>
> These experimental contracts and examples are not suitable for production use or
> irreplaceable data. Use isolated environments and disposable copies. Experimental
> signatures may change within 0.2.x. SDK 0.2.0 is unreleased; publication remains
> deferred. Examples do not register plugins or activate missing hosts.

[Coverage/status overview](../contracts.md) · [Installation and runner](../../examples/contracts/README.md#run-every-contract-family)

These are policies behind fixed builtin selectors, not a general replaceable
plugin registry. CreatorStandardizer normalizes names; TitleFingerprint returns
heuristic matching keys. `NameGenerator[RowT, MetadataRowT]` retains the owning
catalogue's row and assembled-metadata types.

## Contracts

| Contract | Role |
| --- | --- |
| `CreatorStandardizer` | Declare a creator-name policy selected by an owning application. |
| `TitleFingerprint` | Declare heuristic title/author comparison keys, not content hashes. |
| `NameGenerator` | Names are candidates, not reserved paths or collision/safety guarantees. |

Import these names from `LiuXin_alpha_plugins.api.standardization`.
[Complete signatures and member docstrings](../../src/LiuXin_alpha_plugins/api/standardization.py)
are also available through Python `help()`; protocols have no default implementation.

## Ownership, failures and integration

Fingerprints can collide and must not alone justify record merging or deletion.
Name candidates do not reserve paths or prove portability. Book/creator folder
methods return `(name, tag)` pairs, while restriction checking returns a boolean.
The complete example keeps its rows immutable and deliberately uses a small naming
policy: optional series/identity parameters are accepted but not encoded into file
names. It rejects forbidden names and empty creator lists. Real Unicode, collision,
length and storage rules remain host policy; no selector is changed by installation.

## Standardization selectors

Current host status: **fixed-builtin**. SDK status: **experimental**.

```sh
python -m liuxin_api_example.contract_walkthrough standardization-selectors
```

Expected output: `standardization-selectors: OK`. After installing the example distribution, this
recipe can also be run directly:

```python
from liuxin_api_example.contract_standardization import Creator, Fingerprint, Names, Row

creator = Creator.standardize_creator(" A   Writer ")
key = Fingerprint.make_phash("A Book", [creator])
assert key in Fingerprint.make_cand_phashes("A Book", [creator])
name, tag = Names().make_book_folder_name(Row("A Book", 1), 7)
assert (name, tag) == ("A-Book", "folder-7")
assert Names().check_against_restrictions(name) is True
```

Before host integration: Add explicit selection/registration policy before allowing replacement of fixed builtins.

## Implementation and checks

Read the [example implementation](../../examples/contracts/src/liuxin_api_example/contract_standardization.py)
and [family runner](../../examples/contracts/src/liuxin_api_example/contract_walkthrough.py).
The installed-wheel suite executes every family and every Python recipe above.
Concrete implementations are structurally type-checked; protocols are not used
as a source of inherited placeholder methods. Run failures propagate with a nonzero
exit code; the runner removes its temporary directory even on failure.
