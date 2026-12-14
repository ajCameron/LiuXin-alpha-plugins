"""
Default behaviour for Providers.

:class:`BaseProvider` implements the optional parts of ``ProviderAPI``; subclasses
implement record lookup.
"""

from __future__ import annotations

__stability__ = "stable"


from LiuXin_alpha_plugins.api.providers.errors import ProviderUnsupported
from LiuXin_alpha_plugins.api.providers.models import (
    ExternalAssetDescriptor,
    ExternalIdentifier,
    ProviderCursor,
    ProviderDescription,
    ProviderPage,
    ProviderRecordRef,
    SourceRecord,
)


class BaseProvider:
    """
    Supply explicit unsupported defaults; override description and get_record.

    This convenience class is optional. Structural implementations can implement
    ProviderAPI directly. Advertise only the optional methods actually supported.

    Example:
        >>> class Fixed(BaseProvider):
        ...     description = ProviderDescription("fixed", "example", "Fixed")
        >>> Fixed().search("Austen")
        Traceback (most recent call last):
        LiuXin_alpha_plugins.api.providers.errors.ProviderUnsupported: Search is not supported.
    """

    @property
    def description(self) -> ProviderDescription:
        """
        Return the configured description supplied by the concrete adapter.

        Example:
            >>> BaseProvider().description
            Traceback (most recent call last):
            NotImplementedError


        :return: Never returns here; subclasses override it.
        :raises NotImplementedError: Always.
        """
        raise NotImplementedError

    def get_record(self, ref: ProviderRecordRef) -> SourceRecord:
        """
        Retrieve one record in the concrete adapter.

        Example:
            >>> BaseProvider().get_record(ProviderRecordRef("fixed", "work", "1"))
            Traceback (most recent call last):
            NotImplementedError


        :param ref: Reference to a record of this provider.
        :return: Never returns here; subclasses override it.
        :raises NotImplementedError: Always.
        """
        raise NotImplementedError

    def lookup(
        self,
        identifier: ExternalIdentifier,
        *,
        cursor: ProviderCursor | None = None,
        limit: int = 100,
    ) -> ProviderPage[SourceRecord]:
        """
        Reject identifier lookup unless the adapter implements and advertises it.

        Example:
            >>> BaseProvider().lookup(ExternalIdentifier("isbn", "9780141439518"))
            Traceback (most recent call last):
            LiuXin_alpha_plugins.api.providers.errors.ProviderUnsupported: Identifier lookup is not supported.


        :param identifier: Identifier to match.
        :param cursor: Continuation, ignored here.
        :param limit: Page size, ignored here.
        :return: Never returns here.
        :raises ProviderUnsupported: Always.
        """
        raise ProviderUnsupported("Identifier lookup is not supported.")

    def search(
        self, query: str, *, cursor: ProviderCursor | None = None, limit: int = 100
    ) -> ProviderPage[SourceRecord]:
        """
        Reject search unless the adapter implements and advertises it.

        Example:
            >>> BaseProvider().search("Austen")
            Traceback (most recent call last):
            LiuXin_alpha_plugins.api.providers.errors.ProviderUnsupported: Search is not supported.


        :param query: Search text.
        :param cursor: Continuation, ignored here.
        :param limit: Page size, ignored here.
        :return: Never returns here.
        :raises ProviderUnsupported: Always.
        """
        raise ProviderUnsupported("Search is not supported.")

    def enumerate_records(
        self, *, cursor: ProviderCursor | None = None, limit: int = 100
    ) -> ProviderPage[SourceRecord]:
        """
        Reject enumeration unless the adapter implements and advertises it.

        Example:
            >>> BaseProvider().enumerate_records()
            Traceback (most recent call last):
            LiuXin_alpha_plugins.api.providers.errors.ProviderUnsupported: Enumeration is not supported.


        :param cursor: Continuation, ignored here.
        :param limit: Page size, ignored here.
        :return: Never returns here.
        :raises ProviderUnsupported: Always.
        """
        raise ProviderUnsupported("Enumeration is not supported.")

    def assets(
        self,
        ref: ProviderRecordRef,
        *,
        cursor: ProviderCursor | None = None,
        limit: int = 100,
    ) -> ProviderPage[ExternalAssetDescriptor]:
        """
        Reject asset browsing unless the adapter implements and advertises it.

        Example:
            >>> BaseProvider().assets(ProviderRecordRef("fixed", "work", "1"))
            Traceback (most recent call last):
            LiuXin_alpha_plugins.api.providers.errors.ProviderUnsupported: Asset advertisements are not supported.


        :param ref: Record whose assets were requested.
        :param cursor: Continuation, ignored here.
        :param limit: Page size, ignored here.
        :return: Never returns here.
        :raises ProviderUnsupported: Always.
        """
        raise ProviderUnsupported("Asset advertisements are not supported.")


__all__ = [
    "BaseProvider",
]
