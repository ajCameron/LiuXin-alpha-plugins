# Plugin authoring API

> **PRE-ALPHA — EXPERIMENTAL SOFTWARE**
>
> These contracts are under active development and are not suitable for production
> use or irreplaceable data. Use isolated environments and disposable data.
> Interfaces may change between minor releases. SDK 0.2.0 is unreleased;
> production PyPI publication remains deferred.

This is the reference. The [plugin guides](guides/README.md) show how to write each
kind of plugin.

Import the domain you implement from `LiuXin_alpha_plugins.api`. The package
requires Python 3.14 and the standard library only. Imports do not discover or
activate plugins, open connections, or construct an application. Concrete plugin
implementations may declare additional dependencies, including LiuXin-alpha.

## Contracts and default implementations

`LiuXin_alpha_plugins.api` holds contracts only: protocols, abstract classes, values,
enums and errors. Default implementations live in top-level domain modules. A plugin
types against the `...API` class and subclasses the matching `...Base` class, which
implements everything except the primitives the plugin must supply.
`scripts/check_api_purity.py` keeps `api` free of implementations.

| Domain module | Default implementations and helpers | Contracts |
| --- | --- | --- |
| `storage` | `StorageDriverBase`, `StoreBase` and their per-surface bases (`ReadableStorageDriverBase`, `StoreFileBase`, `StoreConvenienceBase` ...), `derive_storage_hints`, transfer and stream helpers | `api.storage` |
| `databases` | `DatabaseDriverBase`, `DriverDatabasePropertiesMixinBase`, `freeze_column_options`, `repair_json_scalar`, `build_row_dataclass_for_table` | `api.database` |
| `formats` | `ProviderBase` and a base per family (`OEBImporterBase`, `ConverterBase`, `CalibreMetadataReaderBase` ...), `ConversionEdgeRegistry` and edge builders, declaration and format-name helpers | `api.formats` |
| `providers` | `BaseProvider`, HTTP, paging, JSON, remote, index, snapshot and registry helpers | `api.providers` |
| `preferences` | `CapturedPluginPreferences`, `PluginPreferencesClient`, `extension_declaration` | `api.preferences` |
| `registry` | Plugin registry, `discover_extensions`, `bind_extensions`, `ExtensionBinding` | `api.extensions` |
| `jobs`, `maintenance`, `discovery`, `terminal` | `JobHandlerBase`, `MaintenancePluginBase`, `DiscoverySourceBase`, `TerminalLifecyclePluginBase` (experimental) | `api.jobs`, `api.maintenance`, `api.discovery`, `api.terminal` |


## Contract catalogue

The Stability column summarises each module's `__stability__`; see
[stability levels](stability.md) for what each level promises.

