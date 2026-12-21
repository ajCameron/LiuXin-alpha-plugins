"""
Provide the state shared by main tables and link tables in a cache.
"""

from __future__ import annotations

from LiuXin_alpha_plugins.api.cache_backends.storage_tables_api.base_table_api import (
    MANY_MANY as MANY_MANY,
)
from LiuXin_alpha_plugins.api.cache_backends.storage_tables_api.base_table_api import (
    MANY_ONE as MANY_ONE,
)
from LiuXin_alpha_plugins.api.cache_backends.storage_tables_api.base_table_api import (
    ONE_MANY as ONE_MANY,
)
from LiuXin_alpha_plugins.api.cache_backends.storage_tables_api.base_table_api import (
    ONE_ONE as ONE_ONE,
)
from LiuXin_alpha_plugins.api.cache_backends.storage_tables_api.base_table_api import (
    null as null,
)
from LiuXin_alpha_plugins.api.cache_backends.types import InterlinkRowT, RowT

__stability__ = "experimental"
import abc
from typing import TYPE_CHECKING

from LiuXin_alpha_plugins.api.cache_backends.storage_tables_api.base_table_api import (
    StorageCacheBaseTableAPI as _StorageCacheBaseTableAPI,
)
from LiuXin_alpha_plugins.api.cache_backends.types import DatabaseT

if TYPE_CHECKING:
    from LiuXin_alpha_plugins.api.cache_backends.types import DatabaseT
from LiuXin_alpha_plugins.api.cache_backends.storage_tables_api.base_table_api import (
    TableMetadata as TableMetadata,
)
from LiuXin_alpha_plugins.api.cache_backends.storage_tables_api.base_table_api import (
    TableTypes as TableTypes,
)


class StorageCacheBaseTableBase(
    _StorageCacheBaseTableAPI[DatabaseT, RowT, InterlinkRowT]
):
    """
    Hold the name, database and metadata of a cached table.

    Subclasses load the rows and report the columns. The database is borrowed: dropping
    or replacing it here does not close it.


    :ivar table: Name of the table.
    :ivar db: Database the table reads from, or None when detached.
    :ivar metadata: Name of the table and which kind it is.
    """

    table: str
    db: "DatabaseT | None"
    metadata: TableMetadata

    def __init__(self, table: str, db: "DatabaseT", metadata: TableMetadata) -> None:
        """
        Record the table's details without loading any rows.


        :param table: Name of the table.
        :param db: Database to read from.
        :param metadata: Name of the table and which kind it is.
        :return: None.
        """
        self.table = table
        self.db = db
        self.metadata = metadata

    def _require_attachment(self) -> DatabaseT:
        """
        Return the database, or fail if the table has been detached from it.


        :return: The current database.
        :raises RuntimeError: If no database is attached.
        """
        if self.db is None:
            raise RuntimeError("No database is attached to this cache table")
        return self.db

    @property
    def catalog(self) -> DatabaseT | None:
        """
        Return the table's database, under the name used by the public cache.


        :return: The current database, or None when detached.
        """
        return self.db

    @catalog.setter
    def catalog(self, db: DatabaseT | None) -> None:
        """
        Replace the table's database without loading any rows.


        :param db: Database to use from now on, or None to detach.
        :return: None.
        """
        self.db = db

    @abc.abstractmethod
    def read(self, db: "DatabaseT") -> None:
        """
        Load the table's rows from a database.


        :param db: Database to read from.
        :return: None.
        """

    @abc.abstractmethod
    def reload(self, db: "DatabaseT") -> None:
        """
        Load all the table's rows again.

        Fields and other views built from this table are not refreshed. Use the storage
        cache's own reload methods to update everything together.


        :param db: Database to read from.
        :return: None.
        """

    @property
    @abc.abstractmethod
    def column_headings(self) -> list[str]:
        """
        Return the names of the table's columns.


        :return: Column names.
        """

    @property
    @abc.abstractmethod
    def column_types(self) -> dict[str, str]:
        """
        Return the declared type of each column.


        :return: Dictionary from column name to the type name used by the database.
        """


StorageCacheBaseTableAPI = StorageCacheBaseTableBase
