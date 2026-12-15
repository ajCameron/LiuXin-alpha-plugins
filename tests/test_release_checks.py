"""Release checks reject bad identities, incompatible contents and index conflicts."""

import importlib.util
import io
import json
import sys
import tarfile
import tomllib
import urllib.error
import zipfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "release_checks", ROOT / "scripts/release_checks.py"
)
assert SPEC is not None and SPEC.loader is not None
checks = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = checks
SPEC.loader.exec_module(checks)


@pytest.fixture
def artifacts(tmp_path):
    def make(*, metadata_change=None, wheel_change=None, source_change=None):
        stem = "liuxin_alpha_plugins-0.1.0"
        readme = (ROOT / "README.md").read_text()
        metadata = (
            "Metadata-Version: 2.4\nName: liuxin-alpha-plugins\nVersion: 0.1.0\n"
            "Requires-Python: >=3.14\nLicense-Expression: GPL-3.0-only\n"
            "Description-Content-Type: text/markdown\n"
            "Classifier: Development Status :: 2 - Pre-Alpha\n"
            'Requires-Dist: pytest; extra == "test"\n'
            + "".join(
                f"Project-URL: {key}, https://github.com/{checks.REPOSITORY}\n"
                for key in ("Repository", "Documentation", "Issues", "Changelog")
            )
            + "\n"
            + readme
        ).encode()
        if metadata_change:
            metadata = metadata_change(metadata)
        source = {}
        for name in ("src", "docs", "scripts", "tests", "LICENSES"):
            for file in (ROOT / name).rglob("*"):
                if file.is_file() and "__pycache__" not in file.parts:
                    source[file.relative_to(ROOT).as_posix()] = file.read_bytes()
        for name in (
            "pyproject.toml",
            "README.md",
            "CHANGELOG.md",
            "LICENSE",
            "COPYRIGHT",
        ):
            source[name] = (ROOT / name).read_bytes()
        source["PKG-INFO"] = metadata
        # Keep this synthetic 0.1.0 fixture usable after the project version advances.
        project_version = tomllib.loads(source["pyproject.toml"].decode())["project"][
            "version"
        ]
        source["pyproject.toml"] = source["pyproject.toml"].replace(
            f'version = "{project_version}"'.encode(), b'version = "0.1.0"'
        )
        wheel = {
            name.removeprefix("src/"): data
            for name, data in source.items()
            if name.startswith("src/LiuXin_alpha_plugins/")
            and (
                name.endswith(".py")
                or name.endswith("/py.typed")
                or name == "src/LiuXin_alpha_plugins/api/coverage.json"
            )
        }
        wheel[stem + ".dist-info/METADATA"] = metadata
        for name in (
            "LICENSE",
            "COPYRIGHT",
            "LICENSES/GPL-3.0-only.txt",
            "LICENSES/Apache-2.0.txt",
        ):
            wheel[stem + ".dist-info/licenses/" + name] = source[name]
        if wheel_change:
            wheel_change(wheel)
        if source_change:
            source_change(source)
        with zipfile.ZipFile(tmp_path / (stem + "-py3-none-any.whl"), "w") as archive:
            for name, data in wheel.items():
                archive.writestr(name, data)
        with tarfile.open(tmp_path / (stem + ".tar.gz"), "w:gz") as archive:
            for name, data in source.items():
                member = tarfile.TarInfo(stem + "/" + name)
                member.size = len(data)
                archive.addfile(member, io.BytesIO(data))
        return tmp_path

    return make


def test_real_source_and_matching_wheel_are_accepted(artifacts):
    files = checks.verify_artifacts(artifacts(), "0.1.0")
    assert len(files) == 2
    assert all(len(value) == 64 for value in files.values())


@pytest.mark.parametrize(
    "before,after",
    [
        (b"Version: 0.1.0", b"Version: 0.2.0"),
        (b"Requires-Python: >=3.14", b"Requires-Python: >=3.12"),
        (
            b"Development Status :: 2 - Pre-Alpha",
            b"Development Status :: 5 - Production/Stable",
        ),
        (b'Requires-Dist: pytest; extra == "test"', b"Requires-Dist: pytest"),
        (checks.WARNING.encode(), b"Experimental"),
    ],
)
def test_invalid_distribution_metadata_is_rejected(artifacts, before, after):
    directory = artifacts(metadata_change=lambda value: value.replace(before, after))
    with pytest.raises(ValueError):
        checks.verify_artifacts(directory, "0.1.0")


