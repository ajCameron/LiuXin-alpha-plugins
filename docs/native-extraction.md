# Native authoring bases and host services

> **PRE-ALPHA — EXPERIMENTAL SOFTWARE**
>
> The SDK is not suitable for production use or irreplaceable data.

SDK 0.2.0 now owns the remaining reusable authoring bases previously defined by
LiuXin-alpha. The host retains execution, registration, persistence and concrete
builtin plugins. The existing structural family protocols remain available; their
presence does not activate a GUI, device, catalogue or database-output host.

| Previous host family | SDK authoring owner |
| --- | --- |
| `plugins.base.Plugin` | `application.PluginBase` |
| File hooks and metadata reader/writer defaults | `file_hooks` |
| Input/output conversion, mutable options | `conversion`; values in `api.conversion_values` |
| Profile defaults and font/screen calculations | `profiles.IOProfilePluginBase`, `InputProfileBase`, `OutputProfileBase` |
| Web metadata-source defaults | `metadata_sources.SourceBase` |
| Archive, catalogue, GUI/store/viewer/editor and metadata-transform bases | `native_families` |
| Naming and title fingerprint algorithms | `standardization` |
| Cache backend and field/table/link contracts | `api.cache_backends` |
| Cache defaults and initialized result helpers | `caches` |
| Callable-job execution boundary and records | `api.jobs.backends` |
| Encryption key resolution | `api.storage.encryption.EncryptionKeyProviderAPI` |
| Palm reader/writer interfaces | `api.formats.palm_formatreader`, `api.formats.palm_formatwriter` |

Names in this table are relative to `LiuXin_alpha_plugins`. Native bases and cache
interfaces are experimental. The existing stable job and key-provider boundaries
keep their stability level. No third-party runtime dependency is added.

## Construction and ownership

Subclass a domain base for inherited behavior. A native host constructs plugins
inside `application.plugin_services(runtime)`, where `runtime` implements
`api.application.PluginRuntimeAPI`. Each instance captures that service object;
subsequent callbacks use the same owner even outside the construction scope.
Constructing `PluginBase(None)` alone creates no host, registry or preference store.
Operations needing host resources raise `PluginHostUnavailable` without services.
A source base needs services at construction to obtain its scoped preferences.

LiuXin-alpha's old constructors bind these services automatically. Its ZIP loader
also accepts subclasses imported exclusively from the SDK. The host owns callback
admission, operation locks, retirement, ZIP generations, resource extraction,
`sys.path` restoration and temporary files. Nested operation attributes are restored
on exit. Preferences, browser construction, source ranking, conversion working
directories, catalogue execution and GUI construction are delegated explicitly.
Installing the SDK alone does not provide those execution services.

Standardization bases expose normalization policies as class attributes. The
application adapters bind ICU case handling, filename normalization, creator sort,
little words, prefixes/suffixes and logging. External hosts must provide the
policies they use; filename operations fail explicitly without the required policy.
Concrete device profiles and builtin implementations remain in the application.

## Cache types

`api.cache_backends` declares the complete cardinality-specific interfaces. The
parallel `caches` modules provide default implementations, with `...Base` names.
They borrow the attachment and physical row types: generic parameters are the
field/link value type where applicable, followed by database, row and interlink-row
types. The host compatibility aliases bind its `DatabaseAPI`, `RowAPI` and
`InterlinkRowAPI` for type checking while preserving the original runtime class.
Host implementation annotations use the corresponding bound pure contracts.

A detached table may retain snapshots while refusing operations requiring its
attachment. Neither an interface nor a default closes a borrowed database.
The independent `liuxin_api_example.native_cache.SnapshotTable` demonstrates this
boundary without importing the application. Cache update records retain mutable
caller-supplied collections; cardinality enums and the null sentinel have one
canonical definition. The earlier `api.caches` structural ports remain available.

## Compatibility

Existing host imports forward to the canonical definitions or thin service/policy
adapters. Old value imports still resolve for pickle lookup. Shared values were
not frozen or copied as part of extraction. The mutable `LegacyConversionOption`
and `LegacySourceOption` are distinct from the earlier passive SDK descriptions.

Two inherited legacy signatures have compatible extensions: the LiuXin metadata
reader default accepts both its historical `file_type` keyword and the parent
reader's `ftype` keyword; archive exit accepts the three historical named exception
arguments plus the native base's optional extra positional arguments. The existing
structural protocols retain their signatures. Both forms and their explanations
are recorded explicitly in `api/coverage.json`; the AST audit rejects further drift.
The LiuXin reader constructor also corrects its former duplicate `self` forwarding.

The coverage audit follows explicit aliases and adapter ancestry without importing
either package. It still checks declared hooks, attributes, omissions and exact
call shapes. The host's class inventory separately records every discovered class,
including concrete implementations, internal services and deferred proposals.
