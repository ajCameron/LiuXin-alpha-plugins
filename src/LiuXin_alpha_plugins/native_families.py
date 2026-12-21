"""
Provide base classes for the smaller calibre-style plugin families.

These cover catalogues, interface actions, preference pages, ebook stores, the viewer,
library-close hooks, the book editor, metadata transforms, LiuXin's own metadata
readers, and archives. Several only describe the plugin and leave loading or running it
to the host, so they need a host to do anything useful.
"""

from __future__ import annotations

from LiuXin_alpha_plugins.api.archives import ZipInfoLike as ZipInfoLike
from LiuXin_alpha_plugins.api.catalogues import CatalogCLIOption as CatalogCLIOption

__stability__ = "experimental"
__license__ = "GPL-3.0-only"
__copyright__ = "Kovid Goyal and calibre contributors; extracted via LiuXin-alpha"
import os
import pathlib
from copy import deepcopy
from typing import Any, BinaryIO, Iterable, Literal, Optional, TypeVar, Union

from LiuXin_alpha_plugins.application import PluginBase as Plugin
from LiuXin_alpha_plugins.application import _translate as _
from LiuXin_alpha_plugins.file_hooks import (
    MetadataReaderMixinBase as _MetadataReaderPlugin,
)

T = TypeVar("T")
calibre_numeric_version = numeric_version = (0, 0, 0)


def six_unicode(value: Any, encoding: str | None = None) -> str:
    """
    Return a value as text, decoding it first if it is bytes.


    :param value: Value to convert.
    :param encoding: Encoding for bytes; None means UTF-8.
    :return: The text.
    :raises UnicodeDecodeError: If the bytes are not valid in that encoding.
    """
    return value.decode(encoding or "utf-8") if isinstance(value, bytes) else str(value)


class CatalogPluginBase(Plugin):
    """
    Generate a catalogue of a library, such as a CSV file or an EPUB.

    Subclasses set ``file_types`` and implement :meth:`run`.


    :ivar file_types: Extensions of the catalogues this plugin can write.
    :ivar cli_options: Command-line options, as ``CatalogCLIOption`` tuples.
    :ivar resources_path: Folder holding the plugin's unpacked interface files, set by
        :meth:`initialize` for plugins loaded from a ZIP.
    """

    resources_path = None
    file_types = set([])
    plugin_type = _("Catalog generator")
    cli_options = []

    def _field_sorter(self, key: str) -> str:
        """
        Return a sort key that places custom fields after standard ones.


        :param key: Field name; custom fields start with ``#``.
        :return: The key to sort by.
        """
        if key.startswith("#"):
            return "~%s" % key[1:]
        else:
            return key

    def search_sort_db(self, db, opts):
        """
        Return the books a catalogue should list, searched and sorted as requested.

        This applies the search and sort to ``db`` itself, so its current view changes.


        :param db: Library database.
        :param opts: Options supplying ``search_text``, ``sort_by`` and ``ids``.
        :return: Book data, one mapping per book.
        :raises PluginHostUnavailable: If the plugin has no host.
        """
        return self._require_runtime().native_families_CatalogPlugin_search_sort_db(
            self, db, opts
        )

    def get_output_fields(self, db, opts) -> list[str]:
        """
        Return the fields to include, checked against those the library has.

        ``ondevice`` is dropped when no device is connected.


        :param db: Library database, which supplies the custom fields.
        :param opts: Options supplying ``fields`` (``"all"`` or a comma-separated list)
            and ``connected_device``.
        :return: Field names: in the requested order, or sorted with custom fields last
            for ``"all"``.
        :raises ValueError: If a requested field does not exist.
        :raises PluginHostUnavailable: If the plugin has no host.
        """
        return self._require_runtime().native_families_CatalogPlugin_get_output_fields(
            self, db, opts
        )

    def initialize(self) -> None:
        """
        Unpack the plugin's ``.ui`` and ``.py`` interface files into a temporary folder.

        The files are named after the plugin in lower case. The host skips this for
        plugins supplied with the application, and for disabled ones.


        :return: None; the folder is stored in ``resources_path``.
        :raises PluginHostUnavailable: If the plugin has no host.
        """
        return self._require_runtime().native_families_CatalogPlugin_initialize(self)

    def run(
        self,
        path_to_output: Union[str, pathlib.Path],
        opts,
        db,
        ids: Iterable[str],
        notification=None,
    ) -> None:
        """
        Write the catalogue.

        Subclasses must override this, and should raise an exception if the catalogue
        cannot be produced.


        :param path_to_output: File to write; its extension selects the format.
        :param opts: Catalogue options.
        :param db: Library database.
        :param ids: IDs of the books to include.
        :param notification: Progress function taking a fraction and a message, or None.
        :return: None.
        :raises NotImplementedError: Unless a subclass overrides this.
        """
        raise NotImplementedError(
            "CatalogPluginBase.generate_catalog() default method, should be overridden in subclass"
        )


