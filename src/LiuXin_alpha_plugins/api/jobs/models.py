"""Shared plugin contract values; no host assembly."""

from __future__ import annotations

__stability__ = "stable"

import dataclasses


@dataclasses.dataclass(slots=True, frozen=True)
class JobProgressUpdate:
    """
    Partial progress observation supplied by a running job handler.

    Example:
        Exercise JobProgressUpdate through a regression in the LiuXin-alpha repository::

            python -m pytest -q tests/jobs/test_jobs_repository.py
    """

    progress_current: int | None = None
    progress_total: int | None = None
    progress_unit: str | None = None
    progress_message: str | None = None
