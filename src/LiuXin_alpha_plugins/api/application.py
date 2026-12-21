"""Experimental author hooks; lifecycle execution and resource ownership stay with the host."""

__stability__ = "experimental"
from collections.abc import Sequence
from contextlib import AbstractContextManager
from dataclasses import dataclass
from typing import Any, Protocol, Self


@dataclass(frozen=True, slots=True)
class ApplicationPluginDeclaration:
    """
    Proposed passive identity, not an installation or entry-point manifest.

    Construction performs no host validation.

    Example:
        Run ``python -m liuxin_api_example.contract_walkthrough application-lifecycle``
        for a standalone demonstration; see docs/contracts/application.md.


    :ivar name: Plugin identity supplied for host validation.
    :ivar version: Three-part plugin version tuple.
    :ivar description: Human-readable plugin description.
    :ivar author: Human-readable author attribution.
    :ivar supported_platforms: Host platform selectors advertised by the plugin.
    :ivar priority: Priority used by the host when ordering plugins.
    :ivar can_be_disabled: Whether the declaration advertises disabling support.
    """

    name: str
    version: tuple[int, int, int] = (0, 0, 1)
    description: str = ""
    author: str = ""
    supported_platforms: frozenset[str] = frozenset({"windows", "osx", "linux"})
    priority: int = 1
    can_be_disabled: bool = True


class ApplicationPlugin(Protocol):
    """
    Author-facing hooks of the retained application plugin base.

    initialize/shutdown are called by the owning runtime. The runtime serializes
    operations and retires plugins after callbacks finish. No default executor
    is supplied here; implementing these hooks alone does not make a loadable ZIP.

    No base implementation is provided. Implement hooks structurally and let
    the owning host decide activation, shutdown ordering and error presentation.

    Example:
        Run ``python -m liuxin_api_example.contract_walkthrough application-lifecycle``
        for a standalone demonstration; see docs/contracts/application.md.
    """

    def initialize(self) -> None:
        """
        Prepare plugin-owned state when the host activates this instance.

        Do not start a second application or retain invocation-scoped services. Report
        initialization failures to the host; it decides whether activation can continue.


        :return: ``None``.
        """
        ...

    def shutdown(self) -> None:
        """
        Release resources allocated by this plugin after callbacks have drained.

        Leave borrowed host services open. Implement repeat-safe cleanup if the owning
        host can retry retirement; this protocol supplies no lifecycle executor.


        :return: ``None``.
        """
        ...

    def customization_help(self, gui: bool = False) -> str:
        """
        Return help text for the customization setting.

        gui selects the presentation context; the host decides how to render the text.
        This hook must not itself display a dialog or persist preferences.


        :param gui: Whether the host will present the help in a graphical interface.
        :return: Help text for the customization setting.
        """
        ...

    def cli_main(self, args: Sequence[str]) -> None:
        """
        Execute this plugin's command with args supplied by its owning CLI.

        The host owns argument dispatch and error presentation. Returning None does
        not define an exit-code protocol; propagate failures for the host to handle.


        :param args: Command arguments supplied by the owning CLI.
        :return: ``None``.
        """
        ...


class PluginResources(Protocol):
    """
    Borrowed runtime services; resource bytes outlive an operation, handles do not.

    The returned context manager is a service offered by a host adapter. Plugin
    authors must not confuse declaring this port with implementing a ZIP loader.

    Example:
        Run ``python -m liuxin_api_example.contract_walkthrough application-lifecycle``
        for a standalone demonstration; see docs/contracts/application.md.
    """

    def load_resources(self, names: list[str]) -> dict[str, bytes]:
        """
        Return bytes indexed by the requested relative resource names.

        The host owns package/ZIP access and its missing-resource policy. Returned
        bytes may be retained; no open file or extracted-directory ownership transfers.


        :param names: Relative resource names to read from the plugin package.
        :return: Bytes indexed by the requested relative resource names.
        """
        ...

    def operation(self, **attributes: object) -> AbstractContextManager[Self]:
        """
        Enter a host-managed callback scope with temporary attributes.

        Use the returned context manager in a with statement. The host serializes
        access, restores attributes and controls resource lifetime even on exceptions;
        this declaration does not implement those protections.


        :param attributes: Temporary attributes to restore when the callback scope
            exits.
        :return: Context manager that scopes temporary attributes and restores them on
            exit.
        """
        ...


