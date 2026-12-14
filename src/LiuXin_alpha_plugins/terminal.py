"""
Default behaviour for terminal lifecycle plugins.
"""

from __future__ import annotations

__stability__ = "experimental"

import abc

from LiuXin_alpha_plugins.api.terminal.lifecycle import TerminalLifecyclePluginAPI


class TerminalLifecyclePluginBase[BrowserT](
    TerminalLifecyclePluginAPI[BrowserT], abc.ABC
):
    """
    Implement both terminal lifecycle hooks as no-ops; override the ones you need.
    """

    def on_startup(self, browser: BrowserT) -> None:
        """
        Accept a session-start notification without changing the supplied host.

        Override this hook to initialize plugin state. The base performs no setup
        and does not track whether a startup notification has already occurred.

        Example:
            >>> TerminalLifecyclePluginBase[object]().on_startup(object()) is None
            True


        :param browser: Caller-owned host for the session being started.
        :return: ``None``; the base hook has no effect.
        """
        return None

    def on_shutdown(self, browser: BrowserT, *, reason: str) -> None:
        """
        Accept a session-end notification without releasing or modifying host resources.

        Override this hook for plugin-owned cleanup. The base neither validates
        the reason nor requires a preceding startup call.

        Example:
            >>> plugin = TerminalLifecyclePluginBase[object]()
            >>> plugin.on_shutdown(object(), reason="command:quit") is None
            True


        :param browser: Caller-owned host whose session is ending.
        :param reason: Caller-provided explanation of the shutdown, passed by keyword.
        :return: ``None``; the base hook has no effect.
        """
        return None


__all__ = [
    "TerminalLifecyclePluginBase",
]
