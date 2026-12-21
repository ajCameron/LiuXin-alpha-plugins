"""
Provide base classes for plugins that act on book files as they pass through.

There are three families here: file-type plugins, which can alter a book on import or
around a conversion; metadata readers; and metadata writers.
"""

from __future__ import annotations

__stability__ = "experimental"
__license__ = "GPL-3.0-only"
__copyright__ = "Kovid Goyal and calibre contributors; extracted via LiuXin-alpha"
import pathlib
from typing import Any, BinaryIO

from LiuXin_alpha_plugins.application import PluginBase as Plugin
from LiuXin_alpha_plugins.application import _translate as _

calibre_numeric_version = (0, 0, 0)


class FileTypePluginBase(Plugin):
    """
    Alter or inspect book files at chosen moments.

    Set ``file_types`` and at least one ``on_...`` flag; with every flag left False the
    plugin never runs.


    :ivar file_types: Extensions the plugin applies to, lower case and without dots.
        ``{"*"}`` means every type.
    :ivar on_import: Run :meth:`run` when a book is added to the library.
    :ivar on_postimport: Call :meth:`postimport` after a book has been added.
    :ivar on_preprocess: Run :meth:`run` on a book about to be converted.
    :ivar on_postprocess: Run :meth:`run` on a book that conversion has just produced.
    """

    file_types: set[str] = set()
    on_import = False
    on_postimport = False
    on_preprocess = False
    on_postprocess = False
    plugin_type = _("File plugin_type")

    def run(self, path_to_ebook: str) -> str:
        """
        Process a book and return the file to use from now on.

        The default leaves the book alone. To change it, write a new file, for example
        with :meth:`~LiuXin_alpha_plugins.application.PluginBase.temporary_file`, and
        return that path. Do not modify the original.


        :param path_to_ebook: Absolute path of the book.
        :return: Path of the processed book, or the original path if nothing changed.
        """
        return path_to_ebook

    def postimport(self, book_id, book_format, db):
        """
        React to a book that has just been added to the library.

        The default does nothing. Called only when ``on_postimport`` is true.


        :param book_id: Library ID of the new book.
        :param book_format: Extension of the file that was added.
        :param db: Library database.
        :return: None.
        """
        pass


class MetadataReaderMixinBase:
    """
    Define what a metadata reader does, separately from the plugin base class.

    Both calibre-style readers
    and :class:`~LiuXin_alpha_plugins.native_families.LXMetadataReaderPluginBase` use
    this mixin. When it is listed after ``PluginBase``, the identity attributes set here
    (``author``, ``version``, ``plugin_type`` and ``supported_platforms``) are hidden by
    the ones on ``PluginBase``.


    :ivar file_types: Extensions this reader understands, lower case and without dots.
    :ivar inplace_run_cost: How expensive :meth:`get_metadata_inplace` is, ``"high"`` by
        default.
    """

    file_types = frozenset([])
    inplace_run_cost = "high"
    supported_platforms = ["windows", "osx", "linux"]
    version = calibre_numeric_version
    author = "Kovid Goyal"
    plugin_type = _("Metadata reader")

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        """
        Start in thorough mode and continue with the next base class.


        :param args: Passed to the next base class.
        :param kwargs: Passed to the next base class.
        :return: None.
        """
        super().__init__(*args, **kwargs)
        self.quick = False

    def get_metadata(self, stream: BinaryIO, ftype: str):
        """
        Read a book's metadata from an open file.

        Subclasses must override this. When ``self.quick`` is true, skip slow work such
        as rendering a cover.


        :param stream: Open, seekable binary file holding the book. Leave it open.
        :param ftype: Extension of the book, one of ``file_types``.
        :return: Metadata object for the book.
        :raises NotImplementedError: Unless a subclass overrides this.
        """
        raise NotImplementedError

    def get_metadata_inplace(self, file_path: pathlib.Path | str, ftype: str):
        """
        Read a book's metadata from its path.

        The default opens the file and calls :meth:`get_metadata`. Override it if the
        format can be read more cheaply from a path.


        :param file_path: Book to read. It is opened for reading only.
        :param ftype: Extension of the book, one of ``file_types``.
        :return: Metadata object for the book.
        """
        with open(file_path, "rb") as md_file_stream:
            return self.get_metadata(stream=md_file_stream, ftype=ftype)


class MetadataReaderPluginBase(Plugin, MetadataReaderMixinBase):
    """
    Read metadata from a set of file types, in calibre's plugin style.

    Set ``file_types`` and implement ``get_metadata``. Set ``author``, ``plugin_type``
    and ``supported_platforms`` as well: those defaults come from ``PluginBase``, not
    from the reader mixin.
    """

    def __init__(
        self, plugin_path: str | pathlib.Path | None, *args: Any, **kwargs: Any
    ) -> None:
        """
        Create the reader in thorough mode.

        Hosts set ``quick`` to True for a call that should avoid slow work.


        :param plugin_path: The plugin's ZIP file, or None.
        :param args: Accepted for calibre's signature. ``PluginBase`` takes no further
            arguments, so passing any raises :class:`TypeError`.
        :param kwargs: As for ``args``.
        :return: None.
        """
        super().__init__(plugin_path, *args, **kwargs)
        self.quick = False


class MetadataWriterPluginBase(Plugin):
    """
    Write metadata into a set of file types, in calibre's plugin style.

    Set ``file_types`` and implement :meth:`set_metadata`.


    :ivar file_types: Extensions this writer can update, lower case and without dots.
    :ivar writes_subjects: Whether the writer stores subjects separately from tags.
    """

    file_types = set([])
    writes_subjects = False
    supported_platforms = ["windows", "osx", "linux"]
    version = calibre_numeric_version
    author = "Kovid Goyal"
    plugin_type = _("Metadata writer")

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        """
        Create the writer in the mode that leaves empty fields alone.

        ``apply_null`` starts False: fields missing from the new metadata keep their
        value in the file. Hosts set it to True to clear them instead.


        :param args: The plugin's ZIP path, or None, as for ``PluginBase``.
        :param kwargs: The same argument by keyword.
        :return: None.
        """
        super().__init__(*args, **kwargs)
        self.apply_null = False

    def set_metadata(self, stream: BinaryIO, mi, type: str) -> None:
        """
        Replace the metadata inside an open book, leaving its content alone.

        Subclasses must override this.


        :param stream: Open, seekable binary file that can be read and written. Leave it
            open.
        :param mi: Metadata object to store.
        :param type: Extension of the book, one of ``file_types``.
        :return: None.
        :raises NotImplementedError: Unless a subclass overrides this.
        """
        raise NotImplementedError

    def set_metadata_inplace(
        self, file_path: str | pathlib.Path, mi, type: str
    ) -> None:
        """
        Replace the metadata inside a book, given its path.

        Unlike the reader's version, this has no default that opens the file.


        :param file_path: Book to update.
        :param mi: Metadata object to store.
        :param type: Extension of the book, one of ``file_types``.
        :return: None.
        :raises NotImplementedError: Unless a subclass overrides this.
        """
        raise NotImplementedError
