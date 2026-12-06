# LiuXin-alpha-plugins

> **PRE-ALPHA — EXPERIMENTAL SOFTWARE**
>
> This SDK is under active development and is not suitable for production use.
> Do not use it with irreplaceable data. Test integrations in isolated environments
> with disposable copies. Bugs and incomplete functionality are expected. Public
> interfaces may change between minor releases.

Plugin authoring contracts and reusable Provider helpers for LiuXin. Install the
`liuxin-alpha-plugins` distribution and import `liuxin_alpha_plugins`. Python 3.14
or newer is required. There are no third-party runtime dependencies, and the
application is not needed to import or test the SDK.

## Installation

Use a Python 3.14 or newer virtual environment:

```sh
python3.14 -m venv .venv
.venv/bin/python -m pip install 'liuxin-alpha-plugins==0.1.0'
```

On Windows, use `py -3.14 -m venv .venv` and `.venv\Scripts\python.exe`.
The first public upload is tracked by the
[release workflow](https://github.com/ajCameron/LiuXin-alpha-plugins/actions/workflows/release.yml).
Until that workflow completes, build from the source checkout as described below.

```python
from liuxin_alpha_plugins.cli import CliCommandContext
from liuxin_alpha_plugins.preferences import PreferenceDeclaration
from liuxin_alpha_plugins.providers.api import ProviderAPI, ProviderRecordRef
from liuxin_alpha_plugins.providers.plugin import ProviderPlugin
from liuxin_alpha_plugins.registry import PluginRegistry
```

See [authoring](https://github.com/ajCameron/LiuXin-alpha-plugins/blob/main/docs/authoring.md)
for the package boundary and migration policy. The SDK provides contracts and
helpers; the application supplies execution, configuration, persistence and
plugin installation. Installing this SDK does not install the LiuXin application.

## Compatibility and status

`0.1.0` identifies a distribution release; it does **not** mean production-ready.
Supported public imports and documented contracts remain compatible within
`0.1.x`. Breaking changes require `0.2.0` and migration notes. Private internals
are not covered. Plugin authors should declare `liuxin-alpha-plugins>=0.1.0,<0.2`.

Read the [changelog](https://github.com/ajCameron/LiuXin-alpha-plugins/blob/main/CHANGELOG.md)
and [release guide](https://github.com/ajCameron/LiuXin-alpha-plugins/blob/main/docs/releases.md)
for known limitations, validation and publication instructions.

## Development

```sh
python -m venv .venv
.venv/bin/python -m pip install '.[test,quality,release]'
.venv/bin/python -m pytest -q
.venv/bin/python scripts/check_boundaries.py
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
The host accepts SDK versions `>=0.1.0,<0.2` and records an exact SDK commit for
CI. This path also supports unpublished, coordinated SDK changes; normal consumer
installations can resolve the released SDK from PyPI after publication.

The code was extracted from LiuXin-alpha. See
[LICENSE](https://github.com/ajCameron/LiuXin-alpha-plugins/blob/main/LICENSE),
[COPYRIGHT](https://github.com/ajCameron/LiuXin-alpha-plugins/blob/main/COPYRIGHT), and
[LICENSES](https://github.com/ajCameron/LiuXin-alpha-plugins/tree/main/LICENSES)
for the existing GPL-3.0-only licensing and retained attribution.
