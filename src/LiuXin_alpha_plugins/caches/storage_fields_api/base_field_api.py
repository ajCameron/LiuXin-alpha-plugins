"""
Provide the starting point for cache fields.

A field gives access to one kind of value, such as titles or tags, without the caller
knowing which table holds it. A *scalar* field reads a column of the row itself. A
*relation* field reads a column of another table, reached through links.
"""

from __future__ import annotations

from LiuXin_alpha_plugins.api.cache_backends.types import InterlinkRowT, RowT

__stability__ = "experimental"
import abc
from collections.abc import Mapping
from typing import (
    TYPE_CHECKING,
    ClassVar,
    Iterable,
    Literal,
    Optional,
    TypeVar,
    Union,
)

from LiuXin_alpha_plugins.api.cache_backends.storage_fields_api.base_field_api import (
    FieldBasicInterfaceAPI as _FieldBasicInterfaceAPI,
)
from LiuXin_alpha_plugins.api.cache_backends.storage_fields_api.base_field_api import (
    RelationFieldBasicInterfaceAPI as _RelationFieldBasicInterfaceAPI,
)
from LiuXin_alpha_plugins.api.cache_backends.storage_fields_api.base_field_api import (
    ScalarFieldBasicInterfaceAPI as _ScalarFieldBasicInterfaceAPI,
)
from LiuXin_alpha_plugins.api.cache_backends.types import DatabaseT

if TYPE_CHECKING:
    from LiuXin_alpha_plugins.api.cache_backends.storage_tables_api.single_table_api import (
        StorageCacheSingleTableAPI,
    )
    from LiuXin_alpha_plugins.api.cache_backends.types import MainTableID, MainTableName
T = TypeVar("T")


class FieldBasicInterfaceBase(
    _FieldBasicInterfaceAPI[T, DatabaseT, RowT, InterlinkRowT]
):
    """
    Load, refresh and describe one field of a storage cache.

    The class flags tell callers what the field's ``update`` method may do. They are
    descriptions only; nothing here enforces them. A field never deletes the rows it
    belongs to. All the methods are still abstract here.

    Example:
        >>> FieldBasicInterfaceBase.deletes_owner_rows
        False


    :ivar metadata: Facts about the field, such as its data type.
    :ivar name: Kind of value the field holds, in calibre's terms.
    :ivar field_storage_shape: Where values are stored: ``"scalar"``, ``"relation"`` or
        ``"generic"`` if undeclared.
    :ivar mutates_links: Whether updates can add or remove links.
    :ivar creates_related_rows: Whether updates can create rows in the linked table.
    :ivar deletes_related_rows: Whether updates can delete rows from the linked table.
    :ivar deletes_owner_rows: Whether updates can delete the rows the field belongs to.
        This should stay False.
    """

    metadata: Mapping[str, object]
    _db: DatabaseT | None

    @property
    @abc.abstractmethod
    def field_key(self) -> str:
        """
        Return the key under which the cache registers this field.


        :return: Canonical name, such as ``works.work_title``.
        """
        raise NotImplementedError

    name: Union[
        Literal["text"],
        Literal["series"],
        Literal["datetime"],
        Literal["int"],
        Literal["float"],
        Literal["bool"],
        Literal["comments"],
        Literal["rating"],
        Literal["enumeration"],
        Literal["composite"],
        Literal["title"],
        Literal["author_sort"],
        Literal["authors"],
        Literal["timestamp"],
        Literal["last_modified"],
        Literal["series_index"],
        Literal["languages"],
        Literal["identifiers"],
    ]
    field_storage_shape: ClassVar[str] = "generic"
    mutates_links: ClassVar[bool] = False
    creates_related_rows: ClassVar[bool] = False
    deletes_related_rows: ClassVar[bool] = False
    deletes_owner_rows: ClassVar[bool] = False

    @abc.abstractmethod
    def read(self, db: "DatabaseT") -> None:
        """
        Load the field's values, replacing any it already holds.

        The field may take its values from tables that are already in the cache, so load
        those first.


        :param db: Database to read from.
        :return: None.
        """

    @abc.abstractmethod
    def get_main_table(
        self,
        name: Union[
            MainTableName, "StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT]"
        ],
    ) -> "StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT]":
        """
        Find one of the cache's main tables.


        :param name: Table, or its name.
        :return: The cached table.
        """

    @abc.abstractmethod
    def refresh_ids(
        self, ids: Iterable["MainTableID"], db: Optional["DatabaseT"] = None
    ) -> None:
        """
        Bring the field up to date after some of its rows changed.

        A backend may rebuild the whole field instead of only these rows. A relation
        field reuses the cached tables, so refresh those first.


        :param ids: IDs of the rows that changed or were deleted.
        :param db: Database to read from; None uses the current one.
        :return: None.
        """

    @abc.abstractmethod
    def remove_ids(self, ids: Iterable["MainTableID"]) -> None:
        """
        Forget rows that have already been deleted from the database.

        This changes only the cache.


        :param ids: IDs of the deleted rows.
        :return: None.
        """


FieldBasicInterfaceAPI = FieldBasicInterfaceBase


class ScalarFieldBasicInterfaceBase(
    _ScalarFieldBasicInterfaceAPI[T, DatabaseT, RowT, InterlinkRowT],
    FieldBasicInterfaceAPI[T, DatabaseT, RowT, InterlinkRowT],
):
    """
    Mark a field whose value is stored in the row it belongs to.

    An update can change or empty the column, but does not affect links or other rows.

    Example:
        >>> ScalarFieldBasicInterfaceBase.field_storage_shape
        'scalar'
    """

    field_storage_shape: ClassVar[str] = "scalar"
    mutates_links: ClassVar[bool] = False
    creates_related_rows: ClassVar[bool] = False
    deletes_related_rows: ClassVar[bool] = False
    deletes_owner_rows: ClassVar[bool] = False


ScalarFieldBasicInterfaceAPI = ScalarFieldBasicInterfaceBase


class RelationFieldBasicInterfaceBase(
    _RelationFieldBasicInterfaceAPI[T, DatabaseT, RowT, InterlinkRowT],
    FieldBasicInterfaceAPI[T, DatabaseT, RowT, InterlinkRowT],
):
    """
    Mark a field whose values are stored in another table and reached by links.

    An update can change links as well as values. A backend that also creates or deletes
    rows in the linked table should set the matching flags.

    Example:
        >>> RelationFieldBasicInterfaceBase.mutates_links
        True
    """

    field_storage_shape: ClassVar[str] = "relation"
    mutates_links: ClassVar[bool] = True
    creates_related_rows: ClassVar[bool] = False
    deletes_related_rows: ClassVar[bool] = False
    deletes_owner_rows: ClassVar[bool] = False


RelationFieldBasicInterfaceAPI = RelationFieldBasicInterfaceBase
