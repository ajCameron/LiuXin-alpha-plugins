"""Native family defaults; catalogue and graphical execution remain host-owned."""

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
    return value.decode(encoding or "utf-8") if isinstance(value, bytes) else str(value)


class CatalogPluginBase(Plugin):
    """
    A plugin that implements a catalog generator.

    Example:
        Exercise CatalogPlugin through a consuming regression::

            python -m pytest -q tests/plugins/test_plugin_base.py
    """

    resources_path = None
    file_types = set([])
    plugin_type = _("Catalog generator")
    cli_options = []

    def _field_sorter(self, key: str) -> str:
        """
        Custom fields sort after standard fields.

        Example:
            Exercise CatalogPlugin. field sorter through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param key: Metadata, identifier or local-variable key.
        :return: The normalized value, metadata record, path, stream result or collection
            described above.
        """
        if key.startswith("#"):
            return "~%s" % key[1:]
        else:
            return key

    def search_sort_db(self, db, opts):
        """
        Generate a catalog off a db search.

        Example:
            Exercise CatalogPlugin.search sort db through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param db: Value supplied for db under the utility contract.
        :param opts: Value supplied for opts under the utility contract.
        :return: The normalized value, metadata record, path, stream result or collection
            described above.
        """
        return self._require_runtime().native_families_CatalogPlugin_search_sort_db(
            self, db, opts
        )

    def get_output_fields(self, db, opts) -> list[str]:
        """
        Returns a list of the requested fields.

        Example:
            Exercise CatalogPlugin.get output fields through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param db: Value supplied for db under the utility contract.
        :param opts: Value supplied for opts under the utility contract.
        :return: The normalized value, metadata record, path, stream result or collection
            described above.
        """
        return self._require_runtime().native_families_CatalogPlugin_get_output_fields(
            self, db, opts
        )

    def initialize(self) -> None:
        """
        If plugin is not a built-in, copy the plugin's .ui and .py files from the zip file to $TMPDIR.

        Example:
            Exercise CatalogPlugin.initialize through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :return: None; the operation mutates state, writes output or performs cleanup in
            place.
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
        Run the plugin. Must be implemented in subclasses. It should generate the catalog in the format specified in file_types, returning the absolute path to the generated catalog file. If an error is encountered it should raise an Exception.

        Example:
            Exercise CatalogPlugin.run through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param path_to_output: Value supplied for path to output under the utility contract.
        :param opts: Value supplied for opts under the utility contract.
        :param db: Value supplied for db under the utility contract.
        :param ids: Value supplied for ids under the utility contract.
        :param notification: Value supplied for notification under the utility contract.
        :return: None; the operation mutates state, writes output or performs cleanup in
            place.
        """
        raise NotImplementedError(
            "CatalogPluginBase.generate_catalog() default method, should be overridden in subclass"
        )


class InterfaceActionBase(Plugin):
    """
    Slots into the GUI.

    Example:
        Exercise InterfaceActionBase through a consuming regression::

            python -m pytest -q tests/plugins/test_plugin_base.py
    """

    supported_platforms = ["windows", "osx", "linux"]
    author = "Kovid Goyal"
    plugin_type = _("User Interface Action")
    can_be_disabled = False
    actual_plugin = None

    def __init__(self, *args, **kwargs):
        """
        Initialize and validate the interfaceactionbase state.

        Example:
            Exercise InterfaceActionBase.  init   through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param args: Positional values forwarded to the compatibility implementation.
        :param kwargs: Keyword values forwarded to the compatibility implementation.
        :return: None; validated state is stored on the receiving object.
        """
        Plugin.__init__(self, *args, **kwargs)
        self.actual_plugin_ = None

    def load_actual_plugin(self, gui):
        """
        This method must return the actual interface action plugin object.

        Example:
            Exercise InterfaceActionBase.load actual plugin through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param gui: Value supplied for gui under the utility contract.
        :return: The normalized value, metadata record, path, stream result or collection
            described above.
        """
        return self._require_runtime().native_families_InterfaceActionBase_load_actual_plugin(
            self, gui
        )


