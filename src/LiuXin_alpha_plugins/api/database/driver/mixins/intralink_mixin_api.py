"""
Define how a driver creates links within one table.
"""

from __future__ import annotations

__stability__ = "stable"

import abc
from typing import Iterable, Optional, Union


class DriverIntralinkMixinAPI(abc.ABC):
    """
    Build the tables that link rows of one main table to each other.

    An example is a work that is a sequel to another work. These methods return SQL and
    do not run it. The method notes describe how LiuXin's SQL drivers behave; where
    SQLite and PostgreSQL differ, they say so.
    """

    @abc.abstractmethod
    def direct_build_allowed_types_table_intralink(
        self, for_table: str, allowed_types: Optional[Iterable[str]] = None
    ) -> list[str]:
        """
        Return the SQL that creates and fills a table of allowed link types.


        :param for_table: Name of the table the types are for.
        :param allowed_types: Types to allow, or None to use the driver's defaults.
        :return: SQL statements; empty if there are no types.
        """

    # Todo: We're gonna need to rename SQL to SQLite - where appropriate
    @abc.abstractmethod
    def direct_build_intralink_table_sql(
        self,
        name: str,
        allowed_types: Optional[Iterable[str]] = None,
        requested_cols: Optional[Union[str, Iterable[str], set[str]]] = None,
        index_both: bool = True,
        nullable_fks: bool = True,
        symmetric: bool = False,
        symmetric_types: Optional[Iterable[str]] = None,
        use_reference_types_table: bool = False,
    ) -> list[str]:
        """
        Return the SQL that creates a table linking rows of one main table.

        A row cannot be linked to itself. For a symmetric relationship, such as "is
        related to", the database accepts the two ends in one order only and rejects the
        reverse; it does not swap them.


        :param name: Name of the main table.
        :param allowed_types: Link types to allow, or None for no restriction. Giving
            any adds the ``type`` column.
        :param requested_cols: Optional link columns to create; ``"all"`` for every one,
            or None for ``type`` only.
        :param index_both: Create an index on each end of the link.
        :param nullable_fks: Allow either end of a link to be empty.
        :param symmetric: Treat the links as symmetric.
        :param symmetric_types: Limit ``symmetric`` to these types, or None for all
            types.
        :param use_reference_types_table: Leave out the built-in type check, because a
            separate table of types will be installed.
        :return: SQL statements, in order.
        """
