"""
Provide terminal session hooks that do nothing.
"""

from __future__ import annotations

__stability__ = "experimental"

import abc

from LiuXin_alpha_plugins.api.terminal.lifecycle import TerminalLifecyclePluginAPI


class TerminalLifecyclePluginBase[BrowserT](
    TerminalLifecyclePluginAPI[BrowserT], abc.ABC
):
    """
    Provide the starting point for a terminal session plugin.

    Both hooks do nothing; override the ones you need.

    Example:
        >>> plugin = TerminalLifecyclePluginBase[object]()
        >>> plugin.on_startup(object()) is None
        True
    """

    def on_startup(self, browser: BrowserT) -> None:
        """
        Do nothing. Override this to act on the start of a session.


        :param browser: The browser that is starting.
        :return: None.
        """
        return None

    def on_shutdown(self, browser: BrowserT, *, reason: str) -> None:
        """
        Do nothing. Override this to act on the end of a session.


        :param browser: The browser that is stopping.
        :param reason: Why it is stopping, such as ``"command:quit"``.
        :return: None.
        """
        return None


__all__ = [
    "TerminalLifecyclePluginBase",
]
