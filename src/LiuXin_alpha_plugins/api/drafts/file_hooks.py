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

    Example:
        Run ``python -m liuxin_api_example.draft_walkthrough file-type-hooks``
        for a standalone demonstration; see docs/drafts/file_hooks.md.
    """

    def run(self, path_to_ebook: str) -> str:
        """Process path_to_ebook and return the original or a replacement path.

        Keep the returned file readable until the host consumes it. The declaration
        selects scheduling; the host owns ordering, temporary cleanup and failures.
        """
        ...

    def postimport(self, book_id: int, book_format: str, db: DatabaseT) -> None:
        """Handle the completed import of book_id/book_format using borrowed db.

        This notification does not grant database ownership or specify rollback of
        an already completed import; propagate failures under the host's policy.
        """
        ...


class MetadataReader[MetadataT](Protocol):
    """Borrow streams without closing them; path-based calls own their opened handles.

    Example:
        Run ``python -m liuxin_api_example.draft_walkthrough legacy-metadata-readers``
        for a standalone demonstration; see docs/drafts/file_hooks.md.
    """

    def get_metadata(self, stream: BinaryIO, ftype: str) -> MetadataT:
        """Read MetadataT from the borrowed binary stream for ftype.

        Do not close the stream. Document seeking/position requirements and report
        unsupported formats or malformed input according to the implementation.
        """
        ...

    def get_metadata_inplace(self, file_path: Path | str, ftype: str) -> MetadataT:
        """Read MetadataT from file_path for ftype, owning any handles opened internally.

        Despite the legacy name, a reader should not rewrite the input file. Close
        opened handles even if parsing fails.
        """
        ...


class MetadataWriter[MetadataT](Protocol):
    """In-place writes are non-transactional; the caller must arrange backups.

    Example:
        Run ``python -m liuxin_api_example.draft_walkthrough legacy-metadata-writers``
        for a standalone demonstration; see docs/drafts/file_hooks.md.
    """

    def set_metadata(self, stream: BinaryIO, mi: MetadataT, type: str) -> None:
        """Write mi to the borrowed binary stream using format type.

        Do not close the stream. The caller must supply required seek/write support
        and arrange backups; partial writes are not guaranteed to roll back.
        """
        ...

    def set_metadata_inplace(
        self, file_path: str | Path, mi: MetadataT, type: str
    ) -> None:
        """Update metadata mi in file_path using format type.

        Own and close opened handles. Report unsupported formats before modifying
        input where possible; the host owns backups and atomic replacement policy.
        """
        ...


class LXMetadataReader[MetadataT](Protocol):
    """Retained LiuXin reader variant; the concrete metadata model remains external.

    Example:
        Run ``python -m liuxin_api_example.draft_walkthrough legacy-metadata-readers``
        for a standalone demonstration; see docs/drafts/file_hooks.md.
    """

    @staticmethod
    def standardize_type(file_type: str) -> str:
        """Normalize file_type for the legacy LiuXin reader.

        The retained host uses uppercase format names. This does not validate that
        the format is supported or inspect a file's contents.
        """
        ...

    def get_metadata(self, stream: BinaryIO | str | Path, file_type: str) -> MetadataT:
        """Read MetadataT from a binary stream or a path using file_type.

        Borrow caller-supplied streams; own handles opened for paths. Specialize
        MetadataT with the real metadata model and any documented missing-result type.
        """
        ...


class MetadataTransform[MetadataT](Protocol):
    """Public synthesis entry point; the legacy private transform hook is host-owned.

    Example:
        Run ``python -m liuxin_api_example.draft_walkthrough metadata-synthesis``
        for a standalone demonstration; see docs/drafts/file_hooks.md.
    """

    def transform_metadata(self, first: MetadataT, /, *rest: MetadataT) -> MetadataT:
        """Combine first and any rest metadata objects into one MetadataT.

        first is positional-only. Implementations must document precedence and
        mutation; the SDK does not deep-copy inputs or dispatch target-class handlers.
        """
        ...


@dataclass(frozen=True, slots=True)
class FileHookDeclaration:
    """Proposed immutable scheduling data; the host validates and binds these flags.

    Attributes:
        file_types selects eligible formats. on_import/on_postimport and
        on_preprocess/on_postprocess select host phases; all default to False.
        Setting flags alone does not install or schedule a hook.

    Example:
        Run ``python -m liuxin_api_example.draft_walkthrough file-type-hooks``
        for a standalone demonstration; see docs/drafts/file_hooks.md.
    """

    file_types: frozenset[str]
    on_import: bool = False
    on_postimport: bool = False
    on_preprocess: bool = False
    on_postprocess: bool = False
