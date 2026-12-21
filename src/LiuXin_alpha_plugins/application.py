"""
Provide the base class for native plugins and connect it to a host.

A native plugin subclasses :class:`PluginBase` or one of its family bases. The host
creates each plugin inside :func:`plugin_services`, and the plugin keeps that host's
services for the rest of its life. Without a host a plugin can still be created, but any
method that needs one raises :class:`PluginHostUnavailable`.

Extracted from LiuXin-alpha; calibre attribution is retained below.
"""

from __future__ import annotations

from LiuXin_alpha_plugins.api.application import PluginPreferences as PluginPreferences

__stability__ = "experimental"
__license__ = "GPL v3"
__copyright__ = "2008, Kovid Goyal <kovid at kovidgoyal.net>"
import pathlib
from collections.abc import Collection
from contextlib import AbstractContextManager, contextmanager
from contextvars import ContextVar
from typing import Any, Iterator, cast

from LiuXin_alpha_plugins.api.application import PluginHostUnavailable, PluginRuntimeAPI


def _translate(value: str) -> str:
    """
    Return the text unchanged.

    This marks text that a host may translate, without making the SDK depend on a
    translation library.


    :param value: Text to mark.
    :return: The same text.
    """
    return value


_ = _translate
_current_runtime: ContextVar[PluginRuntimeAPI | None] = ContextVar(
    "plugin_runtime", default=None
)


def current_plugin_services() -> PluginRuntimeAPI | None:
    """
    Return the services offered to plugins being created now.


    :return: The host services from the innermost :func:`plugin_services` block, or None
        outside any block.
    """
    return _current_runtime.get()


@contextmanager
def plugin_services(runtime: PluginRuntimeAPI) -> Iterator[None]:
    """
    Offer a host's services to every plugin created inside a ``with`` block.

    Plugins keep the services they were created with, so they go on using them after the
    block ends. Blocks can be nested, and each thread or task has its own.


    :param runtime: Services to offer.
    :return: Context manager; the previous services return when it exits.
    """
    token = _current_runtime.set(runtime)
    try:
        yield
    finally:
        _current_runtime.reset(token)


