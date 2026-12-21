"""
Provide the starting point for storage cache backends.

A storage cache holds a copy of the library's tables, links and fields for fast reading.
Backends subclass :class:`StorageCacheBase`, which supplies the parts that do not depend
on how data is held. Searching, display and coordinated writes belong to the public
cache that sits on top of it.
"""

from __future__ import annotations

from LiuXin_alpha_plugins.api.cache_backends.types import InterlinkRowT, RowT

__stability__ = "experimental"
import abc
import inspect
from collections.abc import Callable
from types import MappingProxyType
from typing import (
    TYPE_CHECKING,
    Any,
    ClassVar,
    Iterable,
    Mapping,
    Optional,
    Sequence,
    Union,
    cast,
)

from LiuXin_alpha_plugins.api.cache_backends.storage_cache_api import (
    StorageCacheAPI as _StorageCacheAPI,
)
from LiuXin_alpha_plugins.api.cache_backends.storage_cache_api import (
    StorageCacheCapabilities as StorageCacheCapabilities,
)
from LiuXin_alpha_plugins.api.cache_backends.storage_fields_api.base_field_api import (
    FieldBasicInterfaceAPI,
)
from LiuXin_alpha_plugins.api.cache_backends.storage_tables_api.base_table_api import (
    StorageCacheBaseTableAPI,
)
from LiuXin_alpha_plugins.api.cache_backends.storage_tables_api.link_tables_api.link_table_base_api import (
    StorageCacheLinkTableBaseAPI,
)
from LiuXin_alpha_plugins.api.cache_backends.storage_tables_api.link_tables_api.many_many_tables_api import (
    StorageCacheManyToManyLinkTable,
)
from LiuXin_alpha_plugins.api.cache_backends.storage_tables_api.link_tables_api.many_one_tables_api import (
    StorageCacheManyToOneLinkTable,
)
from LiuXin_alpha_plugins.api.cache_backends.storage_tables_api.link_tables_api.one_many_tables_api import (
    StorageCacheOneToManyLinkTable,
)
from LiuXin_alpha_plugins.api.cache_backends.storage_tables_api.link_tables_api.one_one_tables_api import (
    StorageCacheOneToOneLinkTable,
)
from LiuXin_alpha_plugins.api.cache_backends.storage_tables_api.single_table_api import (
    StorageCacheSingleTableAPI,
)
from LiuXin_alpha_plugins.api.cache_backends.types import DatabaseT
from LiuXin_alpha_plugins.caches.storage_tables_api.base_table_api import TableTypes

if TYPE_CHECKING:
    from LiuXin_alpha_plugins.api.cache_backends.types import (
        DatabaseT,
        MainTableID,
        MainTableName,
    )
FieldKey = str
LinkTableKey = tuple[str, str]


