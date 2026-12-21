"""
Define the values a running job reports.
"""

from __future__ import annotations

__stability__ = "stable"

import dataclasses


@dataclasses.dataclass(slots=True, frozen=True)
class JobProgressUpdate:
    """
    Describe how far a job has got.


    :ivar progress_current: Units completed, or None if unknown.
    :ivar progress_total: Units expected, or None if unknown.
    :ivar progress_unit: What is being counted, such as ``"files"``.
    :ivar progress_message: Short text about the current activity.
    """

    progress_current: int | None = None
    progress_total: int | None = None
    progress_unit: str | None = None
    progress_message: str | None = None
