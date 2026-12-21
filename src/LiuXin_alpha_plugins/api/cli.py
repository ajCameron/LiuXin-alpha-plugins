"""
Describe what a plugin's command-line command is given to work with.

The host that runs the command implements these protocols and owns everything behind
them. Do not keep the context, or anything opened from it, after the command returns.
"""

from __future__ import annotations

__stability__ = "stable"

from pathlib import Path
from typing import TYPE_CHECKING, Any, Protocol

if TYPE_CHECKING:
    from logging import Logger

    from LiuXin_alpha_plugins.api.preferences import PluginPreferencesClientAPI

CONTEXT_API = "liuxin.cli.context.v1"


class CommandCoreClient(Protocol):
    """
    Call LiuXin's Core operations by name.

    The calls have the permissions of the connection they were opened on, no more.
    """

    def query(self, name: str, payload: dict[str, Any] | None = None) -> Any:
        """
        Run an operation that only reads.


        :param name: Name of the operation, such as ``"tags.list"``.
        :param payload: Its arguments, or None.
        :return: The operation's result.
        """
        ...

    def command(
        self,
        name: str,
        payload: dict[str, Any] | None = None,
        *,
        command_id: str | None = None,
    ) -> Any:
        """
        Run an operation that can change something.


        :param name: Name of the operation.
        :param payload: Its arguments, or None.
        :param command_id: ID for this request. Repeating a request with the same ID
            lets Core recognize it as a retry. None lets the client choose one.
        :return: The operation's result.
        """
        ...


class CliCommandContext(Protocol):
    """
    Provide a running command with its settings, log, folders and access to Core.
    """

    @property
    def api_version(self) -> str:
        """
        Return the version of this context interface.


        :return: Identifier such as ``liuxin.cli.context.v1``.
        """
        ...

    @property
    def contribution_id(self) -> str:
        """
        Return the registry's ID for the command being run.


        :return: The ID, which also identifies the command's preferences.
        """
        ...

    @property
    def distribution(self) -> str:
        """
        Return the name of the installed package that provides the command.


        :return: Name of the package.
        """
        ...

    @property
    def distribution_version(self) -> str | None:
        """
        Return the version of the installed package that provides the command.


        :return: The version, or None if it is not known.
        """
        ...

    @property
    def preferences(self) -> PluginPreferencesClientAPI:
        """
        Return the command's own preferences.


        :return: Client that reads them and, where the host allows, changes them.
        """
        ...

    @property
    def logger(self) -> Logger:
        """
        Return the logger to use for diagnostics.


        :return: The logger.
        """
        ...

    @property
    def data_dir(self) -> Path:
        """
        Return the folder where the command can keep its files.


        :return: Path on the machine where the command runs.
        """
        ...

    @property
    def cache_dir(self) -> Path:
        """
        Return the folder for files that can be deleted and made again.


        :return: Path on the machine where the command runs.
        """
        ...

    def open_core(
        self,
        *,
        enable_storage_manager: bool = False,
        enable_maintenance: bool = False,
    ) -> CommandCoreClient:
        """
        Open a connection to Core.

        The host closes it when the command ends. This never creates a catalogue.


        :param enable_storage_manager: Also start access to the Stores that hold the
            files.
        :param enable_maintenance: Also start maintenance.
        :return: Client for Core's operations.
        """
        ...