class PluginBase:
    """
    Give native plugins an identity, a lifecycle and access to host services.

    Subclass one of the family bases where one fits. The host creates the instance,
    calls :meth:`initialize`, runs its operations through :meth:`operation`, and finally
    calls :meth:`retire`, which leads to :meth:`shutdown`.

    Several methods keep calibre's names and raise :class:`NotImplementedError` until a
    subclass provides them; for :meth:`customization_help`, that error means "nothing to
    customize".


    :ivar supported_platforms: Platforms the plugin runs on: ``"windows"``, ``"osx"`` or
        ``"linux"``. The base lists none.
    :ivar name: Name shown to users. It also identifies the plugin's stored preferences.
    :ivar version: Version as three integers.
    :ivar description: One-line description shown to users.
    :ivar author: Author shown to users.
    :ivar priority: Order among plugins that could do the same work; the highest runs
        first.
    :ivar minimum_calibre_version: Oldest calibre version supported, kept for calibre
        plugins.
    :ivar can_be_disabled: Whether users may turn the plugin off.
    :ivar plugin_type: Family name under which the plugin is listed.
    :ivar preference_fields: Declared preference schema, or None if the plugin has none.
    :ivar preference_application_keys: Application preferences this plugin asks to read.
    :ivar preference_schema_version: Version of the plugin's stored preference layout.
    """

    supported_platforms: Collection[str] = []
    name = "Trivial Plugin"
    version = (1, 0, 0)
    description = _("Does absolutely nothing")
    author = _("Unknown")
    priority = 1
    minimum_calibre_version = (0, 4, 118)
    can_be_disabled = True
    plugin_type = _("Base")
    preference_fields: dict[str, Any] | None = None
    preference_application_keys: tuple[str, ...] = ()
    preference_schema_version = 1

    def __init__(self, plugin_path: str | pathlib.Path | None) -> None:
        """
        Record where the plugin came from and take the current host's services.

        Subclasses that override this must call it. ``self.settings`` holds the stored
        preferences, or None without a host; ``self.prefs`` holds calibre-style defaults
        only.


        :param plugin_path: The plugin's ZIP file, or None for a plugin that is not
            packaged as a ZIP.
        :return: None.
        """
        self.plugin_path = plugin_path
        self.site_customization = None
        self._runtime = current_plugin_services()
        self.settings = (
            self._runtime.preferences(self) if self._runtime is not None else None
        )
        self.prefs = PluginPreferences()
        if self._runtime is not None:
            self._runtime.initialize_plugin(self)

    def initialize(self) -> None:
        """
        Prepare the plugin for use, once, after the host has created it.

        The default does nothing. Override it for setup that needs host services or may
        fail.


        :return: None.
        """

    def shutdown(self) -> None:
        """
        Release what the plugin acquired, before the host discards it.

        The default does nothing. The host calls this through :meth:`retire`, once
        running operations have finished. It is called even if :meth:`initialize` failed
        partway, so do not assume that setup completed.


        :return: None.
        """

    def retire(self) -> None:
        """
        Ask the host to stop using this plugin and shut it down.


        :return: None.
        :raises PluginHostUnavailable: If the plugin has no host.
        """
        return self._require_runtime().retire(self)

    def _zip_execution(self, *, current: bool = True):
        """
        Ask the host to keep this plugin's ZIP package loaded during a call.


        :param current: Require the plugin to belong to the currently loaded package
            version.
        :return: Context manager supplied by the host.
        :raises PluginHostUnavailable: If the plugin has no host.
        """
        return self._require_runtime()._zip_execution(self, current=current)

    def operation(self, **attributes: Any) -> AbstractContextManager[PluginBase]:
        """
        Run a block with exclusive access to the plugin and temporary attributes.

        Hosts call shared plugins through this, for example ``with
        reader.operation(quick=True) as active:``. The attributes return to their
        previous values when the block ends, even after an error.


        :param attributes: Attributes to set for the duration of the block.
        :return: Context manager that yields this plugin.
        :raises PluginHostUnavailable: If the plugin has no host.
        """
        return cast(
            AbstractContextManager[PluginBase],
            self._require_runtime().operation(self, **attributes),
        )

    def config_widget(self) -> Any:
        """
        Create the plugin's settings widget.


        :return: A widget that :meth:`save_settings` can read back.
        :raises NotImplementedError: If the plugin has no settings widget; this is the
            default.
        """
        raise NotImplementedError

    def save_settings(self, config_widget: Any) -> None:
        """
        Store the choices made in the plugin's settings widget.


        :param config_widget: Widget returned earlier by :meth:`config_widget`.
        :return: None.
        :raises NotImplementedError: If the plugin has no settings widget; this is the
            default.
        """
        raise NotImplementedError

    def do_user_config(self, parent: Any = None) -> Any:
        """
        Show the plugin's settings to the user, in whichever interface is running.


        :param parent: Parent window for a dialog, or None.
        :return: Defined by the implementation; in calibre, whether the user accepted
            the changes.
        :raises NotImplementedError: Unless a subclass or the host supplies this.
        """
        raise NotImplementedError

    def pyqt5_do_user_config(self, parent: Any = None) -> Any:
        """
        Show the plugin's settings in a Qt dialog.


        :param parent: Parent window for the dialog, or None.
        :return: Defined by the implementation; in calibre, whether the user accepted
            the changes.
        :raises NotImplementedError: Unless a subclass or the host supplies this.
        """
        raise NotImplementedError

    def command_line_do_user_config(self, parent: Any = None) -> Any:
        """
        Ask for the plugin's settings on the command line.


        :param parent: Accepted so that the signature matches the dialog version.
        :return: Defined by the implementation.
        :raises NotImplementedError: Unless a subclass or the host supplies this.
        """
        raise NotImplementedError

    def load_resources(self, names: list[str]) -> dict[str, bytes]:
        """
        Read files packed in the plugin's own ZIP.


        :param names: Paths inside the ZIP.
        :return: Contents of the files that were found, keyed by name. Check for missing
            names; they do not raise.
        :raises PluginHostUnavailable: If the plugin has no host.
        :raises ValueError: If the plugin was not loaded from a ZIP.
        """
        return self._require_runtime().load_resources(self, names)

    def customization_help(self, gui: bool = False) -> str | None:
        """
        Explain what the user can type to customize this plugin.

        A customizable plugin overrides this. The text the user enters is then available
        as ``self.site_customization``.


        :param gui: Whether the text is for the graphical interface, where it may be
            HTML.
        :return: Help text.
        :raises NotImplementedError: If the plugin cannot be customized; this is the
            default.
        """
        raise NotImplementedError

    @staticmethod
    def temporary_file(suffix: str) -> Any:
        """
        Create a temporary file that outlives the call which made it.

        Being static, this uses the :func:`plugin_services` block it is called in, not
        the services captured by an instance.


        :param suffix: Ending for the file name, such as ``".epub"``.
        :return: Open file object created by the host.
        :raises PluginHostUnavailable: Outside a :func:`plugin_services` block.
        """
        runtime = current_plugin_services()
        if runtime is None:
            raise PluginHostUnavailable("Temporary files require an owning host")
        return runtime.temporary_file(suffix)

    def is_customizable(self) -> bool:
        """
        Return whether the plugin offers customization, judged by its help text.


        :return: False only when :meth:`customization_help` raises
            :class:`NotImplementedError`.
        """
        try:
            self.customization_help()
            return True
        except NotImplementedError:
            return False

    def __enter__(self, *args: Any, **kwargs: Any) -> None:
        """
        Make modules inside the plugin's ZIP importable for a ``with`` block.

        This returns None, so ``with plugin as p`` does not bind the plugin.
        Prefer :meth:`operation`, which does.


        :param args: Passed to the host unchanged.
        :param kwargs: Passed to the host unchanged.
        :return: None.
        :raises PluginHostUnavailable: If the plugin has no host.
        """
        return self._require_runtime().__enter__(self, *args, **kwargs)

    def __exit__(self, *args: Any) -> None:
        """
        Undo the import setup made by the matching :meth:`__enter__`.


        :param args: The usual exception type, value and traceback.
        :return: None, so an exception raised in the block continues.
        :raises PluginHostUnavailable: If the plugin has no host.
        """
        return self._require_runtime().__exit__(self, *args)

    def cli_main(self, args: Any) -> None:
        """
        Run the plugin's own command-line command.


        :param args: Arguments following the plugin's name on the command line.
        :return: None.
        :raises NotImplementedError: If the plugin has no command; this is the default.
        """
        raise NotImplementedError(
            f"The {self.name} plugin has no command line interface"
        )

    def _require_runtime(self) -> PluginRuntimeAPI:
        """
        Return the host services captured at construction.


        :return: The host services.
        :raises PluginHostUnavailable: If the plugin was created without a host.
        """
        if self._runtime is None:
            raise PluginHostUnavailable("This plugin operation requires an owning host")
        return self._runtime
