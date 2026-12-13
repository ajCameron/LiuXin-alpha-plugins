# Contracts adapted from calibre customize/__init__.py via LiuXin-alpha.
# Copyright Kovid Goyal and calibre contributors. GPL-3.0-only.

"""Experimental optional application/GUI hooks; importable without Qt or a GUI runtime."""

__stability__ = "experimental"

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from typing import Protocol

from LiuXin_alpha_plugins.api.execution import InvocationContext


class InterfaceAction[HostT, ActionT](Protocol):
    """
    Declare an action loader using explicit HostT and ActionT types.

    This port requires an owning GUI; it does not register menus or shortcuts.

    Example:
        Run ``python -m liuxin_api_example.contract_walkthrough interface-actions``
        for a standalone demonstration; see docs/contracts/application_ui.md.
    """

    def load_actual_plugin(self, gui: HostT) -> ActionT:
        """
        Construct or obtain an ActionT bound to the supplied gui.

        The GUI owns dispatch and disposal. Do not open a separate event loop or
        retain invocation-scoped objects beyond the action lifetime.


        :param gui: Borrowed graphical host to which the implementation is attached.
        :return: Action implementation attached to the borrowed GUI.
        """
        ...


class PreferencesPage[ParentT, WidgetT](Protocol):
    """
    Declare a preferences widget factory without importing a UI toolkit.

    ParentT and WidgetT identify the owning GUI's objects.

    Example:
        Run ``python -m liuxin_api_example.contract_walkthrough preferences-pages``
        for a standalone demonstration; see docs/contracts/application_ui.md.
    """

    def create_widget(self, parent: ParentT | None = None) -> WidgetT:
        """
        Create a WidgetT with the optional host-provided parent.

        Returning a widget does not register a preference category or commit changes.
        The owning GUI defines validation, saving and disposal.


        :param parent: Host-provided widget parent, or ``None`` when unparented.
        :return: New widget whose lifetime is owned by the GUI.
        """
        ...


class EbookStore[HostT, ShopT, WidgetT](Protocol):
    """
    An ebook shop UI extension, unrelated to storage StoreAPI.

    Example:
        Run ``python -m liuxin_api_example.contract_walkthrough ebook-store-ui``
        for a standalone demonstration; see docs/contracts/application_ui.md.
    """

    def load_actual_plugin(self, gui: HostT) -> ShopT:
        """
        Return a ShopT attached to the borrowed gui.

        This is an ebook-shopping UI hook, not a storage backend or a purchase
        authorization. The host owns the returned shop object's lifetime.


        :param gui: Borrowed graphical host to which the implementation is attached.
        :return: A ShopT attached to the borrowed gui.
        """
        ...

    def config_widget(self) -> WidgetT:
        """
        Create a WidgetT for shop configuration; the owning GUI displays it.

        Do not make purchases or persist settings merely by opening configuration.


        :return: New shop configuration widget owned by the GUI.
        """
        ...

    def save_settings(self, config_widget: WidgetT) -> None:
        """
        Validate values from the borrowed config_widget and save through the host.

        Validation and persistence failures propagate to the owning GUI.


        :param config_widget: Borrowed configuration widget containing the proposed
            settings.
        :return: ``None``.
        """
        ...

    def customization_help(self, gui: bool = False) -> str:
        """
        Return customization instructions suitable for the gui presentation flag.

        This is descriptive text; it does not open a shop or change its configuration.


        :param gui: Whether help will be presented in a graphical interface.
        :return: Customization instructions suitable for the gui presentation flag.
        """
        ...


class ViewerPlugin[UIT, MenuT, EventT, HitTestT](Protocol):
    """
    Declare viewer callbacks with explicit UI, menu, event and hit-test types.

    Callbacks borrow host objects; this protocol creates no viewer or event loop.

    Example:
        Run ``python -m liuxin_api_example.contract_walkthrough viewer-plugins``
        for a standalone demonstration; see docs/contracts/application_ui.md.
    """

    def load_fonts(self) -> None:
        """
        Load fonts into the owning viewer's resource context.

        Return None; this is a side-effect hook, not an iterable of font files.
        The viewer defines allowed resources and when they are released.


        :return: ``None``.
        """
        ...

    def load_javascript(self, evaljs: Callable[[str], object]) -> None:
        """
        Load script definitions by calling the borrowed evaljs callback.

        Only pass code trusted by the owning viewer. Loading and invocation are
        separate hooks; the SDK supplies no JavaScript runtime or sandbox.


        :param evaljs: Borrowed callback for evaluating script text in the viewer.
        :return: ``None``.
        """
        ...

    def run_javascript(self, evaljs: Callable[[str], object]) -> None:
        """
        Invoke previously loaded viewer behavior using evaljs.

        Do not retain the callback after the viewer lifetime. Evaluation failures
        follow the owning viewer's error policy.


        :param evaljs: Borrowed callback for evaluating script text in the viewer.
        :return: ``None``.
        """
        ...

    def customize_ui(self, ui: UIT) -> None:
        """
        Customize the borrowed ui object on the owning viewer's UI thread.

        UIT states the capabilities needed by the implementation; the SDK creates
        no widgets and transfers no ownership.


        :param ui: Borrowed viewer interface to customize on its UI thread.
        :return: ``None``.
        """
        ...

    def customize_context_menu(
        self, menu: MenuT, event: EventT, hit_test_result: HitTestT
    ) -> None:
        """
        Add actions using menu, event and hit_test_result from the viewer.

        These objects are borrowed for the callback. The host decides menu disposal
        and action dispatch; do not retain transient event/hit-test objects.


        :param menu: Borrowed context menu to which actions may be added.
        :param event: Borrowed event that requested the context menu.
        :param hit_test_result: Borrowed viewer result describing the clicked content.
        :return: ``None``.
        """
        ...