| API module | Interfaces and values | How the host uses it today | Stability |
| --- | --- | --- | --- |
| `api.providers` | `ProviderAPI`, record/asset/browse protocols, records, capabilities, errors, streams, `ProviderPlugin`, `ProviderFactory` | Installed `liuxin.providers` entry points; configured instances are opened explicitly | Stable |
| `api.storage.drivers` | `StorageDriverAPI`, scoped addresses, status, capabilities, read/write/list/delete protocols and staged write sessions | Explicit driver construction; raw driver addresses are distinct from Store locations | Stable |
| `api.storage.stores` | `StoreAPI`, identity and file interfaces, `StoreConfiguration`, `StoreBackingReference`, `StorageBackendDescriptor`, `BackendBuilder`, `StoreConstructionContext` | Explicit registration with the application's backend registry, which builds Stores | Stable |
| `api.storage` | Shared locations, digests, inventory values, capability records, errors and characteristics | Shared by raw drivers and configured Stores; not a storage-manager implementation | Stable |
| `api.database` | `DatabaseDriverAPI`, SQL connection/cursor protocols, capabilities, schema and predicate values, portable macros, column policies, `DriverRegistration` | Explicit registration with the application's database-driver registry | Stable (`output` experimental) |
| `api.formats` | Provider record/context/availability, metadata readers/writers, covers, converters, HTML/OEB capabilities, stages, edges and conversion reports | Explicit registration with the native format registry; extraction does not wire it into the main conversion pipeline | Stable: base, metadata, report. Experimental: conversion, edges, html, stages |
| `api.maintenance` | Plugin protocol, callback interface, contexts, events, results, modes, upgrade policies and `MaintenanceDeclarationAPI` | Explicit registration with the application's maintenance runtime | Stable |
| `api.cli` | `CliCommandContext`, `CommandCoreClient`, `CONTEXT_API` | Existing `liuxin.cli.command.v1` manifests; opt-in `liuxin.cli.context.v1` execution context | Stable |
| `api.terminal` | `TerminalCommandAPI[HostT]`, `TerminalLifecyclePluginAPI[HostT]` | Explicit command/lifecycle registration with a terminal session | Stable (lifecycle experimental) |
| `api.jobs` | `JobHandlerAPI`, `JobRunContext`, progress, reporting protocols and cancellation/deadline/lease/outcome errors | Explicit handler registration with the application's job worker | Stable |
| `api.discovery` | `DiscoverySourceAPI` and log, discovery and observation callbacks | Explicit source injection into the existing discovery/ingestion pipeline | Stable |
| `api.preferences` | Preference declarations, scopes, snapshots, errors and the transport and client protocols | Host-injected preference services, with the existing capture and persistence rules | Stable |
| `api.extensions` | The `liuxin.extensions` group and extension points | Existing `liuxin.extensions` manifests; surface owners validate and execute their own contracts | Stable |
| `api.application`, `api.execution` | Lifecycle/resources/settings and invocation services | Experimental author hooks; nominal ZIP admission and lifetime remain host-owned | Experimental |
| `api.file_hooks`, `api.metadata_sources` | File processing and metadata source/transport/cache contracts | Experimental; retained legacy hosts need adapters for the new contexts | Experimental |
| `api.conversion` | Inherited conversion callbacks, options/profiles and execution context | Experimental; distinct from the existing native `api.formats` capabilities | Experimental |
| `api.library` | Typed reads, mutations, job submission and headless operations | Experimental; Core adapters are not implemented | Experimental |
| `api.application_ui`, `api.editor`, `api.shops` | Actions/preferences, document edits and ebook-shop operations | Experimental; GUI/editor/shop hosts are not supplied | Experimental |
| `api.devices` | Discovery/session inventory and optional transfer/synchronisation | Experimental; hardware integrations remain unavailable | Experimental |
| `api.database.output` | `DBOutputPlugin`, dump source/iterator and output records | Experimental; live snapshots and publication remain unimplemented | Experimental |
| `api.caches`, `api.archives`, `api.standardization`, `api.utilities`, `api.catalogues` | Cache/archive/selector/utility/catalogue authoring boundaries | Experimental; see per-family integration status | Experimental |
| `api.legacy` | Retired migration-only interfaces and guidance | Retired families remain retired; no execution host is restored | Retired |

The rows describing explicit registration do **not** gain installed-package
discovery in this change. Installing a wheel alone does not activate those
extensions. Manual topics continue to use their existing JSON/Markdown contract.

## Storage and database ownership

A raw driver's address identifies an object in one configured endpoint. A Store
location additionally belongs to a Store UUID. Do not exchange those identities.
Expose optional operations only when the capability declaration and implementation
agree. A structurally matching protocol alone does not establish safe behavior.

The backend registry remains application-owned. Register a
`StorageBackendDescriptor` with a builder accepting `StoreConfiguration` and
`StoreConstructionContext`, returning a `StoreAPI`. Runtime clients in the context
are borrowed; persistent options must not acquire resource ownership. The existing
driver-backed Store adapters remain available in LiuXin-alpha.

Staged writes publish at commit and clean up abandoned state. Preserve the
documented conditional-write/delete, digest, enumeration and partial-effect
semantics of each interface. Translate backend failures to the shared storage
errors while retaining diagnostic causes. `StorageDriverAPI.__enter__` starts its
driver; `StoreAPI.__enter__` only enters an already managed Store lifetime.

