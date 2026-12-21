"""
Define how plugins add commands and session hooks to the terminal browser.
"""

__stability__ = "stable"

# Re-exported from experimental modules; these may change within 0.2.x.
__experimental__ = (
    # lifecycle
    "TerminalLifecyclePluginAPI",
)

from LiuXin_alpha_plugins.api.terminal.commands import TerminalCommandAPI
from LiuXin_alpha_plugins.api.terminal.lifecycle import TerminalLifecyclePluginAPI

__all__ = ["TerminalCommandAPI", "TerminalLifecyclePluginAPI"]
