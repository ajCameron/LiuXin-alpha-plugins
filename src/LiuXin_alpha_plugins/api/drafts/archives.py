# Contracts adapted from calibre customize/__init__.py via LiuXin-alpha.
# Copyright Kovid Goyal and calibre contributors. GPL-3.0-only.

"""Draft archive hooks. No extraction implementation or path-safety guarantee is supplied."""

from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path
from types import TracebackType
from typing import Literal, Protocol, Self


class ArchiveMember(Protocol):
    """Read-only subset shared by ZIP-like member records."""

    @property
    def filename(self) -> str: ...
    @property
    def file_size(self) -> int: ...
    @property
    def compress_size(self) -> int: ...
    @property
    def CRC(self) -> int: ...
    def is_dir(self) -> bool: ...


class Archive[MemberT: ArchiveMember](Protocol):
    """Open archive owned by its caller; close must be idempotent.

    Match the abstract host argument order, using keywords for extractall because
    the concrete ZIP adapter has a different positional order. Passwords are
    bytes in this proposal (zipfile-compatible); the historical base annotates
    str. Adapters must translate explicitly. Extraction must reject traversal,
    escaping links and destination overwrite unless explicitly permitted by the
    host. get_file copies to a destination path; it does not return a stream.
    """

    @classmethod
    def is_valid(cls, path: str | Path) -> bool: ...
    def printdir(self) -> None: ...
    def getinfo(self, name: str) -> MemberT: ...
    def infolist(self) -> list[MemberT]: ...
    def namelist(self) -> list[str]: ...
    @property
    def files(self) -> Iterable[str]: ...
    @property
    def folders(self) -> Iterable[str]: ...
    def extract(
        self, path: str | Path, pwd: bytes | None, member: str | MemberT
    ) -> str | Path: ...
    def extractall(
        self,
        path: str | Path,
        pwd: bytes | None,
        members: Iterable[str | MemberT] | None,
    ) -> None: ...
    def get_file(
        self, path: str | Path, member: str | MemberT, pwd: bytes | None
    ) -> None: ...
    def write(
        self, filename: str | Path, arcname: str | None, compress_type: int | None
    ) -> None: ...
    def writestr(
        self, arcname: str | MemberT, bytes_str: bytes | str, compress_type: int | None
    ) -> None: ...
    def testarc(self) -> str | None: ...
    def close(self) -> None: ...
    def __enter__(self) -> Self: ...
    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None: ...


class ArchiveFactory[ArchiveT](Protocol):
    """Proposed construction port. Opening happens only when explicitly invoked."""

    def __call__(
        self,
        file_path: str | Path,
        *,
        mode: Literal["r", "w", "a"],
        compression_flags: int | None = None,
        write_type: str | None = None,
        password: bytes | None,
    ) -> ArchiveT: ...


@dataclass(frozen=True, slots=True)
class ArchiveDeclaration:
    """Proposed passive format advertisement; factory/runtime support must agree."""

    read_formats: frozenset[str] = frozenset()
    write_formats: frozenset[str] = frozenset()
    default_write_type: str | None = None
