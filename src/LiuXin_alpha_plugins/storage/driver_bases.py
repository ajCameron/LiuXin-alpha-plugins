"""
Default implementations for raw storage drivers.

Subclass :class:`StorageDriverBase` for a complete driver; the per-surface bases are
available for partial compositions. The abstract contracts are in
``LiuXin_alpha_plugins.api.storage.drivers``.
"""

from __future__ import annotations

__stability__ = "stable"

import abc
import hashlib
from typing import TYPE_CHECKING, BinaryIO, Generic, cast

from LiuXin_alpha_plugins.api.storage.constants import DEFAULT_STORAGE_CHUNK_SIZE
from LiuXin_alpha_plugins.api.storage.drivers.accelerators_api import (
    NativeDigestStorageDriverAPI,
)
from LiuXin_alpha_plugins.api.storage.drivers.models import (
    DriverObjectAddressT,
    DriverObjectInfo,
)
from LiuXin_alpha_plugins.api.storage.drivers.readable_api import (
    ReadableStorageDriverAPI,
)
from LiuXin_alpha_plugins.api.storage.errors import (
    StorageIntegrityError,
    StorageNotFound,
    StorageUnsupportedOperation,
)
from LiuXin_alpha_plugins.api.storage.models import Digest

if TYPE_CHECKING:
    pass
import os
from collections.abc import Mapping
from pathlib import Path
from types import TracebackType

from LiuXin_alpha_plugins.api.storage.drivers import (
    StorageDriverAPI,
)
from LiuXin_alpha_plugins.api.storage.drivers.convenience_api import (
    DriverFileIdentifier,
    DriverNativeMetadata,
    StorageDriverConvenienceAPI,
    StorageDriverSource,
)
from LiuXin_alpha_plugins.api.storage.drivers.lifecycle_api import (
    StorageDriverLifecycleAPI,
)
from LiuXin_alpha_plugins.api.storage.drivers.models import (
    DriverObjectAddressInput,
    DriverObjectHints,
)
from LiuXin_alpha_plugins.api.storage.drivers.object_address_api import (
    StorageDriverObjectAddressAPI,
)
from LiuXin_alpha_plugins.api.storage.drivers.optional_api import (
    DeletableStorageDriverAPI,
    ObjectAddressAllocatorStorageDriverAPI,
)
from LiuXin_alpha_plugins.api.storage.models import (
    WriteMode,
)
from LiuXin_alpha_plugins.storage.streams import bytes_stream


def _native_metadata(
    metadata: DriverNativeMetadata,
) -> tuple[tuple[str, str], ...]:
    """
    Normalize native metadata mappings or pairs and validate their keys.

    Mapping iteration order is retained; pair iterables are consumed once. Validation rejects
    duplicate keys but does not validate string types, blank keys, or backend metadata support.

    Example:
        >>> _native_metadata({"content-type": "text/plain"})
        (('content-type', 'text/plain'),)


    :param metadata: Mapping or ordered iterable of native key/value pairs.
    :return: Materialized tuple after duplicate-key checks; values are not coerced to strings.
    """

    if isinstance(metadata, Mapping):
        metadata_mapping = cast(Mapping[str, str], metadata)
        normalized = tuple(metadata_mapping.items())
    else:
        normalized = tuple(metadata)
    return DriverObjectHints(metadata=normalized).metadata


def _driver_file_address(
    address_api: StorageDriverObjectAddressAPI[DriverObjectAddressT],
    identifier: DriverFileIdentifier[DriverObjectAddressT],
) -> DriverObjectAddressT:
    """
    Resolve an ordinary driver-file identifier to a checked address.

    The parser owns validation. The helper adds no stat, URI resolution, or reverse lookup by
    digest.

    Example:
        >>> address = _driver_file_address(driver, stored)  # doctest: +SKIP


    :param address_api: Driver address parser responsible for scope and canonical form.
    :param identifier: Typed address, persisted relative string, or DriverObjectInfo contributing only its address.
    :return: Parsed address; a DriverObjectInfo contributes only object_address, not a pinned version.
    """

    if isinstance(identifier, DriverObjectInfo):
        return address_api.parse_object_address(identifier.object_address)
    return address_api.parse_object_address(identifier)


