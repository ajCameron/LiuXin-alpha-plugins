"""
Describe the parts of the host's job ledger that a running job uses.

The host implements these protocols. Handlers normally reach them
through :class:`~LiuXin_alpha_plugins.api.jobs.contracts.JobRunContext`, which fills in
the worker's identity and lease token.
"""

__stability__ = "stable"

from typing import Protocol

from LiuXin_alpha_plugins.api.jobs.models import JobProgressUpdate


class JobClaimAPI(Protocol):
    """
    Describe a run whose lease has just been checked.
    """

    @property
    def cancel_requested(self) -> bool:
        """
        Return whether someone asked for this run to be cancelled.


        :return: True if cancellation was requested.
        """
        ...


class JobContextRepositoryAPI(Protocol):
    """
    Accept reports about a run from the worker that holds its lease.

    Every method checks the worker and lease token first, and
    raises :class:`~LiuXin_alpha_plugins.api.jobs.errors.JobLeaseLost` if the claim is
    no longer valid.
    """

    @property
    def ledger_uuid(self) -> str:
        """
        Return the identity of the ledger, which tells its run IDs from another
        ledger's.


        :return: The ledger's UUID as text.
        """
        ...

    def heartbeat(
        self,
        job_run_id: int,
        *,
        worker_id: str,
        lease_token: str,
        message: str | None = None,
        lease_for_s: float | None = 60.0,
    ) -> None:
        """
        Record that the worker is alive and extend its lease.


        :param job_run_id: Run being executed.
        :param worker_id: Worker that claims to hold the run.
        :param lease_token: Token issued with that worker's lease.
        :param message: Text for the event history, or None for a generic entry.
        :param lease_for_s: Seconds from now until the lease expires, or None to leave
            the expiry unchanged.
        :return: None.
        :raises JobLeaseLost: If the claim is no longer valid. An expired lease is not
            revived.
        """
        ...

    def update_progress(
        self,
        job_run_id: int,
        update: JobProgressUpdate,
        *,
        worker_id: str,
        lease_token: str,
    ) -> None:
        """
        Replace the run's progress and add an entry to its event history.


        :param job_run_id: Run being executed.
        :param update: Progress to store.
        :param worker_id: Worker that claims to hold the run.
        :param lease_token: Token issued with that worker's lease.
        :return: None.
        :raises JobLeaseLost: If the claim is no longer valid.
        """
        ...

    def check_claim(
        self,
        job_run_id: int,
        *,
        worker_id: str,
        lease_token: str,
    ) -> JobClaimAPI:
        """
        Confirm that the worker still holds the run, without extending the lease.


        :param job_run_id: Run being executed.
        :param worker_id: Worker that claims to hold the run.
        :param lease_token: Token issued with that worker's lease.
        :return: The run's current state, including any request to cancel.
        :raises JobLeaseLost: If the claim is no longer valid.
        """
        ...

    def append_log(
        self,
        job_run_id: int,
        *,
        worker_id: str,
        lease_token: str,
        message: str,
        event_json: str | None = None,
    ) -> None:
        """
        Add a message to the run's log.


        :param job_run_id: Run being executed.
        :param worker_id: Worker that claims to hold the run.
        :param lease_token: Token issued with that worker's lease.
        :param message: Text to record.
        :param event_json: Structured details as JSON text, or None.
        :return: None.
        :raises JobLeaseLost: If the claim is no longer valid.
        """
        ...
