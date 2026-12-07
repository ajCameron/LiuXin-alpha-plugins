# Contracts adapted from calibre customize/__init__.py via LiuXin-alpha.
# Copyright Kovid Goyal and calibre contributors. GPL-3.0-only.

"""Draft optional application/GUI hooks; importable without Qt or a GUI runtime."""

from collections.abc import Callable
from dataclasses import dataclass
from typing import Protocol


class InterfaceAction[HostT, ActionT](Protocol):
    def load_actual_plugin(self, gui: HostT) -> ActionT: ...


class PreferencesPage[ParentT, WidgetT](Protocol):
    def create_widget(self, parent: ParentT | None = None) -> WidgetT: ...


class EbookStore[HostT, ShopT, WidgetT](Protocol):
    """An ebook shop UI extension, unrelated to storage StoreAPI."""

    def load_actual_plugin(self, gui: HostT) -> ShopT: ...
    def config_widget(self) -> WidgetT: ...
    def save_settings(self, config_widget: WidgetT) -> None: ...
    def customization_help(self, gui: bool = False) -> str: ...


class ViewerPlugin[UIT, MenuT, EventT, HitTestT](Protocol):
    def load_fonts(self) -> None: ...
    def load_javascript(self, evaljs: Callable[[str], object]) -> None: ...
    def run_javascript(self, evaljs: Callable[[str], object]) -> None: ...
    def customize_ui(self, ui: UIT) -> None: ...
    def customize_context_menu(
        self, menu: MenuT, event: EventT, hit_test_result: HitTestT
    ) -> None: ...


class LibraryClosed[DatabaseT](Protocol):
    """Notification hook; the host must specify which database reads remain legal."""

    def run(self, db: DatabaseT) -> None: ...


@dataclass(frozen=True, slots=True)
class EditorToolDeclaration:
    """New declaration proposal: the retained editor class defines no invocation API.

    The owning editor still needs to define command dispatch, document access and
    undo/redo. This value must not be interpreted as an executable editor plugin.
    """

    name: str
    description: str = ""