class InterfaceActionBase(Plugin):
    """
    Describe an action for the main window without importing its interface code.

    Command-line programs can then list the plugin without loading a GUI toolkit. The
    real action is a separate class that is imported on demand.


    :ivar actual_plugin: Where to find the real action, as
        ``"package.module:ClassName"``.
    """

    supported_platforms = ["windows", "osx", "linux"]
    author = "Kovid Goyal"
    plugin_type = _("User Interface Action")
    can_be_disabled = False
    actual_plugin = None

    def __init__(self, *args, **kwargs):
        """
        Create the description, with the real action not yet loaded.


        :param args: The plugin's ZIP path, or None, as for ``PluginBase``.
        :param kwargs: The same argument by keyword.
        :return: None.
        """
        Plugin.__init__(self, *args, **kwargs)
        self.actual_plugin_ = None

    def load_actual_plugin(self, gui):
        """
        Import and create the real action, or return the one created earlier.


        :param gui: Main window of the application.
        :return: The action object.
        :raises PluginHostUnavailable: If the plugin has no host.
        """
        return self._require_runtime().native_families_InterfaceActionBase_load_actual_plugin(
            self, gui
        )


class PreferencesPluginBase(Plugin):
    """
    Describe a page in the preferences dialog.


    :ivar config_widget: Where to find the page, as ``"package.module:ClassName"``. The
        class name defaults to ``ConfigWidget``. This replaces the ``config_widget``
        *method* of other plugins.
    :ivar category: Internal name of the category the page belongs to.
    :ivar category_order: Position of the category; lower comes first.
    :ivar name_order: Position of the page within its category; lower comes first.
    :ivar gui_category: Category name shown to users.
    :ivar gui_name: Page name shown to users.
    :ivar icon: Icon for the page.
    :ivar description: Short description shown to users.
    """

    supported_platforms = ["windows", "osx", "linux"]
    author = "Kovid Goyal"
    plugin_type = _("Preferences")
    can_be_disabled = False
    config_widget: Any = None
    category_order = 100
    name_order = 100
    category = None
    gui_category = None
    gui_name = None
    icon = None
    description = None

    def create_widget(self, parent=None):
        """
        Import and create the preferences page.


        :param parent: Parent widget, or None.
        :return: A new widget each time.
        :raises PluginHostUnavailable: If the plugin has no host.
        """
        return self._require_runtime().native_families_PreferencesPlugin_create_widget(
            self, parent
        )


