"""Keep alias and adapter bindings auditable without importing either package."""

import json
import runpy
from pathlib import Path

import pytest


@pytest.mark.parametrize(
    "mutation", [None, "typed-alias", "alias", "override", "method", "cycle"]
)
def test_migrated_bindings_check_ancestry_and_shapes(tmp_path, mutation):
    """Reject redirected exports and signature drift in either owner."""
    script = Path(__file__).resolve().parents[1] / "scripts/check_contract_coverage.py"
    audit = runpy.run_path(str(script))["audit"]
    host = tmp_path / "host"
    sdk = tmp_path / "sdk"
    api = sdk / "api"
    source = host / "src/LiuXin_alpha/compat.py"
    source.parent.mkdir(parents=True)
    api.mkdir(parents=True)
    source.write_text(
        "raise RuntimeError('Never import')\n"
        "from LiuXin_alpha_plugins.defaults import Base as Imported\n"
        + (
            "class Host(Imported):\n    def run(self, renamed): ...\n"
            if mutation == "override"
            else "Host = Imported\n"
        )
    )
    if mutation == "alias":
        source.write_text("class Host: pass\n")
    if mutation == "cycle":
        source.write_text("Host = Host.more\n")
    if mutation == "typed-alias":
        source.write_text(
            "from typing import TYPE_CHECKING\n"
            "from LiuXin_alpha_plugins.defaults import Base as Imported\n"
            "if TYPE_CHECKING:\n    Host = Imported[object]\n"
            "else:\n    Host = Imported\n"
        )
    (sdk / "defaults.py").write_text(
        "raise RuntimeError('Never import')\nclass Base:\n    def run(self, value): ...\n"
        + ("    def added(self): ...\n" if mutation == "method" else "")
    )
    (api / "sample.py").write_text("class Contract:\n    def run(self, value): ...\n")
    (api / "coverage.json").write_text(
        json.dumps(
            {
                "families": [],
                "bindings": [
                    {
                        "source": "src/LiuXin_alpha/compat.py",
                        "class": "Host",
                        "contract": "sample.Contract",
                        "implementation": "LiuXin_alpha_plugins.defaults.Base",
                        "omitted_methods": {},
                    }
                ],
            }
        )
    )
    management = host / "src/LiuXin_alpha/plugins/management"
    management.mkdir(parents=True)
    (management / "legacy_families.json").write_text("[]")
    errors = audit(host, api)
    assert bool(errors) == (mutation not in (None, "typed-alias"))