def _driver_object_address(
    address_api: StorageDriverObjectAddressAPI[DriverObjectAddressT],
    reader: ReadableStorageDriverAPI[DriverObjectAddressT],
    object_address: DriverObjectAddressInput[DriverObjectAddressT] | None,
    *,
    name: str | None,
    expected_size: int | None,
    expected_digest: Digest | None,
) -> DriverObjectAddressT:
    """
    Parse an ordinary address or ask an advertised allocator for one.

    An explicit address bypasses capability inspection and ignores allocation hints. Otherwise call
    the advertised allocator and require its result to round-trip canonically. No byte publication
    or rollback of allocator effects occurs here.

    Example:
        >>> address = _driver_object_address(  # doctest: +SKIP
        ...     driver, driver, "incoming/book.epub", name=None,
        ...     expected_size=4, expected_digest=None,
        ... )


    :param address_api: Parser/canonical checker for the same configured driver.
    :param reader: Driver whose capability and allocator protocol corroborate allocation support.
    :param object_address: Explicit typed/persisted target, or None to request advertised backend allocation.
    :param name: Optional name hint used only when allocating.
    :param expected_size: Optional expected logical byte length to check before publication.
    :param expected_digest: Optional expected content digest to check before publication.
    :return: Parsed explicit address or canonical-checked allocator result; absent support raises StorageUnsupportedOperation.
    """

    if object_address is not None:
        return address_api.parse_object_address(object_address)
    if not reader.capabilities.object_address_allocation or not isinstance(
        reader, ObjectAddressAllocatorStorageDriverAPI
    ):
        raise StorageUnsupportedOperation(
            f"{type(reader).__name__} does not allocate object addresses; "
            + "supply object_address explicitly."
        )
    allocator = cast(
        ObjectAddressAllocatorStorageDriverAPI[DriverObjectAddressT],
        reader,
    )
    return address_api.require_canonical_object_address(
        allocator.allocate_object_address(
            expected_size=expected_size,
            expected_digest=expected_digest,
            name_hint=name,
        )
    )


def _write_mode(mode: WriteMode | str) -> WriteMode:
    """
    Normalize a write mode enum or its string value.

    Example:
        >>> _write_mode("create_only") is WriteMode.CREATE_ONLY
        True


    :param mode: WriteMode instance or exact enum value string.
    :return: Existing enum unchanged or WriteMode conversion result; invalid values propagate ValueError/TypeError.
    """

    return mode if isinstance(mode, WriteMode) else WriteMode(mode)


def _write_mode_argument(
    write_mode: WriteMode | str | None,
    mode: WriteMode | str | None,
) -> WriteMode:
    """
    Select the clear write-mode name while retaining the former alias.

    Even equal values supplied under both names are rejected. Strings are not stripped or
    case-normalized.

    Example:
        >>> _write_mode_argument("replace", None) is WriteMode.REPLACE
        True


    :param write_mode: Preferred collision mode enum/string; None uses mode or CREATE_ONLY.
    :param mode: Compatibility collision-mode alias; supplying both mode names raises TypeError.
    :return: Selected normalized WriteMode, defaulting to CREATE_ONLY; dual non-None inputs raise TypeError.
    """

    if write_mode is not None and mode is not None:
        raise TypeError("use write_mode or mode, not both.")
    selected = write_mode if write_mode is not None else mode
    return WriteMode.CREATE_ONLY if selected is None else _write_mode(selected)


