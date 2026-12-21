"""
Define :class:`DatabaseDriverAPI`, the full interface of a database driver.
"""

from __future__ import annotations

__stability__ = "stable"

import abc
import pathlib
from collections.abc import Callable, Iterable, Iterator, Mapping
from os import PathLike
from queue import Queue
from typing import TYPE_CHECKING, Any, Literal, Optional, Sequence, TypeVar, Union

from LiuXin_alpha_plugins.api.database.backend_capabilities import BackendCapabilities
from LiuXin_alpha_plugins.api.database.driver.mixins.add_mixin_api import (
    DriverAddMixinAPI,
)
from LiuXin_alpha_plugins.api.database.driver.mixins.delete_mixin_api import (
    DriverDeleteMixinAPI,
)
from LiuXin_alpha_plugins.api.database.driver.mixins.interlink_mixin_api import (
    DriverInterlinkMixinAPI,
)
from LiuXin_alpha_plugins.api.database.driver.mixins.intralink_mixin_api import (
    DriverIntralinkMixinAPI,
)
from LiuXin_alpha_plugins.api.database.driver.mixins.metadata_mixin_api import (
    DriverMetadataMixinAPI,
)
from LiuXin_alpha_plugins.api.database.driver.mixins.names_mixin_api import (
    DriverNamesMixinAPI,
)
from LiuXin_alpha_plugins.api.database.driver.mixins.new_books_compressed_files_mixin_api import (
    DriverNewBooksCompressedFilesMixinAPI,
)
from LiuXin_alpha_plugins.api.database.driver.mixins.properties_mixin_api import (
    DriverDatabasePropertiesMixinAPI,
)
from LiuXin_alpha_plugins.api.database.driver.mixins.search_mixin_api import (
    DriverSearchMixinAPI,
)
from LiuXin_alpha_plugins.api.database.driver.mixins.tables_mixin_api import (
    DriverTablesMixinAPI,
)
from LiuXin_alpha_plugins.api.database.driver.mixins.tree_mixin_api import (
    DriverTreeMixinAPI,
)
from LiuXin_alpha_plugins.api.database.driver.mixins.triggers_mixin_api import (
    DriverTriggersMixinAPI,
)
from LiuXin_alpha_plugins.api.database.driver.mixins.update_mixin_api import (
    DriverUpdateMixinAPI,
)
from LiuXin_alpha_plugins.api.database.driver.mixins.view_mixin_api import (
    DriverViewMixinAPI,
)
from LiuXin_alpha_plugins.api.database.driver_types import (
    QueryConnection,
    QueryCursor,
    RowSQLConnection,
    SQLConnection,
    SQLParameters,
)
from LiuXin_alpha_plugins.api.database.portable_macros_api import DatabaseMacrosAPI
from LiuXin_alpha_plugins.api.database.schema import PhysicalTableSpec

if TYPE_CHECKING:
    from LiuXin_alpha_plugins.api.maintenance.contracts import (
        MaintenanceCallbackSinkAPI,
    )


ConnectionT = TypeVar("ConnectionT", bound=SQLConnection)


