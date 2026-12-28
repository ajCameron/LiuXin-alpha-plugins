# LiuXin-alpha-plugins

> **PRE-ALPHA — EXPERIMENTAL SOFTWARE**
>
> This SDK is under active development and is not suitable for production use.
> Do not use it with irreplaceable data. Test integrations in isolated environments
> with disposable copies. Bugs and incomplete functionality are expected. Public
> interfaces may change between minor releases.

Plugin authoring contracts and reusable Provider helpers for LiuXin. Install the
`liuxin-alpha-plugins` distribution and import `LiuXin_alpha_plugins`. Python 3.14
or newer is required. There are no third-party runtime dependencies, and the
application is not needed to import or test the SDK.

## Installation

The current checkout is **0.2.1, unreleased**, with the import name
`LiuXin_alpha_plugins`. Production PyPI publication remains deferred. Install
from this checkout using Python 3.14 or newer:

```sh
python3.14 -m venv .venv
.venv/bin/python -m pip install .
```

On Windows, use `py -3.14 -m venv .venv` and `.venv\Scripts\python.exe`.
The older [TestPyPI 0.1.0](https://test.pypi.org/project/liuxin-alpha-plugins/0.1.0/)
uses `liuxin_alpha_plugins` and does not provide the new import name. To evaluate
that historical version in a separate virtual environment:

```sh
.venv/bin/python -m pip install --index-url https://test.pypi.org/simple/ --no-deps 'liuxin-alpha-plugins==0.1.0'
```

This SDK has no runtime dependencies. Install other development tools from normal
PyPI separately; keep TestPyPI limited to this SDK evaluation.

```python
from LiuXin_alpha_plugins.api.cli import CliCommandContext
from LiuXin_alpha_plugins.api.preferences import PreferenceDeclaration
from LiuXin_alpha_plugins.api.providers import (
    ProviderAPI,
    ProviderRecordRef,
    ProviderPlugin,
)
from LiuXin_alpha_plugins.api.storage.drivers import StorageDriverAPI
from LiuXin_alpha_plugins.api.database import DatabaseDriverAPI
from LiuXin_alpha_plugins.registry import PluginRegistry

# Default implementations to subclass live in the domain modules.
from LiuXin_alpha_plugins.databases import DatabaseDriverBase
from LiuXin_alpha_plugins.storage import StorageDriverBase, StoreBase
```

**To write a plugin, start with the [plugin guides](docs/guides/README.md).** They help
you choose a type, and each has complete, tested code.

See [authoring](https://github.com/ajCameron/LiuXin-alpha-plugins/blob/main/docs/authoring.md)
for the package boundary and migration policy. The SDK provides contracts and
helpers; the application supplies execution, configuration, persistence and
plugin installation. Installing this SDK does not install the LiuXin application.

The SDK holds both contracts and plugin-agnostic helpers shared by the host and
this project's plugin repositories. Helpers that need heavy libraries go behind
optional extras. `api` holds contracts only; default implementations are the
`...Base` classes in the domain modules (`storage`, `databases`, `formats` and so
on). See [package scope](docs/package-scope.md) for what belongs here and when a
split into separate distributions would be worth it.

See the [API catalogue](docs/api.md) for storage, database, format, maintenance,
terminal, job, discovery and shared authoring contracts, with explicit host
ownership and registration requirements.

Contracts for the remaining plugin families are listed in the [contract coverage guide](docs/contracts.md).
Each of the 27 families has [member docstrings, a focused guide and a runnable example](docs/contracts.md#family-guides-and-runnable-examples).
**Contract coverage is not working host support.** Experimental families may change within
0.2.x; unavailable and retired families remain unavailable or retired.

## Compatibility and status

`0.2.1` identifies the next distribution version; it does **not** mean
production-ready. `0.2.0` was never published. The 0.2.x series renames the 0.1.x
import namespace to `LiuXin_alpha_plugins`; update imports and require `liuxin-alpha-plugins>=0.2.0,<0.3` together. There is no
lowercase compatibility alias. Supported public imports and documented contracts
remain compatible within `0.2.x`; later breaking changes require `0.3.0` and
migration notes. Private internals are not covered.

Read the [changelog](https://github.com/ajCameron/LiuXin-alpha-plugins/blob/main/CHANGELOG.md)
and [release guide](https://github.com/ajCameron/LiuXin-alpha-plugins/blob/main/docs/releases.md)
for known limitations, validation and publication instructions.

## Development

```sh
python -m venv .venv
.venv/bin/python -m pip install '.[test,quality,release]'
.venv/bin/python -m pip install --no-deps ./examples/contracts
.venv/bin/python -m pytest -q
.venv/bin/python scripts/check_boundaries.py
.venv/bin/python scripts/check_stability.py
.venv/bin/python scripts/check_api_purity.py
.venv/bin/python -m ruff check .
.venv/bin/python -m ruff format --check .
.venv/bin/python -m basedpyright
.venv/bin/python -m build --outdir release/dist
.venv/bin/python -m twine check --strict release/dist/*
.venv/bin/python scripts/release_checks.py artifacts --dist release/dist
.venv/bin/python scripts/test_artifacts.py --dist release/dist
```

Tests use the installed package. Reinstall after editing source. The boundary
check scans deferred imports and imports every module in fresh processes that
reject application imports. CI also builds and tests the wheel away from source.

For coordinated development, LiuXin-alpha's `scripts/build_plugin_wheels.py`
builds this sibling checkout first, then its consumers into one wheel directory.
The host accepts SDK versions `>=0.2.0,<0.3` and records an exact SDK commit for
CI. Consumers currently need the local SDK wheel route; normal PyPI dependency
resolution remains deferred with production publication.

The code was extracted from LiuXin-alpha. See
[LICENSE](https://github.com/ajCameron/LiuXin-alpha-plugins/blob/main/LICENSE),
[COPYRIGHT](https://github.com/ajCameron/LiuXin-alpha-plugins/blob/main/COPYRIGHT), and
[LICENSES](https://github.com/ajCameron/LiuXin-alpha-plugins/tree/main/LICENSES)
for the existing GPL-3.0-only licensing and retained attribution.

## Stability levels

Every module declares `__stability__`: `stable` contracts keep their documented
behaviour within 0.2.x, `experimental` ones may change, and `retired` ones exist only
for migration. Check an object with `LiuXin_alpha_plugins.stability.stability_of`.
See [stability levels](docs/stability.md) for the current assignment.

## Experimental capability tiers

Contract revision 3 covers all six plugin tiers and database output with offline
examples. New contracts are not host integration or completed plugin ports.
See the [capability tier guide](docs/plugin-tiers.md).

The [review after 49 ported subsets](docs/reviews/2026-12-10-porting-feedback.md)
records current SDK gaps, host fixes and a staged improvement proposal. It does not
change API guarantees or promote experimental families to production support.

Two [faults on Windows](docs/reviews/2026-12-28-windows-faults.md) are known and not yet
fixed.

The former staging namespace has been removed. See the
[domain import migration](docs/api-migration.md) before updating an existing integration.
