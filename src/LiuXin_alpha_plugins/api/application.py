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
    """An operation requires a runtime that was not supplied by the owner."""


class PluginRuntimeAPI(Protocol):
    """Borrowed services captured by a native plugin; the host owns all effects."""

    def preferences(self, plugin: object) -> object:
        """
        Delegate preferences to the captured owning host.

        :param plugin: Plugin instance borrowing these services for its captured host lifetime.
        :return: The result of the documented operation; borrowed services remain host-owned.
        """
        ...

    def initialize_plugin(self, plugin: object) -> None:
        """
        Delegate initialize plugin to the captured owning host.

        :param plugin: Plugin instance borrowing these services for its captured host lifetime.
        :return: The result of the documented operation; borrowed services remain host-owned.
        """
        ...

    def retire(self, plugin: object) -> None:
        """
        Delegate retire to the captured owning host.

        :param plugin: Plugin instance borrowing these services for its captured host lifetime.
        :return: The result of the documented operation; borrowed services remain host-owned.
        """
        ...

    def _zip_execution(
        self, plugin: object, *, current: bool = True
    ) -> AbstractContextManager[object]:
        """
        Delegate zip execution to the captured owning host.

        :param plugin: Plugin instance borrowing these services for its captured host lifetime.
        :param current: Whether ZIP admission must require the currently published generation.
        :return: The result of the documented operation; borrowed services remain host-owned.
        """
        ...

    def operation(
        self, plugin: object, **attributes: object
    ) -> AbstractContextManager[object]:
        """
        Delegate operation to the captured owning host.

        :param plugin: Plugin instance borrowing these services for its captured host lifetime.
        :param attributes: Temporary callback attributes restored when the operation exits.
        :return: The result of the documented operation; borrowed services remain host-owned.
        """
        ...

    def load_resources(self, plugin: object, names: list[str]) -> dict[str, bytes]:
        """
        Delegate load resources to the captured owning host.

        :param plugin: Plugin instance borrowing these services for its captured host lifetime.
        :param names: Relative resource names to read from the owning plugin package.
        :return: The result of the documented operation; borrowed services remain host-owned.
        """
        ...

    def temporary_file(self, suffix: str) -> object:
        """
        Delegate temporary file to the captured owning host.

        :param suffix: Suffix for a host-owned persistent temporary output file.
        :return: The result of the documented operation; borrowed services remain host-owned.
        """
        ...

    def __enter__(self, plugin: object, *args: object, **kwargs: object) -> None:
        """
        Delegate enter to the captured owning host.

        :param plugin: Plugin instance borrowing these services for its captured host lifetime.
        :param args: Positional inputs forwarded unchanged to the owning legacy hook.
        :param kwargs: Keyword inputs forwarded unchanged to the owning legacy hook.
        :return: The result of the documented operation; borrowed services remain host-owned.
        """
        ...

    def __exit__(self, plugin: object, *args: object) -> None:
        """
        Delegate exit to the captured owning host.

        :param plugin: Plugin instance borrowing these services for its captured host lifetime.
        :param args: Positional inputs forwarded unchanged to the owning legacy hook.
        :return: The result of the documented operation; borrowed services remain host-owned.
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
        Delegate conversion InputFormatPlugin call to the captured owning host.

        :param plugin: Plugin instance borrowing these services for its captured host lifetime.
        :param stream: Borrowed input stream; ownership remains with the caller.
        :param options: Host-selected conversion options.
        :param file_ext: Input format extension.
        :param log: Caller-provided progress and diagnostic sink.
        :param accelerators: Host-supplied optional conversion helpers.
        :param output_dir: Workspace managed by the host conversion runtime.
        :return: The result of the documented operation; borrowed services remain host-owned.
        """
        ...

    def metadata_sources_Source_get_prefs(self, plugin: Any) -> Any:
        """
        Delegate metadata sources Source get prefs to the captured owning host.

        :param plugin: Plugin instance borrowing these services for its captured host lifetime.
        :return: The result of the documented operation; borrowed services remain host-owned.
        """
        ...

    def metadata_sources_Source_user_agent(self, plugin: Any) -> Any:
        """
        Delegate metadata sources Source user agent to the captured owning host.

        :param plugin: Plugin instance borrowing these services for its captured host lifetime.
        :return: The result of the documented operation; borrowed services remain host-owned.
        """
        ...

    def metadata_sources_Source_create_browser(self, plugin: Any) -> Any:
        """
        Delegate metadata sources Source create browser to the captured owning host.

        :param plugin: Plugin instance borrowing these services for its captured host lifetime.
        :return: The result of the documented operation; borrowed services remain host-owned.
        """
        ...

    def metadata_sources_Source_identify_results_keygen(
        self, plugin: Any, title=None, authors=None, identifiers={}
    ) -> Any:
        """
        Delegate metadata sources Source identify results keygen to the captured owning host.

        :param plugin: Plugin instance borrowing these services for its captured host lifetime.
        :param title: Supplied title for source matching.
        :param authors: Supplied author names for source matching.
        :param identifiers: Supplied source identifiers for matching.
        :return: The result of the documented operation; borrowed services remain host-owned.
        """
        ...

    def native_families_CatalogPlugin_search_sort_db(
        self, plugin: Any, db, opts
    ) -> Any:
        """
        Delegate native families CatalogPlugin search sort db to the captured owning host.

        :param plugin: Plugin instance borrowing these services for its captured host lifetime.
        :param db: Borrowed application database.
        :param opts: Host-selected operation options.
        :return: The result of the documented operation; borrowed services remain host-owned.
        """
        ...

    def native_families_CatalogPlugin_get_output_fields(
        self, plugin: Any, db, opts
    ) -> Any:
        """
        Delegate native families CatalogPlugin get output fields to the captured owning host.

        :param plugin: Plugin instance borrowing these services for its captured host lifetime.
        :param db: Borrowed application database.
        :param opts: Host-selected operation options.
        :return: The result of the documented operation; borrowed services remain host-owned.
        """
        ...

    def native_families_CatalogPlugin_initialize(self, plugin: Any) -> Any:
        """
        Delegate native families CatalogPlugin initialize to the captured owning host.

        :param plugin: Plugin instance borrowing these services for its captured host lifetime.
        :return: The result of the documented operation; borrowed services remain host-owned.
        """
        ...

    def native_families_InterfaceActionBase_load_actual_plugin(
        self, plugin: Any, gui
    ) -> Any:
        """
        Delegate native families InterfaceActionBase load actual plugin to the captured owning host.

        :param plugin: Plugin instance borrowing these services for its captured host lifetime.
        :param gui: Whether the owning surface is graphical.
        :return: The result of the documented operation; borrowed services remain host-owned.
        """
        ...

    def native_families_PreferencesPlugin_create_widget(
        self, plugin: Any, parent=None
    ) -> Any:
        """
        Delegate native families PreferencesPlugin create widget to the captured owning host.

        :param plugin: Plugin instance borrowing these services for its captured host lifetime.
        :param parent: Borrowed parent widget from the owning surface.
        :return: The result of the documented operation; borrowed services remain host-owned.
        """
        ...

    def native_families_StoreBase_load_actual_plugin(self, plugin: Any, gui) -> Any:
        """
        Delegate native families StoreBase load actual plugin to the captured owning host.

        :param plugin: Plugin instance borrowing these services for its captured host lifetime.
        :param gui: Whether the owning surface is graphical.
        :return: The result of the documented operation; borrowed services remain host-owned.
        """
        ...

    def source_log_exception(self, *args: Any) -> None:
        """
        Delegate source log exception to the captured owning host.

        :param args: Positional inputs forwarded unchanged to the owning legacy hook.
        :return: The result of the documented operation; borrowed services remain host-owned.
        """
        ...


class PluginPreferences:
    """Store the mutable preference defaults associated with one plugin instance."""

    def __init__(self) -> None:
        """
        Delegate init to the captured owning host.


        :return: None.
        """
        self.defaults: dict[str, Any] = {}
