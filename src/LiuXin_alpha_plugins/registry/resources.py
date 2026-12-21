"""
Read data files from an installed package without importing it.
"""

__stability__ = "stable"

import re
from dataclasses import dataclass
from pathlib import Path, PurePosixPath


@dataclass(frozen=True, slots=True)
class PackageResources:
    """
    List the files that belong to an installed package.


    :ivar root: Folder the package is installed in.
    :ivar files: Paths of its files, relative to that folder.
    """

    root: Path
    files: frozenset[str]

    @classmethod
    def from_distribution(cls, distribution) -> PackageResources:
        """
        Collect the files of an installed package.


        :param distribution: Package, from ``importlib.metadata``.
        :return: Its files.
        """
        return cls(
            Path(str(distribution.locate_file(""))).resolve(),
            frozenset(str(path) for path in distribution.files or ()),
        )

    def path(self, location: str, *, suffix: str) -> Path:
        """
        Return the full path of one of the package's files.


        :param location: Location as ``package.name:folder/file``.
        :param suffix: Extension the file must have, such as ``".json"``.
        :return: Path of the file.
        :raises ValueError: If the location is not valid, or the file is not one that
            the package installed.
        """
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
        """
        Read one of the package's files as UTF-8 text.


        :param location: Location as ``package.name:folder/file``.
        :param suffix: Extension the file must have, such as ``".json"``.
        :param max_bytes: Largest size allowed.
        :return: The text.
        :raises ValueError: If the location is not valid, the file is too large or it is
            not UTF-8.
        """
        if type(max_bytes) is not int or max_bytes < 1:
            raise ValueError("Package resource size limit must be a positive integer")
        with self.path(location, suffix=suffix).open("rb") as stream:
            content = stream.read(max_bytes + 1)
        if len(content) > max_bytes:
            raise ValueError(f"Package resource exceeds {max_bytes} bytes")
        return content.decode("utf-8")
