# Contracts adapted from calibre customize/__init__.py via LiuXin-alpha.
# Copyright Kovid Goyal and calibre contributors. GPL-3.0-only.

"""Experimental inherited file/metadata hooks; new integrations should prefer api.formats."""

__stability__ = "experimental"

from dataclasses import dataclass
from pathlib import Path
from typing import BinaryIO, Protocol

from LiuXin_alpha_plugins.api.execution import InvocationContext


class FileTypePlugin[DatabaseT](Protocol):
    """
    run returns the original or replacement path; postimport borrows the database.

    The host decides hook ordering and temporary-path cleanup. A returned path
    must remain readable until the host has consumed it.

    Example:
        Run ``python -m liuxin_api_example.contract_walkthrough file-type-hooks``
        for a standalone demonstration; see docs/contracts/file_hooks.md.
    """

    def run(self, path_to_ebook: str) -> str:
        """
        Process path_to_ebook and return the original or a replacement path.

        Keep the returned file readable until the host consumes it. The declaration
        selects scheduling; the host owns ordering, temporary cleanup and failures.


        :param path_to_ebook: Caller-owned input path to process within the host's
            workspace.
        :return: Original input path or a replacement path under the host's lifetime
            policy.
        """
        ...

    def postimport(self, book_id: int, book_format: str, db: DatabaseT) -> None:
        """
        Handle the completed import of book_id/book_format using borrowed db.

        This notification does not grant database ownership or specify rollback of
        an already completed import; propagate failures under the host's policy.


        :param book_id: Database book identity of the completed import.
        :param book_format: Format selector for the completed import.
        :param db: Borrowed database used by the owning import host.
        :return: ``None``.
        """
        ...


class MetadataReader[MetadataT](Protocol):
    """
    Borrow streams without closing them; path-based calls own their opened handles.

    Example:
        Run ``python -m liuxin_api_example.contract_walkthrough legacy-metadata-readers``
        for a standalone demonstration; see docs/contracts/file_hooks.md.
    """

    def get_metadata(self, stream: BinaryIO, ftype: str) -> MetadataT:
        """
        Read MetadataT from the borrowed binary stream for ftype.

        Do not close the stream. Document seeking/position requirements and report
        unsupported formats or malformed input according to the implementation.


        :param stream: Borrowed binary stream; preserve the caller's ownership.
        :param ftype: Input format selector supplied by the metadata host.
        :return: Metadata object read from the borrowed stream.
        """
        ...

    def get_metadata_inplace(self, file_path: Path | str, ftype: str) -> MetadataT:
        """
        Read MetadataT from file_path for ftype, owning any handles opened internally.

        Despite the legacy name, a reader should not rewrite the input file. Close
        opened handles even if parsing fails.


        :param file_path: Caller-owned file path; the implementation owns handles it
            opens.
        :param ftype: Input format selector supplied by the metadata host.
        :return: Metadata object read from the caller-owned file.
        """
        ...


class MetadataWriter[MetadataT](Protocol):
    """
    In-place writes are non-transactional; the caller must arrange backups.

    Example:
        Run ``python -m liuxin_api_example.contract_walkthrough legacy-metadata-writers``
        for a standalone demonstration; see docs/contracts/file_hooks.md.
    """

    def set_metadata(self, stream: BinaryIO, mi: MetadataT, type: str) -> None:
        """
        Write mi to the borrowed binary stream using format type.

        Do not close the stream. The caller must supply required seek/write support
        and arrange backups; partial writes are not guaranteed to roll back.


        :param stream: Borrowed binary stream; preserve the caller's ownership.
        :param mi: Borrowed metadata object whose fields are to be written.
        :param type: Output format selector supplied by the metadata host.
        :return: ``None``.
        """
        ...

    def set_metadata_inplace(
        self, file_path: str | Path, mi: MetadataT, type: str
    ) -> None:
        """
        Update metadata mi in file_path using format type.

        Own and close opened handles. Report unsupported formats before modifying
        input where possible; the host owns backups and atomic replacement policy.


        :param file_path: Caller-owned file path; the implementation owns handles it
            opens.
        :param mi: Borrowed metadata object whose fields are to be written.
        :param type: Output format selector supplied by the metadata host.
        :return: ``None``.
        """
        ...


