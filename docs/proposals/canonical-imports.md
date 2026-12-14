# Proposal: one documented import path per object

> **PRE-ALPHA — EXPERIMENTAL SOFTWARE**
>
> This SDK is under active development and is not suitable for production use.
> Do not use it with irreplaceable data. This is a proposal for review; it changes
> no runtime API.

## Status (14 December 2026)

The pure-`api` restructure settled the contract side: the provider, preference,
extension and CLI contracts are now defined in `api`, and `providers.api`,
`providers.plugin`, `preferences.models`, `preferences.schema` and `cli` only
re-export them. What remains open is whether to remove those re-exports before
0.2.0 ships; LiuXin-alpha still imports them.

## The problem

Measured on 13 December 2026, counting each module's `__all__` (or its
non-underscore names where it has none). Of the 469 classes and functions the SDK
defines, 324 are reachable from more than one SDK module. Most of these are
harmless: a package re-exporting its own submodule's definitions
(`api.storage.drivers` and `api.storage`). The real duplication is between the
`api.*` facades and the older top-level packages:

| Older path | Facade | Shared objects |
| --- | --- | --- |
| `providers.api`, `providers.plugin` | `api.providers` | 29 |
| `preferences` | `api.preferences` (and `api.execution`, `api.extensions`) | 8 |
| `registry.extensions` | `api.extensions` | 4 |
| `cli` | `api.cli` | 2 |

Authors see both spellings in the README and guides. LiuXin-alpha uses only the
older ones: 182 references (104 `providers.api`, 62 `preferences`, 9
`registry.extensions`, 7 `cli`). The calibre ports use only `api.*`.

## Proposed rule

- **Contracts live under `api`.** Protocols, abstract bases, value types and their
  errors are documented and exported at `LiuXin_alpha_plugins.api.<domain>`.
- **Helpers stay in their packages.** Concrete code a plugin may call, such as
  `providers.http`, `providers.paging`, `registry` and `storage.*`, keeps its path;
  it is not re-exported under `api`.
- **Root types stay at the root.** `errors` and `stability` remain top level.

## Options

1. **Document one path; keep the rest (no breakage).** Guides, examples and the
   README use only canonical paths. Older contract paths stay as undocumented
   re-exports for all of 0.2.x. A check fails if docs or examples import a contract
   from a non-canonical path.
2. **Remove the older contract paths before 0.2.0 ships.** 0.2.0 already breaks
   every import with the namespace rename, so this costs consumers nothing extra
   now, but the host's 182 references must move in the same pin bump.
3. **Deprecate now, remove in 0.3.0.** Older paths emit `DeprecationWarning` on
   import. This is noisy until the host has migrated, so do it after the host's
   imports move.

## Recommendation

Option 1 immediately, then option 2 if 0.2.0 is still unreleased once the host has
moved its imports. Moving the host is mechanical: its compatibility modules are
generated, and the providers repository should move to SDK imports at the same
time. That leaves one documented spelling before anything is published to PyPI.

## Not covered

- Host compatibility modules (`LiuXin_alpha.*` re-exports) are the host's
  decision; they are a third spelling for plugin authors who still import the
  application.
- Modules without `__all__` export their incidental imports by the underscore
  rule; adding `__all__` everywhere would make the measurement exact.