`DatabaseDriverAPI[DatabaseContextT]`, `DatabaseMacrosAPI[DatabaseContextT]` and
`MacrosAPI[DatabaseContextT]` keep host context types explicit. A LiuXin backend
specializes them with its application `DatabaseAPI`; a standalone implementation
can supply its own context. The SDK defines SQL and schema contracts, not a SQL
engine, schema builder, transaction manager or database facade. Concrete drivers
retain responsibility for resource and transaction ownership.

## Format intermediates

Metadata capabilities use the existing `CalibreFields`, `WEMIFields` and
`CoverImage` values. A direct `Converter` receives source/target paths and a
`ProviderContext` containing options, a logger, a work directory and a conversion
report. Preserve caller-owned files and the documented work-directory rules.

The pure `HTMLBook`, page and table-of-contents models live in `api.formats.html`.
They validate structure without loading or saving a book.

OEB importer/exporter/transform bases are generic over the actual book type:

```python
from typing import TYPE_CHECKING
from LiuXin_alpha_plugins.formats import OEBExporterBase

if TYPE_CHECKING:
    from LiuXin_alpha.file_formats.oeb.base import OEBBook


class MyExporter(OEBExporterBase["OEBBook"]):
    # Declare the provider record and implement export_oeb.
    pass
```

That example is an abstract template. An implementation using the concrete OEB
model must declare the application dependency. The SDK does not provide a second
OEB implementation or erase its type to `Any`. The format registry and existing
legacy adapters continue to run in their current hosts; no new conversion planner
or pipeline activation is introduced.

## Execution lifetimes

- **Maintenance:** durable handlers receive a transaction-bound row connection.
  Its lifetime ends when the callback returns. Prompt work remains in the source
  transaction; lazy work retains durable retry/obligation behavior. The host
  validates declarations and upgrade policies. `MaintenanceDeclarationAPI`
  exposes captured policy to migration callbacks without exposing journal logic.
  The legacy optional database field is generic and does not grant a separate
  transaction in durable handlers.
- **Jobs:** `JobRunContext` delegates progress, logging, heartbeat and cancellation
  checks to an injected `JobContextRepositoryAPI`. The concrete repository stays
  in the application. Lease tokens, deadline semantics and partial-effect errors
  are unchanged; a lost lease must not be treated as successful completion.
- **CLI:** services and opened Core sessions belong to one invocation. Do not
  retain them after the command finishes. Preferences retain their existing
  captured/live distinction.
- **Terminal:** specialize the generic interfaces with the host capabilities the
  extension uses. The terminal session owns dispatch and shutdown. These classes
  neither start a browser nor discover extensions.
- **Discovery:** discovery reports candidate URLs and observations. It does not
  authorize downloads, provide Store byte access or register catalogue records.

## Compatibility and examples

Existing supported SDK imports remain available. Application compatibility modules
re-export the same moved class, enum, exception and sentinel objects, including
legacy storage error aliases. Host implementations and registries retain their
existing ownership. Runtime constructors and serialized declarations are unchanged.

Type annotations for application-owned objects now use generic context/book
parameters; specialize concrete host subclasses accordingly. Do not rely on a
class's defining `__module__` string staying at its historical application path.

The [example distribution](../examples/contracts/README.md) builds independently
with only this SDK as a runtime dependency. It includes a read-only driver/Store,
record provider, metadata reader, converter, maintenance handler, job handler,
terminal extensions, CLI callable and discovery source. Its database class is
explicitly an abstract template; real driver compatibility is exercised by the
coordinated application's SQLite/PostgreSQL contract suites.

The remaining cache, inherited application, native utility and inactive families
have [experimental contracts](contracts.md) in their domain modules under `api`.
Their maturity and host integration are recorded per family in `api/coverage.json`;
moving imports does not grant a new stability promise or host implementation. Retired and
unavailable families remain retired or unavailable. Application assembly,
installation, persistence, rendering and execution stay in LiuXin-alpha.

## Experimental capability tiers

Contract revision 3 covers all six plugin tiers and database output with offline
examples. New contracts are not host integration or completed plugin ports.
See the [capability tier guide](plugin-tiers.md).

## Import migration

The unreleased 0.2.0 API now uses domain modules. See the
[complete old-to-new import map](api-migration.md). The former staging namespace
has been removed, with no compatibility aliases.
