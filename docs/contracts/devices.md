# Device discovery, inventory and optional I/O proposals

> **PRE-ALPHA — EXPERIMENTAL SOFTWARE**
>
> These experimental contracts and examples are not suitable for production use or
> irreplaceable data. Use isolated environments and disposable copies. Experimental
> signatures may change within 0.2.x. SDK 0.2.0 is unreleased; publication remains
> deferred. Examples do not register plugins or activate missing hosts.

[Coverage/status overview](../contracts.md) · [Installation and runner](../../examples/contracts/README.md#run-every-contract-family)

These are new proposals, not recovered Calibre device-driver compatibility.
`DeviceDriver[SessionT]` detects identities and opens sessions; `DeviceSession[BookT]`
provides inventory. DeviceIdentity scopes an opaque ID by driver. DeviceCapabilities
is passive; read/write flags do not supply missing byte-transfer methods.

## Contracts

| Contract | Role |
| --- | --- |
| `DeviceIdentity` | Opaque per-driver ID; it must not be treated as a filesystem path. |
| `DeviceCapabilities` | Advertise proposed device features without enabling any transport. |
| `DeviceSession` | Session owned by the opener. close is idempotent; use after close must fail. |
| `DeviceDriver` | Propose explicit discovery and session opening for a future device host. |

Import these names from `LiuXin_alpha_plugins.api.devices`.
[Complete signatures and member docstrings](../../src/LiuXin_alpha_plugins/api/devices.py)
are also available through Python `help()`; protocols have no default implementation.

## Ownership, failures and integration

Detection does not open persistent sessions. Open must reject identities belonging
to another driver; the opener owns close. Keep sessions open while consuming a lazy
inventory. close is idempotent and operations after closure fail. The original example simulates enumeration; revision 2 adds in-memory
upload/read/delete and metadata updates. No real transport, pairing or device
filesystem is implemented, and the device host remains unavailable.

## Device drivers

Current host status: **unavailable**. SDK status: **experimental**.

```sh
python -m liuxin_api_example.contract_walkthrough device-drivers
```

Expected output: `device-drivers: OK`. After installing the example distribution, this
recipe can also be run directly:

```python
from liuxin_api_example.family_examples import SimulatedDevice

driver = SimulatedDevice()
(identity,) = driver.detect()
session = driver.open(identity)
try:
    assert session.capabilities.enumerate_books
    assert not session.capabilities.write_books
    assert len(tuple(session.books())) == 1
finally:
    session.close()
```

Before host integration: Implement a device host and transport; test optional transfer/synchronisation capabilities, identity, pairing and resource ownership.

## Implementation and checks

Read the [example implementation](../../examples/contracts/src/liuxin_api_example/family_examples.py)
and [family runner](../../examples/contracts/src/liuxin_api_example/contract_walkthrough.py).
The installed-wheel suite executes every family and every Python recipe above.
Concrete implementations are structurally type-checked; protocols are not used
as a source of inherited placeholder methods. Run failures propagate with a nonzero
exit code; the runner removes its temporary directory even on failure.

## Revision 2 capability extensions

Revision 2 adds optional `DeviceReader`, `DeviceWriter`, `DeviceDeletion` and
`DeviceSynchronisation` protocols alongside the inventory-only session.
`DeviceBookReference` includes a device identity; adapters reject foreign
references before effects. `TransferRequest` and `TransferResult` describe uploads
and explicit terminal outcomes. `DeviceChangeResult` reports completed deletes
or metadata/collection changes, including partial results.

Owned read contexts close their streams; uploads borrow source streams. A lost
session raises `DeviceDisconnected` before effects. Retained effects require a
failed/cancelled receipt. Closing is idempotent and never implicitly reconnects.
Inventory/read/write flags alone do not implement capabilities: a host must
validate each advertised operation against its corresponding protocol.
The expanded walkthrough simulates transfers in memory; no USB discovery,
Kobo implementation, pairing, device database or hardware support is supplied.

[Capability tier overview](../plugin-tiers.md)

Exercise the revision 2 implementation through the installed runner:

```python
from liuxin_api_example.contract_walkthrough import run

run("device-drivers")
```

Revision 2 signatures: [devices](../../src/LiuXin_alpha_plugins/api/devices.py).
