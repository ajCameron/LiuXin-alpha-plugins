"""Draft builtin-selector hooks; no general registration mechanism currently exists."""

from collections.abc import Iterable, Sequence
from typing import Protocol


class CreatorStandardizer(Protocol):
    @classmethod
    def standardize_creator(cls, creator_string: str) -> str: ...


class TitleFingerprint(Protocol):
    @classmethod
    def make_phash(cls, title: str, authors: Iterable[str]) -> str: ...
    @classmethod
    def make_cand_phashes(cls, title: str, authors: Iterable[str]) -> set[str]: ...


class NameGenerator[RowT, MetadataRowT](Protocol):
    """Names are candidates, not reserved paths or collision/safety guarantees.

    The storage host owns normalization, permitted characters, uniqueness and
    atomic creation. Book/creator folder names return (name, tag) pairs;
    check_against_restrictions is a boolean predicate. Row types remain generic rather than importing a database.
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
    ) -> str: ...
    def make_file_name_meta(
        self,
        meta_row: MetadataRowT,
        extension: str,
        folder_id: int | None = None,
        file_id: int | None = None,
        file_priority: int | None = None,
        tag: str | None = None,
    ) -> str: ...
    def make_book_folder_name_from_row(self, title_row: RowT) -> str: ...
    def make_book_folder_name(
        self, meta_row: MetadataRowT, folder_id: int
    ) -> tuple[str, str]: ...
    def make_series_folder_name(self, series_row: RowT) -> str: ...
    def make_creators_folder_name(
        self, creator_list: Sequence[RowT], folder_id: int
    ) -> tuple[str, str]: ...
    def check_against_restrictions(self, candidate_string: str) -> bool: ...
    def update_file_name_folder(
        self, file_name: str, old_folder_id: int, new_folder_id: int
    ) -> str: ...
    def make_book_cover_name(
        self, book_row: RowT, cover_id: int, extension: str
    ) -> str: ...
    def make_book_cover_name_meta(
        self, book_meta_row: MetadataRowT, cover_id: int, extension: str
    ) -> str: ...
    def make_series_image_name(
        self, series_row: RowT, cover_id: int, extension: str
    ) -> str: ...
    def make_creator_image_name(
        self, creator_row: RowT, cover_id: int, extension: str
    ) -> str: ...
    def make_generic_image_name(self, cover_row: RowT) -> str: ...
