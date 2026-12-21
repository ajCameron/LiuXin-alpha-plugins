# -*- coding: utf-8 -*-

"""
Define the writer interface for the formats stored in Palm databases.
"""

from __future__ import annotations

__stability__ = "experimental"

import typing as _typing

__license__ = "GPL v3"
__copyright__ = "2009, John Schember <john@nachtimwald.com>"
__docformat__ = "restructuredtext en"


class FormatWriter(object):
    """
    Write a book as one of the ebook formats held in Palm databases.

    Unlike :class:`~LiuXin_alpha_plugins.api.formats.palm_formatreader.FormatReader`,
    this is an ordinary class: a subclass that misses a method can be created, and fails
    when that method is called.
    """

    def __init__(self: _typing.Self, opts: _typing.Any, log: _typing.Any) -> None:
        """
        Keep the output options and log for a later write.


        :param opts: Output options for this conversion.
        :param log: Conversion log to write to.
        :return: None.
        :raises NotImplementedError: Always; subclasses must override this.
        """
        raise NotImplementedError()

    def write_content(
        self: _typing.Self,
        oeb_book: _typing.Any,
        output_stream: _typing.Any,
        metadata: _typing.Any = None,
    ) -> None:
        """
        Write a complete Palm database, header included.


        :param oeb_book: Converted book to write.
        :param output_stream: Open binary stream to write to; the caller closes it.
        :param metadata: Metadata for the database, or None to use what the book holds.
        :return: None.
        :raises NotImplementedError: Always; subclasses must override this.
        """
        raise NotImplementedError()
