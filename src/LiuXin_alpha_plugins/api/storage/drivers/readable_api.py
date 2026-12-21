"""
Define the mandatory readable driver core and reusable byte/digest conveniences.

Concrete stat/read methods own backend I/O, range and version enforcement, and
typed error translation. Shared helpers check address/result relationships, hide
only genuine not-found results where documented, and manage streams they open.
Native digest capability is corroborated by its protocol before delegation.

Example:
    >>> payload = driver.read_bytes(address, length=16)  # doctest: +SKIP
"""

from __future__ import annotations

__stability__ = "stable"

import abc
from typing import BinaryIO, Generic

from LiuXin_alpha_plugins.api.storage.constants import DEFAULT_STORAGE_CHUNK_SIZE
from LiuXin_alpha_plugins.api.storage.drivers.models import (
    DriverCapabilities,
    DriverObjectAddressT,
    DriverObjectInfo,
)
from LiuXin_alpha_plugins.api.storage.models import Digest


class ReadableStorageDriverAPI(Generic[DriverObjectAddressT], abc.ABC):
    """
    Small mandatory core for addressing and reading concrete objects.

    A read-only, non-enumerable source can implement this API honestly. Write, delete, listing,
    allocation, and hierarchical joining are independent protocols rather than abstract methods that
    every driver must pretend to support.

    Example:
        >>> header = driver.read_bytes(address, length=16)  # doctest: +SKIP
    """

    @abc.abstractmethod
    def check_object_address(
        self,
        object_address: DriverObjectAddressT,
    ) -> DriverObjectAddressT:
        """
        Validate an address before any backend I/O.

        Example:
            >>> checked = driver.check_object_address(address)  # doctest: +SKIP


        :param object_address: Typed object address expected to belong to this configured driver.
        :return: Validated address under the concrete ownership/type checker contract.
        """
        ...

    @abc.abstractmethod
    def require_canonical_object_address(
        self,
        object_address: DriverObjectAddressT,
    ) -> DriverObjectAddressT:
        """
        Validate ownership and canonical serialization.

        Example:
            >>> checked = driver.require_canonical_object_address(address)  # doctest: +SKIP


        :param object_address: Typed object address expected to belong to this configured driver.
        :return: Owned canonical address or a typed validation failure.
        """
        ...

    @property
    @abc.abstractmethod
    def capabilities(self) -> DriverCapabilities:
        """
        Describe mechanics this raw driver inherently supports.

        Example:
            >>> driver.capabilities.range_reads  # doctest: +SKIP
            True


        :return: DriverCapabilities describing supported mechanics, not current online/writable state.
        """
        ...

    @abc.abstractmethod
    def stat(
        self,
        object_address: DriverObjectAddressT,
    ) -> DriverObjectInfo[DriverObjectAddressT]:
        """
        Describe one object or raise ``StorageNotFound``.

        Connection, permission, and authentication errors must remain visible. The returned
        ``object_address`` must equal the checked requested address. A driver may populate
        ``digest`` only when ``capabilities.stat_digest_authoritative`` is true; such a digest is
        authoritative for the object version described by this result.

        Example:
            >>> info = driver.stat(address)  # doctest: +SKIP


        :param object_address: Typed object address expected to belong to this configured driver.
        :return: Version-specific DriverObjectInfo for the requested address; genuine absence raises StorageNotFound.
        """
        ...

    @abc.abstractmethod
    def open_read(
        self,
        object_address: DriverObjectAddressT,
        *,
        offset: int = 0,
        length: int | None = None,
        if_version: str | None = None,
    ) -> BinaryIO:
        """
        Open a context-managed, binary, read-only object stream.

        The returned stream need not be seekable. Closing it must release all resources. Negative
        ranges are invalid. A non-default range must either be honoured exactly (returning at most
        ``length`` bytes) or raise ``StorageUnsupportedOperation``; it must never be silently
        ignored. ``if_version`` pins the stream to the opaque version returned by ``stat`` and
        requires ``capabilities.conditional_read``. A stale token raises
        ``StoragePreconditionFailed`` before any mismatched bytes are returned.

        Example:
            >>> with driver.open_read(address, offset=10, length=20) as source:  # doctest: +SKIP
            ...     payload = source.read()


        :param object_address: Typed object address expected to belong to this configured driver.
        :param offset: Nonnegative byte offset from the start of the object.
        :param length: Maximum bytes to return, or None to read through the end.
        :param if_version: Optional opaque stat version token requiring conditional-read support.
        :return: Caller-owned context-manageable binary stream; closing it releases backend resources.
        """
        ...

    @abc.abstractmethod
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
        ...

    @abc.abstractmethod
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
        ...

    @abc.abstractmethod
    def exists(self, object_address: DriverObjectAddressT) -> bool:
        """
        Test existence without concealing backend failures.

        Example:
            >>> driver.exists(address)  # doctest: +SKIP
            True


        :param object_address: Typed object address expected to belong to this configured driver.
        :return: Whether try_stat returns metadata; other errors propagate.
        """
        ...

    @abc.abstractmethod
    def file_size(self, object_address: DriverObjectAddressT) -> int | None:
        """
        Return an authoritative byte size, or ``None`` when unknown.

        Example:
            >>> driver.file_size(address)  # doctest: +SKIP
            42


        :param object_address: Typed object address expected to belong to this configured driver.
        :return: Validated stat size in bytes, preserving None for unknown size; absence still raises.
        """
        ...

    @abc.abstractmethod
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
        ...

    @abc.abstractmethod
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
        ...

    @abc.abstractmethod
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
        ...

    @abc.abstractmethod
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
        ...

    @abc.abstractmethod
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
        ...

    @abc.abstractmethod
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
        ...

    @abc.abstractmethod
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
        ...


__all__ = ["ReadableStorageDriverAPI"]
