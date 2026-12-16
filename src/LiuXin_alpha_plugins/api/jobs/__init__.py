"""Public authoring contracts. Importing performs no discovery or assembly."""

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
