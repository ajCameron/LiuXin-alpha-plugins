"""
Define how a driver reads and writes facts about the database.
"""

from __future__ import annotations

__stability__ = "stable"

import abc
import datetime
from contextlib import AbstractContextManager
from typing import Any, Literal


class DriverMetadataMixinAPI(abc.ABC):
    """
    Read and write the database's own identity, versions and notes.

    There are three different versions here: ``user_version`` is set by the application,
    the schema version changes whenever a table does, and ``database_version`` is a
    stored text. The method notes describe how LiuXin's SQL drivers behave; where SQLite
    and PostgreSQL differ, they say so.
    """

    @abc.abstractmethod
    def direct_get_relation_type(self, name: str) -> str | None:
        """
        Return whether a name belongs to a table or a view.


        :param name: Name to look up.
        :return: The kind of object, such as ``"table"`` or ``"view"``, or None if there
            is none.
        """

    # Toodo: not clear how different to database version.
    @property
    @abc.abstractmethod
    def user_version(self) -> int | str | None:
        """
        Return the application's version number for this database.


        :return: The number, or None if it cannot be read.
        """

    @abc.abstractmethod
    def set_database_version(self) -> None:
        """
        Store the driver's own version text in the database and commit.


        :return: None.
        :raises AssertionError: If the version cannot be written or read back.
        """

    @abc.abstractmethod
    def _initialize_md(self) -> Literal[True]:
        """
        Make sure the metadata table has its single row.


        :return: True.
        :raises DatabaseIntegrityError: If there is more than one row.
        """

    @abc.abstractmethod
    def direct_get_schema_version(self) -> int | str | None:
        """
        Return a value that changes whenever the schema changes.

        Compare two results only for equality: SQLite gives a number and PostgreSQL a
        text fingerprint.


        :return: The version, or None if it is not available.
        """

    @abc.abstractmethod
    def schema_read_scope(self) -> AbstractContextManager[None]:
        """
        Let several schema lookups share one check of the schema version.

        Use this around code that reads many facts about the schema. It is an
        optimization: it does not start a transaction. Drivers that gain nothing from it
        do nothing.


        :return: Context manager.
        """

    @abc.abstractmethod
    def direct_last_modified(self) -> datetime.datetime:
        """
        Return when the database file was last changed.

        Recent SQLite changes can still be in a separate WAL file, which this does not
        look at.


        :return: Time in UTC.
        """

    @abc.abstractmethod
    def direct_read_metadata(self, md_field_name: str) -> Any:
        """
        Read one entry from the database's metadata.


        :param md_field_name: Name of the entry, with or without its
            ``database_metadata_`` prefix.
        :return: The value, or None if it is empty or is the text "none".
        :raises ValueError: If there is no such entry.
        """

    @abc.abstractmethod
    def direct_set_db_unique_id(self, force_value: str | None = None) -> bool:
        """
        Set the ID that identifies this catalogue, and commit.


        :param force_value: ID to store, or None to generate a UUID.
        :return: True when the ID has been stored.
        :raises DatabaseIntegrityError: If the ID does not read back correctly.
        """

    @abc.abstractmethod
    def direct_write_metadata(self, md_field_name: str, md_field_value: Any) -> None:
        """
        Write one entry in the database's metadata.


        :param md_field_name: Name of the entry, with or without its
            ``database_metadata_`` prefix.
        :param md_field_value: Value to store.
        :return: None.
        :raises ValueError: If there is no such entry.
        :raises DatabaseIntegrityError: If the metadata table has more than one row.
        """

    @abc.abstractmethod
    def last_modified(self) -> datetime.datetime:
        """
        Return when the database file was last changed.

        This is the same as :meth:`direct_last_modified`.


        :return: Time in UTC.
        """
