# Contract coverage for the remaining plugin families

> **PRE-ALPHA — EXPERIMENTAL SOFTWARE**
>
> Experimental contracts: not suitable for production use or irreplaceable data.
>
> The families listed here remain experimental. Their signatures can change
> within 0.2.x; status is recorded per family in the coverage inventory. Importability and type checking do not mean that LiuXin-alpha loads
> or executes these protocols. Use isolated environments and disposable data.
> SDK 0.2.0 remains unreleased. Production PyPI publication remains deferred.

These contracts cover the recognizable extension families left after the supported
[API extraction](api.md). They provide author hooks and passive descriptions,
with generic parameters for application-owned databases, books, rows and widgets.
They introduce no discovery groups, registration, lifecycle executor, native
loader, GUI dependencies or host compatibility re-exports.

## Coverage inventory

All names below are relative to `LiuXin_alpha_plugins.api`. The packaged
[`coverage.json`](../src/LiuXin_alpha_plugins/api/coverage.json) records each
family's evidence path, host status and host-integration requirement. The source baseline is
LiuXin-alpha `fe82fe40`. “Compatibility” describes retained host contracts; it does
not assert that every optional application feature has a working frontend.

| Family | Contract | Current host support |
| --- | --- | --- |
| Cache backends | `caches.StorageCache`, child ports, factory, capabilities and registration | Active explicit registry; SDK experimental requires an adapter |
| Application lifecycle/resources/settings | `application.ApplicationPlugin`, `PluginResources`, `PluginSettings`, declaration | Retained native base; host owns execution |
| File hooks | `file_hooks.FileTypePlugin` | Compatibility hooks |
| Legacy metadata readers | `file_hooks.MetadataReader`, `LXMetadataReader` | Compatibility readers |
| Legacy metadata writers | `file_hooks.MetadataWriter` | Compatibility writers |
| Metadata synthesis | `file_hooks.MetadataTransform` | Retained public transform hook |
| Web metadata sources | `metadata_sources.MetadataSource`, option/queue/cancellation/log ports | Retained source host |
| Archives | `archives.Archive`, member and factory ports | Compatibility archive adapters |
| Legacy input conversion | `conversion.InputConversion`, configuration and option proposal | Retained conversion pipeline |
| Legacy output conversion | `conversion.OutputConversion` | Retained conversion pipeline |
| Input/output profiles | `conversion.InputProfile`, `OutputProfile` | Host profile initialization required |
| Interface actions | `application_ui.InterfaceAction` | Optional owning GUI required |
| Preferences pages | `application_ui.PreferencesPage` | Optional owning GUI required |
| Ebook shop UI | `application_ui.EbookStore` | Optional shop host; unrelated to storage Stores |
| Viewer plugins | `application_ui.ViewerPlugin` | Optional owning viewer required |
| Library-close hooks | `application_ui.LibraryClosed` | Retained notification hook |
| Editor tools | `application_ui.EditorToolDeclaration`, `editor.EditorTool` and document services | Executable experimental and in-memory example; retained host class is only a marker |
| Standardization, title fingerprints and names | `standardization.CreatorStandardizer`, `TitleFingerprint`, `NameGenerator` | Fixed builtin selectors; no general plugin registry |
| Native/fallback utilities | `utilities.UtilityProbe`, declaration and resolver port | Active allowlisted module resolver |
| Catalogue exporters | `catalogues.CatalogueExporter`, notification port | Implementations unavailable |
| Device integrations | `devices.DeviceDriver`, session, identity and capabilities | Implementations unavailable; **inventory and optional I/O design** |
| Folder-store driver | `legacy.FolderStoreBridge` | Retired; read/identity migration subset |
| Generic abstract plugin API | `legacy.GENERIC_PLUGIN_MIGRATION` | Retired duplicates; use lifecycle plus domain contracts |
| Database-trigger plugins | `legacy.DatabaseTrigger` | Retired; SQL trigger ownership stays with drivers |

Manual topics remain declarative contributions through the supported extension
API. Concrete builtin plugins are implementations of these families, not additional
SDK families. Application assembly and services are not themselves plugin APIs.

## Scope and deliberate differences

**Cache backends.** `StorageCache[DatabaseT, TableT, LinkT, FieldT, TableKindT]`
covers every public method/property declared by the current backend base, excluding
construction and private helpers. `CacheFactory` covers construction separately.
The composed application `CacheAPI` (search, coordination and writes) stays in the
host. The experimental does not invent another database or cache engine.

