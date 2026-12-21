"""
Define what a durable job handler implements and what it is given to work with.

A durable job is a row in the host's ledger. A worker leases it, looks up
the :class:`JobHandlerAPI` for its kind and calls :meth:`JobHandlerAPI.run` with
a :class:`JobRunContext`. The exceptions here are how a handler reports an outcome other
than plain success or an unexpected error.
"""

from __future__ import annotations

__stability__ = "stable"

import abc
import dataclasses
import time
from abc import ABC, abstractmethod
from typing import Any

from LiuXin_alpha_plugins.api.jobs.models import JobProgressUpdate
from LiuXin_alpha_plugins.api.jobs.repository import (
    JobContextRepositoryAPI as JobRepository,
)


class JobCancelled(RuntimeError):
    """
    Report that the handler stopped because cancellation was requested.

    Raise it at a checkpoint, normally
    through :meth:`JobRunContext.raise_if_cancel_requested`. The run is recorded as
    cancelled. Work already done is not undone.
    """


class JobDeadlineExceeded(RuntimeError):
    """
    Report that the handler stopped because its time ran out.

    The run is recorded as timed out. Work already done is not undone, so attach a
    ``result`` when the caller needs to know how far it got.


    :ivar result: Receipt for the work completed, or None.
    """

    def __init__(self, message: str, result: dict[str, Any] | None = None):
        """
        Describe the missed deadline.


        :param message: Explanation stored with the run.
        :param result: JSON-serializable receipt for the work completed, or None.
        :return: None.
        """
        super().__init__(message)
        self.result = result


class JobOutcomeFailure(RuntimeError):
    """
    Report that the job did not succeed, but keep a receipt of what it did.

    Use this instead of an ordinary exception when some effects are already in place and
    the user will need to see them. An ordinary exception fails the run without a
    receipt.


    :ivar result: Copy of the receipt, taken when the exception was created.
    :ivar cancelled: Whether to record the run as cancelled instead of failed.
    """

    def __init__(
        self, message: str, result: dict[str, Any], *, cancelled: bool = False
    ):
        """
        Describe the failure and take a copy of its receipt.

        The receipt is copied through JSON, so later changes to the original do not
        affect it and a bad receipt is rejected here.


        :param message: Explanation stored with the run.
        :param result: JSON-serializable receipt for the work completed.
        :param cancelled: Record the run as cancelled instead of failed.
        :return: None.
        :raises TypeError: If the receipt holds something JSON cannot represent.
        :raises ValueError: If the receipt holds NaN or an infinity.
        """
        super().__init__(message)
        import json

        self.result = json.loads(json.dumps(result, allow_nan=False))
        self.cancelled = cancelled


class JobHandlerAPI(ABC):
    """
    Run every durable job of one kind.

    Subclass :class:`LiuXin_alpha_plugins.jobs.JobHandlerBase` to get safe defaults for
    the three optional decisions: whether to hold a job, what it must not overlap with,
    and whether it can resume.


    :ivar job_kind: Kind of job this handler accepts, as stored in the ledger.
    :ivar guarded_execution: Whether the worker holds an operating-system lock while the
        job runs. The lock stops a retry from overlapping an earlier attempt that is
        still alive, and automatic recovery requires it. False by default.
    """

    job_kind: str

    guarded_execution = False

    @abc.abstractmethod
    def admission_reason(self, payload_json: str) -> str | None:
        """
        Say why a job must wait, or None if it can start.

        The worker asks before claiming a job, and again just before running it. A held
        job stays queued without using up an attempt, and is asked again later. Keep
        this quick and free of side effects.


        :param payload_json: The run's captured JSON payload, exactly as submitted.
        :return: A non-empty reason of at most 1000 characters, or None to let the job
            run. If this raises or returns anything else, the job is held.
        """
        ...

    @abc.abstractmethod
    def execution_key(self, payload_json: str) -> str | None:
        """
        Name the thing this job must have to itself while it runs.

        Two jobs with the same key never run at once, even if they are of different
        kinds. Use it when separate commands could change the same object, for example
        by returning the identity of the Store involved.


        :param payload_json: The run's captured JSON payload.
        :return: A key shared by every job that must not overlap this one, or None if
            overlap is safe.
        """
        ...

    @abc.abstractmethod
    def can_resume(self, payload_json: str) -> bool:
        """
        Say whether an interrupted job can safely be run again from its payload.

        Recovery asks this after a worker disappears partway through. Return True only
        if repeating the work cannot duplicate or damage what was already done. It is
        not asked unless ``guarded_execution`` is true.


        :param payload_json: The captured JSON payload of the interrupted run.
        :return: True to start a new attempt automatically, or False to leave the run
            for a person to decide.
        """
        ...

    @abstractmethod
    def validate_payload(self, payload_json: str) -> None:
        """
        Reject a payload this handler cannot run.

        The worker calls this after claiming a run and before reporting progress, taking
        locks or executing. It must be free of side effects.


        :param payload_json: The run's captured JSON payload, exactly as submitted.
        :return: None when the payload is acceptable.
        :raises Exception: Any exception rejects the payload; the run fails and
            :meth:`run` is not called.
        """
        raise NotImplementedError

    @abstractmethod
    def run(self, *, payload_json: str, run_context: JobRunContext) -> dict[str, Any]:
        """
        Perform the job and return its result receipt.

        Runs inside any requested execution and resource locks. Report progress,
        heartbeat and cancellation through ``run_context``. The returned mapping is
        stored as the run's ``result_json``; it must serialize as strict JSON, without
        NaN or infinity. Returning normally records success, or a timeout if the
        captured deadline passed; the receipt is kept either way.


        :param payload_json: The run's captured JSON payload, already validated.
        :param run_context: Progress, log, heartbeat and cancellation services for this
            run.
        :return: JSON-serializable receipt describing completed effects.
        :raises JobOutcomeFailure: If the job did not succeed; its ``result`` receipt is
            stored and the run is marked failed or cancelled.
        :raises JobCancelled: If cancellation was acknowledged at a checkpoint.
        :raises JobDeadlineExceeded: If the deadline was acknowledged at a checkpoint.
        """
        raise NotImplementedError


