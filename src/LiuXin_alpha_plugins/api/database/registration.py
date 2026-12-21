"""
Define how a database driver is offered to the host.
"""

from __future__ import annotations

__stability__ = "stable"

from dataclasses import dataclass


# Todo: Rename to DatabaseDriverRegistration? We might have multiple things which could be called drivers in the end
@dataclass(frozen=True)
class DriverRegistration:
    """
    Immutable import locations for one backend and its optional build/access helpers.

    ``canonical_name`` is the display/cache name; ``driver_module`` and ``driver_attr``
    locate the driver class. Optional module names identify direct access and building;
    ``package_dir`` bypasses package import when resolving the backend directory.

    Example:
        ``DriverRegistration("Custom", "my_backend.driver")`` uses
        ``DatabaseDriver`` as the driver attribute.
    """

    canonical_name: str
    driver_module: str
    driver_attr: str = "DatabaseDriver"
    direct_access_module: str | None = None
    builder_module: str | None = None
    package_dir: str | None = None
