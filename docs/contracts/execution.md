# Borrowed execution services

> **PRE-ALPHA — EXPERIMENTAL SOFTWARE.** Contract revision 3 is not host integration.
> These contracts are not suitable for production use or irreplaceable data.
> Use disposable data. Signatures can change within 0.2.x.

## invocation-services

Host status: `not-integrated`.

`InvocationContext` supplies scoped preferences, a logger, a borrowed workspace,
`check_cancelled()` and `report(JobProgressUpdate)`. Context construction and
retirement are host actions. Plugins leave borrowed services open and do not
retain them in background jobs. The host owns workspace cleanup. Progress is an
observation, not an operation completion receipt.

`OperationCancelled` acknowledges cooperative cancellation. Check before effects
and between bounded work units. An operation with retained effects returns its
documented partial receipt instead. Checking a flag cannot roll back a write.
Preference reads retain the SDK's captured/live distinction; a live client may
still deny writes. No new persistence mechanism is introduced.

The existing application declarations, lifecycle/resource protocols and registry
remain authoritative. This context is not a nominal ZIP plugin base: the current
host still requires its native Plugin inheritance. Activation, retirement and
compatibility admission need a future tested adapter.

```python
from liuxin_api_example.contract_walkthrough import run

run("invocation-services")
```

Run directly with `python -m liuxin_api_example.contract_walkthrough invocation-services`.

Contract definitions include reStructuredText documentation for every field and
callback. Import the module and use `help()` for exact signatures and ownership.
These examples run from the separately installed example distribution with no
LiuXin-alpha, calibre, GUI toolkit, network service or device attached.

Promotion requirement: Define host context admission/retirement and adapters for scoped preferences, progress and cancellation.

[Experimental catalogue](../contracts.md) · [Tier overview](../plugin-tiers.md)

Revision 2 signatures: [execution](../../src/LiuXin_alpha_plugins/api/execution.py).
