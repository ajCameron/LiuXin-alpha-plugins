# Domain API import migration

> **PRE-ALPHA — EXPERIMENTAL SOFTWARE**
>
> These contracts are not suitable for production use or irreplaceable data.
> Use disposable data. Experimental interfaces may change within 0.2.x.

The unreleased 0.2.0 layout removes `LiuXin_alpha_plugins.api.drafts` completely.
Update imports using this table; there are no compatibility modules or aliases.
Class names, callback signatures and behaviour are retained. The previously
experimental families remain experimental in the coverage inventory. Existing
supported domains keep their previous contracts. Host support does not change.

| Previous module | Canonical module |
| --- | --- |
| `api.drafts.application` | `api.application` |
| `api.drafts.application_ui` | `api.application_ui` |
| `api.drafts.archives` | `api.archives` |
| `api.drafts.caches` | `api.caches` |
| `api.drafts.catalogues` | `api.catalogues` |
| `api.drafts.conversion` | `api.conversion` |
| `api.drafts.database_output` | `api.database.output` |
| `api.drafts.devices` | `api.devices` |
| `api.drafts.editor` | `api.editor` |
| `api.drafts.execution` | `api.execution` |
| `api.drafts.file_hooks` | `api.file_hooks` |
| `api.drafts.library` | `api.library` |
| `api.drafts.metadata_sources` | `api.metadata_sources` |
| `api.drafts.retired` | `api.legacy` |
| `api.drafts.shops` | `api.shops` |
| `api.drafts.standardization` | `api.standardization` |
| `api.drafts.utilities` | `api.utilities` |

For example:

```python
from LiuXin_alpha_plugins.api.devices import DeviceDriver
from LiuXin_alpha_plugins.api.editor import EditorTool
from LiuXin_alpha_plugins.api.library import LibraryOperation
from LiuXin_alpha_plugins.api.database.output import DBOutputPlugin
```

The new `api.conversion` describes inherited conversion hooks and execution
services. Existing `api.formats.conversion` remains the native provider API.
Likewise `api.file_hooks.MetadataReader` and the native format reader bases remain
different contracts; this move does not merge them. `api.legacy` holds retired
migration helpers and does not restore retired plugin families.

`CONTRACT_REVISION = 3` is exported from `LiuXin_alpha_plugins.api`.
The packaged inventory moves from `api/drafts/coverage.json` to `api/coverage.json`.
Its `contract_revision`, `bindings[].contract` and `integration_requirements`
fields replace `draft_revision`, `bindings[].draft` and `promotion`. Family
`sdk_status` is now `experimental`; `host_status` values are unchanged.
`previous_modules` records this import map for tools. Revision 3 describes layout
and inventory schema, not a change to execution behaviour or a stable-release claim.

Run the renamed audit with:

```sh
python scripts/check_contract_coverage.py --host ../LiuXin-alpha
python -m liuxin_api_example.contract_walkthrough --all
```

The audit's optional root selector is now `--api`. Guides live in
`docs/contracts/` and [the family catalogue](contracts.md). Example module names
use `contract_` instead of `draft_`; the old `liuxin_api_example.drafts` module is
now `liuxin_api_example.family_examples`. Reinstall the local example wheel
alongside the SDK wheel before following the new recipes. No package publication,
version bump, application runtime integration or host SDK pin change is included.

## Pure `api` and domain modules (14 December 2026)

`api` now holds contracts only. Every `...API` class is abstract; the defaults it
used to carry are in a `...Base` subclass in a top-level domain module. Subclass
the Base to keep the old behaviour; subclassing the API class directly now means
implementing every method. There are no compatibility aliases inside `api`; the
older non-`api` paths listed in the [authoring guide](authoring.md) still re-export.

| Previously | Now |
| --- | --- |
| Subclass `api.storage.drivers.StorageDriverAPI` | Subclass `storage.StorageDriverBase` |
| Subclass `api.storage.stores.StoreAPI` | Subclass `storage.StoreBase` |
| `api.storage.drivers.StorageDriverConvenienceBase`, `StorageDriverObjectAddressBase` | `storage.StorageDriverConvenienceBase`, `storage.StorageDriverObjectAddressBase` |
| `api.storage.drivers.StorageDriverObjectAddressContract` | `api.storage.drivers.StorageDriverObjectAddressAPI` |
| `api.storage.stores.StoreFileBase`, `StoreConvenienceBase` | `storage.StoreFileBase`, `storage.StoreConvenienceBase` |
| `api.storage.placement_hints_api.derive_storage_hints` | `storage.derive_storage_hints` |
| `storage.constants.DEFAULT_STORAGE_CHUNK_SIZE` | Defined in `api.storage.constants`; the old path re-exports |
| Subclass `api.database.DatabaseDriverAPI` | Subclass `databases.DatabaseDriverBase` |
| `api.database.freeze_column_options`, `repair_json_scalar`, `build_row_dataclass_for_table` | `databases.freeze_column_options`, `databases.repair_json_scalar`, `databases.build_row_dataclass_for_table` |
| Subclass `api.formats.OEBImporter`, `Converter`, `CalibreMetadataReader` ... | Subclass `formats.OEBImporterBase`, `formats.ConverterBase`, `formats.CalibreMetadataReaderBase` ... |
| `api.formats.ConversionEdgeRegistry`, `direct_edge`, `external_tool_edge`, `legacy_oeb_edge`, `build_legacy_oeb_edges`, `plugin_name` | `formats.` same names |
| `api.formats.normalize_format_name`, `is_format_name`, `declared*`, `provider_id_from_name`, `validate_provider_class` | `formats.` same names |
| `api.formats.member_path`, `checked_member_path`, `has_visible_character` | `formats.` same names |
| `api.formats.frozen_json`, `thawed_json`, `frozen_fields` | `formats.` same names |
| `api.formats.ensure_conversion_report`, `stage_position` | `formats.` same names |
| `api.providers.BaseProvider` | `providers.base.BaseProvider` |
| `api.preferences.CapturedPluginPreferences`, `PluginPreferencesClient` | `preferences.` same names; type against `api.preferences.CapturedPluginPreferencesAPI`, `PluginPreferencesClientAPI` |
| `api.extensions.ExtensionBinding`, `bind_extensions`, `discover_extensions` | `registry.extensions.` same names |
| `api.extensions.extension_declaration` | `preferences.extensions.extension_declaration` |
| `api.maintenance.MaintenancePluginBase` | `maintenance.MaintenancePluginBase` |
| Subclass `api.jobs.JobHandlerAPI` | Subclass `jobs.JobHandlerBase` |
| Subclass `api.discovery.DiscoverySourceAPI` | Subclass `discovery.DiscoverySourceBase` |
| Subclass `api.terminal.TerminalLifecyclePluginAPI` | Subclass `terminal.TerminalLifecyclePluginBase` |

The provider, preference, extension and CLI contracts that used to live outside
`api` are now defined there: `providers.api.*`, `providers.plugin`,
`preferences.models`, `preferences.schema` and `cli` re-export them unchanged.

## Remaining native extraction (15 December 2026)

See [native bases, cache types and host services](native-extraction.md) for the
complete owner map, construction requirements and preserved legacy call forms.
