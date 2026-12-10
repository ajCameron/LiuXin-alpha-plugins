# File hooks, metadata readers/writers and synthesis

> **PRE-ALPHA — EXPERIMENTAL SOFTWARE**
>
> These experimental contracts and examples are not suitable for production use or
> irreplaceable data. Use isolated environments and disposable copies. Experimental
> signatures may change within 0.2.x. SDK 0.2.0 is unreleased; publication remains
> deferred. Examples do not register plugins or activate missing hosts.

[Coverage/status overview](../contracts.md) · [Installation and runner](../../examples/contracts/README.md#run-every-contract-family)

Use these ports for adapters to the inherited application hooks; prefer
`api.formats` for new native format capabilities. `DatabaseT` belongs to the
post-import host, and `MetadataT` is the actual metadata model, including any
explicit missing-result type. `FileHookDeclaration` describes eligible formats
and phases; all phase flags default to false.

## Contracts

| Contract | Role |
| --- | --- |
| `FileTypePlugin` | run returns the original or replacement path; postimport borrows the database. |
| `MetadataReader` | Borrow streams without closing them; path-based calls own their opened handles. |
| `MetadataWriter` | In-place writes are non-transactional; the caller must arrange backups. |
| `LXMetadataReader` | Retained LiuXin reader variant; the concrete metadata model remains external. |
| `MetadataTransform` | Public synthesis entry point; the legacy private transform hook is host-owned. |
| `FileHookDeclaration` | Proposed immutable scheduling data; the host validates and binds these flags. |

Import these names from `LiuXin_alpha_plugins.api.file_hooks`.
[Complete signatures and member docstrings](../../src/LiuXin_alpha_plugins/api/file_hooks.py)
are also available through Python `help()`; protocols have no default implementation.

## Ownership, failures and integration

`run` returns a path that must remain readable until the host consumes it;
`postimport` is a notification and does not promise rollback of the import.
Readers and writers borrow streams but own handles opened for path arguments.
Writers can partially modify data: arrange backups in the owning host. The example
rejects unsupported formats before writing, preserves the body and truncates an
old longer title. LX readers normalize to uppercase before adapting to the lower-
case text reader. Synthesis precedence/mutation is implementation policy; the
example chooses the first non-empty title without mutating its inputs.

## File type hooks

Current host status: **compatibility**. SDK status: **experimental**.

```sh
python -m liuxin_api_example.contract_walkthrough file-type-hooks
```

Expected output: `file-type-hooks: OK`. After installing the example distribution, this
recipe can also be run directly:

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from liuxin_api_example.contract_application import file_hook_demo

with TemporaryDirectory() as directory:
    file_hook_demo(Path(directory))  # Identity hook and post-import notification.
```

Before host integration: Verify import/preprocess/postprocess scheduling and replacement file ownership.

## Legacy metadata readers

Current host status: **compatibility**. SDK status: **experimental**.

```sh
python -m liuxin_api_example.contract_walkthrough legacy-metadata-readers
```

Expected output: `legacy-metadata-readers: OK`. After installing the example distribution, this
recipe can also be run directly:

```python
from io import BytesIO
from liuxin_api_example.contract_application import LXReader
from liuxin_api_example.family_examples import Metadata, TextMetadataHooks

with BytesIO(b"A title\nBody") as stream:
    assert TextMetadataHooks().get_metadata(stream, "txt") == Metadata("A title")
    stream.seek(0)
    assert LXReader().get_metadata(stream, "TXT") == Metadata("A title")
    assert not stream.closed
```

Before host integration: Bridge stream/path ownership and specialize the actual metadata model.

## Legacy metadata writers

Current host status: **compatibility**. SDK status: **experimental**.

```sh
python -m liuxin_api_example.contract_walkthrough legacy-metadata-writers
```

Expected output: `legacy-metadata-writers: OK`. After installing the example distribution, this
recipe can also be run directly:

```python
from io import BytesIO
from liuxin_api_example.family_examples import Metadata, TextMetadataHooks

with BytesIO(b"Old long title\nBody") as stream:
    TextMetadataHooks().set_metadata(stream, Metadata("New"), "txt")
    assert stream.getvalue() == b"New\nBody" and not stream.closed
```

Before host integration: Specify write failure and backup policy; prefer api.formats for new readers/writers.

## Metadata synthesis

Current host status: **compatibility**. SDK status: **experimental**.

```sh
python -m liuxin_api_example.contract_walkthrough metadata-synthesis
```

Expected output: `metadata-synthesis: OK`. After installing the example distribution, this
recipe can also be run directly:

```python
from liuxin_api_example.contract_application import Synthesize
from liuxin_api_example.family_examples import Metadata

first, second = Metadata(""), Metadata(" Chosen ")
assert Synthesize().transform_metadata(first, second) == Metadata("Chosen")
assert second.title == " Chosen "
```

Before host integration: Bridge target-class dispatch and the private legacy transform hook.

## Implementation and checks

Read the [example implementation](../../examples/contracts/src/liuxin_api_example/contract_application.py)
and [family runner](../../examples/contracts/src/liuxin_api_example/contract_walkthrough.py).
The installed-wheel suite executes every family and every Python recipe above.
Concrete implementations are structurally type-checked; protocols are not used
as a source of inherited placeholder methods. Run failures propagate with a nonzero
exit code; the runner removes its temporary directory even on failure.

## Revision 2 capability extensions

Revision 2 adds `FileProcessor.process(source, context)` and
`FileProcessResult(path, replaced)` for context-aware hooks. The input remains
caller-owned. Replacements live in the borrowed workspace until consumed; the
plugin does not overwrite the input or delete a returned replacement early.
Scheduling still uses `FileHookDeclaration`. Native metadata ports should use
the existing `api.formats` readers/writers rather than another metadata model.
The file-hook walkthrough now exercises an independently implemented processor.

[Capability tier overview](../plugin-tiers.md)

Exercise the revision 2 implementation through the installed runner:

```python
from liuxin_api_example.contract_walkthrough import run

run("file-type-hooks")
```

Revision 2 signatures: [file_hooks](../../src/LiuXin_alpha_plugins/api/file_hooks.py).
