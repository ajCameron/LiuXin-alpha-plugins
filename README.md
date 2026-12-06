# LiuXin-alpha-plugins

Plugin authoring contracts and reusable Provider helpers for LiuXin. Install the
`liuxin-alpha-plugins` distribution and import `liuxin_alpha_plugins`. Python 3.14
or newer is required. There are no third-party runtime dependencies, and the
application is not needed to import or test the SDK.

```python
from liuxin_alpha_plugins.cli import CliCommandContext
from liuxin_alpha_plugins.preferences import PreferenceDeclaration
from liuxin_alpha_plugins.providers.api import ProviderAPI, ProviderRecordRef
from liuxin_alpha_plugins.providers.plugin import ProviderPlugin
from liuxin_alpha_plugins.registry import PluginRegistry
```

See [authoring](docs/authoring.md) for the package boundary and migration policy.

## Development

```sh
python -m venv .venv
.venv/bin/python -m pip install '.[test,quality]'
.venv/bin/python -m pytest -q
.venv/bin/python scripts/check_boundaries.py
.venv/bin/python -m ruff check .
.venv/bin/python -m ruff format --check .
.venv/bin/python -m basedpyright
.venv/bin/python -m pip wheel --no-deps --wheel-dir dist .
```

Tests use the installed package. Reinstall after editing source. The boundary
check scans deferred imports and imports every module in fresh processes that
reject application imports. CI also builds and tests the wheel away from source.

For coordinated development, LiuXin-alpha's `scripts/build_plugin_wheels.py`
builds this sibling checkout first, then its consumers into one wheel directory.
The host accepts SDK versions `>=0.1.0,<0.2` and records an exact SDK commit for
CI. This initial extraction builds local wheels; no index publication is implied.

The code was extracted from LiuXin-alpha. See LICENSE, COPYRIGHT, and LICENSES
for the existing GPL-3.0-only licensing and retained attribution.
