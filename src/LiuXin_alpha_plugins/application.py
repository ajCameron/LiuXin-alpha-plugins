"""
Native plugin defaults with explicitly captured, borrowed host services.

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
    return value


_ = _translate
_current_runtime: ContextVar[PluginRuntimeAPI | None] = ContextVar(
    "plugin_runtime", default=None
)


def current_plugin_services() -> PluginRuntimeAPI | None:
    """Read the explicitly scoped constructor service, without creating a host."""
    return _current_runtime.get()


@contextmanager
def plugin_services(runtime: PluginRuntimeAPI) -> Iterator[None]:
    """Supply services for construction; instances capture them for their lifetime."""
    token = _current_runtime.set(runtime)
    try:
        yield
    finally:
        _current_runtime.reset(token)


class PluginBase:
    """Base lifecycle and resource contract shared by all LiuXin plugin families."""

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
        """Initialize the plugin after discovery."""

    def shutdown(self) -> None:
        """
        Release instance resources, including resources from partial initialization.

        Hosts call this through ``retire`` after admitted synchronous operations
        finish. Implementations must tolerate incomplete initialization. This is
        separate from a format/archive's per-operation ``close`` method.
        """

    def retire(self) -> None:
        return self._require_runtime().retire(self)

    def _zip_execution(self, *, current: bool = True):
        return self._require_runtime()._zip_execution(self, current=current)

    def operation(self, **attributes: Any) -> AbstractContextManager[PluginBase]:
        return cast(
            AbstractContextManager[PluginBase],
            self._require_runtime().operation(self, **attributes),
        )

    def config_widget(self) -> Any:
        """Return a custom configuration widget when the plugin provides one."""
        raise NotImplementedError

    def save_settings(self, config_widget: Any) -> None:
        """Persist settings supplied by a plugin configuration widget."""
        raise NotImplementedError

    def do_user_config(self, parent: Any = None) -> Any:
        """Run the environment-selected configuration interface."""
        raise NotImplementedError

    def pyqt5_do_user_config(self, parent: Any = None) -> Any:
        """Run the PyQt configuration interface."""
        raise NotImplementedError

    def command_line_do_user_config(self, parent: Any = None) -> Any:
        """Run the command-line configuration interface."""
        raise NotImplementedError

    def load_resources(self, names: list[str]) -> dict[str, bytes]:
        return self._require_runtime().load_resources(self, names)

    def customization_help(self, gui: bool = False) -> str | None:
        """Return help for the plugin's supported customization values."""
        raise NotImplementedError

    @staticmethod
    def temporary_file(suffix: str) -> Any:
        runtime = current_plugin_services()
        if runtime is None:
            raise PluginHostUnavailable("Temporary files require an owning host")
        return runtime.temporary_file(suffix)

    def is_customizable(self) -> bool:
        """Return whether the plugin implements customization help."""
        try:
            self.customization_help()
            return True
        except NotImplementedError:
            return False

    def __enter__(self, *args: Any, **kwargs: Any) -> None:
        return self._require_runtime().__enter__(self, *args, **kwargs)

    def __exit__(self, *args: Any) -> None:
        return self._require_runtime().__exit__(self, *args)

    def cli_main(self, args: Any) -> None:
        """Run the plugin command-line entry point when implemented."""
        raise NotImplementedError(
            f"The {self.name} plugin has no command line interface"
        )

    def _require_runtime(self) -> PluginRuntimeAPI:
        """Return the captured host service or fail before acquiring resources."""
        if self._runtime is None:
            raise PluginHostUnavailable("This plugin operation requires an owning host")
        return self._runtime
