"""
Neutral interfaces for the versioned CLI command execution context.

Importing this SDK does not import Core or a surface. The invoking host owns
sessions; callers must not retain live services beyond their command invocation.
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
    """Named Core operations with the connection's existing authority."""

    def query(self, name: str, payload: dict[str, Any] | None = None) -> Any: ...

    def command(
        self,
        name: str,
        payload: dict[str, Any] | None = None,
        *,
        command_id: str | None = None,
    ) -> Any: ...


class CliCommandContext(Protocol):
    """Services scoped to one admitted command and its client-local deployment."""

    @property
    def api_version(self) -> str: ...

    @property
    def contribution_id(self) -> str: ...

    @property
    def distribution(self) -> str: ...

    @property
    def distribution_version(self) -> str | None: ...

    @property
    def preferences(self) -> PluginPreferencesClientAPI: ...

    @property
    def logger(self) -> Logger: ...

    @property
    def data_dir(self) -> Path: ...

    @property
    def cache_dir(self) -> Path: ...

    def open_core(
        self,
        *,
        enable_storage_manager: bool = False,
        enable_maintenance: bool = False,
    ) -> CommandCoreClient:
        """Open a session owned and closed by the invocation, without creating a DB."""
        ...
