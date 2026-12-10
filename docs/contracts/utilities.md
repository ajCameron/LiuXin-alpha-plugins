# Native utility probes and resolution

> **PRE-ALPHA — EXPERIMENTAL SOFTWARE**
>
> These experimental contracts and examples are not suitable for production use or
> irreplaceable data. Use isolated environments and disposable copies. Experimental
> signatures may change within 0.2.x. SDK 0.2.0 is unreleased; publication remains
> deferred. Examples do not register plugins or activate missing hosts.

[Coverage/status overview](../contracts.md) · [Installation and runner](../../examples/contracts/README.md#run-every-contract-family)

`UtilityProbe` describes the optional `__liuxin_plugin_probe__()` function.
`UtilityResolver` describes mapping lookup; `UtilityDeclaration` documents a module
name, required exports and proposed layer preference. It does not amend an allowlist,
load a binary or validate its ABI.

## Contracts

| Contract | Role |
| --- | --- |
| `UtilityProbe` | Optional module function, called explicitly by the host resolver. |
| `UtilityDeclaration` | Proposed export inventory. This does not amend the host's allowlist. |
| `UtilityResolver` | Existing mapping access shape; host owns resolution, probing and cache writes. |

Import these names from `LiuXin_alpha_plugins.api.utilities`.
[Complete signatures and member docstrings](../../src/LiuXin_alpha_plugins/api/utilities.py)
are also available through Python `help()`; protocols have no default implementation.

## Ownership, failures and integration

The host resolver chooses compiled/alpha/beta/legacy implementations, runs probes
and owns its machine-specific cache. A successful lookup returns `(module, None)`;
an unavailable candidate can return `(None, diagnostic)`, and an unknown name raises
KeyError. Existing hosts accept absent probes; false results and probe exceptions
reject a candidate. The example resolves one fake ModuleType only when indexed,
checks exports, and caches it. It performs no imports, native execution or disk
cache writes. Do not log secrets in diagnostic reasons.

## Native utilities

Current host status: **active**. SDK status: **experimental**.

```sh
python -m liuxin_api_example.contract_walkthrough native-utilities
```

Expected output: `native-utilities: OK`. After installing the example distribution, this
recipe can also be run directly:

```python
from liuxin_api_example.contract_walkthrough import Resolver
from liuxin_api_example.family_examples import FixtureProbe

probe = FixtureProbe()
resolver = Resolver(probe)
assert probe.calls == 0
module, error = resolver["example"]
assert module is not None and error is None and probe.calls == 1
assert resolver["example"][0] is module and probe.calls == 1
```

Before host integration: Verify allowlists, native ABI/export requirements, fallback ordering and machine-specific cache policy.

## Implementation and checks

Read the [example implementation](../../examples/contracts/src/liuxin_api_example/contract_walkthrough.py)
and [family runner](../../examples/contracts/src/liuxin_api_example/contract_walkthrough.py).
The installed-wheel suite executes every family and every Python recipe above.
Concrete implementations are structurally type-checked; protocols are not used
as a source of inherited placeholder methods. Run failures propagate with a nonzero
exit code; the runner removes its temporary directory even on failure.
