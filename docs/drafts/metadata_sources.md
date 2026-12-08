# Web metadata sources

> **PRE-ALPHA — EXPERIMENTAL SOFTWARE**
>
> These draft contracts and examples are not suitable for production use or
> irreplaceable data. Use isolated environments and disposable copies. Draft
> signatures may change within 0.2.x. SDK 0.2.0 is unreleased; publication remains
> deferred. Examples do not register plugins or activate missing hosts.

[Coverage/status overview](../drafts.md) · [Installation and runner](../../examples/contracts/README.md#run-every-draft-family)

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

Import these names from `LiuXin_alpha_plugins.api.drafts.metadata_sources`.
[Complete signatures and member docstrings](../../src/LiuXin_alpha_plugins/api/drafts/metadata_sources.py)
are also available through Python `help()`; protocols have no default implementation.

## Ownership, failures and integration

identify puts metadata objects; download_cover puts `(source, bytes)` pairs.
Returning ends a producer call; there is no completion sentinel. The draft uses
`identifiers=None` instead of the legacy mutable default, so adapters must normalize
it before legacy calls. Poll abort between operations and avoid indefinitely blocked
queue puts; the SDK does not interrupt them. timeout is a request, not an enforced
deadline. Browser acquisition, authentication, networking, retries, cache persistence
and host metadata cleanup are outside this example. URLs returned from identifiers
are neither reachability checks nor authorization to fetch arbitrary content.

## Web metadata sources

Current host status: **compatibility**. SDK status: **draft**.

```sh
python -m liuxin_api_example.draft_walkthrough web-metadata-sources
```

Expected output: `web-metadata-sources: OK`. After installing the example distribution, this
recipe can also be run directly:

```python
import logging
from queue import Queue
from threading import Event
from liuxin_api_example.drafts import FixtureSource, Metadata

results: Queue[Metadata] = Queue()
abort = Event()
source = FixtureSource()
source.identify(logging.getLogger("demo"), results, abort, title="Example")
assert results.get_nowait() == Metadata("Example")
abort.set()
source.identify(logging.getLogger("demo"), results, abort)
assert results.empty()
```

Before promotion: Verify queues, timeout/cancellation, ranking, options and host browser/cache adapters.

## Implementation and checks

Read the [example implementation](../../examples/contracts/src/liuxin_api_example/drafts.py)
and [family runner](../../examples/contracts/src/liuxin_api_example/draft_walkthrough.py).
The installed-wheel suite executes every family and every Python recipe above.
Concrete implementations are structurally type-checked; protocols are not used
as a source of inherited placeholder methods. Run failures propagate with a nonzero
exit code; the runner removes its temporary directory even on failure.
