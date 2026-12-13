# Contracts adapted from calibre customize/__init__.py via LiuXin-alpha.
# Copyright Kovid Goyal and calibre contributors. GPL-3.0-only.

"""Experimental author hooks; lifecycle execution and resource ownership stay with the host."""

__stability__ = "experimental"

from collections.abc import Sequence
from contextlib import AbstractContextManager
from dataclasses import dataclass
from typing import Protocol, Self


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
