"""
Helpers for HTML book member paths and text.
"""

from __future__ import annotations

__stability__ = "experimental"

from pathlib import PurePosixPath

from LiuXin_alpha_plugins.api.formats.html import (
    HTMLBookPathError,
)
from LiuXin_alpha_plugins.api.formats.html import (
    _checked_member_path as checked_member_path,
)
from LiuXin_alpha_plugins.api.formats.html import (
    _has_visible_character as has_visible_character,
)


def member_path(text: str) -> PurePosixPath:
    """
    Turn text into a member path, refusing anything that is not one.

    Use this for text that comes from a file, an archive or a manifest. A
    member path is relative, uses ``/`` between segments, and has no empty,
    ``.`` or ``..`` segment, no drive, no backslash and no NUL character. The
    text is checked as written, before any tidying could hide a problem.

    Example:
        >>> member_path("images/cover.jpg")
        PurePosixPath('images/cover.jpg')
        >>> try:
        ...     member_path("text//page.html")
        ... except HTMLBookPathError as error:
        ...     print(error)
        member path 'text//page.html' has an empty segment


    :param text: The path as written in its source.
    :return: The same path as a :class:`~pathlib.PurePosixPath`.
    :raises HTMLBookPathError: If the text is not a member path.
    """
    if not text:
        raise HTMLBookPathError("a member path must not be empty")
    segments = text.split("/")
    if text.startswith("/"):
        raise HTMLBookPathError(f"member path {text!r} is not relative")
    if "" in segments:
        raise HTMLBookPathError(f"member path {text!r} has an empty segment")
    if "." in segments:
        raise HTMLBookPathError(f"member path {text!r} has a '.' segment")
    return checked_member_path(PurePosixPath(text), "member path")


__all__ = [
    "checked_member_path",
    "has_visible_character",
    "member_path",
]
