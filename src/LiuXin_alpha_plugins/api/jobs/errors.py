"""
Define the errors shared by the job ledger and running handlers.
"""

__stability__ = "stable"


class JobLeaseLost(RuntimeError):
    """
    Report that the caller no longer holds the run it is reporting on.

    The lease expired or another process ended the run. Stop reporting: a newer attempt
    may own the record. Effects already made outside the ledger remain.
    """
