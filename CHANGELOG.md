# Changelog

> **PRE-ALPHA — EXPERIMENTAL SOFTWARE**
>
> This SDK is under active development and is not suitable for production use.
> Do not use it with irreplaceable data. Test integrations in isolated environments
> with disposable copies. Bugs and incomplete functionality are expected. Public
> interfaces may change between minor releases.

## 0.2.1 — unreleased

Replaces 0.2.0, which was never published; its changes are listed below.

### Fixed

- `CreatorStandardizerBase.standardize_creator` no longer cuts a name at the first
  character other than an ASCII letter, digit, space or full stop. "Gabriel García
  Márquez" and "Flann O'Brien" are now kept whole. Names made only of those
  characters give the same result as before.
- `ArchiveBase` can be opened without a `write_type`, `file_ext` holds the extension,
  and `with Archive(...) as archive` gives the archive.
- `NameGeneratorBase.make_file_name` and `make_file_name_meta` accept `ascii_filename`
  results as text or bytes, name every creator, and shorten long names without raising
  `KeyError`.
- `TitleFingerprintBase.make_cand_phashes` tries a single surname order for six or more
  authors. The number of keys previously grew factorially.
- `MetadataReaderPluginBase` and `LXMetadataReaderPluginBase` use the reader's default
  `author`, `version`, `plugin_type` and `supported_platforms`, not those of
  `PluginBase`.

### Documentation

- Add [plugin guides](docs/guides/README.md): a first-plugin tutorial, a guide to each
  kind of plugin and one on packaging and installing. The tests run their code.
- Rewrite about 1,670 docstrings that were generated filler, described code that has
  since moved, or were missing. The tests now reject the generated phrases.

## 0.2.0 — not published

- Added experimental complete Database facade and provider factory contracts, including optional public maintenance hooks.

### Remaining native authoring extraction

- Move native lifecycle, file hooks, conversion/profile, source, archive/UI and
  standardization bases into domain modules, with explicit borrowed host services.
- Move the full cache child hierarchy and mutable payloads, callable-job backend
  records, encryption key-provider protocol and Palm contracts into the SDK.
- Preserve host adapters and old value import identities; audit aliases and
  adapter ancestry. See [ownership and migration](docs/native-extraction.md).

### Pure `api`, default implementations in domain modules

- `api` holds contracts only: protocols, abstract classes, values, enums and
  errors. Each `...API` class is abstract; its former defaults are in a `...Base`
  subclass in a new top-level domain module: `storage` (`StorageDriverBase`,
  `StoreBase` and per-surface bases), `databases` (`DatabaseDriverBase`),
  `formats` (`ProviderBase` and one base per provider family), `jobs`,
  `maintenance`, `discovery` and `terminal`.
- The storage API/Base pairs are reversed: `StoreFileBase`, `StoreConvenienceBase`
  and `StorageDriverConvenienceBase` subclass their APIs.
  `StorageDriverObjectAddressContract` is now `StorageDriverObjectAddressAPI`.
- Public helper functions moved out of `api`: `derive_storage_hints`,
  `ConversionEdgeRegistry` and the edge builders, the `declared_*` and format-name
  helpers, `member_path`, `ensure_conversion_report`, `stage_position`,
  `freeze_column_options`, `repair_json_scalar`, `build_row_dataclass_for_table`.
- The provider, preference, extension and CLI contracts are now defined in `api`;
  their old modules re-export. `BaseProvider`, the concrete preference clients and
  extension discovery/binding stay outside `api`. New `CapturedPluginPreferencesAPI`
  and `PluginPreferencesClientAPI` protocols describe the clients.