class ReadableStorageDriverBase(
    ReadableStorageDriverAPI[DriverObjectAddressT],
    Generic[DriverObjectAddressT],
    abc.ABC,
):
    """
    Implement the derived read operations over a driver's primitive object reads.
    """

    def try_stat(
        self,
        object_address: DriverObjectAddressT,
    ) -> DriverObjectInfo[DriverObjectAddressT] | None:
        """
        Return ``None`` only for genuine absence.

        The initial check_object_address call is outside the not-found guard. This helper does not
        flatten permission, authentication, or integrity failures into absence.

        Example:
            >>> driver.try_stat(missing) is None  # doctest: +SKIP
            True


        :param object_address: Typed object address expected to belong to this configured driver.
        :return: Validated current metadata, or None only for StorageNotFound caught around stat/result validation.
        """
        checked = self.check_object_address(object_address)
        try:
            return self.require_object_info(checked, self.stat(checked))
        except StorageNotFound:
            return None

    def require_object_info(
        self,
        expected_address: DriverObjectAddressT,
        info: DriverObjectInfo[DriverObjectAddressT],
    ) -> DriverObjectInfo[DriverObjectAddressT]:
        """
        Require returned metadata to describe the requested object.

        Driver adapters and reusable callers should apply this to results from raw ``stat``, commit,
        and native operations before trusting them.

        Canonicalize-check both expected and reported addresses, then enforce the
        stat_digest_authoritative flag for any supplied digest. This does not read bytes, compare
        versions, or prove that reported size/digest values are accurate.

        Example:
            >>> info = driver.require_object_info(address, driver.stat(address))  # doctest: +SKIP


        :param expected_address: Requested address checked for canonical round-trip equality.
        :param info: Returned metadata whose address and digest-advertisement rule are checked.
        :return: Original info object after checks; a mismatched address or unadvertised digest raises StorageIntegrityError.
        """
        expected = self.require_canonical_object_address(expected_address)
        actual = self.require_canonical_object_address(info.object_address)
        if actual != expected:
            raise StorageIntegrityError(
                "driver returned metadata for another object address."
            )
        if info.digest is not None and not self.capabilities.stat_digest_authoritative:
            raise StorageIntegrityError(
                "driver returned a stat digest without advertising "
                + "stat_digest_authoritative."
            )
        return info

    def exists(self, object_address: DriverObjectAddressT) -> bool:
        """
        Test existence without concealing backend failures.

        Example:
            >>> driver.exists(address)  # doctest: +SKIP
            True


        :param object_address: Typed object address expected to belong to this configured driver.
        :return: Whether try_stat returns metadata; other errors propagate.
        """
        return self.try_stat(object_address) is not None

    def file_size(self, object_address: DriverObjectAddressT) -> int | None:
        """
        Return an authoritative byte size, or ``None`` when unknown.

        Example:
            >>> driver.file_size(address)  # doctest: +SKIP
            42


        :param object_address: Typed object address expected to belong to this configured driver.
        :return: Validated stat size in bytes, preserving None for unknown size; absence still raises.
        """
        checked = self.check_object_address(object_address)
        return self.require_object_info(checked, self.stat(checked)).size

    def try_file_size(
        self,
        object_address: DriverObjectAddressT,
    ) -> int | None:
        """
        Return the known size or None for either genuine absence or an unknown reported size.

        This deliberately collapses two cases; callers that must distinguish them should use
        ``try_stat``. Address validation and non-not-found failures remain visible.


        :param object_address: Typed object address expected to belong to this driver.
        :return: Reported byte size, or None for absence/unknown size.
        """

        info = self.try_stat(object_address)
        return None if info is None else info.size

    def get(
        self,
        object_address: DriverObjectAddressT,
        *,
        offset: int = 0,
        length: int | None = None,
        if_version: str | None = None,
    ) -> BinaryIO:
        """
        Return ``open_read`` using familiar retrieval vocabulary.

        Check the address first and omit the if_version keyword when it is None, preserving
        compatibility with simple unversioned readers. Range/version validation is delegated to
        open_read.

        Example:
            >>> source = driver.get(address, length=20)  # doctest: +SKIP


        :param object_address: Typed object address expected to belong to this configured driver.
        :param offset: Nonnegative byte offset from the start of the object.
        :param length: Maximum bytes to return, or None to read through the end.
        :param if_version: Optional opaque stat version token requiring conditional-read support.
        :return: Open read stream owned by the caller; all backend errors propagate.
        """
        checked = self.check_object_address(object_address)
        if if_version is None:
            return self.open_read(checked, offset=offset, length=length)
        return self.open_read(
            checked, offset=offset, length=length, if_version=if_version
        )

    def try_get(
        self,
        object_address: DriverObjectAddressT,
        *,
        offset: int = 0,
        length: int | None = None,
        if_version: str | None = None,
    ) -> BinaryIO | None:
        """
        Open a reader or return None only when opening reports genuine object absence.

        The returned stream remains caller-owned. A lazy backend can still report absence while the
        stream is later read; such deferred failures are not converted after this method returns.


        :param object_address: Typed object address expected to belong to this driver.
        :param offset: Nonnegative starting byte offset forwarded to get.
        :param length: Optional maximum byte count forwarded to get.
        :param if_version: Optional version precondition forwarded to get.
        :return: Open reader, or None when opening raises StorageNotFound.
        """

        try:
            return self.get(
                object_address,
                offset=offset,
                length=length,
                if_version=if_version,
            )
        except StorageNotFound:
            return None

    def read_bytes(
        self,
        object_address: DriverObjectAddressT,
        *,
        offset: int = 0,
        length: int | None = None,
        if_version: str | None = None,
    ) -> bytes:
        """
        Read one small object or range fully into memory.

        The helper materializes all returned bytes and imposes no independent memory ceiling or
        range-length check. It closes the stream even when reading fails; a close failure can mask
        that failure.

        Example:
            >>> driver.read_bytes(address, length=4)  # doctest: +SKIP
            b'book'


        :param object_address: Typed object address expected to belong to this configured driver.
        :param offset: Nonnegative byte offset from the start of the object.
        :param length: Maximum bytes to return, or None to read through the end.
        :param if_version: Optional opaque stat version token requiring conditional-read support.
        :return: Complete bytes read from the selected stream, after closing it; non-bytes results raise TypeError.
        """
        checked = self.check_object_address(object_address)
        reader = (
            self.open_read(checked, offset=offset, length=length)
            if if_version is None
            else self.open_read(
                checked,
                offset=offset,
                length=length,
                if_version=if_version,
            )
        )
        with reader as source:
            payload = source.read()
        if not isinstance(payload, bytes):
            raise TypeError("driver read stream must return bytes.")
        return payload

    def try_read_bytes(
        self,
        object_address: DriverObjectAddressT,
        *,
        offset: int = 0,
        length: int | None = None,
        if_version: str | None = None,
    ) -> bytes | None:
        """
        Read an object into memory, or return None if it does not exist.

        Every other problem is raised as usual.


        :param object_address: Address of the object.
        :param offset: Position in bytes to start from.
        :param length: Largest number of bytes to read, or None for the rest.
        :param if_version: Version that the object must still have, or None for any.
        :return: The content, or None.
        """

        try:
            return self.read_bytes(
                object_address,
                offset=offset,
                length=length,
                if_version=if_version,
            )
        except StorageNotFound:
            return None

    def compute_digest(
        self,
        object_address: DriverObjectAddressT,
        algorithm: str = "sha256",
        *,
        chunk_size: int = DEFAULT_STORAGE_CHUNK_SIZE,
    ) -> Digest:
        """
        Use an authoritative native digest or a streaming fallback.

        The native path requires both its capability flag and structural protocol, then trusts the
        returned Digest without rechecking its algorithm/content. The fallback opens an unversioned
        stream, treating a falsey chunk as EOF before requiring nonempty chunks to be bytes. It does
        not pin a source version during hashing.

        Example:
            >>> digest = driver.compute_digest(address, "sha256")  # doctest: +SKIP


        :param object_address: Typed object address expected to belong to this configured driver.
        :param algorithm: Algorithm selector passed to native_compute_digest or hashlib.new.
        :param chunk_size: Positive read chunk size in bytes; validated even for native digest delegation.
        :return: Native result unchanged or a Digest built from streamed bytes; there is no fallback after a native failure.
        """
        object_address = self.check_object_address(object_address)
        if chunk_size < 1:
            raise ValueError("chunk_size must be at least one byte.")
        if self.capabilities.native_digest:
            if not isinstance(self, NativeDigestStorageDriverAPI):
                raise StorageUnsupportedOperation(
                    "driver advertises native_digest but does not "
                    + "implement native_compute_digest()."
                )
            native_driver = cast(
                NativeDigestStorageDriverAPI[DriverObjectAddressT], self
            )
            return native_driver.native_compute_digest(object_address, algorithm)
        try:
            digest = hashlib.new(algorithm)
        except ValueError as exc:
            raise StorageUnsupportedOperation(
                f"digest algorithm is not supported: {algorithm!r}"
            ) from exc
        with self.open_read(object_address) as source:
            while True:
                chunk = source.read(chunk_size)
                if not chunk:
                    break
                if not isinstance(chunk, bytes):
                    raise TypeError("driver read stream must return bytes.")
                digest.update(chunk)
        return Digest(algorithm=algorithm, value=digest.hexdigest())

    def try_compute_digest(
        self,
        object_address: DriverObjectAddressT,
        algorithm: str = "sha256",
        *,
        chunk_size: int = DEFAULT_STORAGE_CHUNK_SIZE,
    ) -> Digest | None:
        """
        Compute the digest of an object's content, or return None if it does not exist.

        Every other problem is raised as usual.


        :param object_address: Address of the object.
        :param algorithm: Name of the hash algorithm.
        :param chunk_size: Largest number of bytes to read at a time.
        :return: The digest, or None.
        """

        try:
            return self.compute_digest(
                object_address,
                algorithm,
                chunk_size=chunk_size,
            )
        except StorageNotFound:
            return None


