# Device discovery and inventory proposals

> **PRE-ALPHA — EXPERIMENTAL SOFTWARE**
>
> These draft contracts and examples are not suitable for production use or
> irreplaceable data. Use isolated environments and disposable copies. Draft
> signatures may change within 0.2.x. SDK 0.2.0 is unreleased; publication remains
> deferred. Examples do not register plugins or activate missing hosts.

[Coverage/status overview](../drafts.md) · [Installation and runner](../../examples/contracts/README.md#run-every-draft-family)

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

Import these names from `LiuXin_alpha_plugins.api.drafts.devices`.
[Complete signatures and member docstrings](../../src/LiuXin_alpha_plugins/api/drafts/devices.py)
are also available through Python `help()`; protocols have no default implementation.

## Ownership, failures and integration

Detection does not open persistent sessions. Open must reject identities belonging
to another driver; the opener owns close. Keep sessions open while consuming a lazy
inventory. close is idempotent and operations after closure fail. The example is
entirely simulated and supports enumeration only. No transport, pairing, filesystem,
upload/delete, permissions or timeout policy is implemented, and the device host
remains unavailable.

## Device drivers

Current host status: **unavailable**. SDK status: **draft**.

```sh
python -m liuxin_api_example.draft_walkthrough device-drivers
```

Expected output: `device-drivers: OK`. After installing the example distribution, this
recipe can also be run directly:

```python
from liuxin_api_example.drafts import SimulatedDevice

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

Before promotion: Implement a device host and transport, pairing and ownership policies; this is a new inventory-only proposal.

## Implementation and checks

Read the [example implementation](../../examples/contracts/src/liuxin_api_example/drafts.py)
and [family runner](../../examples/contracts/src/liuxin_api_example/draft_walkthrough.py).
The installed-wheel suite executes every family and every Python recipe above.
Concrete implementations are structurally type-checked; protocols are not used
as a source of inherited placeholder methods. Run failures propagate with a nonzero
exit code; the runner removes its temporary directory even on failure.
