"""
Default implementations for configured Stores.

Subclass :class:`StoreBase` for a complete Store; the per-surface bases are available
for partial compositions. The abstract contracts are in
``LiuXin_alpha_plugins.api.storage.stores``.
"""

from __future__ import annotations

__stability__ = "stable"

import abc
import hashlib
import io
import os
from collections.abc import Iterator
from pathlib import Path
from types import TracebackType
from typing import (
    BinaryIO,
    cast,
)

from LiuXin_alpha_plugins.api.storage.errors import (
    StoreError,
    StoreIntegrityError,
    StoreInvalidLocation,
    StoreNotFound,
    StoreUnsupportedOperation,
)
from LiuXin_alpha_plugins.api.storage.models import (
    Digest,
    FileInfo,
    Location,
    StoreInventoryEntry,
    StoreInventoryPage,
    StoreUUID,
    WriteMode,
)
from LiuXin_alpha_plugins.api.storage.placement_hints_api import (
    StorageHintSource,
    StoragePlacementHints,
)
from LiuXin_alpha_plugins.api.storage.stores.convenience_api import (
    StoreConvenienceAPI,
    StoreFileIdentifier,
    StoreSource,
)
from LiuXin_alpha_plugins.api.storage.stores.facade_api import (
    StoreAPI,
)
from LiuXin_alpha_plugins.api.storage.stores.file_api import (
    StoreFileAPI,
)
from LiuXin_alpha_plugins.api.storage.stores.identity_api import (
    StoreIdentityAPI,
)
from LiuXin_alpha_plugins.api.storage.stores.lifecycle_api import (
    StoreLifecycleAPI,
)
from LiuXin_alpha_plugins.storage.placement_hints import derive_storage_hints
from LiuXin_alpha_plugins.storage.streams import bytes_stream


def _placement_hints(
    metadata: StorageHintSource | None,
) -> StoragePlacementHints | None:
    """
    Project optional library metadata into Store placement hints.

    The projector may return None for unsupported sources or failed optional providers. Exceptions
    it does not handle propagate even when a later Store capability check would discard the hints.
    This helper does not write metadata to a catalogue.

    Example:
        >>> _placement_hints({"title": "Book"})["title"]
        'Book'


    :param metadata: Optional metadata/hint source accepted by derive_storage_hints.
    :return: None when absent, otherwise the metadata projection returned by derive_storage_hints.
    """

    return None if metadata is None else derive_storage_hints(metadata)


def _store_file_location(
    store: StoreIdentityAPI,
    identifier: StoreFileIdentifier,
) -> Location:
    """
    Resolve an ordinary Store-file identifier to its checked Location.

    The helper does not reuse FileInfo size/digest/version or perform stat; it resolves identity
    only.

    Example:
        >>> location = _store_file_location(store, stored)  # doctest: +SKIP


    :param store: Identity facade responsible for checking Location ownership and parsing keys.
    :param identifier: Opaque key, routed Location, or prior FileInfo used only to identify an object.
    :return: Location obtained from store.locate, using only FileInfo.location for metadata inputs.
    """

    if isinstance(identifier, FileInfo):
        return store.locate(identifier.location)
    return store.locate(identifier)


def _store_location(
    store: StoreIdentityAPI,
    location: str | Location | None,
    *,
    name: str | None,
    expected_size: int | None,
    expected_digest: Digest | None,
    placement_hints: StoragePlacementHints | None,
) -> Location:
    """
    Resolve an ordinary key or ask the Store to allocate a destination.

    An explicit destination bypasses allocation and ignores name, expected size/digest, and
    placement hints here. With no destination, omit the placement_hints keyword when None for older
    allocator signatures. Catch only StoreUnsupportedOperation from allocation; other failures
    propagate, and no additional validation of a returned Location is performed here.

    Example:
        >>> destination = _store_location(  # doctest: +SKIP
        ...     store, "incoming/book.epub", name=None,
        ...     expected_size=4, expected_digest=None,
        ...     placement_hints=None,
        ... )


    :param store: Configured Store identity/allocation facade.
    :param location: Explicit key/Location, or None to request Store allocation.
    :param name: Optional name hint for allocation; an explicit destination does not use it.
    :param expected_size: Optional byte-size hint forwarded only when allocating a destination.
    :param expected_digest: Optional content-digest hint forwarded only when allocating a destination.
    :param placement_hints: Optional already-projected advice forwarded only on the allocation branch.
    :return: Resolved explicit Location or allocator result; unsupported allocation is re-raised with configured-name context.
    """

    if location is not None:
        return store.locate(location)
    try:
        if placement_hints is None:
            return store.allocate_location(
                expected_size=expected_size,
                expected_digest=expected_digest,
                name_hint=name,
            )
        return store.allocate_location(
            expected_size=expected_size,
            expected_digest=expected_digest,
            name_hint=name,
            placement_hints=placement_hints,
        )
    except StoreUnsupportedOperation as error:
        raise StoreUnsupportedOperation(
            f"{store.configuration.store_name!r} does not allocate Locations; "
            + "supply location explicitly."
        ) from error


