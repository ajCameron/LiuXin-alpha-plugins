"""
Adapt familiar file inputs and identifiers to one raw driver's core protocols.

Typed addresses, persisted strings, and returned metadata resolve through the
driver parser. Bytes, borrowed streams, and local paths use staged publication;
omitting a target requires both allocation capability and its structural protocol.
Metadata stays native key/value text rather than catalogue or placement policy.

Read helpers close only streams they open. Stream writes borrow the caller input;
local-file writes own their opened handle. Destination allocation can precede
metadata/mode validation, so a rejected request need not be side-effect-free.

Example:
    >>> info = driver.store_bytes(b"book", object_address="incoming/book.epub")  # doctest: +SKIP
"""

from __future__ import annotations

__stability__ = "stable"

import abc
import os
from collections.abc import Iterable, Mapping
from typing import BinaryIO, Generic, TypeAlias, TypeVar

from LiuXin_alpha_plugins.api.storage.drivers.models import (
    DriverObjectAddress,
    DriverObjectAddressInput,
    DriverObjectAddressT,
    DriverObjectInfo,
)
from LiuXin_alpha_plugins.api.storage.models import Digest, WriteMode

StorageDriverSource: TypeAlias = (
    bytes | bytearray | memoryview | BinaryIO | str | os.PathLike[str]
)
DriverNativeMetadata: TypeAlias = Mapping[str, str] | Iterable[tuple[str, str]]
_DriverFileAddressT = TypeVar(
    "_DriverFileAddressT",
    bound=DriverObjectAddress,
)
DriverFileIdentifier: TypeAlias = (
    DriverObjectAddressInput[_DriverFileAddressT]
    | DriverObjectInfo[_DriverFileAddressT]
)


