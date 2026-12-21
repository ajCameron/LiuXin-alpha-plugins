"""
Define what is common to main tables and link tables in a cache.
"""

from __future__ import annotations

from LiuXin_alpha_plugins.api.cache_backends.types import InterlinkRowT, RowT

__stability__ = "experimental"
import abc
from dataclasses import dataclass
from enum import Enum
from typing import TYPE_CHECKING, Generic

from LiuXin_alpha_plugins.api.cache_backends.types import DatabaseT

if TYPE_CHECKING:
    from LiuXin_alpha_plugins.api.cache_backends.types import DatabaseT
ONE_ONE, MANY_ONE, MANY_MANY, ONE_MANY = range(4)
null = object()


class TableTypes(Enum):
    """
    Name the cardinality of a link table, read from source to destination.

    These are enum members, not integers. Use ``.value`` to compare with the older
    module constants such as ``ONE_ONE``.

    Example:
        >>> TableTypes.ONE_ONE.value == ONE_ONE
        True
    """

    ONE_ONE = ONE_ONE
    MANY_ONE = MANY_ONE
    MANY_MANY = MANY_MANY
    ONE_MANY = ONE_MANY


@dataclass(frozen=True, slots=True)
class TableMetadata:
    """
    Say what a cached table is called and what kind it is.

    Example:
        >>> TableMetadata("books", main_table=True).is_interlink
        False


    :ivar table_name: Name of the table.
    :ivar main_table: Whether it holds things such as books or tags.
    :ivar is_interlink: Whether it links two different main tables.
    :ivar is_intralink: Whether it links rows within one main table.
    """

    table_name: str
    main_table: bool
    is_interlink: bool = False
    is_intralink: bool = False


class StorageCacheBaseTableAPI(abc.ABC, Generic[DatabaseT, RowT, InterlinkRowT]):
    """
    Cache one database table.

    A backend implements loading and column discovery. The database is borrowed:
    dropping or replacing it here does not close it.


    :ivar table: Name of the table.
    :ivar db: Database the table reads from, or None when detached.
    :ivar metadata: Name of the table and which kind it is.
    """

    table: str
    db: "DatabaseT | None"
    metadata: TableMetadata

    @abc.abstractmethod
    def __init__(self, table: str, db: "DatabaseT", metadata: TableMetadata) -> None:
        """
        Record the table's details without loading any rows.


        :param table: Name of the table.
        :param db: Database to read from.
        :param metadata: Name of the table and which kind it is.
        :return: None.
        """
        ...

    @abc.abstractmethod
    def _require_attachment(self) -> DatabaseT:
        """
        Return the database, or fail if the table has been detached from it.


        :return: The current database.
        :raises RuntimeError: If no database is attached.
        """
        ...

    @property
    @abc.abstractmethod
    def catalog(self) -> DatabaseT | None:
        """
        Return the table's database, under the name used by the public cache.


        :return: The current database, or None when detached.
        """
        ...

    @catalog.setter
    @abc.abstractmethod
    def catalog(self, db: DatabaseT | None) -> None:
        """
        Replace the table's database without loading any rows.


        :param db: Database to use from now on, or None to detach.
        :return: None.
        """
        ...

    @abc.abstractmethod
    def read(self, db: "DatabaseT") -> None:
        """
        Load the table's rows from a database.


        :param db: Database to read from.
        :return: None.
        """
        ...

    @abc.abstractmethod
    def reload(self, db: "DatabaseT") -> None:
        """
        Load all the table's rows again.

        Fields and other views built from this table are not refreshed. Use the storage
        cache's own reload methods to update everything together.


        :param db: Database to read from.
        :return: None.
        """
        ...

    @property
    @abc.abstractmethod
    def column_headings(self) -> list[str]:
        """
        Return the names of the table's columns.


        :return: Column names.
        """
        ...

    @property
    @abc.abstractmethod
    def column_types(self) -> dict[str, str]:
        """
        Return the declared type of each column.


        :return: Dictionary from column name to the type name used by the database.
        """
        ...
