"""
Experimental archive hooks. No extraction implementation or path-safety guarantee is supplied.
"""

from __future__ import annotations

from typing import Optional, Tuple, runtime_checkable

__stability__ = "experimental"
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path
from types import TracebackType
from typing import Literal, Protocol, Self


class ArchiveMember(Protocol):
    """
    Read-only subset shared by ZIP-like member records.

    Example:
        Run ``python -m liuxin_api_example.contract_walkthrough archives``
        for a standalone demonstration; see docs/contracts/archives.md.
    """

    @property
    def filename(self) -> str:
        """
        Return the stored member name, which is not yet a safe destination path.


        :return: The stored member name, which is not yet a safe destination path.
        """
        ...

    @property
    def file_size(self) -> int:
        """
        Return the declared uncompressed size in bytes; treat it as untrusted metadata.


        :return: The declared uncompressed size in bytes; treat it as untrusted
            metadata.
        """
        ...

    @property
    def compress_size(self) -> int:
        """
        Return the stored compressed size in bytes; it is not an extraction quota.


        :return: The stored compressed size in bytes; it is not an extraction quota.
        """
        ...

    @property
    def CRC(self) -> int:
        """
        Return the ZIP-compatible CRC value; CRC is corruption detection, not authentication.


        :return: The ZIP-compatible CRC value; CRC is corruption detection, not
            authentication.
        """
        ...

    def is_dir(self) -> bool:
        """
        Return whether this record describes a directory rather than a regular file.


        :return: Whether this record describes a directory rather than a regular file.
        """
        ...