class EbookStoreBase(Plugin):
    """
    Describe an online shop that sells or gives away ebooks.

    This has nothing to do with file storage; for that see
    ``LiuXin_alpha_plugins.storage``. As with :class:`InterfaceActionBase`, the real
    implementation is a separate class that is loaded on demand.


    :ivar actual_plugin: Where to find the implementation, as
        ``"package.module:ClassName"``.
    :ivar actual_plugin_object: The loaded implementation. It does not exist until
        :meth:`load_actual_plugin` has run.
    :ivar drm_free_only: Whether everything the shop offers is free of DRM.
    :ivar headquarters: Two-letter code of the country the shop is based in.
    :ivar formats: Ebook formats the shop offers, in upper case.
    :ivar affiliate: Whether purchases earn a commission for the plugin's author or
        project.
    """

    actual_plugin_object: Any
    supported_platforms = ["windows", "osx", "linux"]
    author = "John Schember"
    plugin_type = _("Store")
    description = _("An ebook store.")
    minimum_calibre_version = (0, 8, 0)
    version = (1, 0, 1)
    actual_plugin = None
    drm_free_only = False
    headquarters = ""
    formats = []
    affiliate = False

    def load_actual_plugin(self, gui):
        """
        Import and create the shop's implementation.


        :param gui: Main window of the application.
        :return: The new object, also kept as ``actual_plugin_object``.
        :raises PluginHostUnavailable: If the plugin has no host.
        """
        return self._require_runtime().native_families_StoreBase_load_actual_plugin(
            self, gui
        )

    def customization_help(self, gui: bool = False) -> None:
        """
        Return the implementation's help on customizing the shop.


        :param gui: Whether the text is for the graphical interface.
        :return: The implementation's help text, despite the None annotation.
        :raises NotImplementedError: If the implementation has not been loaded.
        """
        if getattr(self, "actual_plugin_object", None) is not None:
            return self.actual_plugin_object.customization_help(gui)
        raise NotImplementedError()

    def config_widget(self) -> Any:
        """
        Create the implementation's settings widget.


        :return: The widget.
        :raises NotImplementedError: If the implementation has not been loaded.
        """
        if getattr(self, "actual_plugin_object", None) is not None:
            return self.actual_plugin_object.config_widget()
        raise NotImplementedError()

    def save_settings(self, config_widget: Any) -> None:
        """
        Pass a settings widget to the implementation to be saved.


        :param config_widget: Widget returned by :meth:`config_widget`.
        :return: None.
        :raises NotImplementedError: If the implementation has not been loaded.
        """
        if getattr(self, "actual_plugin_object", None) is not None:
            return self.actual_plugin_object.save_settings(config_widget)
        raise NotImplementedError()


class ViewerPluginBase(Plugin):
    """
    Add features to calibre's ebook viewer.

    Every hook does nothing by default. ``evaljs`` is a function that takes JavaScript
    source and runs it in the page.
    """

    plugin_type = _("Viewer")

    def load_fonts(self) -> None:
        """
        Load extra fonts, once, when the viewer starts.


        :return: None.
        """
        pass

    def load_javascript(self, evaljs):
        """
        Load JavaScript libraries into each new HTML document.


        :param evaljs: Function that runs JavaScript source in the page.
        :return: None.
        """
        pass

    def run_javascript(self, evaljs):
        """
        Run JavaScript each time a document has finished loading.


        :param evaljs: Function that runs JavaScript source in the page.
        :return: None.
        """
        pass

    def customize_ui(self, ui):
        """
        Change the viewer's interface, once, when the viewer is created.


        :param ui: The viewer window; ``tool_bar`` and ``tool_bar2`` are its toolbars.
        :return: None.
        """
        pass

    def customize_context_menu(self, menu, event, hit_test_result):
        """
        Change the right-click menu each time it is about to open.


        :param menu: Menu to change.
        :param event: Qt event that opened the menu.
        :param hit_test_result: Qt description of what was clicked in the page.
        :return: None.
        """
        pass


class LibraryClosedPluginBase(Plugin):
    """
    Do something when a library is closed.

    This happens when the application exits or switches library. Command-line programs
    do not run these plugins.
    """

    plugin_type = _("Library Closed")
    minimum_calibre_version = (2, 54, 0)

    def run(self, db) -> None:
        """
        Act on a library that is about to close.

        Subclasses must override this.


        :param db: The library, through calibre's newer database interface.
        :return: None.
        :raises NotImplementedError: Unless a subclass overrides this.
        """
        raise NotImplementedError(
            "LibraryClosedPluginBase run method must be overridden in subclass"
        )


class EditBookToolPluginBase(Plugin):
    """
    Add a tool to calibre's book editor.

    This only marks the plugin's family. In calibre, the editor looks for ``Tool``
    classes in the plugin's ``main`` module.
    """

    plugin_type = _("Edit Book Tool")
    minimum_calibre_version = (1, 46, 0)


