# Library operations

> **PRE-ALPHA — EXPERIMENTAL SOFTWARE.** Contract revision 3 is not host integration.
> These contracts are not suitable for production use or irreplaceable data.
> Use disposable data. Signatures can change within 0.2.x.

## library-operations

Host status: `not-integrated`.

`LibraryOperation[RequestT, ContextT, ResultT]` exposes `run(request, context)`
without a GUI dependency. `LibraryOperationContext` composes invocation services,
a read interface, optional mutations and optional job submission. Use `None` as
the generic capability type when a service is unavailable.

`RecordReference` scopes an opaque record ID by library and entity kind. No
calibre book integer is assumed to identify a LiuXin work, expression or item.
`LibraryRead` supplies typed queries, detached metadata/custom fields, format
selectors and context-managed format/cover streams. Hosts reject foreign records.
The stream context owns closing its stream; it does not close the library.

`LibraryMutations.apply` accepts typed intent and a request ID, returning a
`MutationReceipt` with completed/cancelled/failed status, typed effects and
diagnostics. The host owns transactions and replay handling. Reusing a request ID
for different intent must fail. No callback may commit a borrowed connection.

`JobSubmission` covers submit/status/result/cancel. Requests are detached; results
are absent until terminal. Cancellation requests do not prove work has stopped.
Worker-side execution remains the existing `api.jobs.JobHandlerAPI`; no second
worker or replacement JobBackend is introduced. The example queue is explicitly
advanced by its test host. Library-close callbacks keep their existing signature;
the future host must define closing order and remaining read permissions.

```python
from liuxin_api_example.contract_walkthrough import run

run("library-operations")
```

Run directly with `python -m liuxin_api_example.contract_walkthrough library-operations`.

Contract definitions include reStructuredText documentation for every field and
callback. Import the module and use `help()` for exact signatures and ownership.
These examples run from the separately installed example distribution with no
LiuXin-alpha, calibre, GUI toolkit, network service or device attached.

Promotion requirement: Adapt typed library reads, explicit mutations and job submissions through Core; validate real port identities and receipts.

[Experimental catalogue](../contracts.md) · [Tier overview](../plugin-tiers.md)

Revision 2 signatures: [library](../../src/LiuXin_alpha_plugins/api/library.py).
