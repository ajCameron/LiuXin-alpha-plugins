"""Check stability markers statically and at runtime."""

import importlib
import importlib.util
import json
import pkgutil
import sys
from pathlib import Path

import pytest

import LiuXin_alpha_plugins
from LiuXin_alpha_plugins.stability import Stability, stability_of

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "check_stability", ROOT / "scripts/check_stability.py"
)
assert SPEC and SPEC.loader
checker = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(checker)


def write(path: Path, text: str) -> None:
    """
    Write a file, creating its parent directories.

    :param path: File to write.
    :param text: Its content.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


@pytest.fixture
def tree(tmp_path):
    """
    Build a minimal conforming SDK source tree.

    :param tmp_path: Pytest's temporary directory.
    :return: The ``src`` directory.
    """
    package = tmp_path / "LiuXin_alpha_plugins"
    write(package / "__init__.py", '__stability__ = "stable"\n')
    write(package / "api/__init__.py", '__stability__ = "stable"\n')
    write(package / "api/solid.py", '__stability__ = "stable"\nclass Solid: ...\n')
    write(
        package / "api/draft.py",
        '__stability__ = "experimental"\nclass Draft: ...\nclass Other: ...\n',
    )
    write(package / "api/old.py", '__stability__ = "retired"\nclass Old: ...\n')
    write(
        package / "api/coverage.json",
        json.dumps(
            {
                "families": [
                    {
                        "id": "draft",
                        "host_status": "not-integrated",
                        "contracts": ["LiuXin_alpha_plugins.api.draft.Draft"],
                    },
                    {
                        "id": "old",
                        "host_status": "retired",
                        "contracts": ["LiuXin_alpha_plugins.api.old.Old"],
                    },
                ]
            }
        ),
    )
    return tmp_path


def test_sdk_source_conforms():
    assert checker.check(ROOT / "src") == []


def test_minimal_tree_conforms(tree):
    assert checker.check(tree) == []


@pytest.mark.parametrize(
    "source, expected",
    [
        ("class Solid: ...\n", "missing __stability__"),
        ('__stability__ = "beta"\n', "must be one of"),
    ],
)
def test_every_module_declares_a_known_level(tree, source, expected):
    write(tree / "LiuXin_alpha_plugins/api/solid.py", source)
    assert any(expected in error for error in checker.check(tree))


@pytest.mark.parametrize(
    "module, level, expected",
    [
        ("draft", "stable", "require __stability__ = 'experimental'"),
        ("old", "experimental", "require __stability__ = 'retired'"),
    ],
)
def test_inventory_families_set_the_level(tree, module, level, expected):
    path = tree / f"LiuXin_alpha_plugins/api/{module}.py"
    path.write_text(path.read_text().replace('"retired"', f'"{level}"', 1))
    path.write_text(path.read_text().replace('"experimental"', f'"{level}"', 1))
    assert any(expected in error for error in checker.check(tree))


def test_stable_module_must_list_experimental_reexports(tree):
    package = tree / "LiuXin_alpha_plugins/api/__init__.py"
    package.write_text(
        '__stability__ = "stable"\nfrom LiuXin_alpha_plugins.api.draft import Draft\n'
    )
    assert any("list it in __experimental__" in e for e in checker.check(tree))
    package.write_text(
        '__stability__ = "stable"\n__experimental__ = ("Draft",)\n'
        "from LiuXin_alpha_plugins.api.draft import Draft\n"
    )
    assert checker.check(tree) == []


def test_relative_and_module_imports_are_caught(tree):
    package = tree / "LiuXin_alpha_plugins/api/__init__.py"
    package.write_text('__stability__ = "stable"\nfrom .draft import Other\n')
    assert any("imports Other" in e for e in checker.check(tree))
    package.write_text('__stability__ = "stable"\nfrom . import draft\n')
    assert any(
        "imports LiuXin_alpha_plugins.api.draft" in e for e in checker.check(tree)
    )
    package.write_text(
        '__stability__ = "stable"\nimport LiuXin_alpha_plugins.api.old\n'
    )
    assert any("(retired)" in e for e in checker.check(tree))


def test_stale_experimental_entries_are_reported(tree):
    write(
        tree / "LiuXin_alpha_plugins/api/__init__.py",
        '__stability__ = "stable"\n__experimental__ = ("Solid",)\n'
        "from LiuXin_alpha_plugins.api.solid import Solid\n",
    )
    assert any("lists Solid" in e for e in checker.check(tree))


def test_experimental_modules_may_import_stable_ones(tree):
    write(
        tree / "LiuXin_alpha_plugins/api/draft.py",
        '__stability__ = "experimental"\n'
        "from LiuXin_alpha_plugins.api.solid import Solid\nclass Draft: ...\n",
    )
    assert checker.check(tree) == []


def sdk_modules():
    """
    Import and return every module in the installed SDK.

    :return: Imported modules, package first.
    """
    found = [LiuXin_alpha_plugins]
    for info in pkgutil.walk_packages(
        LiuXin_alpha_plugins.__path__, f"{LiuXin_alpha_plugins.__name__}."
    ):
        found.append(importlib.import_module(info.name))
    return found


def test_installed_modules_declare_valid_levels():
    modules = sdk_modules()
    assert len(modules) > 100
    for module in modules:
        assert isinstance(stability_of(module), Stability), module.__name__


def test_reexported_objects_report_their_defining_module():
    from LiuXin_alpha_plugins.api import formats, terminal
    from LiuXin_alpha_plugins.api.formats import Provider

    assert stability_of(formats) is Stability.STABLE
    assert stability_of(Provider) is Stability.STABLE
    for package in (formats, terminal):
        for name in package.__experimental__:
            assert stability_of(getattr(package, name)) is not Stability.STABLE, name


def test_legacy_family_is_retired():
    from LiuXin_alpha_plugins.api import legacy

    assert stability_of(legacy) is Stability.RETIRED


def test_objects_outside_the_sdk_have_no_level():
    with pytest.raises(LookupError):
        stability_of(json.dumps)
    with pytest.raises(LookupError):
        stability_of(object())
    assert "LiuXin_alpha_plugins.stability" in sys.modules
