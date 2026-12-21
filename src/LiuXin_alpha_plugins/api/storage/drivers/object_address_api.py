"""
Separate driver-relative address parsing, runtime ownership, and external URI handling.

``StorageDriverObjectAddressAPI`` states the pure abstract contract.
``StorageDriverObjectAddressAPI`` preserves the historical public API and its shared
defaults, while ``StorageDriverObjectAddressBase`` remains the explicitly named base
used by composed drivers. External URI conversion remains distinct from persisted
opaque parsing.

Example:
    >>> checked = driver.require_canonical_object_address(address)  # doctest: +SKIP
"""

from __future__ import annotations

__stability__ = "stable"

import abc
from typing import Generic

from LiuXin_alpha_plugins.api.storage.drivers.models import (
    DriverObjectAddressCheckerAPI,
    DriverObjectAddressInput,
    DriverObjectAddressT,
)


class StorageDriverObjectAddressAPI(Generic[DriverObjectAddressT], abc.ABC):
    """
    Parse opaque persisted addresses for one configured driver endpoint.

    Parsing a stored driver-relative value is deliberately separate from resolving an external URI.
    This prevents URI credentials, host syntax, or endpoint aliases from silently becoming persisted
    object addresses.

    Example:
        >>> address = driver.parse_object_address("incoming/book.epub")  # doctest: +SKIP
    """

    @property
    @abc.abstractmethod
    def object_address_checker(
        self,
    ) -> DriverObjectAddressCheckerAPI[DriverObjectAddressT]:
        """
        Return the injected runtime checker for this driver instance.

        Example:
            >>> checker = driver.object_address_checker  # doctest: +SKIP


        :return: Callable responsible for validating this driver concrete address type and endpoint scope.
        """
        ...

    @abc.abstractmethod
    def check_object_address(
        self,
        object_address: DriverObjectAddressT,
    ) -> DriverObjectAddressT:
        """
        Validate an address's concrete type and configured address space.

        Validation is delegated entirely to the injected callable, so the checker defines the actual
        runtime checks.

        Example:
            >>> checked = driver.check_object_address(address)  # doctest: +SKIP


        :param object_address: Typed object address expected to belong to this configured driver.
        :return: Checker result; this wrapper adds no parsing, canonicalization, or I/O.
        """
        ...

    @abc.abstractmethod
    def require_canonical_object_address(
        self,
        object_address: DriverObjectAddressT,
    ) -> DriverObjectAddressT:
        """
        Require stable scoped serialization for a produced address.

        Call the checker, stringify its result, and compare with parse_object_address.
        Parser/checker errors propagate; this does not probe object existence or inspect bytes.

        Example:
            >>> address = driver.require_canonical_object_address(address)  # doctest: +SKIP


        :param object_address: Typed object address expected to belong to this configured driver.
        :return: Original checked address when reparsing its string compares equal; otherwise raise StorageIntegrityError.
        """
        ...

    @property
    @abc.abstractmethod
    def driver_kind(self) -> str:
        """
        Return a short name for this kind of driver.


        :return: The name. The default class in ``LiuXin_alpha_plugins.storage`` uses
            the driver's class name.
        """
        ...

    @property
    @abc.abstractmethod
    def root_uri(self) -> str:
        """
        Return a credential-free URI identifying the configured endpoint.

        The value is suitable for logs and configuration displays. Drivers must remove passwords,
        access tokens, and equivalent secrets.

        Example:
            >>> root_uri = driver.root_uri  # doctest: +SKIP


        :return: Display-safe endpoint URI with credentials removed by the concrete implementation.
        """
        ...

    @abc.abstractmethod
    def suggest_endpoint_name(self) -> str:
        """
        Suggest a human-readable name for this configured endpoint.

        Example:
            >>> suggested = driver.suggest_endpoint_name()  # doctest: +SKIP


        :return: Current driver_kind value without further sanitization or uniqueness checks.
        """
        ...

    @abc.abstractmethod
    def parse_object_address(
        self,
        identifier: DriverObjectAddressInput[DriverObjectAddressT],
    ) -> DriverObjectAddressT:
        """
        Canonicalize a typed address or persisted driver-relative value.

        Existing typed values must pass ``check_object_address``. Strings are not URIs;
        implementations mint their concrete, scoped address type. Parsing is canonical and stable:
        ``parse_object_address(str(address)) == address`` for every address produced by this driver.

        Example:
            >>> address = driver.parse_object_address("objects/42")  # doctest: +SKIP


        :param identifier: Existing typed address or persisted driver-relative string, distinct from an external URI.
        :return: Canonical concrete address scoped to this driver; invalid input raises the appropriate typed error.
        """
        ...

    @abc.abstractmethod
    def object_address_from_uri(self, uri: str) -> DriverObjectAddressT:
        """
        Turn a web address or other URI into an object address, if the driver supports
        it.

        The result must belong to this driver: a URI for any other place is refused.
        Drivers that support this set ``capabilities.external_uri_parsing``.

        Example:
            >>> address = driver.object_address_from_uri(  # doctest: +SKIP
            ...     "ftp://example.test/incoming/book.epub",
            ... )


        :param uri: URI to turn into an address.
        :return: The checked address.
        :raises StorageUnsupportedOperation: If the driver does not support this, as in
            the default class.
        """
        ...

    @abc.abstractmethod
    def object_uri(self, object_address: DriverObjectAddressT) -> str | None:
        """
        Return a URI for an object, for use outside LiuXin.

        The URI must not contain passwords or keys. Drivers that support this set
        ``capabilities.external_uri_rendering``.


        :param object_address: Address that belongs to this driver.
        :return: The URI, or None if the driver cannot give one, as in the default
            class.
        """
        ...


__all__ = [
    "StorageDriverObjectAddressAPI",
]
