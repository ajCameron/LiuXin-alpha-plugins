"""Shared plugin contract values; no host assembly."""

from __future__ import annotations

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

        :return:
        """
        return not self.missing and not self.conflicts
