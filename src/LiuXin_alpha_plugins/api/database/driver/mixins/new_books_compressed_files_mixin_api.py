"""
Define how a driver handles groups of files waiting to be imported.
"""

__stability__ = "stable"

import abc
from typing import Any, Iterable, Mapping


class DriverNewBooksCompressedFilesMixinAPI(abc.ABC):
    """
    Read and remove groups of files that are waiting to be imported.

    The files of one book share a group ID in the ``new_books`` table. These methods
    only manage that list and do not import anything. The method notes describe how
    LiuXin's SQL drivers behave; where SQLite and PostgreSQL differ, they say so.
    """

    # Todo: Switch over to returning the affected ids?
    @abc.abstractmethod
    def direct_delete_book_group(self, group_id: int | str) -> None:
        """
        Remove a group from the waiting list.


        :param group_id: ID of the group.
        :return: None.
        :raises ValueError: If the ID is not a kind of value the database accepts.
        """

    @abc.abstractmethod
    def direct_get_next_book_group(self) -> tuple[list[dict[str, Any]], int | None]:
        """
        Return the group with the lowest ID, without removing it.


        :return: The group's rows and its ID, or an empty list and None if nothing is
            waiting.
        """

    @abc.abstractmethod
    def sum_book_group_sizes(self, book_group: Iterable[Mapping[str, Any]]) -> int:
        """
        Add up the recorded sizes of a group's files.


        :param book_group: The group's rows, each with ``new_book_size``.
        :return: Total size in bytes; 0 for an empty group.
        """
