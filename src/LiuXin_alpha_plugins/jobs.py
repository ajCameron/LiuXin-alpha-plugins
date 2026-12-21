"""
Provide cautious defaults for job handlers.

The defaults on :class:`JobHandlerBase` never hold a job, never exclude another job, and
never resume an interrupted one.
"""

from __future__ import annotations

__stability__ = "stable"

import abc

from LiuXin_alpha_plugins.api.jobs.contracts import JobHandlerAPI


class JobHandlerBase(JobHandlerAPI, abc.ABC):
    """
    Implement the three optional handler decisions with cautious defaults.

    Subclasses set ``job_kind`` and implement ``validate_payload`` and ``run``.
    """

    def admission_reason(self, payload_json: str) -> str | None:
        """
        Let every job start.


        :param payload_json: Captured JSON payload; not used here.
        :return: None, meaning there is no reason to wait.
        """
        return None

    def execution_key(self, payload_json: str) -> str | None:
        """
        Allow overlap with any other job.


        :param payload_json: Captured JSON payload; not used here.
        :return: None, meaning no exclusion is needed.
        """
        return None

    def can_resume(self, payload_json: str) -> bool:
        """
        Refuse to repeat an interrupted job automatically.


        :param payload_json: Captured JSON payload; not used here.
        :return: False, leaving the decision to a person.
        """
        return False


__all__ = [
    "JobHandlerBase",
]
