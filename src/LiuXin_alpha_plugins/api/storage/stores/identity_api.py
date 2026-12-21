"""
Expose configured Store identity and keep backend addressing below Location routing.

The configuration protocol is the small view needed by a Store, not the whole
manager policy record. Ownership helpers compare durable Store UUIDs; backend
key syntax, canonical form, and physical existence remain separate checks.
Optional URI conversion and target allocation default to unsupported behavior.

Example:
    >>> location = store.locate("incoming/book.epub")  # doctest: +SKIP
"""

from __future__ import annotations

__stability__ = "stable"

import abc
from typing import Protocol, runtime_checkable

from LiuXin_alpha_plugins.api.storage.models import Digest, Location, StoreUUID
from LiuXin_alpha_plugins.api.storage.placement_hints_api import StoragePlacementHints


@runtime_checkable
class StoreConfigurationAPI(Protocol):
    """
    Store-level view of configured identity and endpoint information.

    Manager-owned configurations may contain policy fields as well; the store deliberately depends
    only on this smaller structural view.

    Runtime protocol membership checks structural attributes, not the validity of a configuration or
    whether a concrete Store enforces its read-only policy.

    Example:
        >>> def endpoint(configuration: StoreConfigurationAPI) -> str:
        ...     return configuration.store_root_uri
    """

    @property
    def store_uuid(self) -> StoreUUID:
        """
        Return the stable UUID used in durable Locations.

        Example:
            >>> store_uuid = configuration.store_uuid  # doctest: +SKIP


        :return: Stable UUID used as the Store component of durable Locations.
        """
        ...

    @property
    def store_name(self) -> str:
        """
        Return the configured human-readable name.

        Example:
            >>> name = configuration.store_name  # doctest: +SKIP


        :return: Configured display name, rather than an identifier for Location routing.
        """
        ...

    @property
    def store_kind(self) -> str:
        """
        Return the driver or backend kind selected by configuration.

        Example:
            >>> kind = configuration.store_kind  # doctest: +SKIP


        :return: Configured backend/driver kind used when constructing the Store.
        """
        ...

    @property
    def store_root_uri(self) -> str:
        """
        Return the configured root or endpoint URI.

        Example:
            >>> root_uri = configuration.store_root_uri  # doctest: +SKIP


        :return: Configured endpoint or root URI; this protocol does not normalize or redact it.
        """
        ...

    @property
    def read_only(self) -> bool:
        """
        Return whether configuration forbids all store mutations.

        Example:
            >>> read_only = configuration.read_only  # doctest: +SKIP


        :return: Whether configuration prohibits mutations regardless of backend write support.
        """
        ...


class StoreIdentityAPI(abc.ABC):
    """
    Identity and location ownership for exactly one configured store.

    Store configuration is supplied by the manager-facing configuration layer.  Physical backend
    identity remains an implementation detail for the owned ``StorageDriverAPI``.

    Example:
        >>> def display_name(store: StoreIdentityAPI) -> str:
        ...     return store.configuration.store_name
    """

    @property
    @abc.abstractmethod
    def configuration(self) -> StoreConfigurationAPI:
        """
        Return the durable configuration represented by this store.

        Example:
            >>> configured_name = store.configuration.store_name  # doctest: +SKIP


        :return: Manager-supplied configuration view for this one durable Store identity.
        """
        ...

    @property
    @abc.abstractmethod
    def store_ref(self) -> StoreUUID:
        """
        Return the configured store's durable UUID.

        Example:
            >>> store_ref = store.store_ref  # doctest: +SKIP


        :return: configuration.store_uuid as supplied, without generating a new identity.
        """
        ...

    @abc.abstractmethod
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
        ...

    @abc.abstractmethod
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
        ...

    @abc.abstractmethod
    def location(self, *tokens: str) -> Location:
        """
        Build a location using the owned driver's key-joining semantics.

        Example:
            >>> location = store.location("authors", "book.epub")  # doctest: +SKIP


        :param tokens: Backend-specific key components joined by the concrete Store.
        :return: Location scoped to this Store, without an implied existence check or byte publication.
        """
        ...

    @abc.abstractmethod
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
        ...

    @abc.abstractmethod
    def location_from_uri(self, uri: str) -> Location:
        """
        Turn a URI into a location in this Store, if the Store supports it.

        The Store checks that the URI belongs to it. Do not take URIs apart yourself.

        Example:
            >>> location = store.location_from_uri(  # doctest: +SKIP
            ...     "s3://library/books/book.epub",
            ... )


        :param uri: URI to turn into a location.
        :return: The location.
        :raises StoreUnsupportedOperation: If the Store does not support this, as in the
            default class.
        """
        ...

    @abc.abstractmethod
    def location_uri(self, location: Location) -> str | None:
        """
        Return a URI for a location, for use outside LiuXin.

        The URI must not contain passwords or keys. Keep the location itself as well,
        because not every Store can give a URI.


        :param location: Location in this Store.
        :return: The URI, or None if the Store cannot give one, as in the default class.
        """
        ...

    @abc.abstractmethod
    def allocate_location(
        self,
        *,
        expected_size: int | None = None,
        expected_digest: Digest | None = None,
        name_hint: str | None = None,
        placement_hints: StoragePlacementHints | None = None,
    ) -> Location:
        """
        Choose a location for a new object, if the Store does that.

        This only chooses a place. It does not write anything, and does not reserve the
        place unless the Store says so.

        Example:
            >>> location = store.allocate_location(  # doctest: +SKIP
            ...     expected_size=4, name_hint="book.epub",
            ...     placement_hints=ItemStorageHints(work_id=5),
            ... )


        :param expected_size: Size of the object in bytes, if known.
        :param expected_digest: Digest of the object, if known.
        :param name_hint: Suggested file name.
        :param placement_hints: Facts about the item, which a Store may use to choose a
            meaningful place.
        :return: The location.
        :raises StoreUnsupportedOperation: If the Store does not choose locations, as in
            the default class.
        """
        ...


__all__ = ["StoreConfigurationAPI", "StoreIdentityAPI"]
