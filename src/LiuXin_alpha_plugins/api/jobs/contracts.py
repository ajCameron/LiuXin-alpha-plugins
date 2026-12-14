"""Shared plugin contract values; no host assembly."""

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
    """A handler acknowledged cancellation at a cooperative checkpoint."""


class JobDeadlineExceeded(RuntimeError):
    """An executor acknowledged its captured deadline; prior effects may remain."""

    def __init__(self, message: str, result: dict[str, Any] | None = None):
        super().__init__(message)
        self.result = result


class JobOutcomeFailure(RuntimeError):
    """Preserve a domain's partial-effect receipt when its workflow did not succeed."""

    def __init__(
        self, message: str, result: dict[str, Any], *, cancelled: bool = False
    ):
        super().__init__(message)
        import json

        self.result = json.loads(json.dumps(result, allow_nan=False))
        self.cancelled = cancelled


class JobHandlerAPI(ABC):
    """
    Runtime handler for one durable job kind.

    Example:
        Exercise JobHandlerAPI through a regression in the LiuXin-alpha repository::

            python -m pytest -q tests/jobs/test_jobs_repository.py
    """

    job_kind: str

    guarded_execution = False

    @abc.abstractmethod
    def admission_reason(self, payload_json: str) -> str | None:
        """
        Return a persistent hold reason, or None to admit new execution.

        This hook must be bounded and side-effect free. It is rechecked before
        execution; a hold does not consume an attempt or cancel admitted work.
        """
        ...

    @abc.abstractmethod
    def execution_key(self, payload_json: str) -> str | None:
        """Optionally exclude different commands operating on one durable domain object."""
        ...

    @abc.abstractmethod
    def can_resume(self, payload_json: str) -> bool:
        """Return true only when repeating captured intent is safe for this domain."""
        ...

    @abstractmethod
    def validate_payload(self, payload_json: str) -> None:
        """
        Reject a captured payload this handler cannot run.

        The worker calls this after claiming a run and before any progress,
        exclusion or execution. It must be side-effect free; raising fails the run
        without calling :meth:`run`.

        Example:
            Exercise JobHandlerAPI.validate payload through a regression in the LiuXin-alpha repository::

                python -m pytest -q tests/jobs/test_jobs_repository.py

        :param payload_json: The run's captured JSON payload, exactly as submitted.
        :return: None when the payload is acceptable.
        :raises Exception: Any exception rejects the payload and fails the run.
        """
        raise NotImplementedError

    @abstractmethod
    def run(self, *, payload_json: str, run_context: JobRunContext) -> dict[str, Any]:
        """
        Perform the job and return its result receipt.

        Runs inside any requested execution and resource guards. Report progress,
        heartbeat and cancellation through ``run_context``. The returned mapping is
        stored as the run's ``result_json``; it must serialize as strict JSON (no NaN
        or infinity). Returning normally records success, or a timeout if the
        captured deadline passed, with the receipt kept either way.

        Example:
            Exercise JobHandlerAPI.run through a regression in the LiuXin-alpha repository::

                python -m pytest -q tests/jobs/test_jobs_repository.py

        :param payload_json: The run's captured JSON payload, already validated.
        :param run_context: Lease-bound progress, log, heartbeat and cancellation
            services for this run.
        :return: JSON-serializable result receipt describing completed effects.
        :raises JobOutcomeFailure: The workflow did not succeed; its ``result``
            receipt is stored and the run is marked failed or cancelled.
        :raises JobCancelled: Cancellation was acknowledged at a checkpoint.
        """
        raise NotImplementedError


@dataclasses.dataclass(slots=True)
class JobRunContext:
    """
    Mutable execution context exposed to a running job handler.

    Progress, logs, heartbeat and cancellation checkpoints validate the captured
    lease token. JobLeaseLost forbids further reporting; it does not undo external
    effects. Handlers can acknowledge cancellation with raise_if_cancel_requested.

    Example:
        Exercise JobRunContext through a regression in the LiuXin-alpha repository::

            python -m pytest -q tests/jobs/test_jobs_repository.py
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
        Perform the heartbeat operation under explicit file-format and conversion rules.

        Example:
            Exercise JobRunContext.heartbeat through a regression in the LiuXin-alpha repository::

                python -m pytest -q tests/jobs/test_jobs_repository.py


        :param message: Value supplied for message under the utility contract.
        :return: None; the operation mutates state, writes output or performs cleanup in
            place.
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
        Perform the update progress operation under explicit file-format and conversion rules.

        Example:
            Exercise JobRunContext.update progress through a regression in the LiuXin-alpha repository::

                python -m pytest -q tests/jobs/test_jobs_repository.py


        :param update: Value supplied for update under the utility contract.
        :return: None; the operation mutates state, writes output or performs cleanup in
            place.
        """
        self.repository.update_progress(
            self.job_run_id,
            update,
            worker_id=self.worker_id,
            lease_token=self.lease_token,
        )

    def is_cancel_requested(self) -> bool:
        """
        Return whether is cancel requested holds for the supplied ebook data.

        Example:
            Exercise JobRunContext.is cancel requested through a regression in the LiuXin-alpha repository::

                python -m pytest -q tests/jobs/test_jobs_repository.py


        :return: True when the documented condition holds; otherwise False.
        """
        run = self.repository.check_claim(
            self.job_run_id, worker_id=self.worker_id, lease_token=self.lease_token
        )
        return bool(run.cancel_requested) or self.deadline_exceeded()

    def deadline_exceeded(self) -> bool:
        """Observe the attempt's monotonic execution deadline without changing state."""
        return (
            self.deadline_monotonic is not None
            and time.monotonic() >= self.deadline_monotonic
        )

    def raise_if_cancel_requested(self) -> None:
        """Acknowledge cancellation before the next domain effect or checkpoint."""
        cancelled = self.is_cancel_requested()
        if self.deadline_exceeded():
            raise JobDeadlineExceeded(
                "Execution deadline reached at a handler checkpoint; inspect prior effects"
            )
        if cancelled:
            raise JobCancelled("Cancelled at a handler checkpoint")

    def log(self, message: str, *, event_json: str | None = None) -> None:
        """
        Perform the log operation under explicit file-format and conversion rules.

        Example:
            Exercise JobRunContext.log through a regression in the LiuXin-alpha repository::

                python -m pytest -q tests/jobs/test_jobs_repository.py


        :param message: Value supplied for message under the utility contract.
        :param event_json: Value supplied for event json under the utility contract.
        :return: None; the operation mutates state, writes output or performs cleanup in
            place.
        """
        self.repository.append_log(
            self.job_run_id,
            worker_id=self.worker_id,
            lease_token=self.lease_token,
            message=message,
            event_json=event_json,
        )
