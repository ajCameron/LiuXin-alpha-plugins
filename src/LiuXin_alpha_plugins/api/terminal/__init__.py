"""Public authoring contracts. Importing performs no discovery or assembly."""

__stability__ = "stable"

# Re-exported from experimental modules; these may change within 0.2.x.
__experimental__ = (
    # lifecycle
    "TerminalLifecyclePluginAPI",
)

from LiuXin_alpha_plugins.api.terminal.commands import TerminalCommandAPI
from LiuXin_alpha_plugins.api.terminal.lifecycle import TerminalLifecyclePluginAPI

__all__ = ["TerminalCommandAPI", "TerminalLifecyclePluginAPI"]
