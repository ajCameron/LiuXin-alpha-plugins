"""Check that api/ holds contracts only."""

import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "check_api_purity", ROOT / "scripts/check_api_purity.py"
)
assert SPEC and SPEC.loader
checker = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(checker)


def write(tree: Path, text: str) -> None:
    """
    Write one module under a minimal api package.

    :param tree: The ``src`` directory.
    :param text: Module source.
    """
    path = tree / "LiuXin_alpha_plugins/api/sample.py"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def test_sdk_api_is_pure():
    assert checker.check(ROOT / "src") == []


@pytest.mark.parametrize(
    "source",
    [
        "import abc\nclass ThingAPI(abc.ABC):\n"
        "    @abc.abstractmethod\n    def run(self) -> None:\n        '''Run.'''\n",
        "from typing import Protocol\nclass ThingAPI(Protocol):\n"
        "    def run(self) -> None: ...\n",
        "from dataclasses import dataclass\n@dataclass\nclass Value:\n"
        "    x: int\n    def __post_init__(self) -> None:\n"
        "        if self.x < 0:\n            raise ValueError(self.x)\n",
        "def _private(x: int) -> int:\n    return x + 1\n",
        "from LiuXin_alpha_plugins.api.other import Thing\n"
        "from LiuXin_alpha_plugins.errors import LiuXinException\n",
    ],
)
def test_contracts_values_and_private_helpers_are_allowed(tmp_path, source):
    write(tmp_path, source)
    assert checker.check(tmp_path) == []


@pytest.mark.parametrize(
    "source, expected",
    [
        (
            "import abc\nclass ThingAPI(abc.ABC):\n"
            "    def run(self) -> int:\n        return 1\n",
            "ThingAPI.run is concrete",
        ),
        (
            "from typing import Protocol\nclass ThingAPI(Protocol):\n"
            "    def run(self) -> int:\n        return 1\n",
            "ThingAPI.run is concrete",
        ),
        ("class ThingBase:\n    pass\n", "class ThingBase"),
        ("def helper() -> int:\n    return 1\n", "public function helper"),
        ("from LiuXin_alpha_plugins.storage import StoreBase\n", "imports"),
        (
            "from typing import TYPE_CHECKING\nif TYPE_CHECKING:\n"
            "    from LiuXin_alpha_plugins.preferences import Client\n",
            "imports LiuXin_alpha_plugins.preferences",
        ),
        (
            "def _f() -> None:\n    import LiuXin_alpha_plugins.formats.base\n",
            "imports LiuXin_alpha_plugins.formats.base",
        ),
    ],
)
def test_implementations_and_domain_imports_are_rejected(tmp_path, source, expected):
    write(tmp_path, source)
    assert any(expected in error for error in checker.check(tmp_path))
