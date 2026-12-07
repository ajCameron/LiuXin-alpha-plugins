# Plugin API examples

> **PRE-ALPHA — EXPERIMENTAL SOFTWARE.** Use disposable test data. These examples
> are not production backends. SDK 0.2.0 is unreleased; do not resolve it from PyPI.

After installing a local SDK wheel into a Python 3.14 environment:

```sh
python -m pip install --no-deps ./examples/contracts
```

The example distribution depends only on `liuxin-alpha-plugins`. Its record
provider declares the existing `liuxin.providers` entry point. Every other example
uses explicit invocation/registration; installation does not activate it.

```python
from liuxin_api_example.storage import MemoryDriver

with MemoryDriver({"book.txt": b"Hello"}) as driver:
    assert driver.read_file("book.txt") == b"Hello"
```

`MemoryStore` demonstrates the distinct Store identity and lifecycle. Call
`startup()` before entering its context; closing the Store closes its owned driver.
`BACKEND` is a descriptor for explicit host backend registration.

`TextMetadata`, `CopyText`, `CountEvents`, `EchoJob`, `HelloCommand`,
`HelloLifecycle`, `FixedDiscovery` and `cli_command` implement the corresponding
SDK contracts. The host supplies execution contexts and owns their lifetimes.
`DatabaseDriverTemplate` is intentionally abstract: it demonstrates the generic
driver boundary and registration declaration without pretending to implement a
complete SQL backend. See the application's real driver contract suites.

SDK tests exercise these examples from an installed distribution. Artifact checks
build/install the example from the SDK source distribution and run outside the
checkout with no LiuXin-alpha installation. See the [API guide](../../docs/api.md).

## Experimental drafts

`liuxin_api_example.draft_cache` implements the complete draft cache backend port
with a scalar-only in-memory snapshot. It exercises explicit attachment, refresh,
invalidation and borrowed database lifetime. It has no relationships and does not
claim to implement the host's cardinality-specific child classes.

`liuxin_api_example.drafts` provides offline metadata hooks/sources, a simulated
device, text catalogue export, UI callback fixtures and an explicit utility probe.
The return annotations of `cache_factory` and `authoring_examples` check structural
conformance without inheriting empty protocol methods. No draft entry points are
registered. These examples are not working host adapters or hardware drivers.
See the [draft coverage guide](../../docs/drafts.md) for missing integration work.
