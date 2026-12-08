"""Draft builtin-selector hooks; no general registration mechanism currently exists."""

from collections.abc import Iterable, Sequence
from typing import Protocol


class CreatorStandardizer(Protocol):
    """Declare a creator-name policy selected by an owning application.

    The current application selector returns a fixed builtin; structural conformance
    does not create a new selection mechanism.

    Example:
        Run ``python -m liuxin_api_example.draft_walkthrough standardization-selectors``
        for a standalone demonstration; see docs/drafts/standardization.md.
    """

    @classmethod
    def standardize_creator(cls, creator_string: str) -> str:
        """Return the normalized form of creator_string under the selected policy.

        Name ordering, punctuation and Unicode handling must be documented by the
        implementation; the draft does not replace the host's fixed builtin selector.
        """
        ...


class TitleFingerprint(Protocol):
    """Declare heuristic title/author comparison keys, not content hashes.

    Example:
        Run ``python -m liuxin_api_example.draft_walkthrough standardization-selectors``
        for a standalone demonstration; see docs/drafts/standardization.md.
    """

    @classmethod
    def make_phash(cls, title: str, authors: Iterable[str]) -> str:
        """Return a comparison fingerprint from title and authors.

        This is a metadata matching aid, not a cryptographic identity or proof of
        duplicate content; collisions must be handled by the caller.
        """
        ...

    @classmethod
    def make_cand_phashes(cls, title: str, authors: Iterable[str]) -> set[str]:
        """Return candidate comparison fingerprints for alternate title/author forms.

        Bound expensive permutations in the implementation. A candidate match is
        not sufficient authorization to merge or delete catalogue records.
        """
        ...


class NameGenerator[RowT, MetadataRowT](Protocol):
    """Names are candidates, not reserved paths or collision/safety guarantees.

    The storage host owns normalization, permitted characters, uniqueness and
    atomic creation. Book/creator folder names return (name, tag) pairs;
    check_against_restrictions is a boolean predicate. Row types remain generic rather than importing a database.

    RowT represents catalogue rows and MetadataRowT represents assembled metadata.
    All returned strings remain candidates until the storage host accepts them.

    Example:
        Run ``python -m liuxin_api_example.draft_walkthrough standardization-selectors``
        for a standalone demonstration; see docs/drafts/standardization.md.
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
        """Return a candidate filename from title, creator_rows and extension.

        Optional series/series_index and identity/priority/tag fields follow host
        naming policy. forbidden_names lists candidates to avoid; the result is not
        a reservation and must still pass storage collision and path checks.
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
        """Return a candidate filename using meta_row and extension.

        Optional folder/file identity, priority and tag values affect host naming
        policy only. No file is created or reserved.
        """
        ...

    def make_book_folder_name_from_row(self, title_row: RowT) -> str:
        """Return the untagged book-folder candidate derived from title_row."""
        ...

    def make_book_folder_name(
        self, meta_row: MetadataRowT, folder_id: int
    ) -> tuple[str, str]:
        """Return (folder_name, identity_tag) from meta_row and folder_id.

        The pair must be combined by the caller's naming policy, not mistaken for
        a single path or an already-created folder.
        """
        ...

    def make_series_folder_name(self, series_row: RowT) -> str:
        """Return a series-folder candidate from series_row without creating it."""
        ...

    def make_creators_folder_name(
        self, creator_list: Sequence[RowT], folder_id: int
    ) -> tuple[str, str]:
        """Return (folder_name, identity_tag) for creator_list and folder_id.

        Implementations must document empty-list and row-mutation behavior; callers
        still own path validation and creation.
        """
        ...

    def check_against_restrictions(self, candidate_string: str) -> bool:
        """Return whether candidate_string satisfies the configured naming policy.

        This boolean check does not reserve a name or establish filesystem safety.
        """
        ...

    def update_file_name_folder(
        self, file_name: str, old_folder_id: int, new_folder_id: int
    ) -> str:
        """Return file_name with its encoded folder identity changed to new_folder_id.

        old_folder_id identifies the tag to replace. This changes text only; it does
        not move a file or update catalogue rows.
        """
        ...

    def make_book_cover_name(
        self, book_row: RowT, cover_id: int, extension: str
    ) -> str:
        """Return a cover filename candidate from book_row, cover_id and extension."""
        ...

    def make_book_cover_name_meta(
        self, book_meta_row: MetadataRowT, cover_id: int, extension: str
    ) -> str:
        """Return a cover filename candidate from book_meta_row, cover_id and extension."""
        ...

    def make_series_image_name(
        self, series_row: RowT, cover_id: int, extension: str
    ) -> str:
        """Return an image filename candidate for series_row and cover_id."""
        ...

    def make_creator_image_name(
        self, creator_row: RowT, cover_id: int, extension: str
    ) -> str:
        """Return an image filename candidate for creator_row and cover_id."""
        ...

    def make_generic_image_name(self, cover_row: RowT) -> str:
        """Return an image filename candidate from cover_row under host naming rules."""
        ...
