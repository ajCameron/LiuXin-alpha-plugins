"""Read-only declaration supplied to an admitted maintenance upgrade callback."""

__stability__ = "stable"

from typing import Protocol

from LiuXin_alpha_plugins.api.maintenance.modes import MaintenanceMode


class MaintenanceDeclarationAPI(Protocol):
    """Captured old policy; the host owns admission and persistence."""

    @property
    def name(self) -> str: ...
    @property
    def version(self) -> str: ...
    @property
    def mode(self) -> MaintenanceMode: ...
    @property
    def tables(self) -> tuple[str, ...]: ...
    @property
    def dependencies(self) -> tuple[str, ...]: ...
    @property
    def priority(self) -> int: ...
    @property
    def retry_limit(self) -> int: ...
    @property
    def retry_backoff_s(self) -> float: ...
