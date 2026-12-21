"""
Name the purposes that a copy of a file can have.
"""

__stability__ = "stable"

from enum import StrEnum


class ReplicaMode(StrEnum):
    """
    Name the operational purpose of a concrete Asset copy.

    Active, backup, archive, cache, transient, and unmanaged are string-valued policy labels.
    Choosing a mode does not itself establish availability, verification, placement eligibility, or
    lifecycle behavior.

    Example:
        >>> ReplicaMode.BACKUP.value
        'backup'
    """

    ACTIVE = "active"
    BACKUP = "backup"
    ARCHIVE = "archive"
    CACHE = "cache"
    TRANSIENT = "transient"
    UNMANAGED = "unmanaged"
