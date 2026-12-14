"""
Default behaviour for metadata providers, and the metadata freezing helpers.
"""

from __future__ import annotations

__stability__ = "stable"

from typing import Self

from LiuXin_alpha_plugins.api.formats.metadata import (
    CalibreMetadataReader,
    CalibreMetadataWriter,
    CoverExtractor,
    WEMIMetadataReader,
    WEMIMetadataWriter,
)
from LiuXin_alpha_plugins.api.formats.metadata import (
    _frozen_fields as frozen_fields,
)
from LiuXin_alpha_plugins.api.formats.metadata import (
    _frozen_json as frozen_json,
)
from LiuXin_alpha_plugins.api.formats.metadata import (
    _thawed_json as thawed_json,
)
from LiuXin_alpha_plugins.formats.base import ProviderBase, declared_formats


class CalibreMetadataReaderBase(CalibreMetadataReader, ProviderBase):
    """
    Implement ``CalibreMetadataReader``'s declaration checks; subclasses implement the conversion.
    """

    @classmethod
    def validate_declaration(cls: type[Self]) -> None:
        """
        Check the shared record and the formats this reader reads.

        Example:
            >>> from LiuXin_alpha_plugins.api.formats.base import (
            ...     ProviderDefinitionError,
            ... )
            >>> class Bad(CalibreMetadataReaderBase):
            ...     provider_id = "bad.example"
            ...     version = "1"
            ...     licence = "GPL-3.0-only"
            >>> try:
            ...     Bad.validate_declaration()
            ... except ProviderDefinitionError as error:
            ...     print(error)
            Bad.calibre_read_formats must be set


        :return: None when the declaration is well formed.
        :raises ProviderDefinitionError: If an attribute is missing or malformed.
        """
        super().validate_declaration()
        declared_formats(cls, "calibre_read_formats")


class WEMIMetadataReaderBase(WEMIMetadataReader, ProviderBase):
    """
    Implement ``WEMIMetadataReader``'s declaration checks; subclasses implement the conversion.
    """

    @classmethod
    def validate_declaration(cls: type[Self]) -> None:
        """
        Check the shared record and the formats this reader reads.

        Example:
            >>> from LiuXin_alpha_plugins.api.formats.base import (
            ...     ProviderDefinitionError,
            ... )
            >>> class Bad(WEMIMetadataReaderBase):
            ...     provider_id = "bad.example"
            ...     version = "1"
            ...     licence = "GPL-3.0-only"
            ...     wemi_read_formats = frozenset({".OPF"})
            >>> try:
            ...     Bad.validate_declaration()
            ... except ProviderDefinitionError as error:
            ...     print(error)
            Bad.wemi_read_formats must hold lower-case format names with no leading dot, got '.OPF'


        :return: None when the declaration is well formed.
        :raises ProviderDefinitionError: If an attribute is missing or malformed.
        """
        super().validate_declaration()
        declared_formats(cls, "wemi_read_formats")


class CalibreMetadataWriterBase(CalibreMetadataWriter, ProviderBase):
    """
    Implement ``CalibreMetadataWriter``'s declaration checks; subclasses implement the conversion.
    """

    @classmethod
    def validate_declaration(cls: type[Self]) -> None:
        """
        Check the shared record and the formats this writer writes.

        Example:
            >>> from LiuXin_alpha_plugins.api.formats.base import (
            ...     ProviderDefinitionError,
            ... )
            >>> class Bad(CalibreMetadataWriterBase):
            ...     provider_id = "bad.example"
            ...     version = "1"
            ...     licence = "GPL-3.0-only"
            ...     calibre_write_formats = frozenset({".EPUB"})
            >>> try:
            ...     Bad.validate_declaration()
            ... except ProviderDefinitionError as error:
            ...     print(error)
            Bad.calibre_write_formats must hold lower-case format names with no leading dot, got '.EPUB'


        :return: None when the declaration is well formed.
        :raises ProviderDefinitionError: If an attribute is missing or malformed.
        """
        super().validate_declaration()
        declared_formats(cls, "calibre_write_formats")


class WEMIMetadataWriterBase(WEMIMetadataWriter, ProviderBase):
    """
    Implement ``WEMIMetadataWriter``'s declaration checks; subclasses implement the conversion.
    """

    @classmethod
    def validate_declaration(cls: type[Self]) -> None:
        """
        Check the shared record and the formats this writer writes.

        Example:
            >>> from LiuXin_alpha_plugins.api.formats.base import (
            ...     ProviderDefinitionError,
            ... )
            >>> class Bad(WEMIMetadataWriterBase):
            ...     provider_id = "bad.example"
            ...     version = "1"
            ...     licence = "GPL-3.0-only"
            >>> try:
            ...     Bad.validate_declaration()
            ... except ProviderDefinitionError as error:
            ...     print(error)
            Bad.wemi_write_formats must be set


        :return: None when the declaration is well formed.
        :raises ProviderDefinitionError: If an attribute is missing or malformed.
        """
        super().validate_declaration()
        declared_formats(cls, "wemi_write_formats")


class CoverExtractorBase(CoverExtractor, ProviderBase):
    """
    Implement ``CoverExtractor``'s declaration checks; subclasses implement the conversion.
    """

    @classmethod
    def validate_declaration(cls: type[Self]) -> None:
        """
        Check the shared record and the formats this extractor reads.

        Example:
            >>> class Bad(CoverExtractorBase):
            ...     provider_id = "bad.example"
            ...     version = "1"
            ...     licence = "GPL-3.0-only"
            ...     cover_source_formats = frozenset()
            >>> from LiuXin_alpha_plugins.api.formats.base import (
            ...     ProviderDefinitionError,
            ... )
            >>> try:
            ...     Bad.validate_declaration()
            ... except ProviderDefinitionError as error:
            ...     print(error)
            Bad.cover_source_formats must be a non-empty frozenset of format names, got frozenset()


        :return: None when the declaration is well formed.
        :raises ProviderDefinitionError: If an attribute is missing or malformed.
        """
        super().validate_declaration()
        declared_formats(cls, "cover_source_formats")


__all__ = [
    "CalibreMetadataReaderBase",
    "CalibreMetadataWriterBase",
    "CoverExtractorBase",
    "WEMIMetadataReaderBase",
    "WEMIMetadataWriterBase",
    "frozen_fields",
    "frozen_json",
    "thawed_json",
]