class LiuXinPluginBase(Plugin):
    """
    Mark a plugin written for LiuXin, not for calibre.


    :ivar minimum_liuxin_version: Oldest LiuXin version supported.
    """

    minimum_liuxin_version = (1, 0, 0)


class MetadataTransformBase(LiuXinPluginBase):
    """
    Rewrite or combine metadata records.

    Subclasses implement :meth:`_true_transform_metadata`. Callers
    use :meth:`transform_metadata`, which checks the arguments first.


    :ivar target_classes: Metadata classes the transform applies to.
    """

    target_classes = []

    def transform_metadata(self, first: T, /, *rest: T) -> T:
        """
        Transform one or more metadata objects into a single result.


        :param first: First metadata object.
        :param rest: Further objects, of exactly the same class as ``first``.
        :return: The transformed metadata, in the same class.
        :raises TypeError: If the objects are not all of the same class; a subclass does
            not count as the same.
        """
        if any((type(x) is not type(first) for x in rest)):
            raise TypeError("All args must be the same concrete class")
        return self._true_transform_metadata(first, *rest)

    def _true_transform_metadata(self, first: T, /, *rest: T) -> T:
        """
        Do the transformation. Subclasses must override this.


        :param first: First metadata object.
        :param rest: Further objects, already checked to be of the same class.
        :return: The transformed metadata.
        :raises NotImplementedError: Unless a subclass overrides this.
        """
        raise NotImplementedError("You need to actually work out how to do this.")


class LXMetadataReaderPluginBase(LiuXinPluginBase, _MetadataReaderPlugin):
    """
    Read a book's metadata, using LiuXin's own reader conventions.

    A separate base class lets the host tell these apart from readers that come from
    calibre.


    :ivar valid_for: File types the reader can handle, or None if not declared.
    :ivar priority_for: File types for which this reader should be preferred, or None.
    :ivar run_cost: How expensive the reader is, ``"high"`` by default.
    """

    valid_for = None
    priority_for = None
    run_cost = "high"

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        """
        Create the reader in thorough mode.


        :param args: The plugin's ZIP path, or None, as for ``PluginBase``.
        :param kwargs: The same argument by keyword.
        :return: None.
        """
        super().__init__(*args, **kwargs)
        self.quick = False

    @staticmethod
    def standardize_type(file_type: str) -> str:
        """
        Return a file type in upper case without its leading dot.

        This is LiuXin's form for these readers. Format providers use lower case
        instead.

        Example:
            >>> LXMetadataReaderPluginBase.standardize_type(".epub")
            'EPUB'


        :param file_type: File type or extension.
        :return: The standard form.
        """
        file_type = deepcopy(file_type)
        if file_type.startswith("."):
            file_type = file_type[1:]
        return file_type.upper()

    def get_metadata(
        self,
        stream: Union[BinaryIO, str, pathlib.Path],
        ftype: str | None = None,
        *,
        file_type: str | None = None,
    ):
        """
        Read a book's metadata from an open file or a path.

        Subclasses must override this. Unlike calibre's reader, the default does not
        raise; it returns None.


        :param stream: Open binary file, or the path of the book.
        :param ftype: Type of the book.
        :param file_type: Older name for ``ftype``, still accepted.
        :return: Metadata object, or None if nothing was read.
        """
        return None