`TableT` must cover both ordinary and base tables; `LinkT` may be a union of the
four cardinalities. The common child table/field/link ports are also drafted.
Cardinality-specific child getters and update batches, row classes, relationship
enums and transaction machinery remain host types supplied through those generic
parameters. Experimental capability and registration records are separate objects, not
identity-preserving aliases of host records. A host adapter must translate them.

The database is borrowed. `close` and `detach_db` must leave it open. A `query_view`
is borrowed too and must not be closed independently. Distinguish ordinary live
reads from live held-child objects; a snapshot backend must refresh or invalidate
affected dependencies. Host integration requires exercising schema-backed, database-backed
and NumPy backends against real host freshness/cardinality tests.

**Application and legacy formats.** These are structural author-hook protocols,
not replacement base classes. Immutable file-hook, archive and conversion
declarations describe scheduling/formats without registering them. The current host still provides locking, retirement,
ZIP resources, injected preferences, pipeline orchestration and configuration UI.
`InputConversion.convert` permits an actual book or an intermediate path; its
`__call__` workspace wrapper remains host execution. New format integrations should
prefer `api.formats`. Profile ports describe data **before** initialization: the
legacy host mutates `fsizes` into tuples and derives lookup tables. The new immutable
`ConversionOption` is a proposal, not a drop-in `OptionRecommendation` replacement.

**Metadata sources.** Result queues contain the actual generic metadata type;
cover queues contain `(source, bytes)`. Queues/logging/cancellation belong to the
invocation. The experimental replaces mutable `identifiers={}` defaults with `None`;
an adapter must normalize that before invoking legacy code. Browser acquisition,
network requests, retries, tokenization, preference/cache persistence and metadata
cleaning helpers stay in the host. The source audit verifies call shape, not these
semantic changes or type compatibility of third-party source implementations.

**Archives.** The abstract base and concrete ZIP adapter disagree on positional
`extractall` order. Call it with `path=`, `pwd=` and `members=`. Experimental passwords use
`bytes | None`, matching ZIP behavior; the old abstract base annotates `str`.
`ArchiveMember` deliberately exposes only common metadata. `get_file` copies bytes
to a destination; it does not open a returned stream. The SDK provides no extraction implementation. The separate example
distribution supplies a deliberately limited read-only ZIP adapter for disposable
directories; it is not a production extractor. Before host integration, the host must enforce destination boundaries,
symlink and overwrite policy, decompression limits and deterministic cleanup.

**GUI families.** Host/widget/action types are explicit parameters and importing a
experimental never imports Qt. Object ownership, UI-thread requirements and disposal stay
with the owning application. The retained editor class supplies no invocation API. Revision 2 adds executable
editor contracts and an in-memory example, but no working editor host.

**Builtin selectors.** Name generation preserves `(name, tag)` pairs for book
and creator folders, while restriction checking returns a boolean. The current
selectors return fixed implementations; experimental interfaces do not make them
replaceable.

**Native utilities.** The existing optional `__liuxin_plugin_probe__()` returns
`(ok, reason)`. Missing probes are allowed; failures/exceptions mark a candidate
unavailable. `UtilityResolver[name]` returns `(module, error)` with a nullable error,
or raises `KeyError` for an unknown name. Its resolution, binary loading, fallback
selection and machine-specific cache writes stay with the host. A passive
`UtilityDeclaration` neither permits an unlisted module nor validates its ABI.

**Inactive families.** Catalogue hooks retain the abstract `run` shape, but no
exporters are supplied. Device inventory/session contracts are new proposals, not
claims of recovered Calibre device-driver compatibility. Optional device transfer, deletion and synchronisation contracts are now specified;
pairing and transport still need hosts. `FolderStoreBridge` only sketches read and
identity migration; its generic legacy locations must never be confused with modern
Store locations. The old mutation and scratch-folder interfaces remain retired.
Generic plugin ABC duplication is addressed with a migration decision, not another
superclass. Trigger hooks are historical shapes without an executor or transaction
semantics; use database-driver trigger ownership today.

## Review and host integration

Contracts can be imported without the application:

```python
from LiuXin_alpha_plugins.api.caches import CacheRegistration
from LiuXin_alpha_plugins.api.devices import DeviceIdentity

cache = CacheRegistration("example", "my_package.cache")  # does not register
reader = DeviceIdentity("example", "reader-1", "Demo reader")  # does not connect
```

The independent [example distribution](../examples/contracts/README.md) supplies
small concrete experimental implementations and a complete scalar cache example. These
are test fixtures, not installable host adapters. No experimental entry points are declared.

