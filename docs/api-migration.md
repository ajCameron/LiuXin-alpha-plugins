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
