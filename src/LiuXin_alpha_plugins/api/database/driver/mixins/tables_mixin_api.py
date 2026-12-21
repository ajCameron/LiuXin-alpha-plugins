"""
Define how a driver creates main tables.
"""

__stability__ = "stable"

import abc
from collections.abc import Mapping
from typing import Iterable, Optional, Union


class DriverTablesMixinAPI(abc.ABC):
    """
    Create main tables that follow the naming conventions.

    The method notes describe how LiuXin's SQL drivers behave; where SQLite and
    PostgreSQL differ, they say so.
    """

    @abc.abstractmethod
    def direct_create_main_table(
        self,
        table_name: str,
        column_headings: Mapping[str, Mapping[str, str]] | None = None,
        index_on: Optional[Union[str, Iterable[str]]] = "all",
        default_datatype: str = "TEXT",
        default_unique: bool = False,
    ) -> None:
        """
        Create a main table.

        Without ``column_headings`` the table gets one data column, with an index. With
        them it gets those columns and no indexes.


        :param table_name: Plural name for the table. Its singular becomes the prefix of
            every column.
        :param column_headings: Column settings by column suffix, each with an optional
            ``datatype``. This must be a mapping, although the annotation says
            otherwise.
        :param index_on: Must be ``"all"`` when ``column_headings`` is not given;
            otherwise ignored.
        :param default_datatype: Type for columns that do not name one.
        :param default_unique: Accepted but not used.
        :return: None.
        """
