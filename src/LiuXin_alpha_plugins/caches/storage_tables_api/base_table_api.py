"""
Define cache-table metadata, cardinality values and abstract load/column contracts.

Legacy integer constants run ONE_ONE=0, MANY_ONE=1, MANY_MANY=2 and
ONE_MANY=3; TableTypes wraps those values as Enum members. null is a unique
object sentinel, distinct from None. Table instances retain a borrowed
database reference, name and metadata without loading rows.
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
    Retain common table identity and require loading and column metadata operations.

    The constructor stores its arguments without validation or copying.
    Concrete subclasses implement row loading and column discovery; this base
    does not manage transactions, readiness or database shutdown.

    Example:
        A main-table implementation and a directed link view both inherit this
        base while supplying different row storage and column metadata.
    """

    table: str
    db: "DatabaseT | None"
    metadata: TableMetadata

    def __init__(self, table: str, db: "DatabaseT", metadata: TableMetadata) -> None:
        """
        Retain a table name, borrowed database handle and metadata object.

        Example:
            Construction does not reject metadata whose table_name differs from table.


        :param table: Table name stored without normalization.
        :param db: Database reference retained without validation.
        :param metadata: Metadata value stored independently of the table name.
        :return: None; assigns the three references without reading storage.
        """
        self.table = table
        self.db = db
        self.metadata = metadata

    def _require_attachment(self) -> DatabaseT:
        """
        Return the borrowed database, rejecting SQL access after detach.

        Example:
            A detached table can retain snapshot rows while rejecting later SQL reads.


        :return: Borrowed database handle; raises RuntimeError when detached.
        """
        if self.db is None:
            raise RuntimeError("No database is attached to this cache table")
        return self.db

    @property
    def catalog(self) -> DatabaseT | None:
        """
        Alias the borrowed database attachment.

        Example:
            ``table.catalog is table.db`` tests the attachment alias.


        :return: Current borrowed database, or None after detachment.
        """
        return self.db

    @catalog.setter
    def catalog(self, db: DatabaseT | None) -> None:
        """
        Replace the borrowed database reference without loading rows.

        Example:
            ``table.catalog = None`` detaches SQL access without clearing snapshots.


        :param db: Replacement database handle, or None to detach.
        :return: None; only changes the stored attachment reference.
        """
        self.db = db

    @abc.abstractmethod
    def read(self, db: "DatabaseT") -> None:
        """
        Load table state using the concrete backend's database access path.

        Abstract contract; row copying, attachment and error recovery belong to
        the implementation.

        Example:
            A schema main table loads row dictionaries and builds value indexes.


        :param db: Database reference or override interpreted by the backend.
        :return: None; the backend loads its cached table representation.
        """

    @abc.abstractmethod
    def reload(self, db: "DatabaseT") -> None:
        """
        Refresh complete table state through the concrete backend.

        Abstract contract. Held child views and field dependencies may require
        separate coordinated refresh by the root cache.

        Example:
            Reload physical link records after associations change externally.


        :param db: Database reference or override interpreted by the backend.
        :return: None; the backend refreshes its table representation.
        """

    @property
    @abc.abstractmethod
    def column_headings(self) -> list[str]:
        """
        Expose column names supported by this table view.

        Abstract contract. The backend can derive headings from retained schema
        or query its database; this property does not guarantee either strategy.

        Example:
            A main table can expose ["id", "title"] even when it has no rows.


        :return: List of column names in backend-defined order.
        """

    @property
    @abc.abstractmethod
    def column_types(self) -> dict[str, str]:
        """
        Map column names to backend-provided type descriptions.

        Abstract contract. Declared types and fallback spelling are selected
        by the backend; the mapping does not coerce stored values.

        Example:
            A backend can describe an unknown column type as UNKNOWN.


        :return: Dictionary of column names to type-name strings.
        """


StorageCacheBaseTableAPI = StorageCacheBaseTableBase
