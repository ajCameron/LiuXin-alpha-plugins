"""Exercise the actual wheel with tests and boundary tooling from its sdist."""

import argparse
import os
import tarfile
import venv
from pathlib import Path

from liuxin_testing import Run, run_process
from release_checks import distribution_files, verify_artifacts


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dist", type=Path, required=True)
    args = parser.parse_args()
    wheel, sdist = distribution_files(args.dist.resolve())
    version = wheel.name.split("-")[1]
    verify_artifacts(args.dist, version)
    with Run() as owned:
        temporary = str(owned.scratch)
        root = Path(temporary)
        venv.create(root / "venv", with_pip=True)
        python = (
            root / "venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
        )
        run_process(
            [str(python), "-m", "pip", "install", "--no-deps", str(wheel)], check=True
        )
        helper = os.environ.get("LIUXIN_TESTING_WHEEL")
        if not helper or not Path(helper).is_file():
            raise ValueError("Set LIUXIN_TESTING_WHEEL to the pinned helper wheel")
        run_process([str(python), "-m", "pip", "install", helper], check=True)

        run_process(
            [
                str(python),
                "-m",
                "pip",
                "install",
                "--index-url",
                "https://pypi.org/simple",
                "pytest>=7.4",
                "docutils>=0.22,<0.24",
                "packaging>=24,<27",
            ],
            check=True,
        )
        run_process([str(python), "-m", "pip", "check"], check=True)
        with tarfile.open(sdist, "r:gz") as archive:
            archive.extractall(root / "source", filter="data")
        source = root / "source" / f"liuxin_alpha_plugins-{version}"
        # Examples are a real independent distribution, installed against this
        # wheel without resolving the unreleased SDK from an index.
        run_process(
            [
                str(python),
                "-m",
                "pip",
                "install",
                "--no-deps",
                str(source / "examples/contracts"),
            ],
            cwd=root,
            check=True,
        )
        run_process(
            [
                str(python),
                "-I",
                "-B",
                "-c",
                "import importlib.util; from importlib.metadata import version; "
                "assert importlib.util.find_spec('LiuXin_alpha') is None; "
                "assert importlib.util.find_spec('LiuXin_alpha_plugins') is not None; "
                "assert importlib.util.find_spec('liuxin_alpha_plugins') is None; "
                f"assert version('liuxin-alpha-plugins') == {version!r}",
            ],
            cwd=root,
            check=True,
        )
        run_process(
            [str(python), "-I", "-B", str(source / "scripts/check_boundaries.py")],
            cwd=root,
            check=True,
        )
        run_process(
            [
                str(python),
                "-I",
                "-B",
                "-m",
                "pytest",
                "-p",
                "liuxin_testing.pytest_plugin",
                "-q",
                str(source / "tests"),
            ],
            cwd=root,
            check=True,
        )


if __name__ == "__main__":
    main()
