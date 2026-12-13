"""Experimental builtin-selector hooks; no general registration mechanism currently exists."""

__stability__ = "experimental"

from collections.abc import Iterable, Sequence
from typing import Protocol


class CreatorStandardizer(Protocol):
    """
    Declare a creator-name policy selected by an owning application.

    The current application selector returns a fixed builtin; structural conformance
    does not create a new selection mechanism.

    Example:
        Run ``python -m liuxin_api_example.contract_walkthrough standardization-selectors``
        for a standalone demonstration; see docs/contracts/standardization.md.
    """

    @classmethod
    def standardize_creator(cls, creator_string: str) -> str:
        """
        Return the normalized form of creator_string under the selected policy.

        Name ordering, punctuation and Unicode handling must be documented by the
        implementation; the experimental does not replace the host's fixed builtin selector.


        :param creator_string: Original creator name to normalize under the selected
            policy.
        :return: The normalized form of creator_string under the selected policy.
        """
        ...


class TitleFingerprint(Protocol):
    """
    Declare heuristic title/author comparison keys, not content hashes.

    Example:
        Run ``python -m liuxin_api_example.contract_walkthrough standardization-selectors``
        for a standalone demonstration; see docs/contracts/standardization.md.
    """

    @classmethod
    def make_phash(cls, title: str, authors: Iterable[str]) -> str:
        """
        Return a comparison fingerprint from title and authors.

        This is a metadata matching aid, not a cryptographic identity or proof of
        duplicate content; collisions must be handled by the caller.


        :param title: Title text from which a comparison key or candidate name is
            derived.
        :param authors: Author names used to form metadata comparison candidates.
        :return: A comparison fingerprint from title and authors.
        """
        ...

    @classmethod
    def make_cand_phashes(cls, title: str, authors: Iterable[str]) -> set[str]:
        """
        Return candidate comparison fingerprints for alternate title/author forms.

        Bound expensive permutations in the implementation. A candidate match is
        not sufficient authorization to merge or delete catalogue records.


        :param title: Title text from which a comparison key or candidate name is
            derived.
        :param authors: Author names used to form metadata comparison candidates.
        :return: Candidate comparison fingerprints for alternate title/author forms.
        """
        ...


