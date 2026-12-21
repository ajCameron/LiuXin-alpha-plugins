"""
Define maintenance plugins, which keep derived data in step with the catalogue.
"""

__stability__ = "stable"

from LiuXin_alpha_plugins.api.maintenance.contracts import (
    MaintenanceCallbackSinkAPI,
    MaintenancePluginAPI,
)
from LiuXin_alpha_plugins.api.maintenance.declarations import MaintenanceDeclarationAPI
from LiuXin_alpha_plugins.api.maintenance.events import (
    DirtyInterlinkEvent,
    DirtyRowEvent,
    MaintenanceEvent,
    MaintenanceEventKind,
    RenameRequestEvent,
    RowChangeEvent,
    ShutdownEvent,
    TickEvent,
)
from LiuXin_alpha_plugins.api.maintenance.modes import (
    InstalledPlugin,
    MaintenanceMode,
    MaintenanceObligation,
    MaintenanceObligationStatus,
    RebuildCheckpoint,
)
from LiuXin_alpha_plugins.api.maintenance.plugins import (
    MaintenancePluginContext,
    MaintenancePluginResult,
    MaintenancePluginUpgrade,
)

__all__ = [
    "DirtyInterlinkEvent",
    "DirtyRowEvent",
    "InstalledPlugin",
    "MaintenanceCallbackSinkAPI",
    "MaintenanceDeclarationAPI",
    "MaintenanceEvent",
    "MaintenanceEventKind",
    "MaintenanceMode",
    "MaintenanceObligation",
    "MaintenanceObligationStatus",
    "MaintenancePluginAPI",
    "MaintenancePluginContext",
    "MaintenancePluginResult",
    "MaintenancePluginUpgrade",
    "RebuildCheckpoint",
    "RenameRequestEvent",
    "RowChangeEvent",
    "ShutdownEvent",
    "TickEvent",
]
