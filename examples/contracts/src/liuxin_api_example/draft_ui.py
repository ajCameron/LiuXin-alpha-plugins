"""UI callback examples with plain Python objects; no toolkit or event loop is started."""

from collections.abc import Callable
from dataclasses import dataclass, field

from LiuXin_alpha_plugins.api.drafts.application_ui import (
    EbookStore,
    EditorToolDeclaration,
    InterfaceAction,
    ViewerPlugin,
)


@dataclass
class Host:
    messages: list[str] = field(default_factory=list)


class Action:
    """Build an action that uses its host only when explicitly invoked."""

    def load_actual_plugin(self, gui: Host) -> Callable[[], None]:
        return lambda: gui.messages.append("Action invoked")


class Shop:
    """An offline shop description; no purchase or network action is available."""

    def load_actual_plugin(self, gui: Host) -> str:
        gui.messages.append("Shop opened")
        return "Offline sample shop"

    def config_widget(self) -> dict[str, str]:
        return {"label": "Example shop"}

    def save_settings(self, config_widget: dict[str, str]) -> None:
        if not config_widget.get("label"):
            raise ValueError("Shop label is required")

    def customization_help(self, gui: bool = False) -> str:
        return "Set a display label."


class Viewer:
    """Record viewer events using lists and a borrowed evaluation callback."""

    def __init__(self) -> None:
        self.fonts_loaded = False

    def load_fonts(self) -> None:
        self.fonts_loaded = True  # No real font resources are needed by this fixture.

    def load_javascript(self, evaljs: Callable[[str], object]) -> None:
        evaljs("function greeting() { return 'Hello'; }")

    def run_javascript(self, evaljs: Callable[[str], object]) -> None:
        evaljs("greeting()")

    def customize_ui(self, ui: list[str]) -> None:
        ui.append("Greeting action")

    def customize_context_menu(
        self, menu: list[str], event: str, hit_test_result: str
    ) -> None:
        menu.append(f"Inspect {hit_test_result} ({event})")


def implementations() -> tuple[
    InterfaceAction[Host, Callable[[], None]],
    EbookStore[Host, str, dict[str, str]],
    ViewerPlugin[list[str], list[str], str, str],
]:
    """Verify action, shop and viewer implementations without inheriting stubs."""
    return Action(), Shop(), Viewer()


def action_demo() -> None:
    host = Host()
    action, _, _ = implementations()
    callback = action.load_actual_plugin(host)
    assert not host.messages
    callback()
    assert host.messages == ["Action invoked"]


def shop_demo() -> None:
    host = Host()
    _, shop, _ = implementations()
    assert shop.load_actual_plugin(host) == "Offline sample shop"
    widget = shop.config_widget()
    shop.save_settings(widget)
    assert shop.customization_help() and host.messages == ["Shop opened"]


def viewer_demo() -> None:
    _, _, viewer = implementations()
    scripts: list[str] = []
    ui: list[str] = []
    menu: list[str] = []
    viewer.load_fonts()
    viewer.load_javascript(scripts.append)
    viewer.run_javascript(scripts.append)
    viewer.customize_ui(ui)
    viewer.customize_context_menu(menu, "context", "paragraph")
    assert len(scripts) == 2 and scripts[-1] == "greeting()"
    assert ui == ["Greeting action"] and menu == ["Inspect paragraph (context)"]


def editor_demo() -> None:
    """Only describe a proposed editor tool; there is no invocation API to implement."""
    tool = EditorToolDeclaration("normalize-spaces", "Proposed whitespace tool")
    assert tool.name == "normalize-spaces"