class ArchiveBase(LiuXinPluginBase):
    """
    Present an archive file through an interface like :class:`zipfile.ZipFile`.

    Subclasses implement the methods for one archive format. All of them
    raise :class:`NotImplementedError` here.


    :ivar read_formats: Archive types the class can read.
    :ivar write_formats: Archive types the class can write.
    :ivar default_write_type: Type to use when the caller does not choose one. Declared
        only; the base neither sets nor uses it.
    """

    read_formats: frozenset[str] = frozenset()
    write_formats: frozenset[str] = frozenset()
    default_write_type: str

    def __init__(
        self,
        file_path: Union[pathlib.Path, str],
        *,
        mode: Literal["r", "w", "a"],
        compression_flags=None,
        write_type: Optional[str] = None,
        password: str,
    ) -> None:
        """
        Record how the archive should be opened, without opening it.

        Two results may surprise a subclass. ``write_type`` is checked even when it is
        None or the mode is ``"r"``, so construction fails unless ``write_formats``
        contains the value given. Also, ``file_ext`` receives the path *without* its
        extension, not the extension.


        :param file_path: Archive to open or create.
        :param mode: ``"r"`` to read, ``"w"`` to create or replace, ``"a"`` to add to.
        :param compression_flags: Format-specific compression settings.
        :param write_type: Archive type to write; must be one of ``write_formats``.
        :param password: Password for the archive. It is required, so pass an empty
            string if there is none.
        :return: None.
        :raises NotImplementedError: If ``write_type`` is not in ``write_formats``.
        """
        super().__init__(plugin_path="builtin")
        self.file_path = file_path
        file_ext = os.path.splitext(file_path)[0]
        if file_ext.startswith("."):
            file_ext = file_ext[1:]
        self.file_ext = file_ext
        self.file_name = os.path.splitext(os.path.basename(self.file_path))[0]
        self.mode = mode
        self.compression_flags = compression_flags
        self.write_type = write_type
        if (
            write_type is not None
            and (not self.write_formats)
            or write_type not in self.write_formats
        ):
            err_str = "This class has been called with an invalid write plugin_type - valid write types: {}".format(
                self.write_formats
            )
            raise NotImplementedError(err_str)
        self.compression_type = None
        self.block_count = None
        self.physical_size = None
        self.final_size = None
        self.multivolume = "unknown"
        self.password = password

    def __str__(self) -> str:
        """
        Describe the archive in aligned lines of text: name, sizes, then its files.


        :return: Text for people to read.
        :raises NotImplementedError: If the subclass does not provide ``files``.
        """
        ans = []

        def format(x: Any, y: Any) -> None:
            """
            Add one ``label: value`` line.


            :param x: Label.
            :param y: Value.
            :return: None.
            """
            candidate = None
            try:
                candidate = "%-20s: %s" % (six_unicode(x), six_unicode(y))
            except UnicodeDecodeError:
                candidate = "%-20s: %s" % (
                    six_unicode(x, "utf-8"),
                    six_unicode(y, "utf-8"),
                )
            finally:
                if candidate is None:
                    ans.append("%-20s: %s" % (six_unicode(x), repr(y)))
                else:
                    ans.append(candidate)

        def set_format(x, y):
            """
            Add a label line followed by one line per item.


            :param x: Label.
            :param y: Items to list.
            :return: None.
            """
            assert hasattr(y, "__iter__")
            try:
                candidate = "%-20s: %s" % (six_unicode(x), six_unicode(""))
            except UnicodeDecodeError:
                candidate = "%-20s: %s" % (
                    six_unicode(x, "utf-8"),
                    six_unicode("", "utf-8"),
                )
            ans.append(candidate)
            for item in y:
                try:
                    candidate = "%-20s: %s" % (six_unicode(""), six_unicode(item))
                except UnicodeDecodeError:
                    candidate = "%-20s: %s" % (
                        six_unicode("", "utf-8"),
                        six_unicode(item, "utf-8"),
                    )
                ans.append(candidate)

        format("file_name", self.file_name)
        format("file_extension", self.file_ext)
        format("file_path", self.file_path)
        format("compression_type", self.compression_type)
        format("block_count", self.block_count)
        format("physical_size", self.physical_size)
        set_format("files", self.files)
        return "\n".join(ans)

    def printdir(self) -> None:
        """
        Print a table of the archive's contents to standard output.


        :return: None.
        :raises NotImplementedError: Unless a subclass overrides this.
        """
        raise NotImplementedError

    @classmethod
    def is_valid(cls, path: Union[str, pathlib.Path]) -> bool:
        """
        Return whether a file is an archive this class can read.


        :param path: File to check.
        :return: True if the file can be read.
        :raises NotImplementedError: Unless a subclass overrides this.
        """
        raise NotImplementedError

    def getinfo(self, name: str) -> ZipInfoLike:
        """
        Return the details of one member.


        :param name: Path of the member inside the archive.
        :return: Information about the member.
        :raises NotImplementedError: Unless a subclass overrides this.
        """
        raise NotImplementedError

    def infolist(self) -> list[ZipInfoLike]:
        """
        Return the details of every member.


        :return: One information object per member, in archive order.
        :raises NotImplementedError: Unless a subclass overrides this.
        """
        raise NotImplementedError

    def namelist(self) -> list[str]:
        """
        Return the path of every member.


        :return: Paths inside the archive, in archive order.
        :raises NotImplementedError: Unless a subclass overrides this.
        """
        raise NotImplementedError

    @property
    def files(self) -> Iterable[str]:
        """
        Return the paths of the members that are files.


        :return: Paths inside the archive.
        :raises NotImplementedError: Unless a subclass overrides this.
        """
        raise NotImplementedError

    @property
    def folders(self) -> Iterable[str]:
        """
        Return the paths of the members that are folders.


        :return: Paths inside the archive.
        :raises NotImplementedError: Unless a subclass overrides this.
        """
        raise NotImplementedError

    def extract(
        self, path: Union[str, pathlib.Path], pwd: str, member: Union[str, ZipInfoLike]
    ) -> pathlib.Path:
        """
        Extract one member into a folder.

        The argument order differs from :meth:`zipfile.ZipFile.extract`, so pass the
        arguments by name.


        :param path: Folder to extract into.
        :param pwd: Password for the member.
        :param member: Path of the member, or its information object.
        :return: Path of the extracted file.
        :raises NotImplementedError: Unless a subclass overrides this.
        """
        raise NotImplementedError

    def extractall(self, path, pwd, members):
        """
        Extract several members into a folder.

        An implementation should refuse members whose paths lead outside ``path``.


        :param path: Folder to extract into.
        :param pwd: Password for the archive.
        :param members: Members to extract.
        :return: Defined by the subclass.
        :raises NotImplementedError: Unless a subclass overrides this.
        """
        raise NotImplementedError

    def get_file(self, path, member, pwd):
        """
        Extract one member to an exact file path, not into a folder.


        :param path: File to write.
        :param member: Path of the member, or its information object.
        :param pwd: Password for the member.
        :return: Defined by the subclass.
        :raises NotImplementedError: Unless a subclass overrides this.
        """
        raise NotImplementedError

    def write(self, filename, arcname, compress_type):
        """
        Add a file from disk to an archive opened for writing.


        :param filename: File to add.
        :param arcname: Path to give it inside the archive.
        :param compress_type: Compression for this member.
        :return: Defined by the subclass.
        :raises NotImplementedError: Unless a subclass overrides this.
        """
        raise NotImplementedError

    def writestr(self, arcname, bytes_str, compress_type):
        """
        Add bytes to an archive opened for writing, as a new member.


        :param arcname: Path of the new member inside the archive.
        :param bytes_str: Content of the new member.
        :param compress_type: Compression for this member.
        :return: Defined by the subclass.
        :raises NotImplementedError: Unless a subclass overrides this.
        """
        raise NotImplementedError

    def testarc(self):
        """
        Read every member and check it for damage.


        :return: Path of the first damaged member, or None if all are sound.
        :raises NotImplementedError: Unless a subclass overrides this.
        """
        raise NotImplementedError

    def close(self):
        """
        Finish writing and close the archive.

        An archive opened for writing may be incomplete until this is called.


        :return: None.
        :raises NotImplementedError: Unless a subclass overrides this.
        """
        raise NotImplementedError

    def __enter__(self):
        """
        Begin a ``with`` block that closes the archive at the end.

        This returns None, so create the archive first and then write ``with archive:``.
        ``with Archive(...) as archive`` would bind None.


        :return: None.
        """
        pass

    def __exit__(self, exc_type=None, exc_val=None, exc_tb=None, *args):
        """
        Close the archive at the end of a ``with`` block.


        :param exc_type: Exception type, or None.
        :param exc_val: Exception, or None.
        :param exc_tb: Traceback, or None.
        :param args: Further arguments, ignored.
        :return: None, so an exception raised in the block continues.
        """
        self.close()
