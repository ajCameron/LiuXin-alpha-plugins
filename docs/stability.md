# Stability levels

> **PRE-ALPHA — EXPERIMENTAL SOFTWARE**
>
> This SDK is under active development and is not suitable for production use.
> Do not use it with irreplaceable data. Test integrations in isolated environments
> with disposable copies. Bugs and incomplete functionality are expected. Public
> interfaces may change between minor releases.

Every SDK module declares what it promises in a module-level `__stability__`:

| Level | Promise within 0.2.x |
| --- | --- |
| `stable` | Documented behaviour and signatures are kept; breaking changes wait for 0.3.0 with migration notes. |
| `experimental` | May change in any 0.2.x release. Used by ports and examples, but no host integration is guaranteed. |
| `retired` | Kept only to guide migration; no execution host exists. |

A stable package that re-exports names from an experimental module lists them in
`__experimental__`. For example, `api.formats` re-exports the conversion graph and
HTML book types from experimental modules, and `api.terminal` re-exports
`TerminalLifecyclePluginAPI`.

Check a level at runtime with `stability_of`, which reports the module that
*defines* an object, whatever path it was imported from:

```python
from LiuXin_alpha_plugins.stability import stability_of
from LiuXin_alpha_plugins.api.formats import ConversionEdge, Provider

stability_of(Provider)  # Stability.STABLE
stability_of(ConversionEdge)  # Stability.EXPERIMENTAL
```

## Current assignment

Assigned on 13 December 2026 from what the host imports, host implementations and
the provider and calibre-port repositories. Each domain module (14 December 2026)
has the same level as the `api` module it implements.

**Stable**

- Providers: `api.providers`, `providers.*` helpers.
- Shared plumbing: `registry`, `api.extensions`, `api.preferences`, `preferences`,
  `api.cli`, `cli`, `availability`, `secret_references`, `errors`, `stability`.
- Storage: `api.storage`, `api.storage.drivers`, `api.storage.stores`, `storage.*`.
- Database: `api.database` and its submodules, except `api.database.output`.
  These mirror the host's driver structure; they are stable by decision while
  the host's database layer settles.
- Formats: `api.formats.base`, `api.formats.metadata`, `api.formats.report`.
- `api.jobs`, `api.terminal.commands`, `api.maintenance`, `api.discovery`.
- Domain modules: `storage`, `databases`, `formats.base`, `formats.metadata`,
  `formats.report`, `providers` (including `providers.base`), `preferences`,
  `registry`, `jobs`, `maintenance`, `discovery`.

**Experimental**

- Formats conversion pieces: `api.formats.conversion`, `.edges`, `.html`, `.stages`
  (the host uses its own edges; the authoring path is not wired into the pipeline).
- `api.terminal.lifecycle` and its default, the `terminal` module.
- `formats.conversion`, `formats.edges`, `formats.html` and `formats.stages`, the
  defaults for the experimental format contracts.
- Used by the calibre ports, no host adapter yet: `api.metadata_sources`,
  `api.execution`, `api.library`, `api.editor`, `api.file_hooks`.
- Contract only: `api.application`, `api.application_ui`, `api.conversion`,
  `api.archives`, `api.caches`, `api.shops`, `api.standardization`, `api.utilities`,
  `api.database.output`, `api.catalogues`, `api.devices`.

**Retired**

- `api.legacy`.

`api.catalogues` and `api.devices` have no host at all; they are candidates to move
to documentation only, like `api.legacy`.

## Enforcement

`scripts/check_stability.py` reads the source without importing it and fails when:

- a module has no `__stability__`, or an unknown value;
- a module named by `api/coverage.json` is `stable`, or a module whose families are
  all retired is not `retired`;
- a stable module imports a name from a non-stable SDK module without listing it in
  `__experimental__`, imports a non-stable module object, or lists a name in
  `__experimental__` that it does not import from one.

CI runs it with the other checks; `tests/test_stability.py` covers the rules and
checks every installed module at runtime.

## Changing a level

Promoting a module to `stable` needs the evidence in the
[capability tier guide](plugin-tiers.md): a host integration and a validated port.
Update its `__stability__`, its entry in `api/coverage.json` and this page together;
the check fails if they disagree.
