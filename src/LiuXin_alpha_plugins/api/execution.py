"""
Experimental execution contracts; no host execution or registration.
"""

from __future__ import annotations

__stability__ = "experimental"

from logging import Logger
from pathlib import Path
from typing import Protocol

from LiuXin_alpha_plugins.api.jobs.models import JobProgressUpdate
from LiuXin_alpha_plugins.api.preferences import PluginPreferencesClientAPI


class OperationCancelled(RuntimeError):
    """
    Cooperative cancellation acknowledged before effects, or after host-owned cleanup.
    An operation with retained effects returns its documented partial receipt instead.
    """


class InvocationContext(Protocol):
    """
    Services borrowed for one invocation. Never retain them in background work.
    The host supplies a workspace, owns its cleanup and enforces context retirement.
    """

    @property
    def preferences(self) -> PluginPreferencesClientAPI:
        """
        Return preferences scoped to the admitted contribution.


        :return: Borrowed preference client.
        """
        ...

    @property
    def logger(self) -> Logger:
        """
        Return the host logger without installing handlers.


        :return: Borrowed logger.
        """
        ...

    @property
    def workspace(self) -> Path:
        """
        Return the invocation workspace; input files outside it remain caller-owned.


        :return: Host-owned temporary directory.
        """
        ...

    def check_cancelled(self) -> None:
        """
        Raise OperationCancelled at a cooperative checkpoint.
        The host rejects calls after invocation retirement; checking does not undo effects.


        :return: None.
        """
        ...

    def report(self, update: JobProgressUpdate) -> None:
        """
        Report progress without declaring operation completion.


        :param update: Progress update; reuse the existing SDK job progress value.
        :return: None.
        """
        ...