class StorageDriverConvenienceAPI(Generic[DriverObjectAddressT], abc.ABC):
    """
    Offer everyday file operations on top of a driver's objects.

    These accept a typed address, its text form or information returned earlier,
    whichever is at hand. ``StorageDriverConvenienceBase`` in
    ``LiuXin_alpha_plugins.storage`` implements them.
    """

    @abc.abstractmethod
    def open_file(
        self,
        identifier: DriverFileIdentifier[DriverObjectAddressT],
        *,
        offset: int = 0,
        length: int | None = None,
        if_version: str | None = None,
    ) -> BinaryIO:
        """
        Open a driver object as a read-only binary stream.

        This method never opens the object for mutation and accepts no write mode. Use ``store()``,
        ``store_stream()``, or a supported ``begin_write()`` session for staged, commit-based
        writes. Close the returned stream, preferably by using it as a context manager.

        A content-addressed driver may use a hash as its persisted string, but this method does not
        invent reverse digest lookup for other drivers.

        A supplied DriverObjectInfo contributes only its address; its version is not automatically
        pinned. Runtime casts do not check the mixin host: concrete composition must supply the
        readable and address APIs.

        Example:
            >>> with driver.open_file(  # doctest: +SKIP
            ...     "objects/sha256/abcd",
            ... ) as source:
            ...     payload = source.read()


        :param identifier: Typed address, persisted relative string, or DriverObjectInfo contributing only its address.
        :param offset: Nonnegative byte offset forwarded to the driver.
        :param length: Optional maximum byte count; None requests the rest of the object.
        :param if_version: Optional opaque version requirement forwarded to the read operation.
        :return: Caller-owned read-only binary stream returned by reader.get; close it to release resources.
        """
        ...

    @abc.abstractmethod
    def get_file(
        self,
        identifier: DriverFileIdentifier[DriverObjectAddressT],
        *,
        offset: int = 0,
        length: int | None = None,
        if_version: str | None = None,
    ) -> BinaryIO:
        """
        Return the read-only ``open_file`` stream using familiar vocabulary.

        Example:
            >>> with driver.get_file("objects/42") as source:  # doctest: +SKIP
            ...     payload = source.read()


        :param identifier: Typed address, persisted relative string, or DriverObjectInfo contributing only its address.
        :param offset: Nonnegative byte offset forwarded to the driver.
        :param length: Optional maximum byte count; None requests the rest of the object.
        :param if_version: Optional opaque version requirement forwarded to the read operation.
        :return: The open_file stream, with ownership and errors unchanged.
        """
        ...

    @abc.abstractmethod
    def read_file(
        self,
        identifier: DriverFileIdentifier[DriverObjectAddressT],
        *,
        offset: int = 0,
        length: int | None = None,
        if_version: str | None = None,
    ) -> bytes:
        """
        Read an object by typed address, persisted string, or returned info.

        Materialize the whole selected stream without an independent memory cap or bytes-type check
        here. The underlying driver owns range/version and binary-stream enforcement.

        Example:
            >>> driver.read_file("objects/42", length=4)  # doctest: +SKIP
            b'book'


        :param identifier: Typed address, persisted relative string, or DriverObjectInfo contributing only its address.
        :param offset: Nonnegative byte offset forwarded to the driver.
        :param length: Optional maximum byte count; None requests the rest of the object.
        :param if_version: Optional opaque version requirement forwarded to the read operation.
        :return: Result of source.read() after closing the stream; the binary-stream contract supplies its bytes type.
        """
        ...

    @abc.abstractmethod
    def stat_file(
        self,
        identifier: DriverFileIdentifier[DriverObjectAddressT],
    ) -> DriverObjectInfo[DriverObjectAddressT]:
        """
        Return current object information from any ordinary identifier.

        A supplied ``DriverObjectInfo`` contributes its address; fresh information is still
        requested from the driver.

        Example:
            >>> current = driver.stat_file(stored)  # doctest: +SKIP


        :param identifier: Typed address, persisted relative string, or DriverObjectInfo contributing only its address.
        :return: Fresh stat result after canonical address/digest-capability validation; supplied metadata is not reused as current state.
        """
        ...

    @abc.abstractmethod
    def file_exists(
        self,
        identifier: DriverFileIdentifier[DriverObjectAddressT],
    ) -> bool:
        """
        Test whether a driver object exists from any ordinary identifier.

        Identifier parsing occurs before the readable exists helper, and parsing/ownership failures
        remain visible.

        Example:
            >>> driver.file_exists("objects/42")  # doctest: +SKIP
            True


        :param identifier: Typed address, persisted relative string, or DriverObjectInfo contributing only its address.
        :return: Whether the readable driver finds valid metadata, hiding only its documented not-found result.
        """
        ...

    @abc.abstractmethod
    def delete_file(
        self,
        identifier: DriverFileIdentifier[DriverObjectAddressT],
        *,
        missing_ok: bool = False,
        if_version: str | None = None,
    ) -> None:
        """
        Delete a driver object from a string, typed address, or returned info.

        Drivers without advertised deletion support raise ``StorageUnsupportedOperation``.

        The wrapper checks delete plus protocol shape before parsing the identifier, then forwards
        if_version. The concrete deleter owns conditional capability/version enforcement.

        Example:
            >>> driver.delete_file(stored, missing_ok=True)  # doctest: +SKIP


        :param identifier: Typed address, persisted relative string, or DriverObjectInfo contributing only its address.
        :param missing_ok: Whether the concrete deleter may suppress genuine absence.
        :param if_version: Optional opaque version requirement forwarded to deletion.
        :return: None after delegated deletion; missing capability/protocol support raises StorageUnsupportedOperation.
        """
        ...

    @abc.abstractmethod
    def store(
        self,
        source: StorageDriverSource,
        *,
        object_address: (DriverObjectAddressInput[DriverObjectAddressT] | None) = None,
        name: str | None = None,
        metadata: DriverNativeMetadata = (),
        write_mode: WriteMode | str | None = None,
        expected_size: int | None = None,
        expected_digest: Digest | None = None,
        mode: WriteMode | str | None = None,
    ) -> DriverObjectInfo[DriverObjectAddressT]:
        """
        Store bytes, a binary stream, or a local file through one driver.

        Convert bytes/bytearray/memoryview to bytes and compare any size expectation before
        dispatch. Strings and path-like values select local-file handling. Other inputs only require
        a read attribute here; stream result validation occurs during transfer.

        Example:
            >>> info = driver.store(  # doctest: +SKIP
            ...     b"cover", name="cover.jpg",
            ... )


        :param source: Bytes-like payload, local path, or caller-owned object exposing read.
        :param object_address: Explicit typed/persisted target, or None to request advertised backend allocation.
        :param name: Optional allocation name hint; ignored when an explicit address is supplied.
        :param metadata: Native key/value mapping or pair iterable, materialized and checked for unique keys.
        :param write_mode: Preferred collision mode enum/string; None uses mode or CREATE_ONLY.
        :param expected_size: Optional expected logical byte length to check before publication.
        :param expected_digest: Optional expected content digest to check before publication.
        :param mode: Compatibility collision-mode alias; supplying both mode names raises TypeError.
        :return: Committed destination metadata from the selected bytes/file/stream path.
        """
        ...

    @abc.abstractmethod
    def store_bytes(
        self,
        data: bytes,
        *,
        object_address: (DriverObjectAddressInput[DriverObjectAddressT] | None) = None,
        name: str | None = None,
        metadata: DriverNativeMetadata = (),
        write_mode: WriteMode | str | None = None,
        expected_digest: Digest | None = None,
        mode: WriteMode | str | None = None,
    ) -> DriverObjectInfo[DriverObjectAddressT]:
        """
        Store a small payload without constructing a driver address first.

        The buffer is fully in memory. This delegates to store_stream with an exact len(data)
        expectation; any supplied name affects allocation only.

        Example:
            >>> info = driver.store_bytes(  # doctest: +SKIP
            ...     b"book", object_address="incoming/book.epub",
            ... )


        :param data: Small in-memory payload wrapped by BytesIO; its length becomes the exact byte expectation.
        :param object_address: Explicit typed/persisted target, or None to request advertised backend allocation.
        :param name: Optional allocation name hint; ignored when an explicit address is supplied.
        :param metadata: Native key/value mapping or pair iterable, materialized and checked for unique keys.
        :param write_mode: Preferred collision mode enum/string; None uses mode or CREATE_ONLY.
        :param expected_digest: Optional expected content digest to check before publication.
        :param mode: Compatibility collision-mode alias; supplying both mode names raises TypeError.
        :return: Committed destination metadata after streaming the in-memory buffer.
        """
        ...

    @abc.abstractmethod
    def store_stream(
        self,
        source: BinaryIO,
        *,
        object_address: (DriverObjectAddressInput[DriverObjectAddressT] | None) = None,
        name: str | None = None,
        metadata: DriverNativeMetadata = (),
        write_mode: WriteMode | str | None = None,
        expected_size: int | None = None,
        expected_digest: Digest | None = None,
        mode: WriteMode | str | None = None,
    ) -> DriverObjectInfo[DriverObjectAddressT]:
        """
        Stream bytes to an explicit or driver-allocated object address.

        Resolve or allocate the destination before validating metadata or selecting the write mode.
        Then put_object checks staged-write support, streams with partial-write handling, and
        validates committed metadata. This helper does not rewind or close the source, and
        post-commit validation errors can follow publication.

        Example:
            >>> info = driver.store_stream(  # doctest: +SKIP
            ...     source, expected_size=4, name="book.epub",
            ... )


        :param source: Borrowed binary stream consumed from its current position; it is not closed by this helper.
        :param object_address: Explicit typed/persisted target, or None to request advertised backend allocation.
        :param name: Optional allocation name hint; ignored when an explicit address is supplied.
        :param metadata: Native key/value mapping or pair iterable, materialized and checked for unique keys.
        :param write_mode: Preferred collision mode enum/string; None uses mode or CREATE_ONLY.
        :param expected_size: Optional expected logical byte length to check before publication.
        :param expected_digest: Optional expected content digest to check before publication.
        :param mode: Compatibility collision-mode alias; supplying both mode names raises TypeError.
        :return: Committed metadata validated by put_object against the chosen canonical destination.
        """
        ...

    @abc.abstractmethod
    def store_file(
        self,
        path: str | os.PathLike[str],
        *,
        object_address: (DriverObjectAddressInput[DriverObjectAddressT] | None) = None,
        name: str | None = None,
        metadata: DriverNativeMetadata = (),
        write_mode: WriteMode | str | None = None,
        expected_size: int | None = None,
        expected_digest: Digest | None = None,
        mode: WriteMode | str | None = None,
    ) -> DriverObjectInfo[DriverObjectAddressT]:
        """
        Store one local file and use its filename as the allocation hint.

        Stat the path first and compare a supplied size before opening it. Use the observed size as
        the transfer expectation; stat/open/read are separate observations and the file is not
        locked against changes.

        Example:
            >>> info = driver.store_file(  # doctest: +SKIP
            ...     "/incoming/book.epub",
            ... )


        :param path: Local path opened with Path directly, without expanduser or resolve.
        :param object_address: Explicit typed/persisted target, or None to request advertised backend allocation.
        :param name: Allocation hint; None uses the local basename, while explicit text is retained.
        :param metadata: Native key/value mapping or pair iterable, materialized and checked for unique keys.
        :param write_mode: Preferred collision mode enum/string; None uses mode or CREATE_ONLY.
        :param expected_size: Optional expected logical byte length to check before publication.
        :param expected_digest: Optional expected content digest to check before publication.
        :param mode: Compatibility collision-mode alias; supplying both mode names raises TypeError.
        :return: Committed destination metadata after closing the local source handle.
        """
        ...


__all__ = [
    "DriverFileIdentifier",
    "DriverNativeMetadata",
    "StorageDriverConvenienceAPI",
    "StorageDriverConvenienceAPI",
    "StorageDriverSource",
]