def _write_mode(mode: WriteMode | str) -> WriteMode:
    """
    Normalize a write mode enum or its string value.

    Text is not stripped or case-normalized before enum conversion.

    Example:
        >>> _write_mode("create_only") is WriteMode.CREATE_ONLY
        True


    :param mode: WriteMode instance or exact string value accepted by the enum.
    :return: Existing enum unchanged or WriteMode conversion result; invalid input errors propagate.
    """

    return mode if isinstance(mode, WriteMode) else WriteMode(mode)


def _write_mode_argument(
    write_mode: WriteMode | str | None,
    mode: WriteMode | str | None,
) -> WriteMode:
    """
    Select the clear write-mode name while retaining the former alias.

    Both names being non-None is an error even when their values are equal.

    Example:
        >>> _write_mode_argument("replace", None) is WriteMode.REPLACE
        True


    :param write_mode: WriteMode or exact enum-value string; defaults to CREATE_ONLY when both mode names are None.
    :param mode: Compatibility alias for write_mode; supplying both non-None names raises TypeError.
    :return: Selected normalized policy, defaulting to CREATE_ONLY when both inputs are None.
    """

    if write_mode is not None and mode is not None:
        raise TypeError("use write_mode or mode, not both.")
    selected = write_mode if write_mode is not None else mode
    return WriteMode.CREATE_ONLY if selected is None else _write_mode(selected)


