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

## Experimental domain contracts

`liuxin_api_example.contract_cache` implements the complete experimental cache backend port
with a scalar-only in-memory snapshot. It exercises explicit attachment, refresh,
invalidation and borrowed database lifetime. It has no relationships and does not
claim to implement the host's cardinality-specific child classes.

`liuxin_api_example.family_examples` provides offline metadata hooks/sources, a simulated
device, text catalogue export, UI callback fixtures and an explicit utility probe.
The return annotations of `cache_factory` and `authoring_examples` check structural
conformance without inheriting empty protocol methods. No experimental entry points are
registered. These examples are not working host adapters or hardware drivers.
See the [contract coverage guide](../../docs/contracts.md) for missing integration work.

## Run every contract family

Use Python 3.14 and a local checkout or wheel of the unreleased SDK. From the SDK
repository root, create an environment and install both distributions:

```sh
python3.14 -m venv .venv
.venv/bin/python -m pip install .
.venv/bin/python -m pip install --no-deps ./examples/contracts
.venv/bin/python -m liuxin_api_example.contract_walkthrough --list
.venv/bin/python -m liuxin_api_example.contract_walkthrough --all
```

On Windows use `py -3.14 -m venv .venv` and `.venv\Scripts\python.exe`.
After installation, examples work outside this checkout without LiuXin-alpha.
Choose a single case, for example:

```sh
python -m liuxin_api_example.contract_walkthrough archives
```

Expected output is `archives: OK`; `--all` produces one `family: OK` line for each
of the 27 families. Failures raise an exception and produce a nonzero exit code.
Each case owns a temporary directory and cleans it on success or failure. The
runner uses no network, real database, GUI, native library or hardware device.

The [family guides](../../docs/contracts.md#family-guides-and-runnable-examples)
explain generic types, declaration fields, ownership, failure behavior and the
remaining host work. Their Python recipes are executed by the installed-wheel
suite. All public experimental classes, methods and properties have docstrings accessible
through `help()`, for example:

```python
from LiuXin_alpha_plugins.api.archives import Archive

help(Archive.get_file)
```

The archive example supports only limited, flat, read-only ZIP files in disposable
directories; it is not a general production extractor. Device and trigger cases
are simulations. Editor cases now exercise executable contracts with an in-memory host; retired
generic-API cases demonstrate migration decisions. Neither installs a host.

## Experimental capability tiers

Contract revision 3 covers all six plugin tiers and database output with offline
examples. New contracts are not host integration or completed plugin ports.
See the [capability tier guide](../../docs/plugin-tiers.md).
