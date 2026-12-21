"""
Describe a function call that a backend runs, possibly in another process.

These records carry a call out to a :class:`JobBackend` and its outcome back. They are
separate from durable jobs, which survive a restart; see
``LiuXin_alpha_plugins.api.jobs.contracts`` for those.
"""

from __future__ import annotations

__stability__ = "stable"
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Callable


@dataclass
class JobRequest:
    """
    Say which function to call, with what arguments and in what surroundings.

    The function is named by import path, not passed as an object, so that another
    process can find it.


    :ivar module_name: Import path of the module, or its source text when
        ``module_is_source_code`` is true.
    :ivar function_name: Name of the function within that module.
    :ivar args: Positional arguments. They must be picklable for a process backend.
    :ivar kwargs: Keyword arguments, with the same restriction.
    :ivar module_is_source_code: Treat ``module_name`` as Python source to execute. The
        source runs with the backend's full privileges, so it must be trusted.
    :ivar cwd: Working directory for the call, or None to leave it alone.
    :ivar env: Environment variables to set during the call, or None.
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
    Report how a call ended.


    :ivar ok: Whether the function returned normally.
    :ivar result: The function's return value when ``ok`` is true.
    :ivar traceback: Formatted traceback, or a short reason when the backend itself
        stopped the call; None on success.
    :ivar log_path: File holding the call's captured output, or None if none was kept.
    :ivar timed_out: Whether the call was stopped by the timeout or by a failed
        heartbeat.
    :ivar aborted: Whether the call was stopped because the caller asked.
    """

    ok: bool
    result: Any = None
    traceback: str | None = None
    log_path: str | None = None
    timed_out: bool = False
    aborted: bool = False


class JobBackend(ABC):
    """
    Run a :class:`JobRequest` and report the outcome.


    :ivar name: Short name used to choose the backend, such as ``"process"``.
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
        Run the request and wait for it to finish.

        A failure inside the function is reported in the result, not raised. How
        promptly a running call can be stopped depends on the backend: one that runs in
        the caller's own process may only be able to check before it starts.


        :param request: The call to make.
        :param timeout: Seconds to allow. Backends may be unable to enforce this; a
            negative value means no limit.
        :param no_output: Discard the call's output instead of writing a log file.
        :param heartbeat: Function the backend calls while waiting. Returning False
            stops the job and reports it as timed out. None disables the check.
        :param abort: Event-like object with ``is_set()``; when set, the job is stopped.
            None disables the check.
        :param log_path: File for the call's output, or None to let the backend choose.
            Ignored when ``no_output`` is true.
        :return: The outcome, whether the call succeeded, failed or was stopped.
        """
        raise NotImplementedError