class StorageDriverLifecycleBase(StorageDriverLifecycleAPI, abc.ABC):
    """
    Derive availability and writability from status, and make close a no-op.
    """

    @property
    def available(self) -> bool:
        """
        Return current availability without suppressing failures.

        The property does not independently probe; it uses the concrete status method.

        Example:
            >>> available = driver.available  # doctest: +SKIP


        :return: available from a direct status() call; any status failure propagates.
        """
        return self.status().available

    @property
    def writable(self) -> bool:
        """
        Return whether the driver's current state permits writes.

        This property forwards the flag without deriving it from other status fields.

        Example:
            >>> writable = driver.writable  # doctest: +SKIP


        :return: writable from a direct status() call, without an additional capability or availability check.
        """
        return self.status().writable

    def close(self) -> None:
        """
        Release backend resources; repeated closure should be safe.

        The default returns None, matching ordinary context-manager cleanup semantics. Shutdown
        observations remain available through status/probe rather than a second close-result type.
        Subclasses owning connections, clients, or staged resources supply their own idempotent
        release behavior.

        Example:
            >>> driver.close()  # doctest: +SKIP


        :return: None; this base implementation performs no cleanup.
        """
        return None


class StorageDriverObjectAddressBase(
    StorageDriverObjectAddressAPI[DriverObjectAddressT],
    Generic[DriverObjectAddressT],
    abc.ABC,
):
    """
    Preserve the public address API with endpoint-neutral checks and conservative URI defaults.

    Historically, direct subclasses of ``StorageDriverObjectAddressAPI`` only had to provide their
    checker, root URI, and parser. Keeping the defaults on this public compatibility class avoids
    making those third-party subclasses abstract after the pure contract was separated. New code
    that needs a declaration-only interface can inherit ``StorageDriverObjectAddressContract``;
    composed drivers normally inherit ``StorageDriverObjectAddressBase``. This class performs no
    object I/O and owns no endpoint resources.

    Example:
        >>> checked = driver.require_canonical_object_address(address)  # doctest: +SKIP
    """

    def check_object_address(
        self,
        object_address: DriverObjectAddressT,
    ) -> DriverObjectAddressT:
        """
        Delegate concrete-type and address-space validation to the endpoint checker.

        Example:
            >>> checked = driver.check_object_address(address)  # doctest: +SKIP


        :param object_address: Typed address expected to belong to this configured endpoint.
        :return: The checker result without parsing or physical I/O.
        """
        return self.object_address_checker(object_address)

    def require_canonical_object_address(
        self,
        object_address: DriverObjectAddressT,
    ) -> DriverObjectAddressT:
        """
        Require an owned address to round-trip through persisted-string parsing.

        Example:
            >>> checked = driver.require_canonical_object_address(address)  # doctest: +SKIP


        :param object_address: Typed address checked for ownership and stable serialization.
        :return: Checked address when reparsing its string produces an equal value.
        """
        checked = self.check_object_address(object_address)
        reparsed = self.parse_object_address(str(checked))
        if reparsed != checked:
            raise StorageIntegrityError(
                "driver object address does not round-trip canonically."
            )
        return checked

    @property
    def driver_kind(self) -> str:
        """
        Return the concrete class name as the default driver-kind label.

        Example:
            >>> driver.driver_kind == type(driver).__name__  # doctest: +SKIP
            True


        :return: Concrete Python class name unless a subclass overrides the label.
        """
        return type(self).__name__

    def suggest_endpoint_name(self) -> str:
        """
        Use the driver-kind label as the default endpoint display name.

        Example:
            >>> driver.suggest_endpoint_name() == driver.driver_kind  # doctest: +SKIP
            True


        :return: Current driver-kind label without uniqueness or sanitization changes.
        """
        return self.driver_kind

    def object_address_from_uri(self, uri: str) -> DriverObjectAddressT:
        """
        Reject external URI resolution unless a concrete driver implements it.

        Example:
            >>> driver.object_address_from_uri("scheme://endpoint/object")  # doctest: +SKIP


        :param uri: External URI left uninterpreted by this conservative default.
        :return: No result; the default always raises StorageUnsupportedOperation.
        """
        _ = uri
        raise StorageUnsupportedOperation(
            f"{self.driver_kind} does not resolve external object URIs."
        )

    def object_uri(self, object_address: DriverObjectAddressT) -> str | None:
        """
        Check endpoint ownership and report that no external URI is available by default.

        Example:
            >>> driver.object_uri(address) is None  # doctest: +SKIP
            True


        :param object_address: Typed address checked against this configured endpoint.
        :return: None after successful ownership validation.
        """
        _ = self.check_object_address(object_address)
        return None


