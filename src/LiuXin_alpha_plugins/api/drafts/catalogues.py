# Contracts adapted from calibre customize/__init__.py via LiuXin-alpha.
# Copyright Kovid Goyal and calibre contributors. GPL-3.0-only.

"""Draft catalogue entry point; the host's exporter implementations are absent."""

from collections.abc import Iterable
from pathlib import Path
from typing import Protocol


class ExportNotification(Protocol):
    def __call__(self, fraction: float, message: str = "") -> None: ...


class CatalogueExporter[OptionsT, DatabaseT](Protocol):
    """Retained CatalogPlugin.run shape, not a working export service.

    IDs retain the historical Iterable[str] annotation. The future host must
    define selection IDs, output atomicity, cancellation and progress policy.
    The database is borrowed and must not be closed by the exporter.
    """

    def run(
        self,
        path_to_output: str | Path,
        opts: OptionsT,
        db: DatabaseT,
        ids: Iterable[str],
        notification: ExportNotification | None = None,
    ) -> None: ...
