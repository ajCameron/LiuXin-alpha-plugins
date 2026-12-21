"""
Remember what happened when each plugin was loaded, started and stopped.

This lets the host explain why a plugin is missing. Only observations already made are
recorded; nothing here imports or tests a plugin. Records are kept in memory for the
life of the process.
"""

__stability__ = "stable"

from dataclasses import dataclass
from threading import RLock
from typing import Literal


@dataclass(frozen=True, slots=True)
class PluginObservation:
    """
    Record the latest result of one phase in one plugin's life.


    :ivar identity: Name identifying the plugin or its declaration.
    :ivar phase: Which phase was observed.
    :ivar state: Short name for the result, such as ``"import_failed"``.
    :ivar error_type: Class name of the exception, if there was one. Its message is left
        out because it might contain private paths or credentials.
    :ivar reason: Explanation that is safe to show, or None.
    """

    identity: str
    phase: Literal["discovery", "initialization", "shutdown"]
    state: str
    error_type: str | None = None
    reason: str | None = None


_lock = RLock()
_observations: dict[tuple[str, str], PluginObservation] = {}


def observe(
    identity: str,
    phase: Literal["discovery", "initialization", "shutdown"],
    state: str,
    *,
    error: BaseException | None = None,
    reason: str | None = None,
) -> None:
    """
    Record the latest result for one plugin and phase, replacing the previous one.

    Only the 4096 most recent records are kept.


    :param identity: Name identifying the plugin or its declaration.
    :param phase: Which phase was observed.
    :param state: Short name for the result.
    :param error: Exception that caused it, if any. Only its class name is kept.
    :param reason: Explanation that is safe to show. Do not build it from the
        exception's text.
    :return: None.
    """
    observation = PluginObservation(
        identity, phase, state, None if error is None else type(error).__name__, reason
    )
    with _lock:
        key = identity, phase
        _observations.pop(key, None)
        _observations[key] = observation
        while len(_observations) > 4096:
            del _observations[next(iter(_observations))]


def observations() -> tuple[PluginObservation, ...]:
    """
    Return the current records, least recently updated first.


    :return: One record per plugin and phase.
    """
    with _lock:
        return tuple(_observations.values())


def import_failed(declaration: str, error: BaseException) -> None:
    """
    Record that a plugin supplied with the application could not be imported.


    :param declaration: Name of the plugin's declaration.
    :param error: Exception raised by the import.
    :return: None.
    """
    observe(
        declaration,
        "discovery",
        "import_failed",
        error=error,
        reason="Bundled plugin could not be imported",
    )
