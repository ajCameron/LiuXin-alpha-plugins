# Web metadata sources

> **PRE-ALPHA — EXPERIMENTAL SOFTWARE**
>
> These experimental contracts and examples are not suitable for production use or
> irreplaceable data. Use isolated environments and disposable copies. Experimental
> signatures may change within 0.2.x. SDK 0.2.0 is unreleased; publication remains
> deferred. Examples do not register plugins or activate missing hosts.

[Coverage/status overview](../contracts.md) · [Installation and runner](../../examples/contracts/README.md#run-every-contract-family)

`MetadataSource[MetadataT, SortKeyT]` describes producer callbacks and ranking.
Use a concrete metadata model and a comparable key type. Queue, cancellation and
logging protocols are borrowed invocation services; `SourceOption` is passive
configuration data, not a preference store.

## Contracts

| Contract | Role |
| --- | --- |
| `Cancellation` | Read a cooperative cancellation flag without owning its lifetime. |
| `ResultQueue` | Compatible with queue.Queue; producers must observe cancellation between puts. |
| `SourceLog` | Borrow the owning source host's logging operations. |
| `SourceOption` | Passive option description; validation and persistence belong to the host. |
| `MetadataSource` | Author entry points of Source, with safe None defaults for identifiers. |

Import these names from `LiuXin_alpha_plugins.api.metadata_sources`.
[Complete signatures and member docstrings](../../src/LiuXin_alpha_plugins/api/metadata_sources.py)
are also available through Python `help()`; protocols have no default implementation.

## Ownership, failures and integration

identify puts metadata objects; download_cover puts `(source, bytes)` pairs.
Returning ends a producer call; there is no completion sentinel. The experimental uses
`identifiers=None` instead of the legacy mutable default, so adapters must normalize
it before legacy calls. Poll abort between operations and avoid indefinitely blocked
queue puts; the SDK does not interrupt them. timeout is a request, not an enforced
deadline. Browser acquisition, authentication, networking, retries, cache persistence
and host metadata cleanup are outside this example. URLs returned from identifiers
are neither reachability checks nor authorization to fetch arbitrary content.

## Web metadata sources

Current host status: **compatibility**. SDK status: **experimental**.

```sh
python -m liuxin_api_example.contract_walkthrough web-metadata-sources
```

Expected output: `web-metadata-sources: OK`. After installing the example distribution, this
recipe can also be run directly:

```python
import logging
from queue import Queue
from threading import Event
from liuxin_api_example.family_examples import FixtureSource, Metadata

results: Queue[Metadata] = Queue()
abort = Event()
source = FixtureSource()
source.identify(logging.getLogger("demo"), results, abort, title="Example")
assert results.get_nowait() == Metadata("Example")
abort.set()
source.identify(logging.getLogger("demo"), results, abort)
assert results.empty()
```

Before host integration: Verify queues, timeout/cancellation, ranking, options and host browser/cache adapters.

## Implementation and checks

Read the [example implementation](../../examples/contracts/src/liuxin_api_example/family_examples.py)
and [family runner](../../examples/contracts/src/liuxin_api_example/contract_walkthrough.py).
The installed-wheel suite executes every family and every Python recipe above.
Concrete implementations are structurally type-checked; protocols are not used
as a source of inherited placeholder methods. Run failures propagate with a nonzero
exit code; the runner removes its temporary directory even on failure.

## Revision 2 capability extensions

Revision 2 adds `ContextMetadataSource`, `SourceQuery`, `SourceMatch` and
`SourceContext`. The context supplies invocation services, `SourceTransport` and
`SourceCache`; the original callbacks and queue semantics remain available.

Identify returns detached matches in ascending finite rank order; ties preserve
source order. Ranks are meaningful only within one source. Return marks completion.
Cover lookup returns bytes or None. Hosts choose the concrete metadata model.

Transport response contexts own their binary streams; sources must exit the
context on parsing failures too. Timeouts and cache TTLs are finite positive
seconds. Headers use lowercase keys. Error statuses are visible to sources;
transport failures raise OSError. Authentication, retries, origin policy and
persistence belong to the injected implementation. No browser automation is
implied. The existing provider HTTP helper is unchanged. The walkthrough uses
only fixed response fixtures and a deterministic cache clock.

[Capability tier overview](../plugin-tiers.md)

Exercise the revision 2 implementation through the installed runner:

```python
from liuxin_api_example.contract_walkthrough import run

run("web-metadata-sources")
```

Revision 2 signatures: [metadata_sources](../../src/LiuXin_alpha_plugins/api/metadata_sources.py).