@pytest.mark.parametrize(
    "change",
    [
        lambda files: files.pop("LiuXin_alpha_plugins/py.typed"),
        lambda files: files.update({"LiuXin_alpha_plugins/cli.py": b"# changed\n"}),
        lambda files: files.update({"LiuXin_alpha/__init__.py": b""}),
        lambda files: files.update({"liuxin_alpha_plugins/__init__.py": b""}),
        lambda files: files.pop(
            "liuxin_alpha_plugins-0.1.0.dist-info/licenses/LICENSE"
        ),
    ],
)
def test_incomplete_or_changed_wheel_is_rejected(artifacts, change):
    with pytest.raises((ValueError, KeyError)):
        checks.verify_artifacts(artifacts(wheel_change=change), "0.1.0")


def test_sdist_needs_tests_and_warning_on_each_guide(artifacts):
    directory = artifacts(
        source_change=lambda files: files.update({"docs/releases.md": b"# Release\n"})
    )
    with pytest.raises(ValueError, match="warning"):
        checks.verify_artifacts(directory, "0.1.0")
    directory = artifacts(
        source_change=lambda files: files.pop("tests/test_release_checks.py")
    )
    with pytest.raises(ValueError, match="Missing sdist member"):
        checks.verify_artifacts(directory, "0.1.0")


def test_sdist_rejects_retired_lowercase_namespace(artifacts):
    directory = artifacts(
        source_change=lambda files: files.update(
            {"src/liuxin_alpha_plugins/__init__.py": b""}
        )
    )
    with pytest.raises(ValueError, match="retired lowercase SDK namespace"):
        checks.verify_artifacts(directory, "0.1.0")


@pytest.mark.parametrize(
    "ref,event,repository",
    [
        ("refs/heads/main", "workflow_dispatch", checks.REPOSITORY),
        ("refs/tags/v0.2.0", "workflow_dispatch", checks.REPOSITORY),
        ("refs/tags/v0.1.0", "pull_request", checks.REPOSITORY),
        ("refs/tags/v0.1.0", "push", checks.REPOSITORY),
        ("refs/tags/v0.1.0", "workflow_dispatch", "someone/fork"),
    ],
)
def test_release_identity_refuses_unintended_publication(ref, event, repository):
    with pytest.raises(ValueError):
        checks.check_release_identity(ref, event, repository, "0.1.0")


def test_release_identity_accepts_matching_manual_tag():
    checks.check_release_identity(
        "refs/tags/v0.1.0", "workflow_dispatch", checks.REPOSITORY, "0.1.0"
    )


@pytest.mark.parametrize("version", ["0.2.0a1", "0.2.0b2", "0.2.0rc1"])
def test_pre_releases_may_rehearse_on_testpypi_only(version):
    checks.check_release_identity(
        f"refs/tags/v{version}",
        "workflow_dispatch",
        checks.REPOSITORY,
        version,
        "testpypi",
    )
    with pytest.raises(ValueError, match="final distribution version"):
        checks.check_release_identity(
            f"refs/tags/v{version}",
            "workflow_dispatch",
            checks.REPOSITORY,
            version,
            "pypi",
        )


@pytest.mark.parametrize("version", ["0.2.0.dev1", "0.2.0.post1", "0.2"])
def test_testpypi_refuses_other_version_forms(version):
    with pytest.raises(ValueError, match="pre-release version"):
        checks.check_release_identity(
            f"refs/tags/v{version}",
            "workflow_dispatch",
            checks.REPOSITORY,
            version,
            "testpypi",
        )


def test_testpypi_still_requires_the_matching_tag():
    with pytest.raises(ValueError, match="tag matching"):
        checks.check_release_identity(
            "refs/tags/v0.2.0a2",
            "workflow_dispatch",
            checks.REPOSITORY,
            "0.2.0a1",
            "testpypi",
        )


