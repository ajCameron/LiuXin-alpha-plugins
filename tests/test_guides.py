"""Run the code in docs/guides, so that a reader who copies it gets working code."""

import json
import os
import re
import subprocess
import sys
import tomllib
from pathlib import Path

import pytest

from LiuXin_alpha_plugins.api.extensions import ExtensionPoint
from LiuXin_alpha_plugins.registry.extensions import (
    bind_extensions,
    discover_extensions,
)
from LiuXin_alpha_plugins.registry.models import plugin_id
from LiuXin_alpha_plugins.registry.packages import provider_snapshot, read_descriptor
from LiuXin_alpha_plugins.registry.registry import RegistrySnapshot

GUIDES = Path(__file__).resolve().parents[1] / "docs" / "guides"
PAGES = sorted(path.name for path in GUIDES.glob("*.md"))
HOST_POINTS = (
    ExtensionPoint("liuxin.cli.commands", "liuxin.cli.command.v1"),
    ExtensionPoint("liuxin.manual.plugins", "liuxin.manual.topic.v1"),
)


def blocks(page):
    """Return ``(file name or "", language, text)`` for every code block."""
    found = re.findall(
        r"^(?:`([\w./-]+)`:\n\n)?```([\w-]*)\n(.*?)^```$",
        (GUIDES / page).read_text(encoding="utf-8"),
        re.MULTILINE | re.DOTALL,
    )
    assert len(found) * 2 == len(
        re.findall(r"^```", (GUIDES / page).read_text(encoding="utf-8"), re.MULTILINE)
    )
    return found


def extract(page, folder):
    """Write the page's named files under a folder and return their names."""
    names = []
    for name, _language, text in blocks(page):
        if name:
            path = folder / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
            names.append(name)
    return names


def with_tests(page):
    return any(Path(name).name.startswith("test_") for name, _, _ in blocks(page))


def with_project(page):
    return any(name == "pyproject.toml" for name, _, _ in blocks(page))


@pytest.mark.parametrize("page", [page for page in PAGES if with_tests(page)])
def test_the_samples_pass_their_own_tests(page, tmp_path):
    extract(page, tmp_path)
    result = subprocess.run(
        [sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider"],
        cwd=tmp_path,
        env={**os.environ, "PYTHONPATH": os.pathsep.join(["src", "."])},
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr


@pytest.mark.parametrize("page", PAGES)
def test_every_block_is_well_formed(page):
    """Host samples can't run here, but they must at least be valid Python."""
    for name, language, text in blocks(page):
        if language == "python":
            compile(text, f"{page}:{name}", "exec")
        elif language == "json":
            json.loads(text)
        elif language == "toml":
            tomllib.loads(text)


@pytest.mark.parametrize("page", [page for page in PAGES if with_project(page)])
def test_packages_are_found_when_installed(page, tmp_path, monkeypatch):
    names = extract(page, tmp_path)
    project = tomllib.loads((tmp_path / "pyproject.toml").read_text(encoding="utf-8"))
    distribution = project["project"]["name"]
    groups = project["project"]["entry-points"]
    # Stand in for an installation: the package's files and metadata on sys.path.
    site = tmp_path / "src"
    information = site / f"{distribution.replace('-', '_')}-0.1.0.dist-info"
    information.mkdir()
    (information / "METADATA").write_text(f"Name: {distribution}\nVersion: 0.1.0\n")
    (information / "entry_points.txt").write_text(
        "".join(
            f"[{group}]\n" + "".join(f"{k} = {v}\n" for k, v in entries.items())
            for group, entries in groups.items()
        )
    )
    shipped = [name[4:] for name in names if name.startswith("src/")]
    (information / "RECORD").write_text("".join(f"{name},,\n" for name in shipped))
    data = project["tool"]["setuptools"]["package-data"]
    for name in shipped:
        package, file = name.split("/", 1)
        assert file.endswith(".py") or file in data[package], name
    monkeypatch.syspath_prepend(str(site))

    if "liuxin.extensions" in groups:
        rows = tuple(
            row
            for row in discover_extensions()
            if plugin_id("distribution", distribution)
            in (row.description.id, row.description.parent_id)
        )
        bindings = bind_extensions(RegistrySnapshot(1, rows), HOST_POINTS)
        assert bindings
        assert [binding.reason for binding in bindings if binding.reason] == []
        for binding in bindings:
            if binding.registration.implementation is not None:
                assert callable(binding.registration.implementation.load())
    if "liuxin.providers" in groups:
        from importlib.metadata import entry_points

        for name in groups["liuxin.providers"]:
            plugin = provider_snapshot().resolve(plugin_id("provider", name)).load()
            assert plugin.name == name
            descriptor = read_descriptor(
                name,
                tuple(entry_points(group="liuxin.providers", name=name)),
                tuple(entry_points(group="liuxin.provider_descriptors", name=name)),
            )
            assert descriptor["fields"]


def anchors(path):
    return {
        re.sub(r"[^\w -]", "", line.lstrip("# ")).strip().lower().replace(" ", "-")
        for line in path.read_text(encoding="utf-8").splitlines()
        if re.match(r"#{1,6} ", line)
    }


@pytest.mark.parametrize("page", PAGES)
def test_links_resolve(page):
    path = GUIDES / page
    prose = re.sub(r"^```.*?^```$", "", path.read_text(), flags=re.M | re.S)
    for link in re.findall(r"\]\(([^)\s]+)\)", prose):
        if link.startswith("https://"):
            continue
        relative, _, anchor = link.partition("#")
        target = (path.parent / relative).resolve() if relative else path
        assert target.is_file(), link
        assert not anchor or anchor in anchors(target), link


def test_the_index_links_every_guide():
    index = (GUIDES / "README.md").read_text(encoding="utf-8")
    assert [page for page in PAGES if page != "README.md" and page not in index] == []
