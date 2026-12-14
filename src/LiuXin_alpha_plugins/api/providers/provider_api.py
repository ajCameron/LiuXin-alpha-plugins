"""
Synchronous source operations with bounded pages and explicit capabilities.
"""

__stability__ = "stable"

from typing import Protocol, runtime_checkable

from LiuXin_alpha_plugins.api.providers.models import (
    ExternalAssetDescriptor,
    ExternalIdentifier,
    ProviderCursor,
    ProviderDescription,
    ProviderPage,
    ProviderRecordRef,
    SourceRecord,
)


@runtime_checkable
class ProviderAPI(Protocol):
    """
    Read foreign records without canonical writes or implicit file acquisition.

    Description access must be passive. Implementations own connection cleanup,
    timeouts, snapshot validation and error translation. Calls can perform source
    I/O, so a host must authorize them separately from local catalogue reads.
    Instances are borrowed by Core; their configuring plugin owns their lifetime.
    Explicit source byte access is the separate optional AssetProviderAPI.

    Example:
        >>> page = provider.search("Austen", limit=20)  # doctest: +SKIP
        >>> record = provider.get_record(page.items[0].ref)  # doctest: +SKIP
    """

    @property
    def description(self) -> ProviderDescription:
        """
        Return stable instance identity and implemented operation capabilities.

        Reading it must not contact the source.

        Example:
            >>> provider.description.capabilities.search  # doctest: +SKIP
            True


        :return: The instance's description.
        """
        ...

    def get_record(self, ref: ProviderRecordRef) -> SourceRecord:
        """
        Retrieve exactly this source entity, or raise ProviderRecordNotFound.

        Every reference this provider returns must be accepted here.

        Example:
            >>> provider.get_record(ProviderRecordRef("openlibrary", "work", "OL45883W"))  # doctest: +SKIP


        :param ref: Reference to a record of this provider.
        :return: The record, with the same reference.
        :raises ProviderRecordNotFound: If the source has no such record or the
            reference belongs to another provider.
        :raises ProviderUnavailable: If the source cannot be read now.
        """
        ...

    def lookup(
        self,
        identifier: ExternalIdentifier,
        *,
        cursor: ProviderCursor | None = None,
        limit: int = 100,
    ) -> ProviderPage[SourceRecord]:
        """
        Find records by identifier using explicitly documented source matching.

        Example:
            >>> provider.lookup(ExternalIdentifier("isbn", "9780141439518"))  # doctest: +SKIP


        :param identifier: Identifier to match, as the caller spelled it.
        :param cursor: Continuation from a previous page of the same lookup, or None.
        :param limit: Most records to return, from 1 to MAX_PAGE_SIZE.
        :return: A page of matching records.
        :raises ProviderUnsupported: If lookup, or this namespace, is not supported.
        :raises ProviderCursorError: If the cursor belongs to another request.
        """
        ...

    def search(
        self, query: str, *, cursor: ProviderCursor | None = None, limit: int = 100
    ) -> ProviderPage[SourceRecord]:
        """
        Search with source-defined semantics and explicit completeness.

        Example:
            >>> provider.search("Pride and Prejudice", limit=20)  # doctest: +SKIP


        :param query: Search text, interpreted as the source documents.
        :param cursor: Continuation from a previous page of the same search, or None.
        :param limit: Most records to return, from 1 to MAX_PAGE_SIZE.
        :return: A page of matching records.
        :raises ProviderUnsupported: If search is not supported.
        :raises ProviderCursorError: If the cursor belongs to another request.
        """
        ...

    def enumerate_records(
        self, *, cursor: ProviderCursor | None = None, limit: int = 100
    ) -> ProviderPage[SourceRecord]:
        """
        Traverse source records within a snapshot, preserving identity.

        Example:
            >>> first = provider.enumerate_records(limit=500)  # doctest: +SKIP
            >>> second = provider.enumerate_records(cursor=first.next_cursor)  # doctest: +SKIP


        :param cursor: Continuation from a previous page, or None for the first.
        :param limit: Most records to return, from 1 to MAX_PAGE_SIZE.
        :return: A page of records.
        :raises ProviderUnsupported: If enumeration is not supported.
        :raises ProviderCursorError: If the cursor belongs to another snapshot.
        """
        ...

    def assets(
        self,
        ref: ProviderRecordRef,
        *,
        cursor: ProviderCursor | None = None,
        limit: int = 100,
    ) -> ProviderPage[ExternalAssetDescriptor]:
        """
        Advertise assets for one record; never download or verify their bytes.

        Example:
            >>> provider.assets(ProviderRecordRef("gutenberg", "ebook", "1342"))  # doctest: +SKIP


        :param ref: Reference to a record of this provider.
        :param cursor: Continuation from a previous page for the same record, or None.
        :param limit: Most descriptors to return, from 1 to MAX_PAGE_SIZE.
        :return: A page of asset descriptors.
        :raises ProviderUnsupported: If asset advertisements are not supported.
        :raises ProviderRecordNotFound: If the record is unknown.
        """
        ...


@runtime_checkable
class ProviderBrowseAPI(Protocol):
    """
    Optional hierarchical navigation; a missing reference selects the root.

    Advertised by ``ProviderCapabilities.browse``.

    Example:
        >>> root = provider.browse()  # doctest: +SKIP
        >>> children = provider.browse(root.items[0].ref)  # doctest: +SKIP
    """

    def browse(
        self,
        ref: ProviderRecordRef | None = None,
        *,
        cursor: ProviderCursor | None = None,
        limit: int = 100,
    ) -> ProviderPage[SourceRecord]:
        """
        Return bounded child records without recursively crawling a source.

        Example:
            >>> page = provider.browse(limit=50)  # doctest: +SKIP


        :param ref: Record whose children to list, or None for the root.
        :param cursor: Continuation from a previous page of the same node, or None.
        :param limit: Most records to return, from 1 to MAX_PAGE_SIZE.
        :return: A page of child records.
        :raises ProviderCursorError: If the cursor belongs to another request.
        """
        ...