@dataclasses.dataclass(slots=True)
class JobRunContext:
    """
    Give a running handler its link back to the ledger.

    A worker holds each run under a *lease*: a claim that expires unless renewed. Every
    method that touches the ledger proves the claim is still this worker's. If it is
    not, the repository
    raises :class:`~LiuXin_alpha_plugins.api.jobs.errors.JobLeaseLost`, and the handler
    must stop reporting. Losing the lease does not undo work already done.


    :ivar repository: Ledger access borrowed from the host.
    :ivar job_definition_id: Ledger ID of the job.
    :ivar job_run_id: Ledger ID of this attempt at the job.
    :ivar worker_id: Identity of the worker holding the lease.
    :ivar started_timestamp_ep_k: When the attempt started, in milliseconds since the
        Unix epoch.
    :ivar lease_token: Secret that proves this worker's claim.
    :ivar lease_for_s: How many seconds each heartbeat extends the lease.
    :ivar deadline_monotonic: Time limit on the :func:`time.monotonic` clock, or None
        for no limit.
    """

    repository: JobRepository
    job_definition_id: int
    job_run_id: int
    worker_id: str
    started_timestamp_ep_k: int
    lease_token: str
    lease_for_s: float = 60.0
    deadline_monotonic: float | None = None

    def heartbeat(self, message: str | None = None) -> None:
        """
        Extend the lease and record that the job is still alive.

        The host's worker also renews the lease in the background, so a handler needs
        this only to leave a message at a particular point.


        :param message: Text for the run's event history, or None for a generic entry.
        :return: None.
        :raises JobLeaseLost: If this worker no longer holds the run.
        """
        self.repository.heartbeat(
            self.job_run_id,
            worker_id=self.worker_id,
            lease_token=self.lease_token,
            message=message,
            lease_for_s=self.lease_for_s,
        )

    def update_progress(self, update: JobProgressUpdate) -> None:
        """
        Replace the run's reported progress.

        The four values are stored together, so a value left as None clears the previous
        one.


        :param update: Progress to show.
        :return: None.
        :raises JobLeaseLost: If this worker no longer holds the run.
        """
        self.repository.update_progress(
            self.job_run_id,
            update,
            worker_id=self.worker_id,
            lease_token=self.lease_token,
        )

    def is_cancel_requested(self) -> bool:
        """
        Return whether the job should stop, by request or because time is up.

        This reads the ledger. To stop with the right outcome,
        call :meth:`raise_if_cancel_requested` instead.


        :return: True if a user asked to cancel the run or its deadline has passed.
        :raises JobLeaseLost: If this worker no longer holds the run.
        """
        run = self.repository.check_claim(
            self.job_run_id, worker_id=self.worker_id, lease_token=self.lease_token
        )
        return bool(run.cancel_requested) or self.deadline_exceeded()

    def deadline_exceeded(self) -> bool:
        """
        Return whether the run's time limit has passed.

        This only reads the clock; it does not contact the ledger.


        :return: True once the deadline is reached; always False without one.
        """
        return (
            self.deadline_monotonic is not None
            and time.monotonic() >= self.deadline_monotonic
        )

    def raise_if_cancel_requested(self) -> None:
        """
        Stop here if the job was cancelled or has run out of time.

        Call this at points where stopping is safe, such as before each file. When both
        apply, the deadline is reported.


        :return: None if the job may continue.
        :raises JobDeadlineExceeded: If the deadline has passed.
        :raises JobCancelled: If cancellation was requested.
        :raises JobLeaseLost: If this worker no longer holds the run.
        """
        cancelled = self.is_cancel_requested()
        if self.deadline_exceeded():
            raise JobDeadlineExceeded(
                "Execution deadline reached at a handler checkpoint; inspect prior effects"
            )
        if cancelled:
            raise JobCancelled("Cancelled at a handler checkpoint")

    def log(self, message: str, *, event_json: str | None = None) -> None:
        """
        Add a message to the run's log in the ledger.


        :param message: Text to record.
        :param event_json: Structured details as JSON text, or None.
        :return: None.
        :raises JobLeaseLost: If this worker no longer holds the run.
        """
        self.repository.append_log(
            self.job_run_id,
            worker_id=self.worker_id,
            lease_token=self.lease_token,
            message=message,
            event_json=event_json,
        )