Run the source audit explicitly against the matching host checkout:

```sh
python scripts/check_contract_coverage.py --host ../LiuXin-alpha
```

The audit reads ASTs only. It checks argument order, kinds, requiredness,
property/static/classmethod distinctions, accounted omissions and the management
inventory's retired/unavailable statuses. It does not import the host, validate
annotations/default values, or prove runtime substitutability. The JSON records
intentional omissions so later source changes cannot silently disappear.

Host integration requires an explicit owning host, adapters for documented deviations,
positive and failure-path integration tests, lifecycle/resource ownership tests,
and a registration/discovery decision. Changing module location does not establish host support. Record any future
stability commitment explicitly alongside integration evidence. Installing these contracts
alone enables none of the missing hosts.

## Family guides and runnable examples

Every family below has a focused guide, a directly executable recipe and a
standalone runner case. See the [example installation instructions](../examples/contracts/README.md#run-every-contract-family).
Run all cases with `python -m liuxin_api_example.contract_walkthrough --all`.
The package inventory links each guide/example; tests reject missing coverage.

| Family | Guide | Runner selector |
| --- | --- | --- |
| cache-backends | [Guide](contracts/caches.md#cache-backends) | `cache-backends` |
| application-lifecycle | [Guide](contracts/application.md#application-lifecycle) | `application-lifecycle` |
| file-type-hooks | [Guide](contracts/file_hooks.md#file-type-hooks) | `file-type-hooks` |
| legacy-metadata-readers | [Guide](contracts/file_hooks.md#legacy-metadata-readers) | `legacy-metadata-readers` |
| legacy-metadata-writers | [Guide](contracts/file_hooks.md#legacy-metadata-writers) | `legacy-metadata-writers` |
| metadata-synthesis | [Guide](contracts/file_hooks.md#metadata-synthesis) | `metadata-synthesis` |
| web-metadata-sources | [Guide](contracts/metadata_sources.md#web-metadata-sources) | `web-metadata-sources` |
| archives | [Guide](contracts/archives.md#archives) | `archives` |
| legacy-input-conversion | [Guide](contracts/conversion.md#legacy-input-conversion) | `legacy-input-conversion` |
| legacy-output-conversion | [Guide](contracts/conversion.md#legacy-output-conversion) | `legacy-output-conversion` |
| conversion-profiles | [Guide](contracts/conversion.md#conversion-profiles) | `conversion-profiles` |
| interface-actions | [Guide](contracts/application_ui.md#interface-actions) | `interface-actions` |
| preferences-pages | [Guide](contracts/application_ui.md#preferences-pages) | `preferences-pages` |
| ebook-store-ui | [Guide](contracts/application_ui.md#ebook-store-ui) | `ebook-store-ui` |
| viewer-plugins | [Guide](contracts/application_ui.md#viewer-plugins) | `viewer-plugins` |
| library-closed-hooks | [Guide](contracts/application_ui.md#library-closed-hooks) | `library-closed-hooks` |
| editor-tools | [Guide](contracts/application_ui.md#editor-tools) | `editor-tools` |
| standardization-selectors | [Guide](contracts/standardization.md#standardization-selectors) | `standardization-selectors` |
| native-utilities | [Guide](contracts/utilities.md#native-utilities) | `native-utilities` |
| catalog-exporters | [Guide](contracts/catalogues.md#catalog-exporters) | `catalog-exporters` |
| device-drivers | [Guide](contracts/devices.md#device-drivers) | `device-drivers` |
| folder-store-driver | [Guide](contracts/legacy.md#folder-store-driver) | `folder-store-driver` |
| abstract-plugin-api | [Guide](contracts/legacy.md#abstract-plugin-api) | `abstract-plugin-api` |
| database-trigger | [Guide](contracts/legacy.md#database-trigger) | `database-trigger` |

## Experimental capability tiers

Contract revision 3 covers all six plugin tiers and database output with offline
examples. New contracts are not host integration or completed plugin ports.
See the [capability tier guide](plugin-tiers.md).

- [Borrowed execution services](contracts/execution.md#invocation-services): `not-integrated`; `execution`.

- [Library operations](contracts/library.md#library-operations): `not-integrated`; `library`.

- [Database output](contracts/database_output.md#database-output): `not-integrated`; `database.output`.

## Complete database replacement

[Database providers](contracts/database_providers.md#database-providers) replace the whole facade while retaining independent driver selection. The builtin Python provider remains the default.
