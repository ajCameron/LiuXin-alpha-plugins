"""Check the behaviour of the older naming, archive and metadata reader bases."""

import pytest

from LiuXin_alpha_plugins.file_hooks import MetadataReaderPluginBase
from LiuXin_alpha_plugins.native_families import (
    ArchiveBase,
    LXMetadataReaderPluginBase,
)
from LiuXin_alpha_plugins.standardization import (
    CreatorStandardizerBase,
    NameGeneratorBase,
    TitleFingerprintBase,
)


@pytest.mark.parametrize(
    ("name", "expected"),
    [
        ("Gabriel García Márquez", "Gabriel García Márquez"),
        ("García Márquez, Gabriel", "Gabriel García Márquez"),
        ("Flann O'Brien", "Flann O'Brien"),
        ("Jean-Paul Sartre", "Jean-Paul Sartre"),
        ("J.-P. Serre", "J.-P. Serre"),
        ("Smith, John, Jr.", "Smith, John, Jr."),
        ("Ann & Bob", "Ann & Bob"),
        ("émile zola", "Émile Zola"),
        ("Ma\u0301rquez, G", "G. Ma\u0301rquez"),
        ("Лев Толстой", "Лев Толстой"),
        ("金 庸", "金 庸"),
        ("ßeta", "ßeta"),
        ("", ""),
    ],
)
def test_creator_names_keep_every_character(name, expected):
    assert CreatorStandardizerBase.standardize_creator(name) == expected


@pytest.mark.parametrize(
    ("name", "expected"),
    [
        ("tolkien, JRR", "J. R. R. Tolkien"),
        ("J.R.R. Tolkien", "J. R. R. Tolkien"),
        ("ursula k le guin", "Ursula K. Le Guin"),
        ("deVries, a", "A. De Vries"),
        ("Cormac McCarthy", "Cormac McCarthy"),
        ("Mc Donald, Ann", "Ann McDonald"),
    ],
)
def test_creator_names_keep_the_existing_ascii_style(name, expected):
    assert CreatorStandardizerBase.standardize_creator(name) == expected


@pytest.mark.parametrize(("authors", "keys"), [(3, 49), (4, 25), (5, 121), (6, 2)])
def test_candidate_keys_stay_few_and_include_the_stored_key(authors, keys):
    names = [f"First{n} Last{n}" for n in range(authors)]
    candidates = TitleFingerprintBase.make_cand_phashes("Good Omens", names)
    assert len(candidates) == keys
    assert TitleFingerprintBase.make_phash("Good Omens", names) in candidates


class TextNames(NameGeneratorBase):
    """Name generator whose host function returns text."""

    ascii_filename = staticmethod(lambda text: text)


class ByteNames(NameGeneratorBase):
    """Name generator whose host function returns bytes, as it did in Python 2."""

    ascii_filename = staticmethod(lambda text: text.encode("ascii", "replace"))


@pytest.mark.parametrize("names", [TextNames, ByteNames])
def test_file_names_from_rows(names):
    creators = [
        {"creator": "Terry Pratchett ", "creator_short_name": None},
        {"creator": "Neil Gaiman", "creator_short_name": "Gaiman"},
    ]
    assert (
        names().make_file_name("Good Omens", creators, ".epub", book_id=3)
        == "Good Omens by Terry Pratchett & Neil Gaiman - lx_book_id # 3.epub"
    )
    assert (
        names().make_file_name("Good Omens", creators[:1], "epub")
        == "Good Omens by Terry Pratchett.epub"
    )


@pytest.mark.parametrize("names", [TextNames, ByteNames])
def test_file_names_from_meta_view_shorten_to_fit(names):
    row = {
        "id": 7,
        "title": "Good Omens",
        "authors": "Terry Pratchett",
        "series": None,
        "series_index": None,
    }
    assert (
        names().make_file_name_meta(row, "epub", folder_id=2)
        == "Good Omens by Terry Pratchett - lx_book_id # 7 - lx_folder # 2.epub"
    )
    short = names({"total_name_length": 40})
    assert (
        short.make_file_name_meta(row, "epub", folder_id=2)
        == "Good Omens by Terry Pratchett.epub"
    )
    with pytest.raises(NotImplementedError):
        names({"total_name_length": 5}).make_file_name_meta(row, "epub")


class ZipLikeArchive(ArchiveBase):
    """Archive that can write one type and records when it is closed."""

    write_formats = frozenset({"zip"})
    closed = False

    def close(self):
        """Record the call."""
        self.closed = True


def test_archive_opens_for_reading_without_a_write_type():
    with ArchiveBase("books/Dune.part1.cbz", mode="r", password="") as archive:
        assert isinstance(archive, ArchiveBase)
        assert (archive.file_name, archive.file_ext) == ("Dune.part1", "cbz")
        archive.close = lambda: None


def test_archive_checks_a_write_type_that_is_given():
    with ZipLikeArchive("a.zip", mode="w", write_type="zip", password="") as archive:
        assert archive.write_type == "zip"
    assert archive.closed
    with pytest.raises(NotImplementedError, match="valid write types"):
        ZipLikeArchive("a.rar", mode="w", write_type="rar", password="")


@pytest.mark.parametrize("base", [MetadataReaderPluginBase, LXMetadataReaderPluginBase])
def test_metadata_readers_keep_the_reader_identity(base):
    reader = base(None)
    assert reader.plugin_type == "Metadata reader"
    assert reader.supported_platforms == ["windows", "osx", "linux"]
    assert reader.author == "Kovid Goyal"
    assert reader.quick is False