class LibraryClosed[DatabaseT](Protocol):
    """
    Notification hook; the host must specify which database reads remain legal.

    Example:
        Run ``python -m liuxin_api_example.contract_walkthrough library-closed-hooks``
        for a standalone demonstration; see docs/contracts/application_ui.md.
    """

    def run(self, db: DatabaseT) -> None:
        """
        Handle the owning library's close notification for db.

        Do not close db again. The host must specify which reads remain legal and
        whether this callback runs before or after connection shutdown.


        :param db: Borrowed database supplied during the library close notification.
        :return: ``None``.
        """
        ...


@dataclass(frozen=True, slots=True)
class EditorToolDeclaration:
    """
    New declaration proposal: the retained editor class defines no invocation API.

    The owning editor still needs to define command dispatch, document access and
    undo/redo. This value must not be interpreted as an executable editor plugin.

    Neither field supplies an executable command or undo/redo integration.

    Example:
        Run ``python -m liuxin_api_example.contract_walkthrough editor-tools``
        for a standalone demonstration; see docs/contracts/application_ui.md.


    :ivar name: Proposed tool identifier, without an invocation binding.
    :ivar description: Human-readable description of the proposed tool.
    """

    name: str
    description: str = ""


@dataclass(frozen=True, slots=True)
class ActionDeclaration:
    """
    Passive action presentation; installation does not register anything.


    :ivar id: Host-scoped action identifier.
    :ivar label: Visible action label.
    :ivar shortcut: Suggested shortcut, subject to host conflict resolution.
    """

    id: str
    label: str
    shortcut: str | None


class ActionRegistration(Protocol):
    """
    Owned registration handle. Closing removes contribution callbacks.
    """

    def close(self) -> None:
        """
        Remove the registration idempotently after active callbacks drain.


        :return: None.
        """
        ...


class ActionContext[SelectionT](Protocol):
    """
    Borrowed UI services. All methods are called on the owning UI thread.
    """

    @property
    def invocation(self) -> InvocationContext:
        """
        Return action invocation services.


        :return: Borrowed invocation context.
        """
        ...

    def selection(self) -> Sequence[SelectionT]:
        """
        Capture the current selection for an invocation.


        :return: Detached selection snapshot.
        """
        ...

    def register(
        self,
        declaration: ActionDeclaration,
        invoke: Callable[[], None],
        enabled: Callable[[], bool],
    ) -> ActionRegistration:
        """
        Register a menu action and optional shortcut.
        The host resolves placement and conflicts; callbacks are retained until close.


        :param declaration: Passive action presentation.
        :param invoke: Callback dispatched on the UI thread.
        :param enabled: Side-effect-free availability callback.
        :return: Owned registration handle.
        """
        ...


class ExecutableAction[ContextT, ResultT](Protocol):
    """
    Executable action independent of the legacy loader wrapper.
    """

    def enabled(self, context: ContextT) -> bool:
        """
        Inspect whether invocation is currently available without causing effects.


        :param context: Borrowed action context.
        :return: Whether the action can be invoked.
        """
        ...

    def invoke(self, context: ContextT) -> ResultT:
        """
        Execute using a captured selection and scoped services.


        :param context: Borrowed action context.
        :return: Detached operation outcome.
        """
        ...

    def dispose(self) -> None:
        """
        Release owned registrations/resources idempotently; leave borrowed services open.


        :return: None.
        """
        ...


class PreferencesSession[ValuesT](Protocol):
    """
    Configuration editing independent of widget construction.
    """

    def validate(self, values: ValuesT) -> Sequence[str]:
        """
        Validate without persistence.


        :param values: Proposed values.
        :return: Validation messages; empty means valid.
        """
        ...

    def apply(self, values: ValuesT) -> None:
        """
        Validate and persist via scoped preferences; surface stale-write failures.


        :param values: Values to apply.
        :return: None.
        """
        ...

    def cancel(self) -> None:
        """
        Discard unapplied edits without reverting previously applied preferences.


        :return: None.
        """
        ...
