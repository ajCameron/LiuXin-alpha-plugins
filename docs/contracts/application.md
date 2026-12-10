# Application lifecycle, resources and settings

> **PRE-ALPHA — EXPERIMENTAL SOFTWARE**
>
> These experimental contracts and examples are not suitable for production use or
> irreplaceable data. Use isolated environments and disposable copies. Experimental
> signatures may change within 0.2.x. SDK 0.2.0 is unreleased; publication remains
> deferred. Examples do not register plugins or activate missing hosts.

[Coverage/status overview](../contracts.md) · [Installation and runner](../../examples/contracts/README.md#run-every-contract-family)

Use these ports when adapting the retained native plugin base. Implement
`ApplicationPlugin` in a plugin; inject `PluginResources` from its owning runtime.
A resource port is not permission to replace the runtime's ZIP loader or locks.
`PluginSettings[WidgetT]` specializes configuration with the owning GUI's widget.
The passive declaration describes identity and policy, not an entry-point manifest.

## Contracts

| Contract | Role |
| --- | --- |
| `ApplicationPluginDeclaration` | Proposed passive identity, not an installation or entry-point manifest. |
| `ApplicationPlugin` | Author-facing hooks of the retained application plugin base. |
| `PluginResources` | Borrowed runtime services; resource bytes outlive an operation, handles do not. |
| `PluginSettings` | Optional configuration hooks. The GUI and its widget lifetime are host-owned. |

Import these names from `LiuXin_alpha_plugins.api.application`.
[Complete signatures and member docstrings](../../src/LiuXin_alpha_plugins/api/application.py)
are also available through Python `help()`; protocols have no default implementation.

## Ownership, failures and integration

The host calls initialize, serializes operations, retires outstanding callbacks,
then calls shutdown. Keep plugin-owned cleanup separate from borrowed database,
GUI and resource lifetimes. The resource example restores attributes on exceptions
but deliberately supplies neither locking nor ZIP extraction. Settings validation
must complete before saving; the example copies its dictionary widget rather than
retaining it. Real persistence, activation failure and shutdown policy need a host.

## Application lifecycle

Current host status: **compatibility**. SDK status: **experimental**.

```sh
python -m liuxin_api_example.contract_walkthrough application-lifecycle
```

Expected output: `application-lifecycle: OK`. After installing the example distribution, this
recipe can also be run directly:

```python
from liuxin_api_example.contract_application import lifecycle_demo

lifecycle_demo()  # Activation, resource scope, configuration and shutdown.
```

Before host integration: Bridge the native plugin base without copying its ZIP loader, locks, retirement or preference runtime.

## Implementation and checks

Read the [example implementation](../../examples/contracts/src/liuxin_api_example/contract_application.py)
and [family runner](../../examples/contracts/src/liuxin_api_example/contract_walkthrough.py).
The installed-wheel suite executes every family and every Python recipe above.
Concrete implementations are structurally type-checked; protocols are not used
as a source of inherited placeholder methods. Run failures propagate with a nonzero
exit code; the runner removes its temporary directory even on failure.
