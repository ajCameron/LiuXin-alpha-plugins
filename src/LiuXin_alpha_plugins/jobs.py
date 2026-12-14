"""
Default behaviour for job handlers.

Subclass :class:`JobHandlerBase` for conservative defaults on the optional
``JobHandlerAPI`` hooks: no admission hold, no execution key, no resumption.
"""

from __future__ import annotations

__stability__ = "stable"

import abc

from LiuXin_alpha_plugins.api.jobs.contracts import JobHandlerAPI


class JobHandlerBase(JobHandlerAPI, abc.ABC):
    """
    Implement the optional job handler hooks with conservative defaults.

    Subclasses still implement ``validate_payload`` and ``run``.
    """

    def admission_reason(self, payload_json: str) -> str | None:
        """
        Return a persistent hold reason, or None to admit new execution.

        This hook must be bounded and side-effect free. It is rechecked before
        execution; a hold does not consume an attempt or cancel admitted work.
        """
        return None

    def execution_key(self, payload_json: str) -> str | None:
        """Optionally exclude different commands operating on one durable domain object."""
        return None

    def can_resume(self, payload_json: str) -> bool:
        """Return true only when repeating captured intent is safe for this domain."""
        return False


__all__ = [
    "JobHandlerBase",
]
