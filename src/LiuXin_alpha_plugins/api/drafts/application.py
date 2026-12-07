# Contracts adapted from calibre customize/__init__.py via LiuXin-alpha.
# Copyright Kovid Goyal and calibre contributors. GPL-3.0-only.

"""Draft author hooks; lifecycle execution and resource ownership stay with the host."""

from collections.abc import Sequence
from contextlib import AbstractContextManager
from dataclasses import dataclass
from typing import Protocol, Self


@dataclass(frozen=True, slots=True)
class ApplicationPluginDeclaration:
    """Proposed passive identity, not an installation or entry-point manifest."""

    name: str
    version: tuple[int, int, int] = (0, 0, 1)
    description: str = ""
    author: str = ""
    supported_platforms: frozenset[str] = frozenset({"windows", "osx", "linux"})
    priority: int = 1
    can_be_disabled: bool = True


class ApplicationPlugin(Protocol):
    """Author-facing hooks of the retained application plugin base.

    initialize/shutdown are called by the owning runtime. The runtime serializes
    operations and retires plugins after callbacks finish. No default executor
    is supplied here; implementing these hooks alone does not make a loadable ZIP.
    """

    def initialize(self) -> None: ...
    def shutdown(self) -> None: ...
    def customization_help(self, gui: bool = False) -> str: ...
    def cli_main(self, args: Sequence[str]) -> None: ...


class PluginResources(Protocol):
    """Borrowed runtime services; resource bytes outlive an operation, handles do not."""

    def load_resources(self, names: list[str]) -> dict[str, bytes]: ...
    def operation(self, **attributes: object) -> AbstractContextManager[Self]: ...


class PluginSettings[WidgetT](Protocol):
    """Optional configuration hooks. The GUI and its widget lifetime are host-owned."""

    def config_widget(self) -> WidgetT: ...
    def save_settings(self, config_widget: WidgetT) -> None: ...
