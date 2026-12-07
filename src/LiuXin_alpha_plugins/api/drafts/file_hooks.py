# Contracts adapted from calibre customize/__init__.py via LiuXin-alpha.
# Copyright Kovid Goyal and calibre contributors. GPL-3.0-only.

"""Draft inherited file/metadata hooks; new integrations should prefer api.formats."""

from dataclasses import dataclass
from pathlib import Path
from typing import BinaryIO, Protocol


class FileTypePlugin[DatabaseT](Protocol):
    """run returns the original or replacement path; postimport borrows the database.

    The host decides hook ordering and temporary-path cleanup. A returned path
    must remain readable until the host has consumed it.
    """

    def run(self, path_to_ebook: str) -> str: ...
    def postimport(self, book_id: int, book_format: str, db: DatabaseT) -> None: ...


class MetadataReader[MetadataT](Protocol):
    """Borrow streams without closing them; path-based calls own their opened handles."""

    def get_metadata(self, stream: BinaryIO, ftype: str) -> MetadataT: ...
    def get_metadata_inplace(self, file_path: Path | str, ftype: str) -> MetadataT: ...


class MetadataWriter[MetadataT](Protocol):
    """In-place writes are non-transactional; the caller must arrange backups."""

    def set_metadata(self, stream: BinaryIO, mi: MetadataT, type: str) -> None: ...
    def set_metadata_inplace(
        self, file_path: str | Path, mi: MetadataT, type: str
    ) -> None: ...


class LXMetadataReader[MetadataT](Protocol):
    """Retained LiuXin reader variant; the concrete metadata model remains external."""

    @staticmethod
    def standardize_type(file_type: str) -> str: ...
    def get_metadata(
        self, stream: BinaryIO | str | Path, file_type: str
    ) -> MetadataT: ...


class MetadataTransform[MetadataT](Protocol):
    """Public synthesis entry point; the legacy private transform hook is host-owned."""

    def transform_metadata(
        self, first: MetadataT, /, *rest: MetadataT
    ) -> MetadataT: ...


@dataclass(frozen=True, slots=True)
class FileHookDeclaration:
    """Proposed immutable scheduling data; the host validates and binds these flags."""

    file_types: frozenset[str]
    on_import: bool = False
    on_postimport: bool = False
    on_preprocess: bool = False
    on_postprocess: bool = False
