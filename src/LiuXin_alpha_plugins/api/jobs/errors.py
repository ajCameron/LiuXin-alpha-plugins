"""Shared plugin contract values; no host assembly."""

__stability__ = "stable"


class JobLeaseLost(RuntimeError):
    """The caller no longer owns an unexpired claim and must stop reporting effects."""
