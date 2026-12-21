"""
Define how a driver deletes rows.
"""

__stability__ = "stable"

import abc
from collections.abc import Iterable
from typing import Any


class DriverDeleteMixinAPI(abc.ABC):
    """
    Delete rows by ID, by value, or all at once.

    Deleting a row that does not exist is not an error. If any deletion in a call fails,
    for example because of a foreign key, none of them takes effect. The method notes
    describe how LiuXin's SQL drivers behave; where SQLite and PostgreSQL differ, they
    say so.
    """

    @abc.abstractmethod
    def direct_clear_table(self, target_table: str) -> bool:
        """
        Delete every row in a table and commit.


        :param target_table: Name of an existing table.
        :return: True if the table is empty afterwards.
        """

    @abc.abstractmethod
    def direct_delete(
        self, target_table: str, column: str, value: Any, many: bool = False
    ) -> bool:
        """
        Delete the rows whose column has a given value.


        :param target_table: Name of an existing table.
        :param column: Name of a column in that table.
        :param value: Value to match, or several values when ``many`` is true.
        :param many: Treat ``value`` as a collection of values.
        :return: True, whether or not anything matched.
        """

    # Todo: Switch over to returning the affected ids?
    @abc.abstractmethod
    def direct_delete_many(
        self, target_table: str, column: str, values: Iterable[Any]
    ) -> bool | None:
        """
        Delete the rows whose column has any of several values.


        :param target_table: Name of an existing table.
        :param column: Name of a column in that table.
        :param values: Values to match.
        :return: None.
        """

    @abc.abstractmethod
    def direct_delete_many_by_ids(
        self, target_table: str, row_ids: Iterable[int]
    ) -> bool:
        """
        Delete several rows by ID.


        :param target_table: Name of an existing table.
        :param row_ids: IDs of the rows.
        :return: True, whether or not all of the rows existed.
        """

    @abc.abstractmethod
    def direct_delete_row_by_id(self, target_table: str, row_id: int) -> bool:
        """
        Delete one row by ID.


        :param target_table: Name of an existing table.
        :param row_id: ID of the row.
        :return: True, whether or not the row existed.
        """
