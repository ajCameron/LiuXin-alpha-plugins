"""Deliberately simple naming policies; they do not replace fixed host selectors."""

from collections.abc import Iterable, Sequence
from dataclasses import dataclass

from LiuXin_alpha_plugins.api.drafts.standardization import (
    CreatorStandardizer,
    NameGenerator,
    TitleFingerprint,
)


def _name(value: str) -> str:
    """Produce a teaching-example component, not a portable filesystem guarantee."""
    return (
        "-".join("".join(c if c.isalnum() else " " for c in value).split())
        or "untitled"
    )


@dataclass(frozen=True)
class Row:
    name: str
    identity: int


class Creator:
    @classmethod
    def standardize_creator(cls, creator_string: str) -> str:
        return " ".join(creator_string.split())


class Fingerprint:
    @classmethod
    def make_phash(cls, title: str, authors: Iterable[str]) -> str:
        return "|".join(
            [
                title.strip().casefold(),
                *sorted(Creator.standardize_creator(a).casefold() for a in authors),
            ]
        )

    @classmethod
    def make_cand_phashes(cls, title: str, authors: Iterable[str]) -> set[str]:
        return {cls.make_phash(title, authors)}


class Names:
    """Complete naming-port example with explicit (name, tag) folder results."""

    def make_file_name(
        self,
        title: str,
        creator_rows: Sequence[Row],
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
        candidate = f"{_name(title)}.{_name(extension)}"
        if candidate in (forbidden_names or ()):
            raise FileExistsError(candidate)
        return candidate  # Optional tags are intentionally not encoded by this policy.

    def make_file_name_meta(
        self,
        meta_row: Row,
        extension: str,
        folder_id: int | None = None,
        file_id: int | None = None,
        file_priority: int | None = None,
        tag: str | None = None,
    ) -> str:
        return self.make_file_name(meta_row.name, (), extension)

    def make_book_folder_name_from_row(self, title_row: Row) -> str:
        return _name(title_row.name)

    def make_book_folder_name(self, meta_row: Row, folder_id: int) -> tuple[str, str]:
        return _name(meta_row.name), f"folder-{folder_id}"

    def make_series_folder_name(self, series_row: Row) -> str:
        return _name(series_row.name)

    def make_creators_folder_name(
        self, creator_list: Sequence[Row], folder_id: int
    ) -> tuple[str, str]:
        if not creator_list:
            raise ValueError("At least one creator is required")
        return "-and-".join(
            _name(row.name) for row in creator_list
        ), f"folder-{folder_id}"

    def check_against_restrictions(self, candidate_string: str) -> bool:
        return bool(candidate_string) and len(candidate_string) <= 100

    def update_file_name_folder(
        self, file_name: str, old_folder_id: int, new_folder_id: int
    ) -> str:
        return file_name.replace(
            f"[folder-{old_folder_id}]", f"[folder-{new_folder_id}]"
        )

    def make_book_cover_name(self, book_row: Row, cover_id: int, extension: str) -> str:
        return f"{_name(book_row.name)}-cover-{cover_id}.{_name(extension)}"

    def make_book_cover_name_meta(
        self, book_meta_row: Row, cover_id: int, extension: str
    ) -> str:
        return self.make_book_cover_name(book_meta_row, cover_id, extension)

    def make_series_image_name(
        self, series_row: Row, cover_id: int, extension: str
    ) -> str:
        return self.make_book_cover_name(series_row, cover_id, extension)

    def make_creator_image_name(
        self, creator_row: Row, cover_id: int, extension: str
    ) -> str:
        return self.make_book_cover_name(creator_row, cover_id, extension)

    def make_generic_image_name(self, cover_row: Row) -> str:
        return f"image-{cover_row.identity}.png"


def implementations() -> tuple[
    CreatorStandardizer, TitleFingerprint, NameGenerator[Row, Row]
]:
    return Creator(), Fingerprint(), Names()


def standardization_demo() -> None:
    creator, fingerprint, names = implementations()
    book, author = Row("A Book", 1), Row("A Writer", 2)
    assert creator.standardize_creator(" A   Writer ") == "A Writer"
    key = fingerprint.make_phash(book.name, [author.name])
    assert key in fingerprint.make_cand_phashes(book.name, [author.name])
    assert names.make_file_name(book.name, [author], "txt") == "A-Book.txt"
    assert names.make_file_name_meta(book, "txt") == "A-Book.txt"
    assert names.make_book_folder_name(book, 7) == ("A-Book", "folder-7")
    assert names.make_creators_folder_name([author], 7) == ("A-Writer", "folder-7")
    assert names.make_book_folder_name_from_row(book) == names.make_series_folder_name(
        book
    )
    assert names.check_against_restrictions("A-Book.txt")
    assert names.update_file_name_folder("Book[folder-7]", 7, 8) == "Book[folder-8]"
    assert names.make_book_cover_name(
        book, 3, "png"
    ) == names.make_book_cover_name_meta(book, 3, "png")
    assert names.make_creator_image_name(
        author, 4, "png"
    ) == names.make_series_image_name(author, 4, "png")
    assert names.make_generic_image_name(Row("cover", 3)) == "image-3.png"
