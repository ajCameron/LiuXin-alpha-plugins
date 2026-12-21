"""
Define how a plugin adds a command to the terminal browser.
"""

from __future__ import annotations

__stability__ = "stable"

import abc


class TerminalCommandAPI[BrowserT](abc.ABC):
    """
    Add a command to the terminal browser.

    Subclasses set the attributes and implement :meth:`execute`. The type parameter is
    the browser class that the command works with.

    Example:
        >>> TerminalCommandAPI.expose_direct, TerminalCommandAPI.mutates_data
        (True, False)


    :ivar name: Name that the user types.
    :ivar aliases: Other names for the command.
    :ivar group: Name of a group to put the command in, typed before ``name``, or None.
    :ivar group_aliases: Other names for the group.
    :ivar expose_direct: Whether the command can also be typed without its group.
    :ivar summary: One-line help text.
    :ivar usage: How to type the command.
    :ivar mutates_data: Whether the command changes the catalogue. The browser then
        refreshes afterwards.
    """

    group: str | None = None
    group_aliases: tuple[str, ...] = ()
    name: str = ""
    aliases: tuple[str, ...] = ()
    summary: str = ""
    usage: str = ""
    expose_direct: bool = True
    mutates_data: bool = False

    @abc.abstractmethod
    def execute(self, browser: BrowserT, args: list[str]) -> bool:
        """
        Run the command.

        The browser reports any exception to the user.


        :param browser: The browser it was typed in.
        :param args: Words typed after the command's name.
        :return: True to continue the session, or False to end it.
        """
