"""Callable-job backend contracts; execution and process ownership belong to the host."""

from __future__ import annotations

__stability__ = "stable"
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Callable


@dataclass
class JobRequest:
    """
    Description of a callable to execute.

    Example:
        Exercise JobRequest through a consuming regression::

            python -m pytest -q tests/utils/jobs/test_jobs_manager.py
    """

    module_name: str
    function_name: str
    args: tuple[Any, ...] = ()
    kwargs: dict[str, Any] = field(default_factory=dict)
    module_is_source_code: bool = False
    cwd: str | None = None
    env: dict[str, str] | None = None


@dataclass
class JobExecution:
    """
    Execution result returned by a backend.

    Example:
        Exercise JobExecution through a consuming regression::

            python -m pytest -q tests/utils/jobs/test_jobs_manager.py
    """

    ok: bool
    result: Any = None
    traceback: str | None = None
    log_path: str | None = None
    timed_out: bool = False
    aborted: bool = False


class JobBackend(ABC):
    """
    Backend interface for running a `JobRequest`.

    Example:
        Exercise JobBackend through a consuming regression::

            python -m pytest -q tests/utils/jobs/test_jobs_manager.py
    """

    name: str

    @abstractmethod
    def run(
        self,
        request: JobRequest,
        *,
        timeout: float,
        no_output: bool,
        heartbeat: Callable[[], bool] | None,
        abort: Any,
        log_path: str | None = None,
    ) -> JobExecution:
        """
        Perform the run utility operation under explicit compatibility rules.

        Example:
            Exercise JobBackend.run through a consuming regression::

                python -m pytest -q tests/utils/jobs/test_jobs_manager.py


        :param request: Value supplied for request under the utility contract.
        :param timeout: Maximum wait time before the operation fails.
        :param no_output: Value supplied for no output under the utility contract.
        :param heartbeat: Value supplied for heartbeat under the utility contract.
        :param abort: Value supplied for abort under the utility contract.
        :param log_path: Value supplied for log path under the utility contract.
        :return: None; the operation mutates state, writes output or performs cleanup in
            place.
        """
        raise NotImplementedError
