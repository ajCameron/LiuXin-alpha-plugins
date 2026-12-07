"""Shared plugin contract values; no host assembly."""


class JobLeaseLost(RuntimeError):
    """The caller no longer owns an unexpired claim and must stop reporting effects."""