class StorageDriverConvenienceBase(
    StorageDriverConvenienceAPI[DriverObjectAddressT],
    Generic[DriverObjectAddressT],
    abc.ABC,
):
    """
    Familiar file operations layered over optional driver protocols.

    An explicit address may be supplied as its typed value or persisted string. Omitting it asks a
    driver advertising object-address allocation to choose one. Native string metadata stays
    Store-neutral and backend-facing.

    Example:
        >>> info = driver.store_bytes(  # doctest: +SKIP
        ...     b"book", name="book.epub",
        ...     metadata={"content-type": "application/epub+zip"},
        ... )
    """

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

        reader = cast(
            ReadableStorageDriverAPI[DriverObjectAddressT],
            cast(object, self),
        )
        address_api = cast(
            StorageDriverObjectAddressAPI[DriverObjectAddressT],
            cast(object, self),
        )
        return reader.get(
            _driver_file_address(address_api, identifier),
            offset=offset,
            length=length,
            if_version=if_version,
        )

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

        return self.open_file(
            identifier,
            offset=offset,
            length=length,
            if_version=if_version,
        )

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

        with self.open_file(
            identifier,
            offset=offset,
            length=length,
            if_version=if_version,
        ) as source:
            return source.read()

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

        reader = cast(
            ReadableStorageDriverAPI[DriverObjectAddressT],
            cast(object, self),
        )
        address_api = cast(
            StorageDriverObjectAddressAPI[DriverObjectAddressT],
            cast(object, self),
        )
        address = _driver_file_address(address_api, identifier)
        return reader.require_object_info(address, reader.stat(address))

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

        reader = cast(
            ReadableStorageDriverAPI[DriverObjectAddressT],
            cast(object, self),
        )
        address_api = cast(
            StorageDriverObjectAddressAPI[DriverObjectAddressT],
            cast(object, self),
        )
        return reader.exists(_driver_file_address(address_api, identifier))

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

        reader = cast(
            ReadableStorageDriverAPI[DriverObjectAddressT],
            cast(object, self),
        )
        if not reader.capabilities.delete or not isinstance(
            reader, DeletableStorageDriverAPI
        ):
            raise StorageUnsupportedOperation(
                f"{type(reader).__name__} does not support deletion."
            )
        address_api = cast(
            StorageDriverObjectAddressAPI[DriverObjectAddressT],
            cast(object, self),
        )
        deleter = cast(
            DeletableStorageDriverAPI[DriverObjectAddressT],
            reader,
        )
        deleter.delete(
            _driver_file_address(address_api, identifier),
            missing_ok=missing_ok,
            if_version=if_version,
        )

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

        if isinstance(source, (bytes, bytearray, memoryview)):
            data = bytes(source)
            if expected_size is not None and expected_size != len(data):
                raise StorageIntegrityError(
                    f"expected {expected_size} bytes, received {len(data)}."
                )
            return self.store_bytes(
                data,
                object_address=object_address,
                name=name,
                metadata=metadata,
                write_mode=write_mode,
                expected_digest=expected_digest,
                mode=mode,
            )
        if isinstance(source, (str, os.PathLike)):
            return self.store_file(
                source,
                object_address=object_address,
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
            object_address=object_address,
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

        return self.store_stream(
            bytes_stream(data),
            object_address=object_address,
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

        reader = cast(
            ReadableStorageDriverAPI[DriverObjectAddressT],
            cast(object, self),
        )
        address_api = cast(
            StorageDriverObjectAddressAPI[DriverObjectAddressT],
            cast(object, self),
        )
        destination = _driver_object_address(
            address_api,
            reader,
            object_address,
            name=name,
            expected_size=expected_size,
            expected_digest=expected_digest,
        )
        native_metadata = _native_metadata(metadata)

        from LiuXin_alpha_plugins.storage.driver import put_object

        return cast(
            DriverObjectInfo[DriverObjectAddressT],
            put_object(
                reader,
                destination,
                source,
                mode=_write_mode_argument(write_mode, mode),
                expected_size=expected_size,
                expected_digest=expected_digest,
                metadata=native_metadata,
            ),
        )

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

        source_path = Path(path)
        observed_size = source_path.stat().st_size
        if expected_size is not None and expected_size != observed_size:
            raise StorageIntegrityError(
                f"expected {expected_size} bytes, found {observed_size}."
            )
        with source_path.open("rb") as source:
            return self.store_stream(
                source,
                object_address=object_address,
                name=source_path.name if name is None else name,
                metadata=metadata,
                write_mode=write_mode,
                expected_size=observed_size,
                expected_digest=expected_digest,
                mode=mode,
            )


class StorageDriverBase(
    StorageDriverConvenienceBase[DriverObjectAddressT],
    StorageDriverObjectAddressBase[DriverObjectAddressT],
    StorageDriverLifecycleBase,
    ReadableStorageDriverBase[DriverObjectAddressT],
    StorageDriverAPI[DriverObjectAddressT],
    Generic[DriverObjectAddressT],
    abc.ABC,
):
    """
    Compose the storage driver API with every default implementation.

    Concrete drivers subclass this and implement the remaining primitives.
    """

    def __enter__(self) -> StorageDriverAPI[DriverObjectAddressT]:
        """
        Idempotently start the driver and return it for the managed lifetime.

        Discard the returned status and do not separately require available=True. Idempotent
        resource behavior is the concrete startup contract.

        Example:
            >>> entered = driver.__enter__()  # doctest: +SKIP


        :return: This driver after startup returns; startup errors propagate.
        """
        _ = self.startup()
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        """
        Close the driver when leaving its context.

        A close failure propagates and can replace an exception already leaving the body.

        Example:
            >>> driver.__exit__(None, None, None)  # doctest: +SKIP


        :param exc_type: Exception class from the context body, or None; ignored by this implementation.
        :param exc: Body exception instance, or None; ignored.
        :param traceback: Body traceback, or None; ignored.
        :return: None after close, so body exceptions are not suppressed.
        """
        self.close()


__all__ = [
    "ReadableStorageDriverBase",
    "StorageDriverLifecycleBase",
    "StorageDriverObjectAddressBase",
    "StorageDriverConvenienceBase",
    "StorageDriverBase",
]