class LXMetadataReader[MetadataT](Protocol):
    """
    Retained LiuXin reader variant; the concrete metadata model remains external.

    Example:
        Run ``python -m liuxin_api_example.contract_walkthrough legacy-metadata-readers``
        for a standalone demonstration; see docs/contracts/file_hooks.md.
    """

    @staticmethod
    def standardize_type(file_type: str) -> str:
        """
        Normalize file_type for the legacy LiuXin reader.

        The retained host uses uppercase format names. This does not validate that
        the format is supported or inspect a file's contents.


        :param file_type: Legacy file-type selector to normalize or interpret.
        :return: Normalized legacy file-type selector.
        """
        ...

    def get_metadata(self, stream: BinaryIO | str | Path, file_type: str) -> MetadataT:
        """
        Read MetadataT from a binary stream or a path using file_type.

        Borrow caller-supplied streams; own handles opened for paths. Specialize
        MetadataT with the real metadata model and any documented missing-result type.


        :param stream: Borrowed binary stream or caller-owned path; own only handles
            opened here.
        :param file_type: Legacy file-type selector to normalize or interpret.
        :return: Metadata object read from the supplied stream or path.
        """
        ...


class MetadataTransform[MetadataT](Protocol):
    """
    Public synthesis entry point; the legacy private transform hook is host-owned.

    Example:
        Run ``python -m liuxin_api_example.contract_walkthrough metadata-synthesis``
        for a standalone demonstration; see docs/contracts/file_hooks.md.
    """

    def transform_metadata(self, first: MetadataT, /, *rest: MetadataT) -> MetadataT:
        """
        Combine first and any rest metadata objects into one MetadataT.

        first is positional-only. Implementations must document precedence and
        mutation; the SDK does not deep-copy inputs or dispatch target-class handlers.


        :param first: Initial metadata object to combine under the host's merge policy.
        :param rest: Additional metadata objects to merge in the supplied order.
        :return: Combined metadata object under the owning host's merge policy.
        """
        ...


@dataclass(frozen=True, slots=True)
class FileHookDeclaration:
    """
    Proposed immutable scheduling data; the host validates and binds these flags.

    Setting flags alone does not install or schedule a hook.

    Example:
        Run ``python -m liuxin_api_example.contract_walkthrough file-type-hooks``
        for a standalone demonstration; see docs/contracts/file_hooks.md.


    :ivar file_types: Eligible format selectors for this hook.
    :ivar on_import: Whether to request the import phase; defaults to false.
    :ivar on_postimport: Whether to request the completed-import phase; defaults to
        false.
    :ivar on_preprocess: Whether to request preprocessing; defaults to false.
    :ivar on_postprocess: Whether to request postprocessing; defaults to false.
    """

    file_types: frozenset[str]
    on_import: bool = False
    on_postimport: bool = False
    on_preprocess: bool = False
    on_postprocess: bool = False


@dataclass(frozen=True, slots=True)
class FileProcessResult:
    """
    Result consumed before the host retires the workspace.
    The result conveys no ownership of caller input files.


    :ivar path: Original input or a replacement inside the borrowed workspace.
    :ivar replaced: True exactly when the result identifies a replacement file.
    """

    path: Path
    replaced: bool


class FileProcessor(Protocol):
    """
    Context-aware native file hook. Scheduling remains in FileHookDeclaration.
    """

    def process(self, source: Path, context: InvocationContext) -> FileProcessResult:
        """
        Process a borrowed input without overwriting it.
        Create replacements in the workspace and leave them readable for the host.
        On failure, propagate the error; never claim that the import completed.


        :param source: Caller-owned input file.
        :param context: Borrowed invocation services.
        :return: Original or replacement path and replacement indicator.
        """
        ...