class PreferencesPluginBase(Plugin):
    """
    A plugin representing a widget displayed in the Preferences dialog.

    Example:
        Exercise PreferencesPlugin through a consuming regression::

            python -m pytest -q tests/plugins/test_plugin_base.py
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
        Create and return the actual Qt widget used for setting this group of preferences. The widget must implement the

        Example:
            Exercise PreferencesPlugin.create widget through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param parent: Value supplied for parent under the utility contract.
        :return: The normalized value, metadata record, path, stream result or collection
            described above.
        """
        return self._require_runtime().native_families_PreferencesPlugin_create_widget(
            self, parent
        )


class EbookStoreBase(Plugin):
    actual_plugin_object: Any
    "\n    Interface to an ebook store to allow buying books from within calibre.\n\n    Example:\n        Exercise StoreBase through a consuming regression::\n\n            python -m pytest -q tests/plugins/test_plugin_base.py\n    "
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
        This method must return the actual interface action plugin object.

        Example:
            Exercise StoreBase.load actual plugin through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param gui: Value supplied for gui under the utility contract.
        :return: The normalized value, metadata record, path, stream result or collection
            described above.
        """
        return self._require_runtime().native_families_StoreBase_load_actual_plugin(
            self, gui
        )

    def customization_help(self, gui: bool = False) -> None:
        """
        Help with customizing the store.

        Example:
            Exercise StoreBase.customization help through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param gui: Value supplied for gui under the utility contract.
        :return: The normalized value, metadata record, path, stream result or collection
            described above.
        """
        if getattr(self, "actual_plugin_object", None) is not None:
            return self.actual_plugin_object.customization_help(gui)
        raise NotImplementedError()

    def config_widget(self) -> Any:
        """
        Provides a config widget to config the store plugin.

        Example:
            Exercise StoreBase.config widget through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :return: The normalized value, metadata record, path, stream result or collection
            described above.
        """
        if getattr(self, "actual_plugin_object", None) is not None:
            return self.actual_plugin_object.config_widget()
        raise NotImplementedError()

    def save_settings(self, config_widget: Any) -> None:
        """
        Save setting changes made with the config_widget.

        Example:
            Exercise StoreBase.save settings through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param config_widget: Value supplied for config widget under the utility contract.
        :return: The normalized value, metadata record, path, stream result or collection
            described above.
        """
        if getattr(self, "actual_plugin_object", None) is not None:
            return self.actual_plugin_object.save_settings(config_widget)
        raise NotImplementedError()


class ViewerPluginBase(Plugin):
    """
    These plugins are used to add functionality to the calibre viewer.

    Example:
        Exercise ViewerPlugin through a consuming regression::

            python -m pytest -q tests/plugins/test_plugin_base.py
    """

    plugin_type = _("Viewer")

    def load_fonts(self) -> None:
        """
        This method is called once at viewer startup. It should load any fonts it wants to make available. See the example below.

        Example:
            Exercise ViewerPlugin.load fonts through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :return: None; the operation mutates state, writes output or performs cleanup in
            place.
        """
        pass

    def load_javascript(self, evaljs):
        """
        This method is called every time a new HTML document is loaded in the viewer. Use it to load javascript libraries into the viewer. See the example below.

        Example:
            Exercise ViewerPlugin.load javascript through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param evaljs: Value supplied for evaljs under the utility contract.
        :return: None; the operation mutates state, writes output or performs cleanup in
            place.
        """
        pass

    def run_javascript(self, evaljs):
        """
        This method is called every time a document has finished loading. Use it in the same way as load_javascript().

        Example:
            Exercise ViewerPlugin.run javascript through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param evaljs: Value supplied for evaljs under the utility contract.
        :return: None; the operation mutates state, writes output or performs cleanup in
            place.
        """
        pass

    def customize_ui(self, ui):
        """
        This method is called once when the viewer is created. Use it to make any customizations you want to the viewer's user interface. For example, you can modify the toolbars via ui.tool_bar and ui.tool_bar2.

        Example:
            Exercise ViewerPlugin.customize ui through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param ui: Value supplied for ui under the utility contract.
        :return: None; the operation mutates state, writes output or performs cleanup in
            place.
        """
        pass

    def customize_context_menu(self, menu, event, hit_test_result):
        """
        This method is called every time the context (right-click) menu is shown. You can use it to customize the context menu. ``event`` is the context menu event and hit_test_result is the QWebHitTestResult for this event in the currently loaded document.

        Example:
            Exercise ViewerPlugin.customize context menu through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param menu: Value supplied for menu under the utility contract.
        :param event: Value supplied for event under the utility contract.
        :param hit_test_result: Value supplied for hit test result under the utility
            contract.
        :return: None; the operation mutates state, writes output or performs cleanup in
            place.
        """
        pass


class LibraryClosedPluginBase(Plugin):
    """
    LibraryClosedPlugins are run when a library is closed, either at shutdown, when the library is changed, or when a library is used in some other way. At the moment these plugins won't be called by the CLI functions.

    Example:
        Exercise LibraryClosedPlugin through a consuming regression::

            python -m pytest -q tests/plugins/test_plugin_base.py
    """

    plugin_type = _("Library Closed")
    minimum_calibre_version = (2, 54, 0)

    def run(self, db) -> None:
        """
        The db will be a reference to the new_api (db.cache.py).

        Example:
            Exercise LibraryClosedPlugin.run through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param db: Value supplied for db under the utility contract.
        :return: None; the operation mutates state, writes output or performs cleanup in
            place.
        """
        raise NotImplementedError(
            "LibraryClosedPluginBase run method must be overridden in subclass"
        )


class EditBookToolPluginBase(Plugin):
    """
    Tool to edit a book.

    Example:
        Exercise EditBookToolPlugin through a consuming regression::

            python -m pytest -q tests/plugins/test_plugin_base.py
    """

    plugin_type = _("Edit Book Tool")
    minimum_calibre_version = (1, 46, 0)


class LiuXinPluginBase(Plugin):
    """
    Base class for all LiuXin specific plugins.

    Example:
        Exercise LiuXinPlugin through a consuming regression::

            python -m pytest -q tests/plugins/test_plugin_base.py
    """

    minimum_liuxin_version = (1, 0, 0)


class MetadataTransformBase(LiuXinPluginBase):
    """
    Base class for the MetaData Input Transformation plugins.

    Example:
        Exercise MDInputTransform through a consuming regression::

            python -m pytest -q tests/plugins/test_plugin_base.py
    """

    target_classes = []

    def transform_metadata(self, first: T, /, *rest: T) -> T:
        """
        Takes a collection of MetaData objects. Uses them to preform a transform. Returns the transformed MetaData.

        Example:
            Exercise MDInputTransform.transform metadata through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param first: Value supplied for first under the utility contract.
        :param rest: Value supplied for rest under the utility contract.
        :return: The normalized value, metadata record, path, stream result or collection
            described above.
        """
        if any((type(x) is not type(first) for x in rest)):
            raise TypeError("All args must be the same concrete class")
        return self._true_transform_metadata(first, *rest)

    def _true_transform_metadata(self, first: T, /, *rest: T) -> T:
        """
        Mostly needed for typing.

        Example:
            Exercise MDInputTransform. true transform metadata through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param first: Value supplied for first under the utility contract.
        :param rest: Value supplied for rest under the utility contract.
        :return: None; the operation mutates state, writes output or performs cleanup in
            place.
        """
        raise NotImplementedError("You need to actually work out how to do this.")


class LXMetadataReaderPluginBase(LiuXinPluginBase, _MetadataReaderPlugin):
    """
    To distinguish the calibre metadata readers from the ones which have been re-written for LiuXin.

    Example:
        Exercise LXMetadataReaderPlugin through a consuming regression::

            python -m pytest -q tests/plugins/test_plugin_base.py
    """

    valid_for = None
    priority_for = None
    run_cost = "high"

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        """
        Startup the plugin.

        Example:
            Exercise LXMetadataReaderPlugin.  init   through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param args: Positional values forwarded to the compatibility implementation.
        :param kwargs: Keyword values forwarded to the compatibility implementation.
        :return: None; validated state is stored on the receiving object.
        """
        super().__init__(*args, **kwargs)
        self.quick = False

    @staticmethod
    def standardize_type(file_type: str) -> str:
        """
        Standardizes a plugin_type so that it can be compared against the known types that the plugin can be run for.

        Example:
            Exercise LXMetadataReaderPlugin.standardize type through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param file_type: Value supplied for file type under the utility contract.
        :return: The normalized value, metadata record, path, stream result or collection
            described above.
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
        Return metadata for the file represented by stream or path.

        Example:
            Exercise LXMetadataReaderPlugin.get metadata through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param stream: Input or output stream wrapped by the terminal or compatibility
            layer.
        :param file_type: Value supplied for file type under the utility contract.
        :return: The normalized value, metadata record, path, stream result or collection
            described above.
        """
        return None


class ArchiveBase(LiuXinPluginBase):
    """
    Provides a zipfile like read interface to a compressed file format.

    Example:
        Exercise Archive through a consuming regression::

            python -m pytest -q tests/plugins/test_plugin_base.py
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
        Initialize an object representing the compressed file.

        Example:
            Exercise Archive.  init   through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param file_path: Value supplied for file path under the utility contract.
        :param mode: Open or adapter mode controlling read/write behavior.
        :param compression_flags: Value supplied for compression flags under the utility
            contract.
        :param write_type: Value supplied for write type under the utility contract.
        :param password: Value supplied for password under the utility contract.
        :return: None; validated state is stored on the receiving object.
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
        Returns a string representation of the object

        Example:
            Exercise Archive.  str   through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :return: The normalized value, metadata record, path, stream result or collection
            described above.
        """
        ans = []

        def format(x: Any, y: Any) -> None:
            """
            Perform the format operation under explicit file-format and conversion rules.

            Example:
                Exercise Archive.  str  .format through a consuming regression::

                    python -m pytest -q tests/plugins/test_plugin_base.py


            :param x: Value supplied for x under the utility contract.
            :param y: Value supplied for y under the utility contract.
            :return: None; the operation mutates state, writes output or performs cleanup in
                place.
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
            Set format under the format's safety and compatibility rules.

            Example:
                Exercise Archive.  str  .set format through a consuming regression::

                    python -m pytest -q tests/plugins/test_plugin_base.py


            :param x: Value supplied for x under the utility contract.
            :param y: Value supplied for y under the utility contract.
            :return: None; the operation mutates state, writes output or performs cleanup in
                place.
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
        Prints a contents of the archive to sys.stdout.

        Example:
            Exercise Archive.printdir through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :return: None; the operation mutates state, writes output or performs cleanup in
            place.
        """
        raise NotImplementedError

    @classmethod
    def is_valid(cls, path: Union[str, pathlib.Path]) -> bool:
        """
        Takes a local path - determines if the file can be read by this class.

        Example:
            Exercise Archive.is valid through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param path: Filesystem path read, written, normalized or validated by the
            operation.
        :return: True when the documented condition holds; otherwise False.
        """
        raise NotImplementedError

    def getinfo(self, name: str) -> ZipInfoLike:
        """
        Return info on an element in the archive.

        Example:
            Exercise Archive.getinfo through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param name: Field, file, function or resource name addressed by the operation.
        :return: None; the operation mutates state, writes output or performs cleanup in
            place.
        """
        raise NotImplementedError

    def infolist(self) -> list[ZipInfoLike]:
        """
        Returns a list containing an info object for every element.

        Example:
            Exercise Archive.infolist through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :return: None; the operation mutates state, writes output or performs cleanup in
            place.
        """
        raise NotImplementedError

    def namelist(self) -> list[str]:
        """
        Returns a list of all members of the archive by name.

        Example:
            Exercise Archive.namelist through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :return: None; the operation mutates state, writes output or performs cleanup in
            place.
        """
        raise NotImplementedError

    @property
    def files(self) -> Iterable[str]:
        """
        Returns all the files in the archive.

        Example:
            Exercise Archive.files through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :return: None; the operation mutates state, writes output or performs cleanup in
            place.
        """
        raise NotImplementedError

    @property
    def folders(self) -> Iterable[str]:
        """
        Returns all the folders in the archive.

        Example:
            Exercise Archive.folders through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :return: None; the operation mutates state, writes output or performs cleanup in
            place.
        """
        raise NotImplementedError

    def extract(
        self, path: Union[str, pathlib.Path], pwd: str, member: Union[str, ZipInfoLike]
    ) -> pathlib.Path:
        """
        Extract a member of the archive.

        Example:
            Exercise Archive.extract through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param path: Filesystem path read, written, normalized or validated by the
            operation.
        :param pwd: Value supplied for pwd under the utility contract.
        :param member: Value supplied for member under the utility contract.
        :return: None; the operation mutates state, writes output or performs cleanup in
            place.
        """
        raise NotImplementedError

    def extractall(self, path, pwd, members):
        """
        Extract all members from the archive to the current working directory.

        Example:
            Exercise Archive.extractall through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param path: Filesystem path read, written, normalized or validated by the
            operation.
        :param pwd: Value supplied for pwd under the utility contract.
        :param members: Value supplied for members under the utility contract.
        :return: None; the operation mutates state, writes output or performs cleanup in
            place.
        """
        raise NotImplementedError

    def get_file(self, path, member, pwd):
        """
        Extract the file and write it out to a pre-prepared file path.

        Example:
            Exercise Archive.get file through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param path: Filesystem path read, written, normalized or validated by the
            operation.
        :param member: Value supplied for member under the utility contract.
        :param pwd: Value supplied for pwd under the utility contract.
        :return: None; the operation mutates state, writes output or performs cleanup in
            place.
        """
        raise NotImplementedError

    def write(self, filename, arcname, compress_type):
        """
        Write the file named filename to the archive, giving it the archive name arcname (by default, this will be the same as filename, but without a drive letter and with leading path separators removed). If given, compress_type overrides the value given for the compression parameter to the constructor for the new entry. The archive must be open with mode ’w’ or ’a’ – calling write() on a ZipFile created with mode ’r’ will raise a RuntimeError.

        Example:
            Exercise Archive.write through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param filename: Filename used for type inference or archive output.
        :param arcname: Value supplied for arcname under the utility contract.
        :param compress_type: Value supplied for compress type under the utility contract.
        :return: None; the operation mutates state, writes output or performs cleanup in
            place.
        """
        raise NotImplementedError

    def writestr(self, arcname, bytes_str, compress_type):
        """
        Method for writing bytes directly to the archive.

        Example:
            Exercise Archive.writestr through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param arcname: Value supplied for arcname under the utility contract.
        :param bytes_str: Value supplied for bytes str under the utility contract.
        :param compress_type: Value supplied for compress type under the utility contract.
        :return: None; the operation mutates state, writes output or performs cleanup in
            place.
        """
        raise NotImplementedError

    def testarc(self):
        """
        Tests the archive to check that it's valid. Ideally reads all the files and checks them. Returns the name of the first bad file, or None.

        Example:
            Exercise Archive.testarc through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :return: None; the operation mutates state, writes output or performs cleanup in
            place.
        """
        raise NotImplementedError

    def close(self):
        """
        Write anything in memory to file and close up. You must call this method when you've finished working with a file to ensure that everything is written and the file can safely be finalized.

        Example:
            Exercise Archive.close through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :return: None; the operation mutates state, writes output or performs cleanup in
            place.
        """
        raise NotImplementedError

    def __enter__(self):
        """
        Allows use of this class as a context manager. Functions to ensure a call to close at the end of operations.

        Example:
            Exercise Archive.  enter   through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :return: None; the operation mutates state, writes output or performs cleanup in
            place.
        """
        pass

    def __exit__(self, exc_type=None, exc_val=None, exc_tb=None, *args):
        """
        Ensures that self.close() is called at the end of operations.

        Example:
            Exercise Archive.  exit   through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param exc_type: Value supplied for exc type under the utility contract.
        :param exc_val: Value supplied for exc val under the utility contract.
        :param exc_tb: Value supplied for exc tb under the utility contract.
        :return: None; the operation mutates state, writes output or performs cleanup in
            place.
        """
        self.close()
