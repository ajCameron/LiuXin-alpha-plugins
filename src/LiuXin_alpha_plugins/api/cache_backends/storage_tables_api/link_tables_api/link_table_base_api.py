"""
Define what is common to all kinds of link table in a cache.

A link table joins two main tables. A cached view of it has a direction: links run from
the *source* (or primary) table to the *destination* (or secondary) table.
"""

from __future__ import annotations

from LiuXin_alpha_plugins.api.cache_backends.types import InterlinkRowT, RowT

__stability__ = "experimental"
import abc
from typing import TYPE_CHECKING, Generic, TypeVar

from LiuXin_alpha_plugins.api.cache_backends.storage_tables_api.base_table_api import (
    StorageCacheBaseTableAPI,
)
from LiuXin_alpha_plugins.api.cache_backends.types import DatabaseT

if TYPE_CHECKING:
    from LiuXin_alpha_plugins.api.cache_backends.storage_tables_api.base_table_api import (
        TableTypes,
    )
T = TypeVar("T")


class StorageCacheLinkTableBaseAPI(
    StorageCacheBaseTableAPI[DatabaseT, RowT, InterlinkRowT],
    Generic[T, DatabaseT, RowT, InterlinkRowT],
):
    """
    Describe a link table seen in one direction.

    The subclasses for each cardinality add the lookups.
    """

    _table_type: TableTypes
    _priority = False
    _typed = False

    @property
    @abc.abstractmethod
    def table_type(self) -> TableTypes:
        """
        Return how many rows each side of a link can have.


        :return: One of the cardinalities in ``TableTypes``.
        """
        ...

    @property
    @abc.abstractmethod
    def priority(self) -> bool:
        """
        Return whether links have a priority that orders them.


        :return: True if they do. When True, lookups return the highest priority first.
        """
        ...

    @property
    @abc.abstractmethod
    def typed(self) -> bool:
        """
        Return whether links have a type, such as an author's role.


        :return: True if they do. When False, looking for any particular type finds
            nothing.
        """
        ...

    @property
    @abc.abstractmethod
    def primary_table(self) -> str:
        """
        Return the name of the source table in this direction.


        :return: Table name.
        """
        ...

    @property
    @abc.abstractmethod
    def secondary_table(self) -> str:
        """
        Return the name of the destination table in this direction.


        :return: Table name.
        """
        ...

    @property
    @abc.abstractmethod
    def designated_secondary_col(self) -> str:
        """
        Return the destination column used when a lookup does not name one.


        :return: Column name.
        """
        ...

    @abc.abstractmethod
    def get_primary_id_secondary_value_id_map(self) -> dict[int, int]:
        """
        Return the destination ID for each linked source.

        Despite the ``value`` in its name, this returns IDs. It holds one destination
        per source, so it is only safe for one-to-one and many-to-one tables; a backend
        may raise an error for a source with several.


        :return: Dictionary from source ID to destination ID.
        """
        ...

    @abc.abstractmethod
    def get_secondary_id_primary_id_map(self) -> dict[int, int]:
        """
        Return the source ID for each linked destination.

        It holds one source per destination, so it is only safe for one-to-one and
        one-to-many tables; a backend may raise an error for a destination with several.


        :return: Dictionary from destination ID to source ID.
        """
        ...
