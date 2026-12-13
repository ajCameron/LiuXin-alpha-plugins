"""Services borrowed by a job context; persistence remains host-owned."""

__stability__ = "stable"

from typing import Protocol

from LiuXin_alpha_plugins.api.jobs.models import JobProgressUpdate


class JobClaimAPI(Protocol):
    """Cancellation state returned after the host validates a captured lease."""

    @property
    def cancel_requested(self) -> bool: ...


class JobContextRepositoryAPI(Protocol):
    """The reporting port required by JobRunContext, with fenced host operations."""

    @property
    def ledger_uuid(self) -> str: ...

    def heartbeat(
        self,
        job_run_id: int,
        *,
        worker_id: str,
        lease_token: str,
        message: str | None = None,
        lease_for_s: float | None = 60.0,
    ) -> None: ...

    def update_progress(
        self,
        job_run_id: int,
        update: JobProgressUpdate,
        *,
        worker_id: str,
        lease_token: str,
    ) -> None: ...

    def check_claim(
        self,
        job_run_id: int,
        *,
        worker_id: str,
        lease_token: str,
    ) -> JobClaimAPI: ...

    def append_log(
        self,
        job_run_id: int,
        *,
        worker_id: str,
        lease_token: str,
        message: str,
        event_json: str | None = None,
    ) -> None: ...
