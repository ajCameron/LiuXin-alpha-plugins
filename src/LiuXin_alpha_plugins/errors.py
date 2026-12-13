"""
Root exception shared by the SDK and the LiuXin application.

Import :class:`LiuXinException` from here. ``api.database.errors`` re-exports the
same class for existing imports.
"""

__stability__ = "stable"

__all__ = ["LiuXinException"]


class LiuXinException(Exception):
    """
    Root of LiuXin's own exception hierarchy.

    Catching it catches the errors that derive from it, not every error a LiuXin
    operation can raise: Provider, storage and job errors are not rooted here yet.

    Example:
        >>> issubclass(LiuXinException, Exception)
        True
    """