class DatabaseDriverAPI[DatabaseContextT = object](
    DriverTreeMixinAPI,
    DriverMetadataMixinAPI,
    DriverInterlinkMixinAPI,
    DriverIntralinkMixinAPI,
    DriverDatabasePropertiesMixinAPI,
    DriverNamesMixinAPI,
    DriverSearchMixinAPI,
    DriverAddMixinAPI,
    DriverDeleteMixinAPI,
    DriverTablesMixinAPI,
    DriverTriggersMixinAPI,
    DriverNewBooksCompressedFilesMixinAPI,
    DriverViewMixinAPI,
    DriverUpdateMixinAPI,
):
    """
    Run SQL against one database and work with its rows as dictionaries.

    This is the lowest layer of database access. The mixins each cover one group of
    operations, and this class adds connections, raw SQL and whole-database operations.
    Names beginning ``direct_`` act on the database at once, without the checks that the
    facade and catalogue layers add.

    A driver keeps one *primary* connection, and may open short-lived ones for single
    operations. Work on the primary connection stays uncommitted until its owner commits
    it.

    Table and column names are placed into SQL as they are given. Only pass names you
    trust.

    The method notes describe how LiuXin's SQL drivers behave; where SQLite and
    PostgreSQL differ, they say so.
    """

    conn: SQLConnection | None
    db: DatabaseContextT | None
    dirty_records_queue: Queue[tuple[str, int, str]] | None
    maintainer_callback: MaintenanceCallbackSinkAPI

    @abc.abstractmethod
    def __init__(
        self,
        db_metadata: dict[str, Any],
        db: DatabaseContextT | None = None,
        set_conn: bool = True,
        dirty_records_queue: Queue[tuple[str, int, str]] | None = None,
    ) -> None:
        """
        Set up the driver, and connect if asked.


        :param db_metadata: Connection settings. They must include ``database_path``.
        :param db: Database facade that will use this driver, or None.
        :param set_conn: Open the primary connection now instead of when it is first
            needed.
        :param dirty_records_queue: Queue that receives notices of changed rows, or
            None.
        :return: None.
        :raises KeyError: If ``database_path`` is missing.
        """

    @abc.abstractmethod
    def _read_row_for_update(
        self,
        connection: RowSQLConnection,
        table: str,
        id_column: str,
        row_id: Any,
        *,
        lock_row: bool = False,
    ) -> dict[str, Any] | None:
        """
        Read a row's stored values on the caller's connection, before changing it.

        The transaction is left open.


        :param connection: Connection whose transaction the change belongs to.
        :param table: Name of an existing table.
        :param id_column: Name of its ID column.
        :param row_id: ID of the row.
        :param lock_row: Stop other transactions changing the row, where the database
            supports row locks.
        :return: Column values, or None if the row does not exist.
        """

    @staticmethod
    @abc.abstractmethod
    def _canonicalise_table_name_for_cache(table: str) -> str:
        """
        Reduce a table name to the form used as a cache key.

        Spaces, a schema prefix and one pair of surrounding quotes or brackets are
        removed. This does not check that the name is valid or safe to put into SQL.


        :param table: Name of a table or view.
        :return: The plain name.
        """

    @abc.abstractmethod
    def _close_all_open_connections(self) -> None:
        """
        Close every connection this driver opened, without committing.

        All of them are attempted. Any that fail to close are kept, so that the call can
        be repeated.


        :return: None, once nothing is left open.
        :raises BaseExceptionGroup: If some connections could not be closed.
        """

    @abc.abstractmethod
    def _coerce_db_value(self, value: Any, declared_type: Any) -> Any:
        """
        Convert a stored value to the Python type its column calls for.

        Text that should be a number is converted if possible and otherwise left as
        text. Bytes outside a BLOB column become their Python representation, such as
        ``"b'12'"``; they are not decoded.


        :param value: Value read from the database.
        :param declared_type: The column's declared type. A missing or unknown type is
            treated as numeric.
        :return: The converted value; None stays None.
        """

    @staticmethod
    @abc.abstractmethod
    def _coerce_untyped_value(
        value: Any,
    ) -> Optional[Union[bool, int, float, str, bytes]]:
        """
        Convert a stored value whose column type is not known.

        Numbers stay numbers and text stays text, even if it looks like a number. Bytes
        become their Python representation, but a ``memoryview`` becomes bytes.


        :param value: Value read from the database.
        :return: The converted value; None stays None.
        """

    @staticmethod
    @abc.abstractmethod
    def _normalize_declared_type(declared_type: Any) -> str:
        """
        Return the first word of a declared column type, in capitals and without its
        size.

        For example, ``varchar(20) not null`` becomes ``VARCHAR``.


        :param declared_type: Type from the table definition, or None.
        :return: The type name, or empty text if there is none.
        """

    @abc.abstractmethod
    def _register_open_connection(self, conn: ConnectionT) -> ConnectionT:
        """
        Remember a new connection so that the driver can close it on shutdown.


        :param conn: Connection just opened.
        :return: The same connection.
        """

    @abc.abstractmethod
    def _row_to_dict(
        self,
        *,
        table: Optional[str] = None,
        headings: Sequence[Any],
        row: Sequence[Any],
    ) -> dict[Any, Any]:
        """
        Turn a database row into a dictionary with converted values.


        :param table: Table the row came from, whose column types guide the conversion.
            None converts the values without type information.
        :param headings: Column names, in the order of the values.
        :param row: The values. Extra values are ignored.
        :return: A new dictionary from column name to value.
        :raises IndexError: If there are fewer values than names.
        """

    @staticmethod
    @abc.abstractmethod
    def _sanitize_embedded_nul_text(
        *, target_table: str, row_dict: dict[str, Any]
    ) -> None:
        """
        Replace NUL characters in text values with a visible ``<NUL>``.


        :param target_table: Name of the table; not used.
        :param row_dict: Column values, changed in place.
        :return: None.
        """

    # Todo: Probably not an API level function
    @classmethod
    @abc.abstractmethod
    def _sqlite_affinity(cls, declared_type: str) -> str:
        """
        Decide how to convert a column's values, following SQLite's rules for type
        names.


        :param declared_type: Type from the table definition, or None.
        :return: ``INTEGER``, ``TEXT``, ``BLOB``, ``REAL``, or ``NUMERIC`` for anything
            else.
        """

    # Todo: See below?
    @abc.abstractmethod
    def _zero_prop_cache(self) -> None:
        """
        Forget cached facts about the schema if it has changed or cannot be checked.


        :return: None.
        """

    @abc.abstractmethod
    def call_after_table_changes(self) -> None:
        """
        Rebuild the cached schema information after creating or altering tables.


        :return: None.
        """

    @abc.abstractmethod
    def close(self) -> None:
        """
        Close every connection, discarding uncommitted work.

        The driver object can be used again afterwards. If some connections fail to
        close, they are kept and the call can be repeated.


        :return: None, once nothing is left open.
        :raises BaseExceptionGroup: If some connections could not be closed.
        """

    @abc.abstractmethod
    def direct_backup(
        self, path: str | PathLike[str] | None = None
    ) -> str | PathLike[str]:
        """
        Write a checked copy of the committed database to a new file.

        Only SQLite supports this; back up a PostgreSQL database with its own tools.
        Uncommitted work is not included and is not disturbed.


        :param path: File to create, or None to let the driver choose. An existing file
            is never replaced.
        :return: Path of the backup.
        """

    @abc.abstractmethod
    def direct_create_new_database(self) -> None:
        """
        Create a new, empty catalogue.

        Nothing existing is replaced: creation fails if the file exists or the server
        schema already has tables. For a file database, create the driver without
        connecting it first.


        :return: None.
        """

    def direct_replace_database(
        self, *, backup_path: str | PathLike[str]
    ) -> pathlib.Path:
        """
        Replace the database with a new, empty catalogue, after taking a required
        backup.

        Not every driver supports this. Close all connections first.


        :param backup_path: Where to put the backup.
        :return: Path of the backup.
        """
        raise NotImplementedError("This driver does not support database replacement.")

    @abc.abstractmethod
    def direct_get_backend_capabilities(
        self, *, connection: QueryConnection | None = None
    ) -> BackendCapabilities:
        """
        Report what the database can do and its current limits.


        :param connection: Connection to ask on, or None to use the driver's own. Its
            transaction is left open.
        :return: The capabilities.
        """

    @abc.abstractmethod
    def direct_get_physical_table_spec(
        self, table: str, *, connection: QueryConnection | None = None
    ) -> PhysicalTableSpec:
        """
        Describe a table as the database itself defines it.


        :param table: Name of an existing table.
        :param connection: Connection to use, or None to open one. A connection passed
            in is not closed.
        :return: The table's columns, keys and indexes.
        """

    @abc.abstractmethod
    def _get_unique_column_groups(self, table: str) -> tuple[tuple[str, ...], ...]:
        """
        Return the sets of columns that the database keeps unique in a table.

        Unique indexes that cover only some rows are left out. Links use this to work
        out their cardinality.


        :param table: Name of an existing table.
        :return: One tuple of column names per unique index.
        """

    @abc.abstractmethod
    def direct_execute(
        self, sql: str, values: SQLParameters | int | None = None
    ) -> QueryCursor:
        """
        Run one SQL statement on the primary connection.

        A statement run this way is committed on success and rolled back on failure,
        together with any earlier uncommitted work on that connection.


        :param sql: Statement to run.
        :param values: Values for its placeholders, or None. A single integer is
            accepted and is bound as text.
        :return: The cursor, which the caller should close.
        :raises DatabaseDriverError: If the statement fails.
        """

    @abc.abstractmethod
    def direct_executemany(
        self, sql: str, values: Iterable[SQLParameters] | None = None
    ) -> None:
        """
        Run one SQL statement once for each set of values.

        Either all of them take effect or none do. Success also commits earlier
        uncommitted work on the primary connection.


        :param sql: Statement to run.
        :param values: One sequence of values per run. A tuple of plain values is
            treated as one value per run. With None, ``sql`` is run as a script by
            :meth:`direct_executescript`.
        :return: None.
        :raises DatabaseDriverError: If any run fails.
        """

    @abc.abstractmethod
    def direct_get_db_unique_id(self) -> Optional[str]:
        """
        Return the ID that identifies this catalogue.


        :return: The ID, or None if it has not been set.
        :raises DatabaseIntegrityError: If the metadata table has more than one row.
        """

    @abc.abstractmethod
    def direct_get_null_row(self, table: str) -> dict[str, Any] | Literal[False]:
        """
        Return the row with ID 0, which stands for "none" or "unknown".


        :param table: Name of an existing table.
        :return: Column values, or False if the table has no such row.
        """

    @abc.abstractmethod
    def direct_has_null_row(self, table: str) -> bool:
        """
        Return whether a table has a row with ID 0.


        :param table: Name of an existing table.
        :return: True if it does.
        """

    @abc.abstractmethod
    def direct_self_delete(self) -> None:
        """
        Close all connections and permanently delete the database file.


        :return: None.
        :raises DatabaseDriverError: If the file cannot be deleted.
        """

    @abc.abstractmethod
    def direct_update_null_row(
        self,
        table: str,
        updates: Mapping[str, Any] | Iterable[tuple[str, Any]] | None = None,
        **fields: Any,
    ) -> bool:
        """
        Change the row with ID 0.

        Do not include the ID column: a value there would redirect the change to another
        row.


        :param table: Name of an existing table.
        :param updates: New column values, or None. A dictionary passed here is modified
            if ``fields`` are given too.
        :param fields: New column values given by name; these win over ``updates``.
        :return: True.
        :raises InputIntegrityError: If the table has no such row.
        """

    @abc.abstractmethod
    def direct_dirty_record(self, table: str, table_id: int, reason: str) -> None:
        """
        Announce that a row has changed, by adding a notice to the queue.

        Nothing is written to the database. An unknown table is logged as a warning, but
        the notice is still queued.


        :param table: Name of the row's table.
        :param table_id: ID of the row.
        :param reason: Why the row changed.
        :return: None.
        """

    @abc.abstractmethod
    def dump_and_restore(
        self,
        callback: Callable[[str], object] | None = lambda x: x,
        sql: str | bytes | None = None,
    ) -> None:
        """
        Rebuild a SQLite database from its own SQL, to repair or compact it.

        The new copy is checked before it replaces the original, so a failure up to that
        point leaves the original alone. Nothing else may be using the database.
        PostgreSQL does not support this.


        :param callback: Function called with progress messages, or None.
        :param sql: SQL to run before the dump is loaded, or None.
        :return: None.
        """

    @abc.abstractmethod
    def direct_execute_sql(
        self, sql: str, parameters: SQLParameters | None = None
    ) -> Optional[int]:
        """
        Run one SQL statement on its own connection and commit it.


        :param sql: Statement to run.
        :param parameters: Values for its placeholders, or None.
        :return: ID of the last inserted row, which means nothing for other statements.
        """

    @abc.abstractmethod
    def direct_executescript(self, sqlscript: str) -> None:
        """
        Run several SQL statements on the primary connection.

        Only run scripts you trust. SQLite commits any open transaction before a script
        starts.


        :param sqlscript: The statements.
        :return: None.
        :raises DatabaseDriverError: If the script fails.
        """

    @abc.abstractmethod
    def exists(self) -> bool:
        """
        Return whether the database is there, without opening it.


        :return: True if it exists. For SQLite, this means that the file exists; its
            contents are not checked.
        """

    # Todo: Need a protocol for this
    # Todo: direct_*
    @abc.abstractmethod
    def get_connection(self) -> SQLConnection:
        """
        Open an additional connection to the catalogue.

        The catalogue's version is checked first, and a missing, unversioned or
        unsupported catalogue is refused. The caller must finish its own transactions
        and close the connection; the driver closes any that are left when it shuts
        down.


        :return: New connection.
        """

    @abc.abstractmethod
    def get_id_from_row_dict(self, row_dict: dict[str, Any]) -> Any:
        """
        Return the ID held in a row dictionary.


        :param row_dict: Column values. A ``table`` entry is removed from it.
        :return: The ID, or False if the ID column is missing.
        """

    @abc.abstractmethod
    def direct_identify_table_from_column(
        self,
        column_heading: str,
        headings_and_columns: Optional[dict[str, set[str]]] = None,
    ) -> str:
        """
        Find which table a column belongs to.

        Column names are normally unique across a catalogue. If several tables have the
        column, the first is returned.


        :param column_heading: Name of the column.
        :param headings_and_columns: Column names by table to search, or None to use the
            database's own.
        :return: Name of the table.
        :raises InputIntegrityError: If no table has the column.
        """

    @abc.abstractmethod
    def direct_identify_table_from_row(
        self, row_dict: dict[str, Any]
    ) -> str | Literal[False]:
        """
        Find which table a row dictionary belongs to, from its column names.


        :param row_dict: Column values. A ``table`` entry is removed from it and is not
            used.
        :return: Name of the first table that has every column, or False for an empty
            dictionary.
        :raises DatabaseIntegrityError: If no table has them all.
        """

    @abc.abstractmethod
    def direct_iterator_return(
        self,
        stmt: str,
        headings: Iterable[str],
        table: Optional[str] = None,
        bindings: SQLParameters | None = None,
    ) -> Iterator[dict[str, Any]]:
        """
        Run a query and yield its rows as dictionaries, one at a time.

        A connection stays open until the iterator is finished or closed, so do not
        abandon it partway.


        :param stmt: Query to run.
        :param headings: Column names, in the order the query returns them.
        :param table: Table whose column types guide the conversion of values, or None.
        :param bindings: Values for the query's placeholders.
        :return: Iterator over row dictionaries, despite the None annotation.
        """

    @property
    @abc.abstractmethod
    def macros(self) -> "DatabaseMacrosAPI[DatabaseContextT]":
        """
        Return the helper that holds this driver's ready-made queries.


        :return: The macros object.
        """

    @abc.abstractmethod
    def refresh(self, reconnect: bool = False) -> None:
        """
        Forget cached schema information and check that the primary connection still
        works.


        :param reconnect: Also replace the primary connection, which discards its
            uncommitted work.
        :return: None.
        """

    @abc.abstractmethod
    def reopen(self) -> None:
        """
        Close the primary connection and open a new one, discarding uncommitted work.


        :return: None.
        """

    @abc.abstractmethod
    def shell(self) -> None:
        """
        Let the user type SQL at a prompt.

        Statements run without confirmation, and each is committed. A blank line ends
        the session.


        :return: None.
        """

    @abc.abstractmethod
    def simple_print_progress_handler(self) -> None:
        """
        Print a counter occasionally, to show that a long statement is still running.

        SQLite calls this many times during a statement.


        :return: None.
        """

    @abc.abstractmethod
    def sql_dump(self) -> Iterator[str]:
        """
        Yield the SQL that would recreate the database.

        This reads through the primary connection, so uncommitted work is included. Do
        not use that connection for anything else until the iterator is finished.


        :return: Iterator over SQL statements.
        """

    @abc.abstractmethod
    def zero_prop_cache(self) -> None:
        """
        Forget cached facts about the schema, so that they are read again when needed.


        :return: None.
        """