class PluginSettings[WidgetT](Protocol):
    """
    Optional configuration hooks. The GUI and its widget lifetime are host-owned.

    WidgetT is the concrete UI widget type supplied by the owning application.

    Example:
        Run ``python -m liuxin_api_example.contract_walkthrough application-lifecycle``
        for a standalone demonstration; see docs/contracts/application.md.
    """

    def config_widget(self) -> WidgetT:
        """
        Build a configuration widget for the owning GUI.

        WidgetT is the host-specific widget type. Creation does not save settings;
        the host owns display, disposal and the UI thread.


        :return: Configuration widget whose lifetime is owned by the GUI.
        """
        ...

    def save_settings(self, config_widget: WidgetT) -> None:
        """
        Validate and save the values from config_widget through host services.

        The widget is borrowed for this callback. Report validation failures without
        claiming that partial writes were rolled back; persistence policy is host-owned.


        :param config_widget: Borrowed widget containing values to validate and save.
        :return: ``None``.
        """
        ...


class PluginHostUnavailable(RuntimeError):
    """
    Report that a plugin needs a host service and has no host.

    This happens when a plugin was created
    outside :func:`LiuXin_alpha_plugins.application.plugin_services`, or when its host
    does not supply the service requested.
    """


class PluginRuntimeAPI(Protocol):
    """
    Provide the host services that native plugins cannot supply for themselves.

    :class:`LiuXin_alpha_plugins.application.PluginBase` and its subclasses capture one
    of these when they are created and pass themselves back as ``plugin`` on each call.
    Plugin authors do not call it directly; a host implements it.

    The long method names are ``<module>_<class>_<method>``: each one carries out the
    plugin method it is named after. ``Source``, ``CatalogPlugin`` and similar are the
    host's older names for ``SourceBase``, ``CatalogPluginBase`` and so on.
    """

    def preferences(self, plugin: object) -> object:
        """
        Open the plugin's stored preferences.

        Called while the plugin is being created, before :meth:`initialize_plugin`.


        :param plugin: Plugin being created; its ``name`` identifies the stored values.
        :return: Preferences object, kept as ``plugin.settings``.
        """
        ...

    def initialize_plugin(self, plugin: object) -> None:
        """
        Set up whatever the host needs to track on the new instance, such as its lock.

        This is not the plugin's own ``initialize`` hook, which the host calls later.


        :param plugin: Plugin at the end of its construction.
        :return: None.
        """
        ...

    def retire(self, plugin: object) -> None:
        """
        Stop new calls into the plugin, wait for running ones, then shut it down.

        The plugin's ``shutdown`` hook runs at most once, even if retirement is
        requested again.


        :param plugin: Plugin to retire.
        :return: None.
        """
        ...

    def _zip_execution(
        self, plugin: object, *, current: bool = True
    ) -> AbstractContextManager[object]:
        """
        Keep a ZIP plugin's package loaded while its code runs.


        :param plugin: Plugin about to be called.
        :param current: Require the plugin to come from the currently loaded version of
            its package. Pass False to let an outdated plugin finish or shut down.
        :return: Context manager held during the call. It does nothing for a plugin that
            did not come from a ZIP.
        """
        ...

    def operation(
        self, plugin: object, **attributes: object
    ) -> AbstractContextManager[object]:
        """
        Run one call into the plugin with exclusive access to it.


        :param plugin: Plugin to call.
        :param attributes: Attributes to set on the plugin for this call; the previous
            values return afterwards, even after an error.
        :return: Context manager that yields the plugin.
        """
        ...

    def load_resources(self, plugin: object, names: list[str]) -> dict[str, bytes]:
        """
        Read named files from the plugin's ZIP package.


        :param plugin: Plugin whose package is read.
        :param names: Paths inside the ZIP.
        :return: Contents of the files that were found, keyed by name. Names that are
            absent from the ZIP are left out.
        """
        ...

    def temporary_file(self, suffix: str) -> object:
        """
        Create a temporary file that outlives the call which made it.


        :param suffix: Ending for the file name, such as ``".epub"``.
        :return: Open file object.
        """
        ...

    def __enter__(self, plugin: object, *args: object, **kwargs: object) -> None:
        """
        Begin a call into the plugin and make its packaged modules importable.


        :param plugin: Plugin being entered.
        :param args: Extra arguments given to the plugin's ``__enter__``.
        :param kwargs: Extra keyword arguments given to the plugin's ``__enter__``.
        :return: None.
        """
        ...

    def __exit__(self, plugin: object, *args: object) -> None:
        """
        End the call begun by the matching :meth:`__enter__` and undo its import setup.


        :param plugin: Plugin being left.
        :param args: The usual exception type, value and traceback.
        :return: None, so an exception raised in the block continues.
        """
        ...

    def conversion_InputFormatPlugin_call(
        self,
        plugin: Any,
        stream: Any,
        options: Any,
        file_ext: Any,
        log: Any,
        accelerators: Any,
        output_dir: Any,
    ) -> Any:
        """
        Run an input plugin's ``convert`` inside an empty working folder.

        The contents of ``output_dir`` are deleted first, and it becomes the current
        directory for the duration of the call.


        :param plugin: Input plugin to run.
        :param stream: Open book to convert, borrowed from the caller.
        :param options: Conversion options.
        :param file_ext: Lower-case extension of the book, without a dot.
        :param log: Conversion log.
        :param accelerators: Optional faster helpers offered by the host.
        :param output_dir: Folder to empty and convert into.
        :return: Whatever ``convert`` returned: an OPF path or a parsed book.
        """
        ...

    def metadata_sources_Source_get_prefs(self, plugin: Any) -> Any:
        """
        Return a metadata source's preferences as a dictionary-like object.


        :param plugin: Metadata source.
        :return: Preferences with a ``defaults`` mapping. Repeated calls return the same
            object.
        """
        ...

    def metadata_sources_Source_user_agent(self, plugin: Any) -> Any:
        """
        Choose the ``User-Agent`` header for a source's requests.


        :param plugin: Metadata source.
        :return: Header value.
        """
        ...

    def metadata_sources_Source_create_browser(self, plugin: Any) -> Any:
        """
        Create an HTTP browser set up for a metadata source.

        The source's certificate, compression and header settings are applied.


        :param plugin: Metadata source.
        :return: New browser object.
        """
        ...

    def metadata_sources_Source_identify_results_keygen(
        self, plugin: Any, title=None, authors=None, identifiers={}
    ) -> Any:
        """
        Build the sort key that ranks one source's search results.


        :param plugin: Metadata source that produced the results.
        :param title: Title searched for.
        :param authors: Author names searched for.
        :param identifiers: Identifiers searched for.
        :return: Function taking a metadata result and returning its sort key; the best
            match sorts first.
        """
        ...

    def native_families_CatalogPlugin_search_sort_db(
        self, plugin: Any, db, opts
    ) -> Any:
        """
        Search and sort the library, then read the matching books.


        :param plugin: Catalogue plugin asking for the books.
        :param db: Library database.
        :param opts: Catalogue options holding the search, sort field and book IDs.
        :return: Book data, one mapping per book.
        """
        ...

    def native_families_CatalogPlugin_get_output_fields(
        self, plugin: Any, db, opts
    ) -> Any:
        """
        Work out which fields a catalogue should contain.


        :param plugin: Catalogue plugin asking for the fields.
        :param db: Library database, which supplies the custom fields.
        :param opts: Catalogue options holding the requested fields.
        :return: Field names in output order.
        """
        ...

    def native_families_CatalogPlugin_initialize(self, plugin: Any) -> Any:
        """
        Unpack an external catalogue plugin's interface files.


        :param plugin: Catalogue plugin being initialized.
        :return: None; the folder is stored as ``plugin.resources_path``.
        """
        ...

    def native_families_InterfaceActionBase_load_actual_plugin(
        self, plugin: Any, gui
    ) -> Any:
        """
        Import and create the object behind an interface action, once.


        :param plugin: Interface action to load.
        :param gui: Main window of the host application.
        :return: The action object. Later calls return the same one.
        """
        ...

    def native_families_PreferencesPlugin_create_widget(
        self, plugin: Any, parent=None
    ) -> Any:
        """
        Import and create a preferences page.


        :param plugin: Preferences plugin to load.
        :param parent: Parent widget, or None.
        :return: New widget.
        """
        ...

    def native_families_StoreBase_load_actual_plugin(self, plugin: Any, gui) -> Any:
        """
        Import and create the object behind an ebook store plugin.


        :param plugin: Store plugin to load.
        :param gui: Main window of the host application.
        :return: New store object, also kept as ``plugin.actual_plugin_object``.
        """
        ...

    def source_log_exception(self, *args: Any) -> None:
        """
        Write a metadata source's handled exception to the host log.


        :param args: Message, exception, level name, then ``(label, value)`` pairs
            giving context.
        :return: None.
        """
        ...


class PluginPreferences:
    """
    Hold default preference values for one plugin instance.

    This is only a place for defaults; it stores nothing on disk. Saved values are
    reached through ``PluginBase.settings``.


    :ivar defaults: Default value for each preference name.
    """

    def __init__(self) -> None:
        """
        Start with no defaults.


        :return: None.
        """
        self.defaults: dict[str, Any] = {}
