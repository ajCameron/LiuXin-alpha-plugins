"""
Define the report on indexes used by common queries.
"""

from __future__ import annotations

__stability__ = "stable"

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class QueryIndexReport:
    """
    Installed, missing and conflicting indexes from one schema inspection.
    """

    present: tuple[str, ...] = ()
    missing: tuple[str, ...] = ()
    conflicts: tuple[str, ...] = ()
    created: tuple[str, ...] = ()

    @property
    def clean(self) -> bool:
        """
        Whether every required index exists without a conflicting physical definition.

        :return: True when nothing is missing and nothing conflicts.
        """
        return not self.missing and not self.conflicts
