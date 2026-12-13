"""Keep family documentation, installed examples and public docstrings complete."""

import ast
import importlib
import json
import re
import subprocess
import sys
from importlib.resources import files
from pathlib import Path
from zipfile import ZipFile, ZipInfo

import pytest

from liuxin_api_example.contract_application import ResourceScope
from liuxin_api_example.contract_archives import FlatZip
from liuxin_api_example.contract_retired import (
    LegacyPath,
    LegacyRow,
    MemoryFolderBridge,
)
from liuxin_api_example.contract_standardization import Names
from liuxin_api_example.contract_walkthrough import EXAMPLES, run

ROOT = Path(__file__).resolve().parents[1]
API = files("LiuXin_alpha_plugins.api")
INVENTORY = json.loads(API.joinpath("coverage.json").read_text())
GUIDES = sorted({family["guide"].split("#")[0] for family in INVENTORY["families"]})


def test_every_public_family_definition_has_a_docstring():
    missing = []
    for module in sorted(
        {
            target.rsplit(".", 1)[0]
            for row in INVENTORY["families"]
            for target in row["contracts"]
        }
    ):
        source = files(module.rsplit(".", 1)[0]).joinpath(
            module.rsplit(".", 1)[1] + ".py"
        )
        if source.name.endswith(".py"):
            tree = ast.parse(source.read_text())
            if not ast.get_docstring(tree):
                missing.append(source.name)
            for node in ast.walk(tree):
                if isinstance(
                    node, (ast.ClassDef, ast.FunctionDef)
                ) and not ast.get_docstring(node):
                    missing.append(f"{source.name}:{node.name}")
    assert missing == []


def test_each_family_links_a_real_guide_and_executable_example():
    families = {row["id"]: row for row in INVENTORY["families"]}
    assert families.keys() == EXAMPLES.keys()
    for family, row in families.items():
        guide, anchor = row["guide"].split("#")
        text = (ROOT / guide).read_text()
        headings = {
            re.sub(r"[^\w -]", "", line[3:].strip()).lower().replace(" ", "-")
            for line in text.splitlines()
            if line.startswith("## ")
        }
        assert anchor in headings, family
        module, function = row["example"].split(":")
        assert getattr(importlib.import_module(module), function) is EXAMPLES[family]
        assert f"contract_walkthrough {family}" in text
        assert row["host_status"] in text and row["integration_requirements"] in text


@pytest.mark.parametrize("family", sorted(EXAMPLES))
def test_installed_family_example(family):
    run(family)


@pytest.mark.parametrize("guide", GUIDES)
def test_documented_python_recipes_execute(guide):
    """Execute the exact shipped recipe, so code samples cannot silently drift."""
    text = (ROOT / guide).read_text()
    recipes = re.findall(r"^```python\n(.*?)^```", text, re.MULTILINE | re.DOTALL)
    assert recipes, guide
    for index, code in enumerate(recipes):
        exec(compile(code, f"{guide}:recipe-{index + 1}", "exec"), {})


def test_guide_links_resolve_inside_the_source_distribution():
    for name in GUIDES:
        guide = ROOT / name
        for link in re.findall(r"\]\(([^)]+)\)", guide.read_text()):
            relative, _, anchor = link.partition("#")
            target = guide.parent / relative if relative else guide
            assert target.is_file(), (name, link)
            if anchor:
                headings = {
                    re.sub(r"[^\w -]", "", line.lstrip("# ")).lower().replace(" ", "-")
                    for line in target.read_text().splitlines()
                    if line.startswith("#")
                }
                assert anchor in headings, (name, link)


def test_runner_cli_lists_families_and_runs_from_an_unrelated_directory(tmp_path):
    command = [
        sys.executable,
        "-I",
        "-B",
        "-m",
        "liuxin_api_example.contract_walkthrough",
    ]
    listing = subprocess.run(
        [*command, "--list"], cwd=tmp_path, capture_output=True, text=True, check=True
    )
    assert set(listing.stdout.splitlines()) == set(EXAMPLES)
    result = subprocess.run(
        [*command, "archives"], cwd=tmp_path, capture_output=True, text=True, check=True
    )
    assert result.stdout == "archives: OK\n"
    invalid = subprocess.run(
        [*command, "archives", "--all"], cwd=tmp_path, capture_output=True, text=True
    )
    assert invalid.returncode == 2


@pytest.mark.parametrize(
    "kind", ["traversal", "backslash", "directory", "symlink", "oversize"]
)
def test_archive_example_rejects_unsupported_members_before_extraction(tmp_path, kind):
    path = tmp_path / "invalid.zip"
    info = ZipInfo(
        {"traversal": "../escape", "backslash": "..\\escape", "directory": "dir/"}.get(
            kind, "book.txt"
        )
    )
    if kind == "symlink":
        info.create_system = 3
        info.external_attr = 0o120777 << 16
    data = b"x" * (1024 * 1024 + 1) if kind == "oversize" else b"bytes"
    with ZipFile(path, "w") as fixture:
        fixture.writestr(info, data)
    with pytest.raises(ValueError):
        FlatZip(path, mode="r", password=None)
    assert sorted(p.name for p in tmp_path.iterdir()) == ["invalid.zip"]


def test_archive_example_owns_handle_and_rejects_overwrite(tmp_path):
    path = tmp_path / "fixture.zip"
    with ZipFile(path, "w") as fixture:
        fixture.writestr("book.txt", b"book")
    output = tmp_path / "book.txt"
    output.write_bytes(b"preserve")
    archive = FlatZip(path, mode="r", password=None)
    with archive:
        with pytest.raises(FileExistsError):
            archive.get_file(output, "book.txt", None)
        assert output.read_bytes() == b"preserve"
        with pytest.raises(PermissionError):
            archive.writestr("other.txt", b"other", None)
        with pytest.raises(KeyError):
            archive.getinfo("missing")
    archive.close()
    with pytest.raises(ValueError, match="closed"):
        archive.namelist()


def test_resource_example_restores_attributes_after_callback_failure():
    resource = ResourceScope()
    resource.attributes["book_id"] = "original"
    with pytest.raises(RuntimeError, match="callback"):
        with resource.operation(book_id=7, transient=True):
            assert resource.attributes["book_id"] == 7
            raise RuntimeError("callback")
    assert resource.attributes == {"book_id": "original"}


def test_retired_bridge_rejects_foreign_rows_and_escaping_components(tmp_path):
    bridge = MemoryFolderBridge(tmp_path)
    with pytest.raises(ValueError, match="Foreign"):
        bridge.direct_get_location_from_rows(LegacyRow("another-store"))
    with pytest.raises(ValueError, match="component"):
        bridge.direct_get_scratch_file_copy(LegacyPath(("books",)), "../escape")
    assert bridge.direct_get_parent_location(LegacyPath()) == LegacyPath()
    assert list(tmp_path.iterdir()) == []


def test_name_example_reports_collisions_and_requires_creators():
    generator = Names()
    with pytest.raises(FileExistsError):
        generator.make_file_name("Book", (), "txt", forbidden_names=["Book.txt"])
    with pytest.raises(ValueError):
        generator.make_creators_folder_name([], 1)
