"""
Adapt ordinary file identifiers and payloads to one configured Store's exact API.

Read/delete identifiers resolve through Store identity; a prior FileInfo supplies
only its Location, not cached metadata or an implicit version condition. Writes
accept bytes-like values, borrowed streams, or owned local-file reads. Optional
library metadata becomes placement advice, not catalogue persistence or mandatory
backend-native metadata.

Destination allocation precedes write-mode validation and may have implementation
effects even when a later argument is rejected. The composed Store owns read-only,
capability, Location, verification, and publication enforcement.

Example:
    >>> info = store.store_bytes(b"book", location="incoming/book.epub")  # doctest: +SKIP
"""

from __future__ import annotations

__stability__ = "stable"

import abc
import os
from typing import BinaryIO, TypeAlias

from LiuXin_alpha_plugins.api.storage.models import (
    Digest,
    FileInfo,
    Location,
    WriteMode,
)
from LiuXin_alpha_plugins.api.storage.placement_hints_api import (
    StorageHintSource,
)

StoreSource: TypeAlias = (
    bytes | bytearray | memoryview | BinaryIO | str | os.PathLike[str]
)
StoreFileIdentifier: TypeAlias = str | Location | FileInfo


class StoreConvenienceAPI(abc.ABC):
    """
    Declare the familiar file operations a Store offers over its exact API.

    ``StoreConvenienceBase`` in ``LiuXin_alpha_plugins.storage`` implements them over the
    Store's core operations.
    """

    @abc.abstractmethod
    def open_file(
        self,
        identifier: StoreFileIdentifier,
        *,
        offset: int = 0,
        length: int | None = None,
        if_version: str | None = None,
    ) -> BinaryIO:
        """
        Open a Store file as a read-only binary stream.

        This method never opens the destination for mutation and accepts no write mode. Use
        ``store()``, ``store_stream()``, or ``begin_write()`` for staged, commit-based writes. Close
        the returned stream, preferably by using it as a context manager.

        Store keys may themselves be hashes in a content-addressed Store, but a generic Store does
        not claim a digest reverse index.

        Resolve the identifier before delegating to get. No implicit URI parsing, digest lookup, or
        version pinning is added for a FileInfo input.

        Example:
            >>> with store.open_file("objects/sha256/abcd") as source:  # doctest: +SKIP
            ...     payload = source.read()


        :param identifier: Opaque key, routed Location, or prior FileInfo used only to identify an object.
        :param offset: Starting byte offset forwarded to the Store reader.
        :param length: Optional byte count; None reads the remaining object.
        :param if_version: Optional explicit version precondition; a FileInfo identifier does not supply one automatically.
        :return: Binary read stream owned by the caller, who must close it.
        """
        ...

    @abc.abstractmethod
    def get_file(
        self,
        identifier: StoreFileIdentifier,
        *,
        offset: int = 0,
        length: int | None = None,
        if_version: str | None = None,
    ) -> BinaryIO:
        """
        Return the read-only ``open_file`` stream using familiar vocabulary.

        Example:
            >>> with store.get_file("objects/42") as source:  # doctest: +SKIP
            ...     payload = source.read()


        :param identifier: Opaque key, routed Location, or prior FileInfo used only to identify an object.
        :param offset: Starting byte offset forwarded to the Store reader.
        :param length: Optional byte count; None reads the remaining object.
        :param if_version: Optional explicit version precondition; a FileInfo identifier does not supply one automatically.
        :return: The open_file result unchanged, with the same caller-owned lifetime.
        """
        ...

    @abc.abstractmethod
    def read_file(
        self,
        identifier: StoreFileIdentifier,
        *,
        offset: int = 0,
        length: int | None = None,
        if_version: str | None = None,
    ) -> bytes:
        """
        Read a Store file by opaque key, Location, or returned FileInfo.

        Read the entire selected range without an independent memory cap. Context cleanup owns the
        opened stream, including when read raises.

        Example:
            >>> store.read_file("objects/42", length=4)  # doctest: +SKIP
            b'book'


        :param identifier: Opaque key, routed Location, or prior FileInfo used only to identify an object.
        :param offset: Starting byte offset forwarded to the Store reader.
        :param length: Optional byte count; None reads the remaining object.
        :param if_version: Optional explicit version precondition; a FileInfo identifier does not supply one automatically.
        :return: The complete source.read() result after cleanup; no independent bytes-type check is performed.
        """
        ...

    @abc.abstractmethod
    def stat_file(self, identifier: StoreFileIdentifier) -> FileInfo:
        """
        Return current information using a key, Location, or prior FileInfo.

        A supplied ``FileInfo`` identifies the object; this method still asks the Store for fresh
        information rather than returning a stale value.

        Example:
            >>> current = store.stat_file(stored)  # doctest: +SKIP


        :param identifier: Opaque key, routed Location, or prior FileInfo used only to identify an object.
        :return: Fresh stat metadata for the resolved Location.
        """
        ...

    @abc.abstractmethod
    def file_exists(self, identifier: StoreFileIdentifier) -> bool:
        """
        Test whether a Store file exists using any ordinary identifier.

        Identifier resolution occurs before exists, so parsing and ownership errors remain visible.

        Example:
            >>> store.file_exists("objects/42")  # doctest: +SKIP
            True


        :param identifier: Opaque key, routed Location, or prior FileInfo used only to identify an object.
        :return: Whether the resolved Store object exists; only the underlying not-found path is suppressed.
        """
        ...

    @abc.abstractmethod
    def delete_file(
        self,
        identifier: StoreFileIdentifier,
        *,
        missing_ok: bool = False,
        if_version: str | None = None,
    ) -> None:
        """
        Delete a Store file using a key, Location, or returned FileInfo.

        The wrapper neither infers a version from FileInfo nor performs its own capability check;
        those preconditions belong to the concrete delete operation.

        Example:
            >>> store.delete_file(stored, missing_ok=True)  # doctest: +SKIP


        :param identifier: Opaque key, routed Location, or prior FileInfo used only to identify an object.
        :param missing_ok: Whether the underlying delete may accept genuine absence.
        :param if_version: Optional explicit version condition forwarded to deletion.
        :return: None after delegated deletion; ownership, policy, and operational failures propagate.
        """
        ...

    @abc.abstractmethod
    def store(
        self,
        source: StoreSource,
        *,
        location: str | Location | None = None,
        name: str | None = None,
        metadata: StorageHintSource | None = None,
        write_mode: WriteMode | str | None = None,
        expected_size: int | None = None,
        expected_digest: Digest | None = None,
        mode: WriteMode | str | None = None,
    ) -> FileInfo:
        """
        Store bytes, a binary stream, or a local file at one Store.

        Bytes, bytearray, and memoryview are converted to bytes; a supplied size mismatch fails
        before Store dispatch. Strings and path-like objects select local-file reads. Other values
        only need a read attribute at this point; actual stream results are checked later by put.

        Example:
            >>> info = store.store(  # doctest: +SKIP
            ...     b"cover", name="cover.jpg",
            ...     metadata={"title": "Permutation City"},
            ... )


        :param source: Bytes-like payload, local path, or caller-owned object with a read attribute.
        :param location: Explicit key/Location, or None to request Store allocation.
        :param name: Optional name hint for allocation; an explicit destination does not use it.
        :param metadata: Optional library metadata projected into advisory Store placement hints.
        :param write_mode: WriteMode or exact enum-value string; defaults to CREATE_ONLY when both mode names are None.
        :param expected_size: Optional exact source byte count checked before dispatch or by the staged session.
        :param expected_digest: Optional expected content digest verified by the staged session.
        :param mode: Compatibility alias for write_mode; supplying both non-None names raises TypeError.
        :return: Committed FileInfo from the selected bytes, local-file, or stream path.
        """
        ...

    @abc.abstractmethod
    def store_bytes(
        self,
        data: bytes,
        *,
        location: str | Location | None = None,
        name: str | None = None,
        metadata: StorageHintSource | None = None,
        write_mode: WriteMode | str | None = None,
        expected_digest: Digest | None = None,
        mode: WriteMode | str | None = None,
    ) -> FileInfo:
        """
        Store a small payload without constructing a Location first.

        Example:
            >>> info = store.store_bytes(  # doctest: +SKIP
            ...     b"book", location="incoming/book.epub",
            ... )


        :param data: Small in-memory payload wrapped in BytesIO with len(data) as the size expectation.
        :param location: Explicit key/Location, or None to request Store allocation.
        :param name: Optional name hint for allocation; an explicit destination does not use it.
        :param metadata: Optional library metadata projected into advisory Store placement hints.
        :param write_mode: WriteMode or exact enum-value string; defaults to CREATE_ONLY when both mode names are None.
        :param expected_digest: Optional expected content digest verified by the staged session.
        :param mode: Compatibility alias for write_mode; supplying both non-None names raises TypeError.
        :return: Committed metadata from store_stream.
        """
        ...

    @abc.abstractmethod
    def store_stream(
        self,
        source: BinaryIO,
        *,
        location: str | Location | None = None,
        name: str | None = None,
        metadata: StorageHintSource | None = None,
        write_mode: WriteMode | str | None = None,
        expected_size: int | None = None,
        expected_digest: Digest | None = None,
        mode: WriteMode | str | None = None,
    ) -> FileInfo:
        """
        Stream bytes to an explicit or Store-allocated Location.

        Project metadata before checking placement-hint capability or resolving the destination.
        Allocation receives hints only when advertised, while put always receives the projected
        value and its default implementation gates begin_write accordingly. Select write mode after
        resolution/allocation, so a later mode error does not undo allocator effects.

        Example:
            >>> info = store.store_stream(  # doctest: +SKIP
            ...     source, expected_size=4, name="book.epub",
            ... )


        :param source: Borrowed binary input consumed at its current position without closing or rewinding it.
        :param location: Explicit key/Location, or None to request Store allocation.
        :param name: Optional name hint for allocation; an explicit destination does not use it.
        :param metadata: Optional library metadata projected into advisory Store placement hints.
        :param write_mode: WriteMode or exact enum-value string; defaults to CREATE_ONLY when both mode names are None.
        :param expected_size: Optional exact source byte count checked before dispatch or by the staged session.
        :param expected_digest: Optional expected content digest verified by the staged session.
        :param mode: Compatibility alias for write_mode; supplying both non-None names raises TypeError.
        :return: Result of the Store put operation at the explicit or allocated destination.
        """
        ...

    @abc.abstractmethod
    def store_file(
        self,
        path: str | os.PathLike[str],
        *,
        location: str | Location | None = None,
        name: str | None = None,
        metadata: StorageHintSource | None = None,
        write_mode: WriteMode | str | None = None,
        expected_size: int | None = None,
        expected_digest: Digest | None = None,
        mode: WriteMode | str | None = None,
    ) -> FileInfo:
        """
        Store one local file and use its filename as the default name hint.

        Observe size before opening and use that observation as the transfer expectation. Stat,
        open, and reading are separate operations; the helper does not lock the source against
        changes. A read/close failure can be reported after destination publication.

        Example:
            >>> info = store.store_file(  # doctest: +SKIP
            ...     "/incoming/book.epub",
            ... )


        :param path: Local path opened directly with Path, without expanduser or resolve.
        :param location: Explicit key/Location, or None to request Store allocation.
        :param name: Optional allocation name; None uses the source basename.
        :param metadata: Optional library metadata projected into advisory Store placement hints.
        :param write_mode: WriteMode or exact enum-value string; defaults to CREATE_ONLY when both mode names are None.
        :param expected_size: Optional byte count compared with the initial path stat before opening.
        :param expected_digest: Optional expected content digest verified by the staged session.
        :param mode: Compatibility alias for write_mode; supplying both non-None names raises TypeError.
        :return: Committed metadata after closing the owned local source handle.
        """
        ...


__all__ = [
    "StoreConvenienceAPI",
    "StoreConvenienceAPI",
    "StoreFileIdentifier",
    "StoreSource",
]