class Archive[MemberT: ArchiveMember](Protocol):
    """
    Open archive owned by its caller; close must be idempotent.

    Match the abstract host argument order, using keywords for extractall because
    the concrete ZIP adapter has a different positional order. Passwords are
    bytes in this proposal (zipfile-compatible); the historical base annotates
    str. Adapters must translate explicitly. Extraction must reject traversal,
    escaping links and destination overwrite unless explicitly permitted by the
    host. get_file copies to a destination path; it does not return a stream.

    Example:
        Run ``python -m liuxin_api_example.contract_walkthrough archives``
        for a standalone demonstration; see docs/contracts/archives.md.
    """

    @classmethod
    def is_valid(cls, path: str | Path) -> bool:
        """
        Probe whether path has a recognizable archive format.

        A true result does not validate every member, password, CRC or extraction
        path. Any handle opened for this probe must be closed by the implementation.


        :param path: Archive path to probe without retaining an open handle.
        :return: Whether the path has a recognizable archive format.
        """
        ...

    def printdir(self) -> None:
        """
        Print an archive listing using the implementation's diagnostic output.

        Use infolist for structured data; printdir defines no machine-readable format.


        :return: ``None``.
        """
        ...

    def getinfo(self, name: str) -> MemberT:
        """
        Return the member record for name.

        Unknown names should fail according to the concrete archive's lookup policy
        (typically KeyError). Duplicate-name handling must be documented by the adapter.


        :param name: Stored member name to look up without extracting it.
        :return: The member record for name.
        """
        ...

    def infolist(self) -> list[MemberT]:
        """
        Return member records in archive order.

        The list is metadata only; it does not imply that member contents are valid
        or that names are safe to extract.


        :return: Member records in archive order.
        """
        ...

    def namelist(self) -> list[str]:
        """
        Return stored member names in archive order without extracting data.


        :return: Stored member names in archive order without extracting data.
        """
        ...

    @property
    def files(self) -> Iterable[str]:
        """
        Iterate names classified as files.

        This is a property; use archive.files, not archive.files(). Entries still
        require destination and resource-limit checks before extraction.


        :return: Iterable of names classified as files.
        """
        ...

    @property
    def folders(self) -> Iterable[str]:
        """
        Iterate stored directory names without creating directories.

        This property need not invent implicit parent folders absent from the archive.


        :return: Iterable of stored directory names without creating directories.
        """
        ...

    def extract(
        self, path: str | Path, pwd: bytes | None, member: str | MemberT
    ) -> str | Path:
        """
        Extract member under path and return the resulting filesystem path.

        pwd is bytes or None in this draft. Reject traversal, escaping links and
        unauthorized overwrites; apply decompression limits before accepting data.
        Failure may leave partial output unless the concrete adapter promises cleanup.


        :param path: Destination directory under which members must be contained.
        :param pwd: Password bytes, or ``None`` for no password.
        :param member: Stored member name or compatible member record.
        :return: Filesystem path of the extracted member.
        """
        ...

    def extractall(
        self,
        path: str | Path,
        pwd: bytes | None,
        members: Iterable[str | MemberT] | None,
    ) -> None:
        """
        Extract members, or all entries when members is None, under path.

        Call with path=, pwd= and members= because legacy adapters disagree on
        positional order. The host must define limits and partial-failure cleanup;
        this protocol does not promise an atomic multi-file transaction.


        :param path: Destination directory under which members must be contained.
        :param pwd: Password bytes, or ``None`` for no password.
        :param members: Members to extract, or ``None`` for all entries.
        :return: ``None``.
        """
        ...

    def get_file(
        self, path: str | Path, member: str | MemberT, pwd: bytes | None
    ) -> None:
        """
        Copy member contents to the explicit destination path.

        Return None, not a stream. The implementation owns any handles it opens;
        the caller owns the output path and must permit its write/overwrite policy.


        :param path: Explicit destination file path owned by the caller.
        :param member: Stored member name or compatible member record.
        :param pwd: Password bytes, or ``None`` for no password.
        :return: ``None``.
        """
        ...

    def write(
        self, filename: str | Path, arcname: str | None, compress_type: int | None
    ) -> None:
        """
        Add the local filename under arcname with the requested compression type.

        None selects the adapter default for arcname/compress_type. Read-only
        archives must reject this operation; do not delete or modify the input file.


        :param filename: Local source file to read without modifying or deleting it.
        :param arcname: Stored member name; ``None`` selects the adapter default.
        :param compress_type: Compression selector, or ``None`` for the adapter default.
        :return: ``None``.
        """
        ...

    def writestr(
        self, arcname: str | MemberT, bytes_str: bytes | str, compress_type: int | None
    ) -> None:
        """
        Add bytes_str under a string name or member record.

        For str input the adapter must document its encoding. compress_type=None
        selects its default. Read-only/unsupported compression failures must propagate.


        :param arcname: Stored member name or compatible member record.
        :param bytes_str: Member contents; the adapter defines encoding for text input.
        :param compress_type: Compression selector, or ``None`` for the adapter default.
        :return: ``None``.
        """
        ...

    def testarc(self) -> str | None:
        """
        Check archive integrity and return a failing member name, or None on success.

        Concrete adapters must define how unreadable/encrypted data is reported.
        An integrity check does not establish extraction safety or authenticity.


        :return: Failing member name, or ``None`` on successful integrity checking.
        """
        ...

    def close(self) -> None:
        """
        Release archive-owned handles; repeated close calls must be harmless.

        The caller owns extracted files. Operations needing an open archive must
        reject use after close instead of silently reopening it.


        :return: ``None``.
        """
        ...

    def __enter__(self) -> Self:
        """
        Enter the lifetime of an already constructed archive and return it.

        The caller must leave through __exit__ or close, including on failures.


        :return: This opened archive; the caller must close it or leave the context.
        """
        ...

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        """
        Close archive-owned resources while propagating the body exception.

        exc_type, exc_val and exc_tb are the context-manager exception details;
        return None so the exception is not suppressed.


        :param exc_type: Exception class from the context body, or ``None`` on normal
            exit.
        :param exc_val: Exception from the context body, or ``None`` on normal exit.
        :param exc_tb: Traceback from the context body, or ``None`` on normal exit.
        :return: ``None``.
        """
        ...