class StorageCacheBase(_StorageCacheAPI[DatabaseT, RowT, InterlinkRowT]):
    """
    Provide the shared parts of a storage cache backend.

    Loading happens in
    steps: :meth:`read_tables`, :meth:`initialize_tables`, :meth:`read_fields`,
    then :meth:`initialize_fields`. :meth:`read` runs all of them. After an outside
    change, the ``reload_...`` methods bring data up to date, while the
    ``invalidate_...`` methods mark it as out of date.

    The database is borrowed. No method here closes it, and none starts a transaction or
    makes the cache safe to use from several threads.


    :ivar plugin_name: Name used to choose this backend.
    :ivar plugin_capabilities: What this backend can do.
    :ivar db: Database the cache reads from, or None when detached.
    """

    plugin_name: ClassVar[str] = "storage_cache"
    plugin_capabilities: ClassVar[StorageCacheCapabilities] = StorageCacheCapabilities()
    db: Optional["DatabaseT"]

    @property
    @abc.abstractmethod
    def main_tables(
        self,
    ) -> Mapping[str, StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT]]:
        """
        Return the cached main tables. Do not modify the mapping.


        :return: The backend's own mapping, keyed by table name.
        """
        raise NotImplementedError

    @property
    @abc.abstractmethod
    def link_tables(
        self,
    ) -> Mapping[
        LinkTableKey, StorageCacheLinkTableBaseAPI[Any, DatabaseT, RowT, InterlinkRowT]
    ]:
        """
        Return the cached link tables. Do not modify the mapping.


        :return: The backend's own mapping, keyed by ``(source, destination)`` table
            names. One database table normally appears twice, once in each direction.
        """
        raise NotImplementedError

    @property
    @abc.abstractmethod
    def fields(
        self,
    ) -> Mapping[FieldKey, FieldBasicInterfaceAPI[Any, DatabaseT, RowT, InterlinkRowT]]:
        """
        Return the cached fields. Do not modify the mapping.


        :return: The backend's own mapping, keyed by names such as ``works.work_title``.
        """
        raise NotImplementedError

    def query_view(self) -> StorageCacheAPI[DatabaseT, RowT, InterlinkRowT]:
        """
        Return the cache to read from while running one query.

        The default returns this cache, which is right for a backend that already holds
        a snapshot. A backend that reads the live database can return a temporary
        snapshot, so that one query sees consistent data without repeated reads. Do not
        close the result.


        :return: A cache that is valid for the length of the query.
        """
        return self

    def __init__(self, db: Optional["DatabaseT"]) -> None:
        """
        Record the database without loading anything.


        :param db: Database to read from, or None to attach one later.
        :return: None.
        """
        self.db = db

    @property
    def catalog(self) -> Optional["DatabaseT"]:
        """
        Return the cache's database, under the name used by the public cache.


        :return: The current database, or None when detached.
        """
        return self.db

    @catalog.setter
    def catalog(self, database: Optional["DatabaseT"]) -> None:
        """
        Replace the cache's database without loading anything.

        Tables and fields already created keep their old database. Use :meth:`detach_db`
        to release those as well.


        :param database: Database to use from now on, or None.
        :return: None.
        """
        self.db = database

    @property
    def cache_type(self) -> str:
        """
        Return the backend's name.


        :return: ``plugin_name`` as text.
        """
        return str(self.plugin_name)

    @property
    def capabilities(self) -> StorageCacheCapabilities:
        """
        Return what this backend can do.

        A backend whose abilities depend on an optional library can override this to
        report what is really available.


        :return: The capabilities.
        """
        return self.plugin_capabilities

    @property
    @abc.abstractmethod
    def is_loaded(self) -> bool:
        """
        Return whether the cache has loaded any data.

        A cache can be loaded but not yet ready; see :meth:`is_initialized`.


        :return: True once data has been loaded.
        """

    @property
    @abc.abstractmethod
    def is_initialized(self) -> bool:
        """
        Return whether every loading step has finished and the cache can be used.


        :return: True when ready.
        """

    def assert_ready(self) -> None:
        """
        Fail unless the cache is ready to use.

        This checks :meth:`is_initialized` only, not whether a database is attached.


        :return: None.
        :raises RuntimeError: If the cache is not initialized.
        """
        if not self.is_initialized:
            raise RuntimeError("StorageCache is not fully initialized")

    @abc.abstractmethod
    def read(self, db: Optional["DatabaseT"] = None) -> None:
        """
        Load everything from the database.


        :param db: Database to read from; None uses the current one.
        :return: None.
        """

    @abc.abstractmethod
    def reload(self, db: Optional["DatabaseT"] = None) -> None:
        """
        Load everything again, for example after changes by another program.

        The backend may replace its table and field objects, so fetch them again
        afterwards.


        :param db: Database to read from; None uses the current one.
        :return: None.
        """

    @abc.abstractmethod
    def clear(self) -> None:
        """
        Drop the cached data but stay usable.

        Table and field objects obtained earlier should not be used afterwards.


        :return: None.
        """

    @abc.abstractmethod
    def detach_db(self) -> Optional["DatabaseT"]:
        """
        Let go of the database without closing it.


        :return: The database that was attached, or None if there was none.
        """

    @abc.abstractmethod
    def close(self) -> None:
        """
        Drop the cached data and let go of the database without closing it.


        :return: None.
        """

    @abc.abstractmethod
    def read_tables(self, db: Optional["DatabaseT"] = None) -> None:
        """
        Find the tables and create their cache objects, without loading rows.

        This is the first loading step.


        :param db: Database to read from; None uses the current one.
        :return: None.
        """

    @abc.abstractmethod
    def initialize_tables(self, db: Optional["DatabaseT"] = None) -> None:
        """
        Load the rows of the tables created by :meth:`read_tables`.

        This is the second loading step.


        :param db: Database to read from; None uses the current one.
        :return: None.
        """

    @abc.abstractmethod
    def read_fields(self, db: Optional["DatabaseT"] = None) -> None:
        """
        Create the fields that the tables and links make possible, without loading
        values.

        This is the third loading step.


        :param db: Database to read from; None uses the current one.
        :return: None.
        """

    @abc.abstractmethod
    def initialize_fields(self, db: Optional["DatabaseT"] = None) -> None:
        """
        Load the values of the fields created by :meth:`read_fields`.

        This is the last loading step. It reads from the cached tables, so they must be
        loaded.


        :param db: Database to read from; None uses the current one.
        :return: None.
        """

    def get_cached_value(
        self, owner_id: "MainTableID", field_key: FieldKey, default_value: Any = None
    ) -> Any:
        """
        Return a field's value for one row.

        This works for every kind of field. A field with several values per row returns
        a sequence, and an empty one is returned as it is: the default only replaces
        None.


        :param owner_id: ID of the row.
        :param field_key: Name of the field.
        :param default_value: Value to return in place of None.
        :return: The value, a sequence of values, or the default.
        :raises TypeError: If the field has none of the known ways to look up a value.
        """
        field = self.get_field(field_key)
        row_id = int(owner_id)
        getter = getattr(field, "get_value_from_id", None)
        if callable(getter):
            value = getter(row_id)
            return default_value if value is None else value
        getter = getattr(field, "get_value_from_src_id", None)
        if callable(getter):
            value = getter(row_id)
            return default_value if value is None else value
        getter = getattr(field, "get_values_from_src_id", None)
        if callable(getter):
            return getter(row_id)
        ids_values_map = getattr(field, "ids_values_map", None)
        if isinstance(ids_values_map, Mapping):
            value = ids_values_map.get(row_id)
            return default_value if value is None else value
        raise TypeError(
            f"Field {field_key!r} does not expose a supported cached-value accessor"
        )

    def get_cached_row_values(
        self,
        owner_id: "MainTableID",
        field_keys: Sequence[FieldKey],
        default_value: Any = None,
    ) -> Sequence[Any]:
        """
        Return several fields' values for one row.

        The fields are read one at a time, so a change made in between can show in some
        values and not others.


        :param owner_id: ID of the row.
        :param field_keys: Names of the fields.
        :param default_value: Value to return in place of None.
        :return: One result per name, in the same order.
        """
        return tuple(
            (
                self.get_cached_value(owner_id, field_key, default_value=default_value)
                for field_key in field_keys
            )
        )

    @abc.abstractmethod
    def has_main_table(self, name: "MainTableName") -> bool:
        """
        Return whether the cache has a main table.


        :param name: Name of the table.
        :return: True if it does.
        """

    @abc.abstractmethod
    def get_main_table(
        self,
        name: Union[
            "MainTableName", StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT]
        ],
    ) -> StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT]:
        """
        Return a cached main table.


        :param name: Name of the table. A table object is also accepted, and the backend
            may return its own object for that table instead.
        :return: The table.
        """

    @abc.abstractmethod
    def iter_main_tables(
        self,
    ) -> Iterable[StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT]]:
        """
        Go through every cached main table.


        :return: The tables, in an order chosen by the backend.
        """

    @abc.abstractmethod
    def get_table(
        self, name: str
    ) -> StorageCacheBaseTableAPI[DatabaseT, RowT, InterlinkRowT]:
        """
        Return a cached table of either kind by its database name.

        A link table can be cached in both directions; the backend decides which view
        this returns. Use :meth:`get_link_table` to choose.


        :param name: Name of the table.
        :return: The table.
        """

    @abc.abstractmethod
    def iter_tables(
        self,
    ) -> Iterable[StorageCacheBaseTableAPI[DatabaseT, RowT, InterlinkRowT]]:
        """
        Go through every cached table of either kind.

        A link table appears once for each direction in which it is cached.


        :return: The tables, in an order chosen by the backend.
        """

    @abc.abstractmethod
    def has_link_table(
        self,
        src_table: Union[
            "MainTableName", StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT]
        ],
        dst_table: Union[
            "MainTableName", StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT]
        ],
        table_type: Optional[TableTypes] = None,
    ) -> bool:
        """
        Return whether two tables are joined by a link table in this direction.


        :param src_table: Source table, or its name.
        :param dst_table: Destination table, or its name.
        :param table_type: Cardinality to require, or None for any.
        :return: True if there is one. An unknown table may raise an error instead.
        """

    @abc.abstractmethod
    def get_link_table(
        self,
        src_table: Union[
            "MainTableName", StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT]
        ],
        dst_table: Union[
            "MainTableName", StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT]
        ],
        table_type: Optional[TableTypes] = None,
    ) -> StorageCacheLinkTableBaseAPI[Any, DatabaseT, RowT, InterlinkRowT]:
        """
        Return the link table that joins two tables in this direction.


        :param src_table: Source table, or its name.
        :param dst_table: Destination table, or its name.
        :param table_type: Cardinality to require, or None for any.
        :return: The link table.
        :raises KeyError: If there is no such link table.
        """

    @staticmethod
    def _call_link_row_getter(
        link_table: StorageCacheLinkTableBaseAPI[Any, DatabaseT, RowT, InterlinkRowT],
        getter_name: str,
        row_id: int,
        *,
        require_ordering: bool = False,
        type_filter: Optional[str] = None,
    ) -> Sequence[Any]:
        """
        Call one of a link table's row lookups and always return a tuple.

        Backends' lookups differ in the options they accept and in whether they return
        one row or many. Options that the lookup does not accept are left out, including
        a type filter, so in that case the result is not filtered.

        Example:
            >>> from types import SimpleNamespace
            >>> table = SimpleNamespace(get_rows=lambda row_id: {"id": row_id})
            >>> StorageCacheBase._call_link_row_getter(table, "get_rows", 7)
            ({'id': 7},)


        :param link_table: Link table to ask.
        :param getter_name: Name of the lookup method.
        :param row_id: ID of the row at one end of the link.
        :param require_ordering: Ask for rows in link order.
        :param type_filter: Ask only for links of this type.
        :return: The rows found; empty for None.
        :raises AttributeError: If the link table has no such method.
        """
        getter = getattr(link_table, getter_name, None)
        if not callable(getter):
            raise AttributeError(
                f"Link table {link_table.table!r} does not expose {getter_name!r}"
            )
        kwargs: dict[str, Any] = {}
        try:
            parameters = inspect.signature(getter).parameters
        except TypeError, ValueError:
            parameters = MappingProxyType({})
            accepts_arbitrary_kwargs = True
        else:
            accepts_arbitrary_kwargs = any(
                (
                    parameter.kind == inspect.Parameter.VAR_KEYWORD
                    for parameter in parameters.values()
                )
            )
        if accepts_arbitrary_kwargs or "require_ordering" in parameters:
            kwargs["require_ordering"] = require_ordering
        if accepts_arbitrary_kwargs or "type_filter" in parameters:
            kwargs["type_filter"] = type_filter
        rows = cast(Callable[..., Any], getter)(int(row_id), **kwargs)
        if rows is None:
            return ()
        if hasattr(rows, "row_dict") or isinstance(rows, dict):
            return (rows,)
        if isinstance(rows, (str, bytes)):
            return (rows,)
        try:
            return tuple(rows)
        except TypeError:
            return (rows,)

    @classmethod
    def _call_link_rows_for_side(
        cls,
        link_table: StorageCacheLinkTableBaseAPI[Any, DatabaseT, RowT, InterlinkRowT],
        row_id: int,
        *,
        side: str,
        require_ordering: bool = False,
        type_filter: Optional[str] = None,
    ) -> Sequence[Any]:
        """
        Return the link rows at one end of a link table, however many it allows.

        This tries ``get_link_rows_for_<side>`` and then ``get_link_row_for_<side>``.
        The second is also tried if the first exists but raises :class:`AttributeError`
        while running, which can hide a mistake inside it.

        Example:
            >>> from types import SimpleNamespace
            >>> table = SimpleNamespace(table="links", get_link_row_for_src=lambda row_id: None)
            >>> StorageCacheBase._call_link_rows_for_side(table, 7, side="src")
            ()


        :param link_table: Link table to ask.
        :param row_id: ID of the row at that end of the link.
        :param side: ``"src"`` or ``"dst"``.
        :param require_ordering: Ask for rows in link order.
        :param type_filter: Ask only for links of this type.
        :return: The rows found.
        :raises AttributeError: If the link table has neither method.
        """
        plural_getter = f"get_link_rows_for_{side}"
        singular_getter = f"get_link_row_for_{side}"
        try:
            return cls._call_link_row_getter(
                link_table,
                plural_getter,
                int(row_id),
                require_ordering=require_ordering,
                type_filter=type_filter,
            )
        except AttributeError:
            row = cls._call_link_row_getter(
                link_table, singular_getter, int(row_id), type_filter=type_filter
            )
            return row

    def get_link_rows_for_source(
        self,
        source_table: Union[
            "MainTableName", StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT]
        ],
        source_id: "MainTableID",
        target_table: Union[
            "MainTableName", StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT]
        ],
        *,
        require_ordering: bool = False,
        type_filter: Optional[str] = None,
    ) -> Sequence[Any]:
        """
        Return the link rows from one row towards another table.

        This also works when the cache holds the link only in the opposite direction.
        The columns of the returned rows are not renamed in that case.


        :param source_table: Table the row belongs to, or its name.
        :param source_id: ID of the row.
        :param target_table: Table to look for links to, or its name.
        :param require_ordering: Return the rows in link order.
        :param type_filter: Only return links of this type; None allows every type.
        :return: Link rows; empty if there are no links.
        :raises KeyError: If the tables are not linked in either direction.
        """
        try:
            link_table = self.get_link_table(source_table, target_table)
        except KeyError:
            link_table = None
        if link_table is not None:
            return self._call_link_rows_for_side(
                link_table,
                int(source_id),
                side="src",
                require_ordering=require_ordering,
                type_filter=type_filter,
            )
        try:
            reverse_link_table = self.get_link_table(target_table, source_table)
        except KeyError as exc:
            raise KeyError((source_table, target_table)) from exc
        return self._call_link_rows_for_side(
            reverse_link_table,
            int(source_id),
            side="dst",
            require_ordering=require_ordering,
            type_filter=type_filter,
        )

    @abc.abstractmethod
    def get_one_one_link_table(
        self,
        src_table: Union[
            "MainTableName", StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT]
        ],
        dst_table: Union[
            "MainTableName", StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT]
        ],
    ) -> StorageCacheOneToOneLinkTable[Any, DatabaseT, RowT, InterlinkRowT]:
        """
        Return the one-to-one link table that joins two tables in this direction.


        :param src_table: Source table, or its name.
        :param dst_table: Destination table, or its name.
        :return: The link table. The backend raises an error if there is none of this
            kind.
        """

    @abc.abstractmethod
    def get_one_many_link_table(
        self,
        src_table: Union[
            "MainTableName", StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT]
        ],
        dst_table: Union[
            "MainTableName", StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT]
        ],
    ) -> StorageCacheOneToManyLinkTable[DatabaseT, RowT, InterlinkRowT]:
        """
        Return the one-to-many link table that joins two tables in this direction.


        :param src_table: Source table, or its name.
        :param dst_table: Destination table, or its name.
        :return: The link table. The backend raises an error if there is none of this
            kind.
        """

    @abc.abstractmethod
    def get_many_one_link_table(
        self,
        src_table: Union[
            "MainTableName", StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT]
        ],
        dst_table: Union[
            "MainTableName", StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT]
        ],
    ) -> StorageCacheManyToOneLinkTable[DatabaseT, RowT, InterlinkRowT]:
        """
        Return the many-to-one link table that joins two tables in this direction.


        :param src_table: Source table, or its name.
        :param dst_table: Destination table, or its name.
        :return: The link table. The backend raises an error if there is none of this
            kind.
        """

    @abc.abstractmethod
    def get_many_many_link_table(
        self,
        src_table: Union[
            "MainTableName", StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT]
        ],
        dst_table: Union[
            "MainTableName", StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT]
        ],
    ) -> StorageCacheManyToManyLinkTable[DatabaseT, RowT, InterlinkRowT]:
        """
        Return the many-to-many link table that joins two tables in this direction.


        :param src_table: Source table, or its name.
        :param dst_table: Destination table, or its name.
        :return: The link table. The backend raises an error if there is none of this
            kind.
        """

    @abc.abstractmethod
    def iter_link_tables(
        self,
    ) -> Iterable[StorageCacheLinkTableBaseAPI[Any, DatabaseT, RowT, InterlinkRowT]]:
        """
        Go through every cached link table.

        A link table appears once for each direction in which it is cached.


        :return: The link tables, in an order chosen by the backend.
        """

    @abc.abstractmethod
    def has_field(self, name: FieldKey) -> bool:
        """
        Return whether the cache has a field.


        :param name: Name of the field, such as ``works.work_title``. Backends may
            accept shorter names that are not ambiguous.
        :return: True if it does.
        """

    @abc.abstractmethod
    def get_field(
        self,
        name: Union[
            FieldKey, FieldBasicInterfaceAPI[Any, DatabaseT, RowT, InterlinkRowT]
        ],
    ) -> FieldBasicInterfaceAPI[Any, DatabaseT, RowT, InterlinkRowT]:
        """
        Return a cached field.


        :param name: Name of the field. A field object is also accepted, and the backend
            may return its own object for that field instead.
        :return: The field.
        """

    @abc.abstractmethod
    def iter_fields(
        self,
    ) -> Iterable[FieldBasicInterfaceAPI[Any, DatabaseT, RowT, InterlinkRowT]]:
        """
        Go through every cached field.


        :return: The fields, in an order chosen by the backend.
        """

    @abc.abstractmethod
    def get_fields_for_table(
        self,
        table: Union[
            "MainTableName", StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT]
        ],
    ) -> Sequence[FieldBasicInterfaceAPI[Any, DatabaseT, RowT, InterlinkRowT]]:
        """
        Return the fields that belong to one table.

        A field that reads tags for books belongs to the books table, not to the tags
        table.


        :param table: Table, or its name.
        :return: The fields.
        """

    @abc.abstractmethod
    def reload_main_table(
        self,
        name: Union[
            "MainTableName", StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT]
        ],
        db: Optional["DatabaseT"] = None,
    ) -> None:
        """
        Load one main table again and update the fields that use it.


        :param name: Table, or its name.
        :param db: Database to read from; None uses the current one.
        :return: None.
        """

    def reload_ids(
        self,
        table: Union[
            "MainTableName", StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT]
        ],
        ids: Iterable[int],
        db: Optional["DatabaseT"] = None,
    ) -> None:
        """
        Load some rows of a main table again and update the fields that use them.

        The default ignores the IDs and reloads the whole table, which is always correct
        but slow. Backends that can reload single rows should override it.


        :param table: Table, or its name.
        :param ids: IDs of the rows that changed.
        :param db: Database to read from; None uses the current one.
        :return: None.
        """
        del ids
        self.reload_main_table(table, db=db)

    def reload_link_rows(
        self, link_table: str, row_ids: Iterable[int], db: DatabaseT | None = None
    ) -> None:
        """
        Load some rows of a link table again, in both directions.

        The default ignores the IDs and reloads the whole link table. Backends that can
        reload single rows should override it.


        :param link_table: Database name of the link table.
        :param row_ids: IDs of the link rows that changed.
        :param db: Database to read from; None uses the current one.
        :return: None.
        """
        del row_ids
        for source, target in [
            key
            for key, view in self.link_tables.items()
            if getattr(view, "table", None) == link_table
        ]:
            self.reload_link_table(source, target, db=db)

    @abc.abstractmethod
    def reload_link_table(
        self,
        src_table: Union[
            "MainTableName", StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT]
        ],
        dst_table: Union[
            "MainTableName", StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT]
        ],
        db: Optional["DatabaseT"] = None,
        table_type: Optional[TableTypes] = None,
    ) -> None:
        """
        Load a link table again and update the fields that use it.


        :param src_table: Source table, or its name.
        :param dst_table: Destination table, or its name.
        :param db: Database to read from; None uses the current one.
        :param table_type: Cardinality to require, or None for any.
        :return: None.
        """

    @abc.abstractmethod
    def reload_field(
        self,
        name: Union[
            FieldKey, FieldBasicInterfaceAPI[Any, DatabaseT, RowT, InterlinkRowT]
        ],
        db: Optional["DatabaseT"] = None,
    ) -> None:
        """
        Rebuild one field from the cached tables.

        If the database has changed, reload the tables first.


        :param name: Field, or its name.
        :param db: Database to read from; None uses the current one.
        :return: None.
        """

    @abc.abstractmethod
    def invalidate_table(
        self,
        table: Union[
            "MainTableName", StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT]
        ],
    ) -> None:
        """
        Report that a main table's cached rows are out of date.

        A backend may reload at once or wait until the table is next used.


        :param table: Table, or its name.
        :return: None.
        """

    @abc.abstractmethod
    def invalidate_link_table(
        self,
        src_table: Union[
            "MainTableName", StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT]
        ],
        dst_table: Union[
            "MainTableName", StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT]
        ],
        table_type: Optional[TableTypes] = None,
    ) -> None:
        """
        Report that a link table's cached rows are out of date.

        A backend may reload at once or wait until the table is next used.


        :param src_table: Source table, or its name.
        :param dst_table: Destination table, or its name.
        :param table_type: Cardinality to require, or None for any.
        :return: None.
        """

    @abc.abstractmethod
    def invalidate_field(
        self,
        name: Union[
            FieldKey, FieldBasicInterfaceAPI[Any, DatabaseT, RowT, InterlinkRowT]
        ],
    ) -> None:
        """
        Report that a field's values are out of date.

        A backend may rebuild at once or wait until the field is next used.


        :param name: Field, or its name.
        :return: None.
        """

    @abc.abstractmethod
    def invalidate_ids(
        self,
        table: Union[
            "MainTableName", StorageCacheSingleTableAPI[DatabaseT, RowT, InterlinkRowT]
        ],
        ids: Iterable[int],
    ) -> None:
        """
        Report that some rows of a main table are out of date.

        A backend may treat this as the whole table being out of date.


        :param table: Table, or its name.
        :param ids: IDs of the rows that were changed or deleted.
        :return: None.
        """


StorageCacheAPI = StorageCacheBase
