"""
The job contracts: durable jobs, and one-off calls run by a job backend.

There are two separate kinds of job here. A *durable* job is stored in the host's ledger
and run by a worker; plugins implement :class:`JobHandlerAPI` for those. A *callable*
job is a single function call described by a :class:`JobRequest` and run by
a :class:`JobBackend`.
"""

__stability__ = "stable"

from LiuXin_alpha_plugins.api.jobs.contracts import (
    JobCancelled,
    JobDeadlineExceeded,
    JobHandlerAPI,
    JobOutcomeFailure,
    JobRunContext,
)
from LiuXin_alpha_plugins.api.jobs.errors import JobLeaseLost
from LiuXin_alpha_plugins.api.jobs.models import JobProgressUpdate
from LiuXin_alpha_plugins.api.jobs.repository import (
    JobClaimAPI,
    JobContextRepositoryAPI,
)

__all__ = [
    "JobCancelled",
    "JobClaimAPI",
    "JobContextRepositoryAPI",
    "JobDeadlineExceeded",
    "JobHandlerAPI",
    "JobLeaseLost",
    "JobOutcomeFailure",
    "JobProgressUpdate",
    "JobRunContext",
]

from LiuXin_alpha_plugins.api.jobs.backends import JobBackend, JobExecution, JobRequest

__all__ += ["JobBackend", "JobExecution", "JobRequest"]