class ArchiveFactory[ArchiveT](Protocol):
    """
    Proposed construction port. Opening happens only when explicitly invoked.

    ArchiveT is the concrete archive type returned by the opener. The factory
    does no work until explicitly called.

    Example:
        Run ``python -m liuxin_api_example.contract_walkthrough archives``
        for a standalone demonstration; see docs/contracts/archives.md.
    """

    def __call__(
        self,
        file_path: str | Path,
        *,
        mode: Literal["r", "w", "a"],
        compression_flags: int | None = None,
        write_type: str | None = None,
        password: bytes | None,
    ) -> ArchiveT:
        """
        Open file_path in mode and return a caller-owned ArchiveT.

        compression_flags and write_type select adapter-specific behavior. password
        is explicitly supplied as bytes or None. Reject unsupported modes/options;
        construction errors must release any partially opened resources.


        :param file_path: Archive path to open; the returned archive owns its handles.
        :param mode: Requested read, write or append mode; unsupported modes must fail.
        :param compression_flags: Adapter-specific compression flags, or ``None`` for
            defaults.
        :param write_type: Writer format selector, or ``None`` for the adapter default.
        :param password: Explicit password bytes, or ``None`` for no password.
        :return: Caller-owned archive opened with the requested mode and options.
        """
        ...


@dataclass(frozen=True, slots=True)
class ArchiveDeclaration:
    """
    Proposed passive format advertisement; factory/runtime support must agree.

    The factory must validate actual mode and format support.

    Example:
        Run ``python -m liuxin_api_example.contract_walkthrough archives``
        for a standalone demonstration; see docs/contracts/archives.md.


    :ivar read_formats: Format identifiers advertised for reading.
    :ivar write_formats: Format identifiers advertised for writing.
    :ivar default_write_type: Preferred writer format, or ``None`` for a reader-only
        declaration.
    """

    read_formats: frozenset[str] = frozenset()
    write_formats: frozenset[str] = frozenset()
    default_write_type: str | None = None


@runtime_checkable
class ZipInfoLike(Protocol):
    """
    Describe one member of an archive, with the attributes of :class:`zipfile.ZipInfo`.

    Archive plugins for other formats return objects of this shape so that callers can
    treat every archive like a ZIP. Values that a format does not have should be given a
    neutral value such as 0.


    :ivar filename: Path of the member inside the archive.
    :ivar date_time: Modification time as year, month, day, hour, minute and second.
    :ivar compress_type: Compression method.
    :ivar comment: Comment on the member.
    :ivar extra: Extra data stored with the member.
    :ivar file_size: Size when extracted, in bytes.
    :ivar compress_size: Size inside the archive, in bytes.
    :ivar CRC: CRC-32 checksum of the extracted data.
    :ivar flag_bits: ZIP flags, such as the one for encryption.
    :ivar create_system: System that created the member.
    :ivar create_version: PKZIP version that created the member.
    :ivar extract_version: PKZIP version needed to extract it.
    :ivar reserved: Always 0 in a ZIP file.
    :ivar internal_attr: Internal attributes.
    :ivar external_attr: File attributes, such as permissions, in the form the creating
        system uses.
    :ivar header_offset: Position of the member's header in the archive.
    :ivar volume: Number of the volume that holds the header.
    """

    filename: str
    date_time: Tuple[int, int, int, int, int, int]
    compress_type: int
    comment: bytes
    extra: bytes
    file_size: int
    compress_size: int
    CRC: int
    flag_bits: int
    create_system: int
    create_version: int
    extract_version: int
    reserved: int
    internal_attr: int
    external_attr: int
    header_offset: int
    volume: int

    def is_dir(self) -> bool:
        """
        Return whether the member is a folder.


        :return: True for a folder.
        """
        ...

    def FileHeader(self, zip64: Optional[bool] = None) -> bytes:
        """
        Return the member's local header in ZIP format.


        :param zip64: Use the format for very large files, or None to decide from the
            sizes.
        :return: The header.
        """
        ...

    def __repr__(self) -> str:
        """
        Describe the member for debugging.


        :return: Text for developers.
        """
        ...
