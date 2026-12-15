"""Validate release identity, distribution contents and index download hashes."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import tarfile
import time
import tomllib
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from email import policy
from email.parser import Parser
from pathlib import Path

NAME = "liuxin-alpha-plugins"
WARNING = "PRE-ALPHA — EXPERIMENTAL SOFTWARE"
CLASSIFIER = "Development Status :: 2 - Pre-Alpha"
REPOSITORY = "ajCameron/LiuXin-alpha-plugins"
INDEXES = {"pypi": "https://pypi.org", "testpypi": "https://test.pypi.org"}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def check_warning(text: str, name: str) -> None:
    opening = text[:900]
    require(WARNING in opening, f"Missing prominent pre-alpha warning: {name}")
    require(
        "not suitable for production" in opening, f"Missing production warning: {name}"
    )
    require("irreplaceable data" in opening, f"Missing data warning: {name}")


def check_metadata(raw: bytes, version: str) -> None:
    from packaging.requirements import Requirement

    message = Parser(policy=policy.default).parsestr(raw.decode("utf-8"))
    require(message["Name"] == NAME, "Unexpected distribution name")
    require(message["Version"] == version, "Distribution version does not match source")
    require(message["Requires-Python"] == ">=3.14", "Expected Python >=3.14")
    require(message["License-Expression"] == "GPL-3.0-only", "Unexpected license")
    require(
        CLASSIFIER in message.get_all("Classifier", []), "Missing Pre-Alpha classifier"
    )
    require(message["Description-Content-Type"] == "text/markdown", "Expected Markdown")
    for value in message.get_all("Requires-Dist", []):
        requirement = Requirement(value)
        require(
            requirement.marker is not None
            and not requirement.marker.evaluate({"extra": ""}),
            f"Unexpected runtime dependency: {value}",
        )
    urls = dict(value.split(", ", 1) for value in message.get_all("Project-URL", []))
    for key in ("Repository", "Documentation", "Issues", "Changelog"):
        require(
            urls.get(key, "").startswith(f"https://github.com/{REPOSITORY}"),
            f"Missing project URL: {key}",
        )
    check_warning(str(message.get_payload()), "package description")


def distribution_files(directory: Path) -> list[Path]:
    wheels = sorted(directory.glob("*.whl"))
    sdists = sorted(directory.glob("*.tar.gz"))
    require(len(wheels) == len(sdists) == 1, "Expected exactly one wheel and one sdist")
    require(
        {p.name for p in directory.iterdir()} == {p.name for p in wheels + sdists},
        "Distribution directory must contain only the wheel and sdist",
    )
    return wheels + sdists


def verify_artifacts(directory: Path, version: str) -> dict[str, str]:
    wheel, sdist = distribution_files(directory)
    stem = f"liuxin_alpha_plugins-{version}"
    require(wheel.name == stem + "-py3-none-any.whl", "Unexpected wheel filename")
    require(sdist.name == stem + ".tar.gz", "Unexpected sdist filename")
    with tarfile.open(sdist, "r:gz") as archive:
        source: dict[str, bytes] = {}
        for member in archive.getmembers():
            parts = Path(member.name).parts
            require(parts and parts[0] == stem, "Unexpected sdist root")
            require(
                ".." not in parts and not member.name.startswith("/"), "Unsafe path"
            )
            require(
                member.isfile() or member.isdir(),
                "Links/devices are not release inputs",
            )
            if member.isfile():
                handle = archive.extractfile(member)
                require(handle is not None, "Unreadable sdist member")
                assert handle is not None
                relative = "/".join(parts[1:])
                require(relative not in source, "Duplicate sdist member")
                source[relative] = handle.read()
    for name in (
        "pyproject.toml",
        "README.md",
        "CHANGELOG.md",
        "docs/authoring.md",
        "docs/releases.md",
        "docs/contracts.md",
        "scripts/check_contract_coverage.py",
        "src/LiuXin_alpha_plugins/api/coverage.json",
        "scripts/check_boundaries.py",
        "scripts/release_checks.py",
        "scripts/test_artifacts.py",
        "tests/test_contract.py",
        "tests/test_release_checks.py",
        "LICENSE",
        "COPYRIGHT",
        "LICENSES/GPL-3.0-only.txt",
        "LICENSES/Apache-2.0.txt",
        "src/LiuXin_alpha_plugins/py.typed",
        "PKG-INFO",
    ):
        require(name in source, f"Missing sdist member: {name}")
    require(
        not any(name.startswith("src/liuxin_alpha_plugins/") for name in source),
        "Source distribution contains the retired lowercase SDK namespace",
    )
    require(
        not any(
            name.startswith("src/LiuXin_alpha_plugins/api/drafts/") for name in source
        ),
        "Source distribution contains the removed api.drafts namespace",
    )
    project = tomllib.loads(source["pyproject.toml"].decode())["project"]
    require(project["version"] == version, "Wrong source version")
    require(project["dependencies"] == [], "Source has runtime dependencies")
    check_metadata(source["PKG-INFO"], version)
    for name, data in source.items():
        if name in {"README.md", "CHANGELOG.md"} or (
            name.startswith("docs/") and name.endswith(".md")
        ):
            check_warning(data.decode(), name)
    with zipfile.ZipFile(wheel) as archive:
        names = archive.namelist()
        require(len(names) == len(set(names)), "Duplicate wheel members")
        require(
            not any(
                name.startswith("LiuXin_alpha_plugins/api/drafts/") for name in names
            ),
            "Wheel contains the removed api.drafts namespace",
        )
        info = stem + ".dist-info/"
        check_metadata(archive.read(info + "METADATA"), version)
        package = {
            name.removeprefix("src/"): data
            for name, data in source.items()
            if name.startswith("src/LiuXin_alpha_plugins/")
            and (
                name.endswith(".py")
                or name.endswith("/py.typed")
                or name == "src/LiuXin_alpha_plugins/api/coverage.json"
            )
        }
        require(
            {name for name in names if name.startswith("LiuXin_alpha_plugins/")}
            == set(package),
            "Wheel package members differ from source distribution",
        )
        for name, data in package.items():
            require(archive.read(name) == data, f"Wheel/source mismatch: {name}")
        for name in (
            "LICENSE",
            "COPYRIGHT",
            "LICENSES/GPL-3.0-only.txt",
            "LICENSES/Apache-2.0.txt",
        ):
            require(
                archive.read(info + "licenses/" + name) == source[name],
                f"License mismatch: {name}",
            )
        require(
            all(name.startswith(("LiuXin_alpha_plugins/", info)) for name in names),
            "Wheel contains unexpected top-level files",
        )
    return {path.name: digest(path.read_bytes()) for path in (wheel, sdist)}


FINAL_VERSION = r"\d+\.\d+\.\d+"
REHEARSAL_VERSION = FINAL_VERSION + r"(?:(?:a|b|rc)\d+)?"


def check_release_identity(
    ref: str, event: str, repository: str, version: str, target: str = "pypi"
) -> None:
    require(event == "workflow_dispatch", "Releases require manual dispatch")
    require(repository == REPOSITORY, "Publishing is restricted to the SDK repository")
    require(target in INDEXES, f"Unknown release target: {target}")
    if target == "pypi":
        require(
            re.fullmatch(FINAL_VERSION, version) is not None,
            "Expected a final distribution version",
        )
    else:
        require(
            re.fullmatch(REHEARSAL_VERSION, version) is not None,
            "Expected a final or a, b or rc pre-release version",
        )
    require(
        ref == f"refs/tags/v{version}", "Dispatch the tag matching the package version"
    )


def guard_release(version: str, target: str = "pypi") -> None:
    check_release_identity(
        os.environ.get("GITHUB_REF", ""),
        os.environ.get("GITHUB_EVENT_NAME", ""),
        os.environ.get("GITHUB_REPOSITORY", ""),
        version,
        target,
    )
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    tag = subprocess.check_output(
        ["git", "rev-parse", f"refs/tags/v{version}^{{commit}}"], text=True
    ).strip()
    require(
        head == tag == os.environ.get("GITHUB_SHA"),
        "Checkout does not match dispatched tag",
    )
    subprocess.run(
        ["git", "merge-base", "--is-ancestor", head, "origin/main"], check=True
    )
    print(f"Release identity verified: v{version} at {head} for {target}")


def read_url(url: str) -> bytes:
    request = urllib.request.Request(
        url, headers={"User-Agent": "liuxin-sdk-release-check/1"}
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read()


def verify_index(
    index: str,
    version: str,
    expected: dict[str, str],
    output: Path,
    *,
    allow_missing: bool = False,
) -> None:
    endpoint = f"{INDEXES[index]}/pypi/{NAME}/{version}/json"
    try:
        record = json.loads(read_url(endpoint))
    except urllib.error.HTTPError as error:
        if error.code == 404 and allow_missing:
            print(f"{index}: version is not yet published")
            return
        raise
    entries = {entry["filename"]: entry for entry in record["urls"]}
    require(set(entries) <= set(expected), "Index contains unexpected release files")
    if not allow_missing:
        require(set(entries) == set(expected), "Index is missing release files")
    output.mkdir(parents=True, exist_ok=True)
    for name, entry in entries.items():
        require(not entry.get("yanked"), f"Release file is yanked: {name}")
        require(
            entry["digests"]["sha256"] == expected[name], f"Index hash conflict: {name}"
        )
        url = urllib.parse.urlsplit(entry["url"])
        require(
            url.scheme == "https"
            and url.hostname
            in {"files.pythonhosted.org", "test-files.pythonhosted.org"},
            "Unexpected distribution download origin",
        )
        payload = read_url(entry["url"])
        require(digest(payload) == expected[name], f"Downloaded hash conflict: {name}")
        (output / name).write_bytes(payload)
    print(f"{index}: verified {len(entries)} published artifact hashes")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    guard = commands.add_parser("guard")
    guard.add_argument("--target", choices=INDEXES, default="pypi")
    artifacts = commands.add_parser("artifacts")
    artifacts.add_argument("--dist", type=Path, required=True)
    artifacts.add_argument("--evidence", type=Path)
    index = commands.add_parser("index")
    index.add_argument("--index", choices=INDEXES, required=True)
    index.add_argument("--record", type=Path, required=True)
    index.add_argument("--output", type=Path, required=True)
    index.add_argument("--allow-missing", action="store_true")
    args = parser.parse_args()
    if args.command == "index":
        record = json.loads(args.record.read_text())
        for attempt in range(6):
            try:
                verify_index(
                    args.index,
                    record["version"],
                    record["sha256"],
                    args.output,
                    allow_missing=args.allow_missing,
                )
                break
            except urllib.error.HTTPError as error:
                if error.code not in {404, 429, 500, 502, 503, 504} or attempt == 5:
                    raise
                time.sleep(10)
        return
    version = tomllib.loads(Path("pyproject.toml").read_text())["project"]["version"]
    if args.command == "guard":
        guard_release(version, args.target)
        return
    hashes = verify_artifacts(args.dist, version)
    if args.evidence:
        args.evidence.mkdir(parents=True, exist_ok=True)
        commit = subprocess.check_output(
            ["git", "rev-parse", "HEAD"], text=True
        ).strip()
        record = {"name": NAME, "version": version, "commit": commit, "sha256": hashes}
        (args.evidence / "release.json").write_text(json.dumps(record, indent=2) + "\n")
        (args.evidence / "SHA256SUMS").write_text(
            "".join(f"{value}  {name}\n" for name, value in sorted(hashes.items()))
        )
    print(json.dumps({"version": version, "sha256": hashes}, indent=2))


if __name__ == "__main__":
    main()