class NameGenerator[RowT, MetadataRowT](Protocol):
    """
    Names are candidates, not reserved paths or collision/safety guarantees.

    The storage host owns normalization, permitted characters, uniqueness and
    atomic creation. Book/creator folder names return (name, tag) pairs;
    check_against_restrictions is a boolean predicate. Row types remain generic rather than importing a database.

    RowT represents catalogue rows and MetadataRowT represents assembled metadata.
    All returned strings remain candidates until the storage host accepts them.

    Example:
        Run ``python -m liuxin_api_example.contract_walkthrough standardization-selectors``
        for a standalone demonstration; see docs/contracts/standardization.md.
    """

    def make_file_name(
        self,
        title: str,
        creator_rows: Sequence[RowT],
        extension: str,
        series: str | None = None,
        series_index: float | None = None,
        book_id: int | None = None,
        folder_id: int | None = None,
        file_id: int | None = None,
        file_priority: int | None = None,
        tag: str | None = None,
        forbidden_names: Iterable[str] | None = None,
    ) -> str:
        """
        Return a candidate filename from title, creator_rows and extension.

        Optional series/series_index and identity/priority/tag fields follow host
        naming policy. forbidden_names lists candidates to avoid; the result is not
        a reservation and must still pass storage collision and path checks.


        :param title: Title text from which a comparison key or candidate name is
            derived.
        :param creator_rows: Borrowed creator rows in the intended naming order.
        :param extension: File extension supplied according to the host's naming
            convention.
        :param series: Optional series name used by the host's naming policy.
        :param series_index: Optional position within the named series.
        :param book_id: Optional book identity used by the host's naming policy.
        :param folder_id: Folder identity to encode according to host naming rules.
        :param file_id: Optional file identity used by the host's naming policy.
        :param file_priority: Optional host-specific file priority used in naming.
        :param tag: Optional identity tag interpreted by the host's naming policy.
        :param forbidden_names: Names to avoid, or ``None`` for no supplied exclusion
            list.
        :return: A candidate filename from title, creator_rows and extension.
        """
        ...

    def make_file_name_meta(
        self,
        meta_row: MetadataRowT,
        extension: str,
        folder_id: int | None = None,
        file_id: int | None = None,
        file_priority: int | None = None,
        tag: str | None = None,
    ) -> str:
        """
        Return a candidate filename using meta_row and extension.

        Optional folder/file identity, priority and tag values affect host naming
        policy only. No file is created or reserved.


        :param meta_row: Borrowed assembled metadata containing the naming inputs.
        :param extension: File extension supplied according to the host's naming
            convention.
        :param folder_id: Folder identity to encode according to host naming rules.
        :param file_id: Optional file identity used by the host's naming policy.
        :param file_priority: Optional host-specific file priority used in naming.
        :param tag: Optional identity tag interpreted by the host's naming policy.
        :return: A candidate filename using meta_row and extension.
        """
        ...

    def make_book_folder_name_from_row(self, title_row: RowT) -> str:
        """
        Return the untagged book-folder candidate derived from title_row.


        :param title_row: Borrowed title row containing book-folder naming inputs.
        :return: The untagged book-folder candidate derived from title_row.
        """
        ...

    def make_book_folder_name(
        self, meta_row: MetadataRowT, folder_id: int
    ) -> tuple[str, str]:
        """
        Return (folder_name, identity_tag) from meta_row and folder_id.

        The pair must be combined by the caller's naming policy, not mistaken for
        a single path or an already-created folder.


        :param meta_row: Borrowed assembled metadata containing the naming inputs.
        :param folder_id: Folder identity to encode according to host naming rules.
        :return: (folder_name, identity_tag) from meta_row and folder_id.
        """
        ...

    def make_series_folder_name(self, series_row: RowT) -> str:
        """
        Return a series-folder candidate from series_row without creating it.


        :param series_row: Borrowed series row containing the naming inputs.
        :return: A series-folder candidate from series_row without creating it.
        """
        ...

    def make_creators_folder_name(
        self, creator_list: Sequence[RowT], folder_id: int
    ) -> tuple[str, str]:
        """
        Return (folder_name, identity_tag) for creator_list and folder_id.

        Implementations must document empty-list and row-mutation behavior; callers
        still own path validation and creation.


        :param creator_list: Borrowed creator rows in the intended naming order.
        :param folder_id: Folder identity to encode according to host naming rules.
        :return: (folder_name, identity_tag) for creator_list and folder_id.
        """
        ...

    def check_against_restrictions(self, candidate_string: str) -> bool:
        """
        Return whether candidate_string satisfies the configured naming policy.

        This boolean check does not reserve a name or establish filesystem safety.


        :param candidate_string: Candidate name to check without reserving a filesystem
            path.
        :return: Whether candidate_string satisfies the configured naming policy.
        """
        ...

    def update_file_name_folder(
        self, file_name: str, old_folder_id: int, new_folder_id: int
    ) -> str:
        """
        Return file_name with its encoded folder identity changed to new_folder_id.

        old_folder_id identifies the tag to replace. This changes text only; it does
        not move a file or update catalogue rows.


        :param file_name: Existing filename text containing the folder identity tag.
        :param old_folder_id: Existing folder identity whose tag must be replaced.
        :param new_folder_id: Replacement folder identity to encode in the filename.
        :return: File_name with its encoded folder identity changed to new_folder_id.
        """
        ...

    def make_book_cover_name(
        self, book_row: RowT, cover_id: int, extension: str
    ) -> str:
        """
        Return a cover filename candidate from book_row, cover_id and extension.


        :param book_row: Borrowed book row used to name its cover.
        :param cover_id: Image identity to encode according to host naming rules.
        :param extension: File extension supplied according to the host's naming
            convention.
        :return: A cover filename candidate from book_row, cover_id and extension.
        """
        ...

    def make_book_cover_name_meta(
        self, book_meta_row: MetadataRowT, cover_id: int, extension: str
    ) -> str:
        """
        Return a cover filename candidate from book_meta_row, cover_id and extension.


        :param book_meta_row: Borrowed assembled book metadata used to name its cover.
        :param cover_id: Image identity to encode according to host naming rules.
        :param extension: File extension supplied according to the host's naming
            convention.
        :return: A cover filename candidate from book_meta_row, cover_id and extension.
        """
        ...

    def make_series_image_name(
        self, series_row: RowT, cover_id: int, extension: str
    ) -> str:
        """
        Return an image filename candidate for series_row and cover_id.


        :param series_row: Borrowed series row containing the naming inputs.
        :param cover_id: Image identity to encode according to host naming rules.
        :param extension: File extension supplied according to the host's naming
            convention.
        :return: An image filename candidate for series_row and cover_id.
        """
        ...

    def make_creator_image_name(
        self, creator_row: RowT, cover_id: int, extension: str
    ) -> str:
        """
        Return an image filename candidate for creator_row and cover_id.


        :param creator_row: Borrowed creator row used to name its image.
        :param cover_id: Image identity to encode according to host naming rules.
        :param extension: File extension supplied according to the host's naming
            convention.
        :return: An image filename candidate for creator_row and cover_id.
        """
        ...

    def make_generic_image_name(self, cover_row: RowT) -> str:
        """
        Return an image filename candidate from cover_row under host naming rules.


        :param cover_row: Borrowed image row containing naming inputs.
        :return: An image filename candidate from cover_row under host naming rules.
        """
        ...
