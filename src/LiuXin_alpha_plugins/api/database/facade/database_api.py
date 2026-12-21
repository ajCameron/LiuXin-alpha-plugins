"""
Define :class:`DatabaseAPI`, the full interface of the database facade.
"""

from __future__ import annotations

__stability__ = "experimental"
import abc
import builtins
from collections.abc import Mapping, Set
from types import TracebackType
from typing import TYPE_CHECKING, Any, Iterable, Optional

from LiuXin_alpha_plugins.api.database.driver_types import SQLGetOperation
from LiuXin_alpha_plugins.api.database.facade.mixins import (
    DatabaseNullRowsMixinAPI,
    DatabaseRatingMixinAPI,
)
from LiuXin_alpha_plugins.api.database.facade.mixins.dirty_records_mixin_api import (
    DatabaseDirtiedRecordsMixinAPI,
)
from LiuXin_alpha_plugins.api.database.facade.mixins.interlink_mixin_api import (
    DatabaseInterlinkRowsMixinAPI,
)
from LiuXin_alpha_plugins.api.database.facade.mixins.intralink_mixin_api import (
    DatabaseIntralinkRowsMixinAPI,
)
from LiuXin_alpha_plugins.api.database.facade.mixins.linked_rows_mixin_api import (
    DatabaseLinkedRowsMixinAPI,
)
from LiuXin_alpha_plugins.api.database.facade.mixins.metadata_mixin_api import (
    DatabaseMetadataMixinAPI,
)
from LiuXin_alpha_plugins.api.database.facade.mixins.search_mixin_api import (
    DatabaseSearchMixinAPI,
)
from LiuXin_alpha_plugins.api.database.facade.mixins.tree_mixin_api import (
    DatabaseTreeMixinAPI,
)
from LiuXin_alpha_plugins.api.database.facade.mixins.triggers_mixin_api import (
    DatabaseTriggerHelpersAPI,
)

if TYPE_CHECKING:
    from _thread import RLock

    from LiuXin_alpha_plugins.api.database.driver.driver_api import DatabaseDriverAPI
    from LiuXin_alpha_plugins.api.database.portable_macros_api import DatabaseMacrosAPI