class StoreFileBase(StoreFileAPI, abc.ABC):
    """
    Nominal configured-store byte API with safe convenience operations.

    These methods add no independent Location-ownership check or committed-result validation;
    concrete primitives retain those responsibilities. Iteration and optional accelerators remain
    subject to backend support.

    Example:
        >>> def read_header(store: StoreFileAPI, location: Location) -> bytes:
        ...     return store.read_bytes(location, length=16)
    """

    def try_stat(self, location: Location) -> FileInfo | None:
        """
        Return ``None`` only when the store reports genuine absence.

        The helper adds no separate preflight or error conversion beyond catching StoreNotFound.

        Example:
            >>> store.try_stat(Location(UUID(int=1), "missing")) is None  # doctest: +SKIP
            True


        :param location: Routed object Location belonging to this configured Store.
        :return: stat result unchanged, or None only when stat raises StoreNotFound.
        """
        try:
            return self.stat(location)
        except StoreNotFound:
            return None

    def exists(self, location: Location) -> bool:
        """
        Test existence without masking permission or availability errors.

        Example:
            >>> store.exists(Location(UUID(int=1), "objects/42"))  # doctest: +SKIP
            True


        :param location: Routed object Location belonging to this configured Store.
        :return: Whether try_stat returns non-None; other stat failures propagate.
        """
        return self.try_stat(location) is not None

    def file_size(self, location: Location) -> int:
        """
        Return one object's authoritative byte size.

        Example:
            >>> size = store.file_size(Location(UUID(int=1), "objects/42"))  # doctest: +SKIP


        :param location: Routed object Location belonging to this configured Store.
        :return: size from a fresh stat result, measured in logical bytes.
        """
        return self.stat(location).size

    def try_file_size(self, location: Location) -> int | None:
        """
        Return an object's byte size, or None only for genuine absence.


        :param location: Routed object Location belonging to this configured Store.
        :return: Current logical size, or None when stat reports StoreNotFound.
        """

        info = self.try_stat(location)
        return None if info is None else info.size

    def get(
        self,
        location: Location,
        *,
        offset: int = 0,
        length: int | None = None,
        if_version: str | None = None,
    ) -> BinaryIO:
        """
        Familiar alias for ``open_read``.

        When if_version is None, omit the keyword entirely so readers without the optional keyword
        remain compatible.

        Example:
            >>> source = store.get(location, offset=10, length=20)  # doctest: +SKIP


        :param location: Routed object Location belonging to this configured Store.
        :param offset: Starting byte offset, zero by default.
        :param length: Optional byte count; None reads through the remaining object.
        :param if_version: Optional opaque stat version used as a read precondition when supported.
        :return: open_read stream owned and closed by the caller.
        """
        if if_version is None:
            return self.open_read(location, offset=offset, length=length)
        return self.open_read(
            location, offset=offset, length=length, if_version=if_version
        )

    def try_get(
        self,
        location: Location,
        *,
        offset: int = 0,
        length: int | None = None,
        if_version: str | None = None,
    ) -> BinaryIO | None:
        """
        Open an object for reading, or return None if it does not exist.

        Every other problem is raised as usual. An object that disappears after it was
        opened can still raise an error while it is being read.


        :param location: Location of the object in this Store.
        :param offset: Position in bytes to start from.
        :param length: Largest number of bytes to read, or None for the rest.
        :param if_version: Version that the object must still have, or None for any.
        :return: Open stream, which the caller must close, or None.
        """

        try:
            return self.get(
                location,
                offset=offset,
                length=length,
                if_version=if_version,
            )
        except StoreNotFound:
            return None

    def read_bytes(
        self,
        location: Location,
        *,
        offset: int = 0,
        length: int | None = None,
        if_version: str | None = None,
    ) -> bytes:
        """
        Read one object or range fully into memory.

        The whole selected range is materialized without an independent memory cap. A None version
        omits the keyword when opening the stream; context cleanup runs when reading exits.

        Example:
            >>> store.read_bytes(location, length=4)  # doctest: +SKIP
            b'book'


        :param location: Routed object Location belonging to this configured Store.
        :param offset: Starting byte offset, zero by default.
        :param length: Optional byte count; None reads through the remaining object.
        :param if_version: Optional opaque stat version used as a read precondition when supported.
        :return: source.read() result after stream cleanup, without an additional bytes-type check.
        """
        reader = (
            self.open_read(location, offset=offset, length=length)
            if if_version is None
            else self.open_read(
                location,
                offset=offset,
                length=length,
                if_version=if_version,
            )
        )
        with reader as source:
            return source.read()

    def try_read_bytes(
        self,
        location: Location,
        *,
        offset: int = 0,
        length: int | None = None,
        if_version: str | None = None,
    ) -> bytes | None:
        """
        Read an object into memory, or return None if it does not exist.

        Every other problem is raised as usual.


        :param location: Location of the object in this Store.
        :param offset: Position in bytes to start from.
        :param length: Largest number of bytes to read, or None for the rest.
        :param if_version: Version that the object must still have, or None for any.
        :return: The content, or None.
        """

        try:
            return self.read_bytes(
                location,
                offset=offset,
                length=length,
                if_version=if_version,
            )
        except StoreNotFound:
            return None

    def put(
        self,
        location: Location,
        source: BinaryIO,
        *,
        mode: WriteMode = WriteMode.CREATE_ONLY,
        expected_size: int | None = None,
        expected_digest: Digest | None = None,
        placement_hints: StoragePlacementHints | None = None,
        chunk_size: int = 1024 * 1024,
    ) -> FileInfo:
        """
        Stream, verify, and transactionally publish one object.

        Validate the chunk size and any size expectation before beginning a session. Forward
        placement_hints only when supplied and advertised; otherwise omit the keyword. Falsey read
        results end transfer before type checking, while nonempty chunks must be bytes. Retry
        partial writes and reject nonpositive or excessive acceptance. Session context cleanup owns
        abandoned staging, and commit owns verification and publication.

        Example:
            >>> import io
            >>> info = store.put(  # doctest: +SKIP
            ...     location, io.BytesIO(b"book"), expected_size=4,
            ... )


        :param location: Owned final destination supplied to begin_write.
        :param source: Borrowed binary input read from its current position; this method does not close or rewind it.
        :param mode: Destination collision policy; CREATE_ONLY unless explicitly overridden.
        :param expected_size: Optional exact logical byte count checked by the staged session before publication.
        :param expected_digest: Optional expected content digest checked by the staged session before publication.
        :param placement_hints: Optional advisory placement metadata; unsupported Stores may ignore it.
        :param chunk_size: Positive maximum requested bytes per read; 1 MiB by default.
        :return: session.commit() result without a separate metadata or Location validation pass.
        """
        if chunk_size < 1:
            raise ValueError("chunk_size must be at least one byte.")
        if expected_size is not None and expected_size < 0:
            raise ValueError("expected_size must not be negative.")

        session = (
            self.begin_write(
                location,
                mode=mode,
                expected_size=expected_size,
                expected_digest=expected_digest,
            )
            if placement_hints is None or not self.capabilities.placement_hints
            else self.begin_write(
                location,
                mode=mode,
                expected_size=expected_size,
                expected_digest=expected_digest,
                placement_hints=placement_hints,
            )
        )
        with session:
            while True:
                chunk = source.read(chunk_size)
                if not chunk:
                    break
                if not isinstance(chunk, bytes):
                    raise TypeError("source must be a binary stream returning bytes.")
                view = memoryview(chunk)
                written = 0
                while written < len(view):
                    accepted = session.write(view[written:].tobytes())
                    if accepted <= 0:
                        raise StoreError(
                            "write session accepted no bytes and made no progress."
                        )
                    if accepted > len(view) - written:
                        raise StoreError(
                            "write session accepted more bytes than supplied."
                        )
                    written += accepted
            return session.commit()

    def write_bytes(
        self,
        location: Location,
        data: bytes,
        *,
        mode: WriteMode = WriteMode.CREATE_ONLY,
        expected_digest: Digest | None = None,
        placement_hints: StoragePlacementHints | None = None,
    ) -> FileInfo:
        """
        Write a small in-memory payload with an exact size expectation.

        This does not perform digest verification itself; the exact size and optional digest are
        passed to put and its staged session.

        Example:
            >>> info = store.write_bytes(location, b"book")  # doctest: +SKIP


        :param location: Owned final destination supplied to put.
        :param data: Small payload wrapped in BytesIO; len(data) supplies the exact size expectation.
        :param mode: Destination collision policy; CREATE_ONLY unless explicitly overridden.
        :param expected_digest: Optional expected content digest checked by the staged session before publication.
        :param placement_hints: Optional advisory placement metadata; unsupported Stores may ignore it.
        :return: Committed destination metadata returned by put.
        """
        return self.put(
            location,
            io.BytesIO(data),
            mode=mode,
            expected_size=len(data),
            expected_digest=expected_digest,
            placement_hints=placement_hints,
        )

    def iter_file_infos(
        self,
        *,
        prefix: Location | None = None,
    ) -> Iterator[FileInfo]:
        """
        Enumerate concrete locations and describe each object.

        Enumeration and stat occur as the iterator advances. A later error propagates after any
        earlier results were yielded; the method adds no snapshot or duplicate filtering.

        Example:
            >>> infos = list(store.iter_file_infos())  # doctest: +SKIP


        :param prefix: Optional owned prefix forwarded to iter_locations.
        :return: Lazy sequence of stat results in enumeration order.
        """
        for location in self.iter_locations(prefix=prefix):
            yield self.stat(location)

    def iter_inventory_entries(
        self,
        *,
        prefix: Location | None = None,
    ) -> Iterator[StoreInventoryEntry]:
        """
        Enumerate discovery entries, including objects with unknown sizes.

        The default derives entries from authoritative ``FileInfo`` values. Driver-backed Stores
        override this to preserve optional-size inventory without forcing a ``stat`` call.

        The default calls each FileInfo.as_inventory_entry and therefore retains the stat cost of
        iter_file_infos. It does not itself discover unknown-size objects.

        Example:
            >>> entries = list(store.iter_inventory_entries())  # doctest: +SKIP


        :param prefix: Optional owned prefix forwarded to iter_file_infos.
        :return: Lazy inventory-entry projections of the default per-object FileInfo results.
        """

        for info in self.iter_file_infos(prefix=prefix):
            yield info.as_inventory_entry()

    def inventory_page(
        self,
        *,
        prefix: Location | None = None,
        cursor: str | None = None,
        limit: int | None = None,
        snapshot_token: str | None = None,
    ) -> StoreInventoryPage:
        """
        Return one resumable inventory page when inherently supported.

        This default ignores all supplied arguments and performs no inventory call or pagination
        validation.

        Example:
            >>> page = store.inventory_page(limit=500)  # doctest: +SKIP


        :param prefix: Optional owned prefix for a supporting implementation.
        :param cursor: Optional opaque continuation token from a preceding page.
        :param limit: Optional requested maximum entries, interpreted by the backend.
        :param snapshot_token: Optional backend snapshot identity used for continuation.
        :return: StoreInventoryPage in a supporting override; this default raises StoreUnsupportedOperation.
        """

        _ = prefix, cursor, limit, snapshot_token
        raise StoreUnsupportedOperation(
            f"{type(self).__name__} does not support resumable inventory pages."
        )

    def compute_digest(
        self,
        location: Location,
        algorithm: str = "sha256",
        *,
        chunk_size: int = 1024 * 1024,
    ) -> Digest:
        """
        Compute an object digest by streaming through the configured store.

        A concrete store may override this method to expose an authoritative driver-side digest.
        The algorithm remains a string because Python providers and backend-native implementations
        can extend the supported set at runtime; a closed enum would incorrectly narrow that
        contract.

        Validate chunk size, translate hashlib ValueError to StoreUnsupportedOperation, and then
        open an unversioned stream. Falsey reads mean EOF; nonempty reads must be bytes. Stream
        cleanup is owned here. This default does not select a native protocol on its own.

        Example:
            >>> digest = store.compute_digest(location, "sha256")  # doctest: +SKIP


        :param location: Routed object Location belonging to this configured Store.
        :param algorithm: Runtime-supported hashlib algorithm name; sha256 by default.
        :param chunk_size: Positive maximum bytes requested per source read; 1 MiB by default.
        :return: Normalized Digest of bytes observed through the opened stream.
        """
        if chunk_size < 1:
            raise ValueError("chunk_size must be at least one byte.")
        try:
            digest = hashlib.new(algorithm)
        except ValueError as exc:
            available = ", ".join(sorted(hashlib.algorithms_available))
            raise StoreUnsupportedOperation(
                f"digest algorithm is not supported: {algorithm!r}; "
                f"available algorithms: {available}"
            ) from exc

        with self.open_read(location) as source:
            while True:
                chunk = source.read(chunk_size)
                if not chunk:
                    break
                if not isinstance(chunk, bytes):
                    raise TypeError("store read stream must return bytes.")
                digest.update(chunk)
        return Digest(algorithm=algorithm, value=digest.hexdigest())

    def try_compute_digest(
        self,
        location: Location,
        algorithm: str = "sha256",
        *,
        chunk_size: int = 1024 * 1024,
    ) -> Digest | None:
        """
        Compute the digest of an object's content, or return None if it does not exist.

        Every other problem is raised as usual.


        :param location: Location of the object in this Store.
        :param algorithm: Name of the hash algorithm.
        :param chunk_size: Largest number of bytes to read at a time.
        :return: The digest, or None.
        """

        try:
            return self.compute_digest(
                location,
                algorithm,
                chunk_size=chunk_size,
            )
        except StoreNotFound:
            return None

    def copy(
        self,
        source: Location,
        destination: Location,
        *,
        mode: WriteMode = WriteMode.CREATE_ONLY,
    ) -> FileInfo:
        """
        Copy by verified streaming unless a concrete store overrides it.

        Stat once, then pass if_version only when conditional_read is advertised and the observed
        version is non-None.
        Otherwise read unversioned.
        Destination verification uses the observed size/digest.
        The default does not forward placement hints or native metadata, and a close
        failure can occur after destination commit.

        Example:
            >>> info = store.copy(source, destination)  # doctest: +SKIP


        :param source: Owned source Location whose content is copied.
        :param destination: Owned destination Location subject to the requested collision policy.
        :param mode: Destination collision policy; CREATE_ONLY unless explicitly overridden.
        :return: Destination metadata returned by put after source-stream cleanup.
        """
        source_info = self.stat(source)
        reader = (
            self.open_read(source, if_version=source_info.version)
            if self.capabilities.conditional_read and source_info.version is not None
            else self.open_read(source)
        )
        with reader as source_stream:
            return self.put(
                destination,
                source_stream,
                mode=mode,
                expected_size=source_info.size,
                expected_digest=source_info.digest,
            )

    def move(
        self,
        source: Location,
        destination: Location,
        *,
        mode: WriteMode = WriteMode.CREATE_ONLY,
    ) -> FileInfo:
        """
        Perform a verified copy followed by conditional source deletion.

        A concrete store may override this method with a safe native move. The generic fallback
        refuses to publish the destination unless the source advertises conditional deletion and
        ``stat`` returns a version token.

        Stat first and reject missing conditional-delete support or a missing version before
        copying. Then call self.copy, which may be overridden and may observe the source again, and
        delete using the first stat token. Deletion failure is not rolled back and can leave both
        copies present.

        Example:
            >>> info = store.move(source, destination)  # doctest: +SKIP


        :param source: Owned source Location to copy and conditionally delete.
        :param destination: Owned destination Location subject to the requested collision policy.
        :param mode: Destination collision policy; CREATE_ONLY unless explicitly overridden.
        :return: Copy result after conditional source deletion succeeds.
        """
        source_info = self.stat(source)
        if not self.capabilities.conditional_delete:
            raise StoreUnsupportedOperation(
                "safe fallback move requires conditional deletion."
            )
        if source_info.version is None:
            raise StoreUnsupportedOperation(
                "safe fallback move requires a source version for "
                + "conditional deletion."
            )
        result = self.copy(source, destination, mode=mode)
        self.delete(source, if_version=source_info.version)
        return result


