"""
Exceptions raised by database drivers and the database layer.

:class:`LiuXinException` is re-exported from ``LiuXin_alpha_plugins.errors``.
"""

from __future__ import annotations

__stability__ = "stable"

from LiuXin_alpha_plugins.errors import (
    LiuXinException as LiuXinException,  # re-export for existing imports
)


class LiuXinDatabaseException(LiuXinException):
    """
    Root of the database exceptions.

    Example:
        Exercise LiuXinDatabaseException through a regression in the LiuXin-alpha repository::

            python -m pytest -q tests/surfaces/test_surface_read_errors.py
    """


class DatabaseIntegrityError(LiuXinDatabaseException):
    """
    Something has brought the database into a compromised state.

    The message is shown verbatim, so it can carry recovery commands.

    Example:
        >>> str(DatabaseIntegrityError("Run: liuxin db repair"))
        'Run: liuxin db repair'

    :ivar argument: The message or object given at construction.
    """

    def __init__(self, argument: object) -> None:
        """
        Store the message.

        :param argument: Message or object describing the damage.
        """
        super().__init__(argument)
        self.argument = argument

    def __str__(self) -> str:
        """
        Display the message verbatim, preserving executable recovery commands.

        :return: ``str(argument)``, without repr escaping.
        """
        return str(self.argument)


class DatabaseDriverError(LiuXinDatabaseException):
    """
    Attempting to load or use a database driver has failed.

    Constructing the exception has no side effects; it no longer logs. Callers
    that want a log record should log when they handle it.

    Example:
        >>> str(DatabaseDriverError("sqlite3 unavailable"))
        "'sqlite3 unavailable'"
        >>> str(DatabaseDriverError())
        ''

    :ivar argument: The value given at construction, or None.
    """

    def __init__(self, argument: object = None) -> None:
        """
        Store the failure description.

        :param argument: Message or object describing the failure, or None.
        """
        super().__init__(*(() if argument is None else (argument,)))
        self.argument = argument

    def __str__(self) -> str:
        """
        Show the failure description as its repr, or nothing when there is none.

        :return: ``repr(argument)``, or an empty string when ``argument`` is None.
        """
        return "" if self.argument is None else repr(self.argument)