class DatabaseAPI[RowT, WrapperT, MetadataSQLT, StorageT, MaintenanceT, StorageReportT](
    DatabaseRatingMixinAPI,
    DatabaseNullRowsMixinAPI,
    DatabaseMetadataMixinAPI,
    DatabaseDirtiedRecordsMixinAPI,
    DatabaseSearchMixinAPI[RowT],
    DatabaseInterlinkRowsMixinAPI[RowT],
    DatabaseIntralinkRowsMixinAPI[RowT],
    DatabaseTreeMixinAPI[RowT],
    DatabaseLinkedRowsMixinAPI[RowT],
    DatabaseTriggerHelpersAPI,
    abc.ABC,
):
    """
    Work with a catalogue's tables through row objects.

    The mixins add searching, links, trees, triggers and column rules to the lifecycle
    and row methods here. The facade protects the structure of the data, not its
    meaning: use the catalogue for changes to bibliographic metadata.

    The method notes describe LiuXin's own ``Database`` class.


    :ivar storage: Manager of the Stores that hold the files, if there is one.
    :ivar storage_bootstrap_report: What happened when storage was set up, if it was.
    :ivar maintenance: Service that acts on notices about changed rows, if it is
        running.
    :ivar preferences: Application preferences.
    :ivar get: Shortcut for reading a single value with SQL, or None before a driver is
        set.
    """

    storage: StorageT | None
    storage_bootstrap_report: StorageReportT | None
    maintenance: MaintenanceT | None
    preferences: Mapping[str, Any]
    get: SQLGetOperation | None

    @abc.abstractmethod
    def set_driver(
        self,
        new_driver: "DatabaseDriverAPI[DatabaseAPI[RowT, WrapperT, MetadataSQLT, StorageT, MaintenanceT, StorageReportT]]",
    ) -> None:
        """
        Switch the facade to another driver.

        The new driver is checked and prepared first, so a failure before the switch
        leaves the old driver in use. Afterwards the old driver is closed and its
        uncommitted work is discarded. If closing it fails, the switch has already
        happened: call :meth:`close` again, not this method.

        Do this only while nothing else is using the database, and only for the same
        catalogue. To open another catalogue, create another facade.


        :param new_driver: Open driver that no other facade is using.
        :return: None.
        """

    @property
    @abc.abstractmethod
    def driver(
        self,
    ) -> "DatabaseDriverAPI[DatabaseAPI[RowT, WrapperT, MetadataSQLT, StorageT, MaintenanceT, StorageReportT]]":
        """
        Return the driver in use.


        :return: The driver.
        :raises DatabaseIntegrityError: If the facade has no driver or has been closed.
        """

    @property
    @abc.abstractmethod
    def driver_wrapper(self) -> "WrapperT":
        """
        Return the wrapper between the facade and its driver.

        It holds the lock that protects shared use of the database. For your own SQL,
        use its ``get_connection()``.


        :return: The wrapper.
        :raises DatabaseIntegrityError: If the facade has no driver or has been closed.
        """

    @property
    @abc.abstractmethod
    def macros(
        self,
    ) -> "DatabaseMacrosAPI[DatabaseAPI[RowT, WrapperT, MetadataSQLT, StorageT, MaintenanceT, StorageReportT]]":
        """
        Return the ready-made queries for this kind of database, including transactions.


        :return: The macros object.
        :raises DatabaseIntegrityError: If the facade has no driver or has been closed.
        """

    @property
    @abc.abstractmethod
    def metadata_sql(self) -> MetadataSQLT | None:
        """
        Return the helper for SQL on single tables.

        It reads and writes plain rows and takes part in transactions started through
        ``macros``. It does not interpret bibliographic data.


        :return: The helper, or None before a driver is set or after closing.
        """

    lock: RLock | None
    metadata: Optional[dict[str, Any]]
    type: Optional[str]

    @abc.abstractmethod
    def close(self) -> None:
        """
        Stop the facade's services and close its connections, discarding uncommitted
        work.

        If something fails to stop, it is kept and the call can be repeated. Closing
        twice is harmless. A storage manager that was passed in is not closed.


        :return: None.
        """

    @abc.abstractmethod
    def refresh_db_metadata(self) -> None:
        """
        Sort the database's tables into categories again and check that the required
        ones exist.

        Call this after tables have been added or removed.


        :return: None.
        :raises DatabaseIntegrityError: If a required helper table is missing.
        """

    @abc.abstractmethod
    def check_exists(self) -> bool:
        """
        Return whether the database exists, according to the driver.


        :return: True if it exists. Its contents are not checked.
        """

    @abc.abstractmethod
    def backup(self) -> None:
        """
        Back up the database to a location that the driver chooses.

        To choose the location, call ``driver.direct_backup`` with a path.


        :return: None.
        """

    @abc.abstractmethod
    def create_new_database(self, blank: bool = True, backup: bool = True) -> None:
        """
        Create a new catalogue. Existing data is never replaced.


        :param blank: Accepted for older callers but not used.
        :param backup: Accepted for older callers but not used. In particular, it does
            not permit replacing anything.
        :return: None.
        """

    @abc.abstractmethod
    def break_cycles(self) -> None:
        """
        Drop references to connections and services, to help Python free them.

        This does not close anything; :meth:`close` does that and then calls this.


        :return: None.
        """

    @abc.abstractmethod
    def __enter__(
        self,
    ) -> "DatabaseAPI[RowT, WrapperT, MetadataSQLT, StorageT, MaintenanceT, StorageReportT]":
        """
        Begin a ``with`` block that closes the database at the end.

        This does not start a transaction.


        :return: This facade.
        """
        ...

    @abc.abstractmethod
    def __exit__(
        self,
        exc_type: builtins.type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> bool:
        """
        Close the database at the end of a ``with`` block, discarding uncommitted work.

        Work committed inside the block stays. To make several changes succeed or fail
        together, use ``macros.transaction()``.


        :param exc_type: Exception type, or None.
        :param exc: Exception, or None.
        :param tb: Traceback, or None.
        :return: False, so an exception raised in the block continues.
        """
        ...

    all_tables: Optional[set[str]]
    custom_tables: Optional[set[str]]
    intralink_tables: Optional[set[str]]
    dirtiable_tables: Optional[Set[str]]
    helper_tables: Set[str]
    allowed_type_tables: Optional[set[str]]

    @property
    @abc.abstractmethod
    def main_tables(self) -> frozenset[str]:
        """
        Return the names of the main tables, such as ``works`` and ``agents``.


        :return: The names when the categories were last refreshed.
        :raises TypeError: If the tables have not been categorized yet.
        """

    @property
    @abc.abstractmethod
    def interlink_tables(self) -> frozenset[str]:
        """
        Return the names of the tables that link two different main tables.


        :return: The names when the categories were last refreshed.
        :raises TypeError: If the tables have not been categorized yet.
        """

    @abc.abstractmethod
    def categorize_table(self, table_name: str) -> str:
        """
        Return which kind of table a name belongs to, judged by the naming conventions.


        :param table_name: Name of an existing table.
        :return: ``main``, ``interlink``, ``intralink``, ``helper``, ``custom`` or
            ``allowed_types``.
        :raises InputIntegrityError: If there is no such table.
        """

    @abc.abstractmethod
    def get_tables(self, force_refresh: bool = False) -> Iterable[str]:
        """
        Return the names of all tables. Views may be included.


        :param force_refresh: Read the schema again instead of using the cached names.
        :return: The names.
        """

    @abc.abstractmethod
    def get_column_headings(self, table: str) -> list[str]:
        """
        Return a table's column names.


        :param table: Name of the table.
        :return: Names in table order.
        """

    @abc.abstractmethod
    def get_view_column_headings(self, view: str) -> list[str]:
        """
        Return a view's column names.


        :param view: Name of the view.
        :return: Names in order.
        """

    @abc.abstractmethod
    def get_tables_and_columns(self) -> dict[str, list[str]]:
        """
        Return the columns of every table.


        :return: Column names by table.
        """

    @abc.abstractmethod
    def get_record_count(self, target_table: str) -> int:
        """
        Count a table's rows.


        :param target_table: Name of the table.
        :return: Number of rows.
        """

    @abc.abstractmethod
    def get_max(self, column: str) -> Any:
        """
        Return the highest value in a column.


        :param column: Name of the column. Its table is found automatically.
        :return: The value as a whole number, or None if there is none.
        """

    @abc.abstractmethod
    def get_min(self, column: str) -> Any:
        """
        Return the lowest value in a column.


        :param column: Name of the column. Its table is found automatically.
        :return: The value as a whole number, or None if there is none.
        """

    @abc.abstractmethod
    def row_counts(self) -> str:
        """
        Describe how many rows each table has, grouped by kind of table.

        The tables are counted one after another, so the numbers may not be from a
        single moment.


        :return: Text for people to read.
        """

    @abc.abstractmethod
    def get_blank_row(self, table: Optional[str] = None) -> "RowT":
        """
        Add an empty row to a table and return it.

        The row is written to the database at once, so delete it if it turns out not to
        be needed.


        :param table: Name of the table. It is required, although the signature allows
            None.
        :return: The new row, with its ID.
        """

    @abc.abstractmethod
    def dupe_row(self, row: "RowT") -> "RowT":
        """
        Copy a row within its table, under a new ID.

        Links to the original are not copied.


        :param row: Row to copy.
        :return: The new row.
        :raises DatabaseIntegrityError: If the copy breaks a rule, such as a column
            whose values must be unique. The unfinished copy is removed.
        """

    @abc.abstractmethod
    def delete(self, row: "RowT") -> None:
        """
        Delete a row from this database.

        The row is found by its table and ID, so a row object that came from another
        database would delete the wrong row.


        :param row: Row to delete. The object itself keeps its values.
        :return: None.
        :raises InputIntegrityError: If the row has no ID.
        """

    @abc.abstractmethod
    def update_columns(
        self,
        values_map: dict[int, Any],
        field: Optional[str] = None,
        table: Optional[str] = None,
    ) -> None:
        """
        Set one column in several rows.


        :param values_map: New values by row ID.
        :param field: Name of the column.
        :param table: Name of the table, or None to find it from the column.
        :return: None.
        """

    @abc.abstractmethod
    def get_table_from_column(self, column_name: str) -> str:
        """
        Find which table a column belongs to.


        :param column_name: Name of the column.
        :return: Name of the first table that has it.
        :raises InputIntegrityError: If no table does.
        """