class StoreConvenienceBase(StoreConvenienceAPI, abc.ABC):
    """
    Familiar file operations layered over a configured Store's exact API.

    This mixin owns no state. An omitted Location asks the Store allocator to choose one; a string
    is parsed by the Store; and a Location remains available when the caller needs an exact
    destination.

    The runtime casts used by this mixin do not validate its host. Composition must provide
    StoreIdentityAPI and StoreFileAPI behavior.

    Example:
        >>> info = store.store_bytes(  # doctest: +SKIP
        ...     b"book", name="book.epub", metadata=item_metadata,
        ... )
    """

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

        identity = cast(StoreIdentityAPI, cast(object, self))
        return cast(StoreFileAPI, cast(object, self)).get(
            _store_file_location(identity, identifier),
            offset=offset,
            length=length,
            if_version=if_version,
        )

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

        return self.open_file(
            identifier,
            offset=offset,
            length=length,
            if_version=if_version,
        )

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

        with self.open_file(
            identifier,
            offset=offset,
            length=length,
            if_version=if_version,
        ) as source:
            return source.read()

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

        identity = cast(StoreIdentityAPI, cast(object, self))
        return cast(StoreFileAPI, cast(object, self)).stat(
            _store_file_location(identity, identifier)
        )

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

        identity = cast(StoreIdentityAPI, cast(object, self))
        return cast(StoreFileAPI, cast(object, self)).exists(
            _store_file_location(identity, identifier)
        )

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

        identity = cast(StoreIdentityAPI, cast(object, self))
        cast(StoreFileAPI, cast(object, self)).delete(
            _store_file_location(identity, identifier),
            missing_ok=missing_ok,
            if_version=if_version,
        )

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

        if isinstance(source, (bytes, bytearray, memoryview)):
            data = bytes(source)
            if expected_size is not None and expected_size != len(data):
                raise StoreIntegrityError(
                    f"expected {expected_size} bytes, received {len(data)}."
                )
            return self.store_bytes(
                data,
                location=location,
                name=name,
                metadata=metadata,
                write_mode=write_mode,
                expected_digest=expected_digest,
                mode=mode,
            )
        if isinstance(source, (str, os.PathLike)):
            return self.store_file(
                source,
                location=location,
                name=name,
                metadata=metadata,
                write_mode=write_mode,
                expected_size=expected_size,
                expected_digest=expected_digest,
                mode=mode,
            )
        if not hasattr(source, "read"):
            raise TypeError("source must be bytes, a binary stream, or a local path.")
        return self.store_stream(
            source,
            location=location,
            name=name,
            metadata=metadata,
            write_mode=write_mode,
            expected_size=expected_size,
            expected_digest=expected_digest,
            mode=mode,
        )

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

        return self.store_stream(
            bytes_stream(data),
            location=location,
            name=name,
            metadata=metadata,
            write_mode=write_mode,
            expected_size=len(data),
            expected_digest=expected_digest,
            mode=mode,
        )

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

        hints = _placement_hints(metadata)
        identity = cast(StoreIdentityAPI, cast(object, self))
        file_store = cast(StoreFileAPI, cast(object, self))
        destination = _store_location(
            identity,
            location,
            name=name,
            expected_size=expected_size,
            expected_digest=expected_digest,
            placement_hints=(
                hints if file_store.capabilities.placement_hints else None
            ),
        )
        return file_store.put(
            destination,
            source,
            mode=_write_mode_argument(write_mode, mode),
            expected_size=expected_size,
            expected_digest=expected_digest,
            placement_hints=hints,
        )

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

        source_path = Path(path)
        observed_size = source_path.stat().st_size
        if expected_size is not None and expected_size != observed_size:
            raise StoreIntegrityError(
                f"expected {expected_size} bytes, found {observed_size}."
            )
        with source_path.open("rb") as source:
            return self.store_stream(
                source,
                location=location,
                name=source_path.name if name is None else name,
                metadata=metadata,
                write_mode=write_mode,
                expected_size=observed_size,
                expected_digest=expected_digest,
                mode=mode,
            )


