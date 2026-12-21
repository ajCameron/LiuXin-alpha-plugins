"""
Define hooks for the start and end of a terminal browser session.
"""

from __future__ import annotations

__stability__ = "experimental"

import abc


# Preserve the historical ABC registration API without making optional hooks abstract.
class TerminalLifecyclePluginAPI[BrowserT](abc.ABC):  # noqa: B024
    """
    Do something when a terminal browser session starts or ends.

    ``TerminalLifecyclePluginBase`` in ``LiuXin_alpha_plugins.terminal`` provides both
    hooks, doing nothing, so that a plugin can override only one. If the same plugin is
    registered twice, its hooks are called twice.


    :ivar name: Name of the plugin, for listing.
    """

    name: str = ""

    @abc.abstractmethod
    def on_startup(self, browser: BrowserT) -> None:
        """
        Act on the start of a session.


        :param browser: The browser that is starting.
        :return: None.
        """
        ...

    @abc.abstractmethod
    def on_shutdown(self, browser: BrowserT, *, reason: str) -> None:
        """
        Act on the end of a session. Release only what the plugin itself holds.


        :param browser: The browser that is stopping.
        :param reason: Why it is stopping, such as ``"command:quit"``.
        :return: None.
        """
        ...
