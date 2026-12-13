"""Read bounded package-owned data without importing the package."""

__stability__ = "stable"

import re
from dataclasses import dataclass
from pathlib import Path, PurePosixPath


@dataclass(frozen=True, slots=True)
class PackageResources:
    """An installed distribution's captured root and declared file inventory."""

    root: Path
    files: frozenset[str]

    @classmethod
    def from_distribution(cls, distribution) -> PackageResources:
        """Capture installed file ownership from one distribution metadata object."""
        return cls(
            Path(str(distribution.locate_file(""))).resolve(),
            frozenset(str(path) for path in distribution.files or ()),
        )

    def path(self, location: str, *, suffix: str) -> Path:
        """Require a package-relative location owned by this distribution."""
        package, separator, filename = location.partition(":")
        relative = PurePosixPath(package.replace(".", "/")) / filename
        if (
            not separator
            or not re.fullmatch(r"[A-Za-z_]\w*(?:\.[A-Za-z_]\w*)*", package, re.ASCII)
            or not filename
            or "\\" in filename
            or ":" in filename
            or relative.is_absolute()
            or ".." in relative.parts
            or relative.suffix != suffix
            or str(relative) not in self.files
        ):
            raise ValueError("Invalid package resource location or ownership")
        path = (self.root / str(relative)).resolve()
        if not path.is_relative_to(self.root.resolve()):
            raise ValueError("Package resource escapes its distribution root")
        return path

    def read_text(self, location: str, *, suffix: str, max_bytes: int) -> str:
        """Read literal UTF-8 data; no resource package or entry point is loaded."""
        if type(max_bytes) is not int or max_bytes < 1:
            raise ValueError("Package resource size limit must be a positive integer")
        with self.path(location, suffix=suffix).open("rb") as stream:
            content = stream.read(max_bytes + 1)
        if len(content) > max_bytes:
            raise ValueError(f"Package resource exceeds {max_bytes} bytes")
        return content.decode("utf-8")