class StoreIdentityBase(StoreIdentityAPI, abc.ABC):
    """
    Implement Store identity and location helpers over the configuration and owner checks.
    """

    @property
    def store_ref(self) -> StoreUUID:
        """
        Return the configured store's durable UUID.

        Example:
            >>> store_ref = store.store_ref  # doctest: +SKIP


        :return: configuration.store_uuid as supplied, without generating a new identity.
        """
        return self.configuration.store_uuid

    def owns_location(self, location: Location) -> bool:
        """
        Return whether a routed location belongs to this configured store.

        This helper reads the two store_ref attributes directly; it does not perform a runtime
        Location type check or parse the key.

        Example:
            >>> store.owns_location(Location(store.store_ref, "objects/42"))  # doctest: +SKIP
            True


        :param location: Routed Location whose Store UUID is compared with this configuration.
        :return: Whether the UUIDs compare equal; key validity and physical existence are not inspected.
        """
        return location.store_ref == self.store_ref

    def require_location(self, location: Location) -> Location:
        """
        Return an owned location or raise ``StoreInvalidLocation``.

        Store implementations should call this before passing ``location.key`` to a low-level
        driver.

        The returned value is not copied or canonicalized. Configuration access and ownership-check
        failures propagate.

        Example:
            >>> owned = store.require_location(  # doctest: +SKIP
            ...     Location(store.store_ref, "objects/42"),
            ... )


        :param location: Location that must name this configured Store before backend dispatch.
        :return: The same Location object when owned; a foreign Store UUID raises StoreInvalidLocation.
        """
        if not self.owns_location(location):
            raise StoreInvalidLocation(
                f"location belongs to store {location.store_ref!r}, "
                f"not {self.store_ref!r}."
            )
        return location

    def locate(self, identifier: str | Location) -> Location:
        """
        Resolve a persisted key or validate an existing routed location.

        Only actual Location instances take the ownership branch. The fallback performs no
        additional coercion or URI detection before invoking location.

        Example:
            >>> location = store.locate("authors/book.epub")  # doctest: +SKIP


        :param identifier: Existing Location to check or persisted key passed as one location token.
        :return: Owned existing Location or the concrete location builder result.
        """
        if isinstance(identifier, Location):
            return self.require_location(identifier)
        return self.location(identifier)

    def location_from_uri(self, uri: str) -> Location:
        """
        Resolve an external URI owned by this Store when supported.

        The Store validates that the URI belongs to its configured endpoint; callers must not strip
        roots or parse backend address syntax themselves.

        The default performs no parsing or endpoint access. Unsupported URI handling remains
        distinct from a missing object.

        Example:
            >>> location = store.location_from_uri(  # doctest: +SKIP
            ...     "s3://library/books/book.epub",
            ... )


        :param uri: External object URI whose endpoint ownership a supporting Store must validate.
        :return: Owned Location in an override; this default always raises StoreUnsupportedOperation.
        """

        _ = uri
        raise StoreUnsupportedOperation(
            f"{type(self).__name__} does not resolve external object URIs."
        )

    def location_uri(self, location: Location) -> str | None:
        """
        Return a credential-free external URI for an owned Location, if any.

        ``None`` means that the Store cannot safely or canonically render one. Generic code should
        preserve the opaque Location regardless.

        Example:
            >>> uri = store.location_uri(location)  # doctest: +SKIP


        :param location: Owned Location whose external representation is requested.
        :return: None after ownership validation in this default; supporting overrides may return a credential-free URI.
        """

        _ = self.require_location(location)
        return None

    def allocate_location(
        self,
        *,
        expected_size: int | None = None,
        expected_digest: Digest | None = None,
        name_hint: str | None = None,
        placement_hints: StoragePlacementHints | None = None,
    ) -> Location:
        """
        Allocate a driver-selected location when inherently supported.

        Writable store implementations override this method by delegating to
        ``ObjectAddressAllocatorStorageDriverAPI.allocate_object_address``. This replaces unsafe
        legacy writes whose implicit destination was hidden inside ``write_bytes``.
        ``placement_hints`` is advisory library metadata. Rich Stores may use it to choose a
        meaningful layout; ordinary Stores may ignore it.

        Allocation selects a target, not a completed write. Reservation or exclusivity requires a
        concrete implementation contract; this default performs no validation or allocation.

        Example:
            >>> location = store.allocate_location(  # doctest: +SKIP
            ...     expected_size=4, name_hint="book.epub",
            ...     placement_hints=ItemStorageHints(work_id=5),
            ... )


        :param expected_size: Optional expected object length in bytes supplied to allocation policy.
        :param expected_digest: Optional expected content digest supplied to allocation policy.
        :param name_hint: Optional suggested object name rather than an explicit destination key.
        :param placement_hints: Optional advisory library metadata; ordinary Stores may ignore it.
        :return: Driver-selected Location in a supporting override; this default raises StoreUnsupportedOperation.
        """
        raise StoreUnsupportedOperation(
            f"{type(self).__name__} does not support driver-selected locations."
        )


