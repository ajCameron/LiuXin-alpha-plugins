# Experimental plugin capability tiers

> **PRE-ALPHA — EXPERIMENTAL SOFTWARE.** Contract revision 3 is not host integration.
> These contracts are not suitable for production use or irreplaceable data.
> Use disposable data. Signatures can change within 0.2.x.

All six tiers have authoring/service contracts and offline examples. This is
contract coverage, not operational support for any of the 272 inventoried ports.
SDK 0.2.0 remains unreleased. Nothing is published by this change.

| Capability | Contracts | Example selector | Status |
| --- | --- | --- | --- |
| Common services | `execution.InvocationContext` | `invocation-services` | New experimental; no host adapter |
| File processing | Native `api.formats`, experimental `FileProcessor` | `file-type-hooks` | Contracts/example only for new hooks |
| Online metadata | `ContextMetadataSource`, source transport/cache/context | `web-metadata-sources` | Offline fixtures; no live source port |
| Conversion | Existing native formats; experimental execution/resolution | `legacy-input-conversion` | Example context adapter; no pipeline integration |
| Library operations | `library.LibraryOperation`, read/mutation/job services | `library-operations` | In-memory fixtures; no Core adapter |
| Actions/preferences | `ExecutableAction`, `ActionContext`, `PreferencesSession` | `interface-actions` | Plain-Python test host |
| Editor | `editor.EditorTool`, document/edit groups | `editor-tools` | In-memory undo/redo; no editor host |
| Ebook shops | `shops.EbookShop`, query/offer/context | `ebook-store-ui` | Offline offers; no purchases |
| Devices | Optional read/write/delete/synchronisation | `device-drivers` | Simulated device; hardware unavailable |
| Database output | `database.output.DBOutputPlugin`, source/iterator/results | `database-output` | Supplied SQL example; no snapshot/export host |

The contracts live in domain modules under `LiuXin_alpha_plugins.api`, revision 3.
Host-derived signatures are retained; imports changed as described in the
[migration guide](api-migration.md). Optional service protocols
avoid forcing a read-only plugin to implement mutation or UI APIs. No new
entry-point groups or nominal ZIP bases are provided.

Run the independently installed examples with:

```sh
python -m liuxin_api_example.contract_walkthrough --all
```

Evidence levels remain distinct: **contract defined**, **example exercised**,
**host integrated**, **plugin port validated**. These new capabilities reach the
first two only. Host integration requires a real owning host, explicit admission and
registration, lifetime/failure tests and a representative installed port.
Concrete inherited implementations (EPUB metadata parents, TXTOutput, KOBOTOUCH)
remain additional porting work.

See the [contract catalogue](contracts.md), [execution guide](contracts/execution.md),
[library guide](contracts/library.md), [database-output guide](contracts/database_output.md)
and [example installation](../examples/contracts/README.md).
