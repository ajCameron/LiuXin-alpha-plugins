# Archives and member records

> **PRE-ALPHA — EXPERIMENTAL SOFTWARE**
>
> These experimental contracts and examples are not suitable for production use or
> irreplaceable data. Use isolated environments and disposable copies. Experimental
> signatures may change within 0.2.x. SDK 0.2.0 is unreleased; publication remains
> deferred. Examples do not register plugins or activate missing hosts.

[Coverage/status overview](../contracts.md) · [Installation and runner](../../examples/contracts/README.md#run-every-contract-family)

`Archive[MemberT]` works with a concrete member record such as `zipfile.ZipInfo`.
`ArchiveFactory[ArchiveT]` opens a caller-owned instance; `ArchiveDeclaration`
advertises supported modes/formats. `ArchiveMember` is deliberately a small
read-only metadata view, not a second ZIP implementation.

## Contracts

| Contract | Role |
| --- | --- |
| `ArchiveMember` | Read-only subset shared by ZIP-like member records. |
| `Archive` | Open archive owned by its caller; close must be idempotent. |
| `ArchiveFactory` | Proposed construction port. Opening happens only when explicitly invoked. |
| `ArchiveDeclaration` | Proposed passive format advertisement; factory/runtime support must agree. |

Import these names from `LiuXin_alpha_plugins.api.archives`.
[Complete signatures and member docstrings](../../src/LiuXin_alpha_plugins/api/archives.py)
are also available through Python `help()`; protocols have no default implementation.

## Ownership, failures and integration

Use `with` and explicit keyword arguments for extractall: the legacy abstract and
concrete APIs disagree on positional order. Experimental passwords are bytes or None.
files/folders are properties; get_file copies to a destination and returns None.

The `FlatZip` example is read-only and accepts only flat, unencrypted regular files:
32 entries maximum, 1 MiB per member, 4 MiB total declared size. It rejects duplicate
names, traversal, directories and symlink members; it bounds decoded reads and uses
exclusive output creation. It is for owned disposable directories, not concurrent
adversarial filesystem access. Multi-member extraction is not atomic, and format
recognition alone does not imply safe extraction. Production hosts need broader
path, quota, overwrite and cleanup policies. Write hooks raise PermissionError.

## Archives

Current host status: **compatibility**. SDK status: **experimental**.

```sh
python -m liuxin_api_example.contract_walkthrough archives
```

Expected output: `archives: OK`. After installing the example distribution, this
recipe can also be run directly:

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from liuxin_api_example.contract_archives import archive_demo

with TemporaryDirectory() as directory:
    archive_demo(Path(directory))  # Owns fixture creation, extraction and close.
```

Before host integration: Resolve positional order/password differences; test traversal, links, limits and overwrite policy in the host.

## Implementation and checks

Read the [example implementation](../../examples/contracts/src/liuxin_api_example/contract_archives.py)
and [family runner](../../examples/contracts/src/liuxin_api_example/contract_walkthrough.py).
The installed-wheel suite executes every family and every Python recipe above.
Concrete implementations are structurally type-checked; protocols are not used
as a source of inherited placeholder methods. Run failures propagate with a nonzero
exit code; the runner removes its temporary directory even on failure.
