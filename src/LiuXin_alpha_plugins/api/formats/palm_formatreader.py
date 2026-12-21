# -*- coding: utf-8 -*-

"""
Define the reader interface for the formats stored in Palm databases.

A ``.pdb`` file is a container: its header identifies which ebook format is inside, such
as eReader, Plucker or PalmDOC. The host reads the header and picks the
matching :class:`FormatReader`.
"""

from __future__ import annotations

__stability__ = "experimental"

import typing as _typing
from abc import ABC, abstractmethod
from os import PathLike
from typing import BinaryIO

__license__ = "GPL v3"
__copyright__ = "2009, John Schember <john@nachtimwald.com>"
__docformat__ = "restructuredtext en"


class FormatReader(ABC):
    """
    Read one ebook format out of a Palm database.
    """

    @abstractmethod
    def __init__(
        self: _typing.Self,
        header: object,
        stream: BinaryIO,
        log: object,
        options: object,
    ) -> None:
        """
        Prepare to read a Palm database whose header is already parsed.


        :param header: Parsed Palm database header, giving access to the records.
        :param stream: Open binary stream over the whole database, borrowed from the
            caller.
        :param log: Conversion log to write to.
        :param options: Input options for this conversion.
        :return: None.
        """
        ...

    @abstractmethod
    def extract_content(
        self: _typing.Self,
        output_dir: str | PathLike[str],
    ) -> object:
        """
        Unpack the book into a folder as HTML, images and an OPF package file.


        :param output_dir: Existing folder to write into.
        :return: Path of the OPF file, which the conversion reads next.
        """
        ...
