"""
Limited read-only ZIP example for disposable directories, not a production extractor.

Only flat regular files are accepted, with at most 32 entries, 1 MiB per member
and 4 MiB total declared bytes. Encrypted archives and writes are unsupported.
Outputs use exclusive creation. Concurrent directory replacement is outside this
teaching adapter's threat model; a production host needs stronger filesystem APIs.
"""

from collections.abc import Iterable
from pathlib import Path, PurePosixPath
from types import TracebackType
from typing import Literal, Self
from zipfile import ZIP_STORED, ZipFile, ZipInfo, is_zipfile

from LiuXin_alpha_plugins.api.drafts.archives import (
    Archive,
    ArchiveDeclaration,
    ArchiveFactory,
    ArchiveMember,
)


class FlatZip:
    """Own one ZIP handle; reject unsafe/unsupported members before reading their data."""

    def __init__(
        self,
        file_path: str | Path,
        *,
        mode: Literal["r", "w", "a"],
        compression_flags: int | None = None,
        write_type: str | None = None,
        password: bytes | None,
    ):
        if (
            mode != "r"
            or password is not None
            or compression_flags is not None
            or write_type is not None
        ):
            raise ValueError("Example supports plain read-only ZIP files only")
        self._archive = ZipFile(file_path, "r")
        self._closed = False
        try:
            entries = self._archive.infolist()
            if (
                len(entries) > 32
                or sum(item.file_size for item in entries) > 4 * 1024 * 1024
            ):
                raise ValueError("Archive exceeds example limits")
            if len({item.filename for item in entries}) != len(entries):
                raise ValueError("Duplicate member names")
            for item in entries:
                self._validate(item)
        except BaseException:
            self.close()
            raise

    @staticmethod
    def _validate(member: ZipInfo) -> None:
        name = member.filename
        kind = (member.external_attr >> 16) & 0o170000
        if (
            not name
            or name in {".", ".."}
            or PurePosixPath(name).name != name
            or any(character in name for character in ("/", "\\", ":", "\x00"))
            or kind not in {0, 0o100000}
            or member.is_dir()
            or member.flag_bits & 1
            or member.file_size > 1024 * 1024
        ):
            raise ValueError(f"Unsupported member: {name!r}")

    def _ready(self) -> None:
        if self._closed:
            raise ValueError("Archive is closed")

    def _bytes(self, member: str | ZipInfo) -> bytes:
        self._ready()
        info = self.getinfo(member if isinstance(member, str) else member.filename)
        self._validate(info)
        with self._archive.open(info) as handle:
            data = handle.read(1024 * 1024 + 1)
        if len(data) > 1024 * 1024:
            raise ValueError("Expanded member exceeds limit")
        return data

    @classmethod
    def is_valid(cls, path: str | Path) -> bool:
        return is_zipfile(
            path
        )  # Format recognition alone, not our full admission policy.

    def printdir(self) -> None:
        self._ready()
        self._archive.printdir()

    def getinfo(self, name: str) -> ZipInfo:
        self._ready()
        return self._archive.getinfo(name)

    def infolist(self) -> list[ZipInfo]:
        self._ready()
        return self._archive.infolist()

    def namelist(self) -> list[str]:
        return [item.filename for item in self.infolist()]

    @property
    def files(self) -> Iterable[str]:
        return self.namelist()

    @property
    def folders(self) -> Iterable[str]:
        self._ready()
        return ()

    def extract(
        self, path: str | Path, pwd: bytes | None, member: str | ZipInfo
    ) -> Path:
        info = self.getinfo(member if isinstance(member, str) else member.filename)
        self._validate(info)
        root = Path(path)
        root.mkdir(parents=True, exist_ok=True)
        if root.is_symlink():
            raise ValueError("Use a disposable directory, not a symlink")
        target = root / info.filename
        self.get_file(target, info, pwd)
        return target

    def extractall(
        self,
        path: str | Path,
        pwd: bytes | None,
        members: Iterable[str | ZipInfo] | None,
    ) -> None:
        for member in self.infolist() if members is None else members:
            self.extract(path=path, pwd=pwd, member=member)

    def get_file(
        self, path: str | Path, member: str | ZipInfo, pwd: bytes | None
    ) -> None:
        if pwd is not None:
            raise ValueError("Passwords are unsupported")
        data = self._bytes(member)  # Decode/check CRC before creating the destination.
        with Path(path).open("xb") as handle:
            handle.write(data)

    def write(
        self, filename: str | Path, arcname: str | None, compress_type: int | None
    ) -> None:
        raise PermissionError("Read-only archive")

    def writestr(
        self, arcname: str | ZipInfo, bytes_str: bytes | str, compress_type: int | None
    ) -> None:
        raise PermissionError("Read-only archive")

    def testarc(self) -> str | None:
        self._ready()
        return self._archive.testzip()

    def close(self) -> None:
        if not self._closed:
            self._closed = True
            self._archive.close()

    def __enter__(self) -> Self:
        self._ready()
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        self.close()


def factory() -> ArchiveFactory[Archive[ZipInfo]]:
    """Type-check the constructor and complete archive interface."""
    return FlatZip


def archive_demo(root: Path) -> None:
    """Create trusted fixture data, inspect it, extract explicitly, and close."""
    declaration = ArchiveDeclaration(read_formats=frozenset({"zip"}))
    source = root / "fixture.zip"
    with ZipFile(source, "w", compression=ZIP_STORED) as fixture:
        fixture.writestr("book.txt", b"An archived book")
    with factory()(source, mode="r", password=None) as archive:
        member: ArchiveMember = archive.getinfo("book.txt")
        assert member.file_size == 16 and not member.is_dir()
        assert tuple(archive.files) == ("book.txt",) and not tuple(archive.folders)
        archive.extractall(path=root / "extracted", pwd=None, members=None)
        assert (root / "extracted/book.txt").read_bytes() == b"An archived book"
        assert archive.testarc() is None and not declaration.write_formats
