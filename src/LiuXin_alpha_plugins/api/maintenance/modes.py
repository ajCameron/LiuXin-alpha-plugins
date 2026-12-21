"""
Define when maintenance work must be finished, and the records kept about it.
"""

__stability__ = "stable"

from enum import StrEnum
from typing import Literal, NotRequired, TypedDict


class MaintenanceMode(StrEnum):
    """
    Say when a plugin's work must be finished.

    ``LAZY`` work is recorded with the change and done later. Until then the derived
    data can be out of date. ``PROMPT`` work is done in the same transaction as the
    change, so if it fails, the change fails too. Priority only decides the order of
    work; it does not make lazy work prompt.

    Example:
        >>> MaintenanceMode.LAZY.value
        'lazy'
    """

    LAZY = "lazy"
    PROMPT = "prompt"


class InstalledPlugin(TypedDict):
    """
    Hold a row of the ``maintenance_plugins`` table, which lists installed plugins.
    """

    plugin_id: str
    version: str
    mode: Literal["lazy", "prompt"]
    enabled: int
    priority: int
    dependencies_json: str
    definition_json: str
    retry_limit: int
    retry_backoff_s: float


class MaintenanceObligation(TypedDict):
    """
    Hold one piece of work that a plugin owes for one change.

    Columns about delivery and completion are None until those have happened. Names
    ending in ``_ms`` are times in milliseconds.
    """

    obligation_id: int
    change_id: int
    plugin_id: str
    plugin_version: str
    mode: Literal["lazy", "prompt"]
    completed_ms: int | None
    attempts: int
    available_ms: int
    retry_generation: int
    last_error: str | None
    last_failure_run_id: int | None
    job_ledger_uuid: str | None
    job_run_id: int | None
    table_name: str
    row_id: int
    operation: Literal["insert", "update", "delete", "manual"]
    before_json: str | None
    after_json: str | None
    event_json: str | None
    ancestry_json: str
    created_ms: int


class MaintenanceObligationStatus(MaintenanceObligation):
    """
    Add facts for diagnosis to a piece of owed work.

    These are worked out when asked for, and are not stored.
    """

    age_ms: int
    implementation_available: bool


class RebuildCheckpoint(TypedDict):
    """
    Record how far a rebuild of derived data has got, so that it can continue later.
    """

    name: str
    run_uuid: str
    signature: str
    plugins: list[str]
    source_table: str
    source_bound: int | None
    projection_bound: str | None
    source_cursor: int | None
    projection_cursor: str | None
    phase: Literal["source", "projections", "waiting"]
    scanned: int
    scheduled: int
    started_ms: int
    last_change_id: int
    updated_ms: NotRequired[int]
