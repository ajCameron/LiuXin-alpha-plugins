"""Shared plugin contract values; no host assembly."""

from __future__ import annotations

import dataclasses


@dataclasses.dataclass(slots=True, frozen=True)
class JobProgressUpdate:
    """
    Partial progress observation supplied by a running job handler.

    Example:
        Exercise JobProgressUpdate through a consuming regression::

            python -m pytest -q tests/jobs/test_jobs_repository.py
    """

    progress_current: int | None = None
    progress_total: int | None = None
    progress_unit: str | None = None
    progress_message: str | None = None