def test_guard_requires_tag_commit_and_main_ancestry(monkeypatch):
    for name, value in {
        "GITHUB_REF": "refs/tags/v0.1.0",
        "GITHUB_EVENT_NAME": "workflow_dispatch",
        "GITHUB_REPOSITORY": checks.REPOSITORY,
        "GITHUB_SHA": "a" * 40,
    }.items():
        monkeypatch.setenv(name, value)
    monkeypatch.setattr(
        checks.subprocess, "check_output", lambda *args, **kwargs: "a" * 40 + "\n"
    )
    calls = []
    monkeypatch.setattr(
        checks.subprocess, "run", lambda command, **kwargs: calls.append(command)
    )
    checks.guard_release("0.1.0")
    assert calls == [["git", "merge-base", "--is-ancestor", "a" * 40, "origin/main"]]
    monkeypatch.setenv("GITHUB_SHA", "b" * 40)
    with pytest.raises(ValueError, match="Checkout"):
        checks.guard_release("0.1.0")


@pytest.fixture
def index(monkeypatch):
    payload = b"a verified distribution"
    name = "liuxin_alpha_plugins-0.1.0-py3-none-any.whl"
    expected = {name: checks.digest(payload)}
    entry = {
        "filename": name,
        "digests": {"sha256": expected[name]},
        "url": "https://files.pythonhosted.org/file.whl",
        "yanked": False,
    }
    record = {"urls": [entry]}

    def read(url):
        return json.dumps(record).encode() if url.endswith("/json") else payload

    monkeypatch.setattr(checks, "read_url", read)
    return expected, entry, record


def test_downloaded_bytes_match_expected_hashes(index, tmp_path):
    expected, _, _ = index
    checks.verify_index("testpypi", "0.1.0", expected, tmp_path)
    for name, sha in expected.items():
        assert checks.digest((tmp_path / name).read_bytes()) == sha


@pytest.mark.parametrize(
    "change",
    [
        lambda entry: entry["digests"].update(sha256="0" * 64),
        lambda entry: entry.update(yanked=True),
        lambda entry: entry.update(url="https://example.org/file.whl"),
        lambda entry: entry.update(filename="../unexpected.whl"),
    ],
)
def test_existing_conflicts_cannot_be_skipped(index, tmp_path, change):
    expected, entry, _ = index
    change(entry)
    with pytest.raises(ValueError):
        checks.verify_index("pypi", "0.1.0", expected, tmp_path, allow_missing=True)
    assert not list(tmp_path.iterdir())


def test_download_corruption_is_rejected(index, monkeypatch, tmp_path):
    expected, _, record = index
    monkeypatch.setattr(
        checks,
        "read_url",
        lambda url: (
            json.dumps(record).encode() if url.endswith("/json") else b"corrupt"
        ),
    )
    with pytest.raises(ValueError, match="Downloaded hash conflict"):
        checks.verify_index("pypi", "0.1.0", expected, tmp_path)


def test_missing_index_version_is_allowed_only_before_upload(monkeypatch, tmp_path):
    def missing(url):
        raise urllib.error.HTTPError(url, 404, "missing", None, None)

    monkeypatch.setattr(checks, "read_url", missing)
    checks.verify_index("pypi", "0.1.0", {}, tmp_path, allow_missing=True)
    with pytest.raises(urllib.error.HTTPError):
        checks.verify_index("pypi", "0.1.0", {}, tmp_path)


def test_partial_upload_must_finish_before_verification(index, tmp_path):
    expected, _, record = index
    record["urls"] = []
    checks.verify_index("pypi", "0.1.0", expected, tmp_path, allow_missing=True)
    with pytest.raises(ValueError, match="missing"):
        checks.verify_index("pypi", "0.1.0", expected, tmp_path)


@pytest.mark.parametrize("remove", [False, True])
def test_contract_inventory_is_required_and_matches_source(artifacts, remove):
    name = "LiuXin_alpha_plugins/api/coverage.json"

    def change(wheel):
        if remove:
            wheel.pop(name)
        else:
            wheel[name] = b'{"families": []}'

    with pytest.raises(ValueError, match="differ|mismatch"):
        checks.verify_artifacts(artifacts(wheel_change=change), "0.1.0")


@pytest.mark.parametrize("location", ["wheel", "source"])
def test_removed_draft_namespace_is_rejected_in_artifacts(artifacts, location):
    """Reject stale modules even when a local build directory preserves them."""

    def add_stale(files):
        """Add a removed namespace member to the selected artifact."""
        prefix = "src/" if location == "source" else ""
        files[prefix + "LiuXin_alpha_plugins/api/drafts/__init__.py"] = b""

    arguments = {"wheel_change" if location == "wheel" else "source_change": add_stale}
    with pytest.raises(ValueError, match="removed api.drafts"):
        checks.verify_artifacts(artifacts(**arguments), "0.1.0")