class StoreLifecycleBase(StoreLifecycleAPI, abc.ABC):
    """
    Derive availability and writability from the Store's status.
    """

    @property
    def available(self) -> bool:
        """
        Return current availability without concealing status failures.

        This property adds no probe call or fallback value of its own.

        Example:
            >>> available = store.available  # doctest: +SKIP


        :return: The available field returned by status() with its default refresh policy.
        """
        return self.status().available

    @property
    def writable(self) -> bool:
        """
        Return whether current store status permits writes.

        Concrete status production owns the combination of endpoint state and configured read-only
        policy.

        Example:
            >>> writable = store.writable  # doctest: +SKIP


        :return: The writable field returned by status(), without an additional availability or capability test here.
        """
        return self.status().writable


class StoreBase(
    StoreConvenienceBase,
    StoreIdentityBase,
    StoreLifecycleBase,
    StoreFileBase,
    StoreAPI,
    abc.ABC,
):
    """
    Compose the Store API with every default implementation.

    Concrete Stores subclass this and implement the remaining primitives.
    """

    def __enter__(self) -> StoreAPI:
        """
        Enter the configured-store lifetime and return this store.

        The caller or concrete construction policy must establish readiness. This differs from the
        raw driver context, whose entry calls startup.

        Example:
            >>> entered = store.__enter__()  # doctest: +SKIP


        :return: This Store unchanged; startup, probing, and availability checks are not performed.
        """
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        """
        Close the configured store when leaving its context.

        Cleanup is attempted regardless of the exception arguments. A close exception propagates and
        can mask an exception from the body.

        Example:
            >>> store.__exit__(None, None, None)  # doctest: +SKIP


        :param exc_type: Exception class from the context body, or None; ignored by this method.
        :param exc: Exception instance from the body, or None; ignored by this method.
        :param traceback: Body exception traceback, or None; ignored by this method.
        :return: None after close returns, leaving any body exception unsuppressed.
        """
        self.close()


__all__ = [
    "StoreFileBase",
    "StoreConvenienceBase",
    "StoreIdentityBase",
    "StoreLifecycleBase",
    "StoreBase",
]