- `scripts/check_api_purity.py` (in CI) enforces the rules, and every module's
  docstring examples now run in the tests. See the
  [migration guide](docs/api-migration.md#pure-api-and-domain-modules-14-december-2026).

### TestPyPI-only releases by default

- `release.yml` takes a `target` input that defaults to `testpypi`. Such a run
  validates, publishes to TestPyPI and verifies, then stops; PyPI and the
  GitHub release need `target=pypi`.
- TestPyPI rehearsals accept `a`, `b` and `rc` pre-release versions
  (`0.2.0a1`). Production still requires a final version. See
  [releases](docs/releases.md).

### Absolute imports

- All 102 relative imports in the SDK and the bundled examples are now absolute.
  Ruff's `TID252` (`ban-relative-imports = "all"`) keeps it that way. No public
  name or behaviour changes.

### Stability levels

- Every module declares `__stability__` (`stable`, `experimental` or `retired`).
  Stable packages list experimental re-exports in `__experimental__`, as
  `api.formats` and `api.terminal` do. `stability.stability_of` reports an object's
  level from its defining module. `scripts/check_stability.py` enforces the markers
  against `api/coverage.json` and runs in CI. See [stability levels](docs/stability.md).

### Errors

- New `LiuXin_alpha_plugins.errors` holds the root `LiuXinException`;
  `api.database.errors` re-exports the same class.
- `DatabaseDriverError` no longer logs when constructed, and `str()` of one built
  without an argument returns `""` instead of raising `AttributeError`.
  `DatabaseDriverError` and `DatabaseIntegrityError` pass their argument to
  `Exception`, so they survive pickling.

### Domain API organization

Removed `api.drafts` and moved all 17 modules to their domain locations, including
`api.database.output` and `api.legacy`. Updated examples, guides, packaging and
source audits; contract revision 3 records the canonical paths and explicit
experimental status. This is an import-path change with no compatibility aliases.
Callback signatures and host support are unchanged. See the
[import migration](docs/api-migration.md).


### Experimental tier contracts

- Add draft revision 2 service contracts for all six plugin tiers and database
  output, preserving existing imports and host-derived signatures.
- Add offline examples and failure-path tests, RST docstrings and tier guides.
- No new host integrations, plugin ports, release or publication.

### reStructuredText docstrings

Adopted LiuXin-alpha's reStructuredText convention across existing Python
docstrings. Draft hooks now use ordered parameter/result fields and declaration
records use attribute fields. Normalized multiline quote placement, repaired two
older markup errors and documented the authoring convention. Tests parse packaged
docstrings and check draft fields against signatures. Runtime behavior, signatures
and the pre-alpha publication deferral are unchanged.

### Draft documentation and examples

Documented every public draft class, method and property, including declaration
fields, generic host types, ownership and failure behavior. Added 12 focused guides
and runnable cases for all 24 families, including simulations/migration sketches
for inactive hosts. Tests execute the shipped recipes and require each inventory
entry to link a guide and example. Draft signatures and runtime support are unchanged.

### Drafts for remaining plugin families

Added experimental `api.drafts` contracts and a packaged coverage inventory for
cache backends, inherited application/GUI/format hooks, native utilities and
retired/unavailable families. Includes standalone examples and an AST source
audit. These are proposals without automatic host integration or a 0.2.x
compatibility promise. Retired and missing hosts remain inactive.
See [scope, differences and promotion gates](docs/contracts.md).

### Shared authoring API

Added `LiuXin_alpha_plugins.api` facades and extracted storage driver/Store,
database, format, maintenance, terminal, job and discovery contracts. Existing
SDK and application import paths retain identity-preserving exports. Shared
preferences and extension declarations have API facades too.

Application-owned database contexts and OEB books use generic type parameters;
specialize concrete subclasses with their host type. Defining module names move
to the SDK. Registration, lifecycle, wire formats and persistence remain unchanged.
There is no new automatic package discovery or conversion-pipeline activation.
The SDK remains dependency-free. See [the API guide](docs/api.md) and installed
[examples](examples/contracts/README.md). Version 0.2.0 remains unreleased.

- Rename the Python import package from `liuxin_alpha_plugins` to
  `LiuXin_alpha_plugins`, matching the application's `LiuXin_alpha` spelling.
  The installed distribution remains `liuxin-alpha-plugins`; normalized wheel
  and source archive names remain lowercase.
- This is a breaking import change. Replace lowercase SDK imports and dynamic
  import targets, then require `liuxin-alpha-plugins>=0.2.0,<0.3` in consumers.
  No lowercase alias is provided. Application compatibility modules still
  re-export the same SDK objects, exceptions and availability store.
- SDK contracts, entry-point groups, protocol versions and saved settings are
  unchanged. Pre-alpha warnings and the production publication deferral remain.
  The existing TestPyPI 0.1.0 artifacts are unchanged; 0.2.0 has not been uploaded.

## 0.1.0 — initial pre-alpha release

Published to [TestPyPI](https://test.pypi.org/project/liuxin-alpha-plugins/0.1.0/)
on 2026-12-06 from `53a153d8c2b2d8556787532799b37a0a3bfc2a1b`.
The downloaded artifacts passed all 154 SDK tests, eight application compatibility
tests and standalone provider/CLI checks. Production PyPI publication is
intentionally deferred while the SDK is pre-alpha. No production upload occurred.
The [release run](https://github.com/ajCameron/LiuXin-alpha-plugins/actions/runs/47682272467)
records the validation and TestPyPI uploads; its overall failure is the earlier
production publisher-configuration rejection, not an SDK test failure.

- Extracted CLI context protocols, preferences clients and schemas, passive plugin
  registry, resource access, availability observations and Provider contracts/helpers.
- Requires Python 3.14 or newer and has no runtime dependencies or application imports.
- Preserves existing entry-point groups, contract versions and saved identities.
  Application compatibility exports share the same classes and exceptions.
- Includes typing information, source-distribution tests, and installed-wheel checks.
- Adds artifact validation, TestPyPI rehearsal and manually initiated Trusted Publishing.

### Compatibility and limitations

Public contracts remain compatible within `0.1.x`; breaking changes require
`0.2.0` with migration notes. Private implementation details are not supported APIs.
This version remains pre-alpha regardless of its distribution version spelling.

Execution, persistence, installation, Core sessions and manual rendering belong
to the application. This SDK neither sandboxes plugins nor supplies an application
runtime. Gutenberg and Calibre integrations still require the host application.
The initial validation platform is Linux with CPython 3.14; other platforms have
not been certified by this release workflow.

### Release evidence

The workflow retains the tested wheel/source distribution, `SHA256SUMS`, and a
JSON record of the source commit, version and hashes. GitHub release assets carry
the same evidence after publication. Both index-verification jobs compare the
downloaded files with these hashes and test isolated installation.
