"""
Re-export the CLI command protocols from ``api.cli``.
"""

__stability__ = "stable"

from LiuXin_alpha_plugins.api.cli import CONTEXT_API as CONTEXT_API
from LiuXin_alpha_plugins.api.cli import CliCommandContext as CliCommandContext
from LiuXin_alpha_plugins.api.cli import CommandCoreClient as CommandCoreClient

__all__ = ["CONTEXT_API", "CliCommandContext", "CommandCoreClient"]
