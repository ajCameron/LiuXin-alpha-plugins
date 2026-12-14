"""
Experimental database output contracts; no host execution or registration.
"""

from __future__ import annotations

__stability__ = "experimental"

from dataclasses import dataclass
from typing import BinaryIO, Literal, Protocol, Self

from LiuXin_alpha_plugins.api.execution import InvocationContext


@dataclass(frozen=True, slots=True)
class DBOutputFormat:
    """
    Passive format declaration; no registration or exporter execution.

    :ivar id: Stable format selector, for example sqlite-sql.
    :ivar media_type: Output media type.
    :ivar suffix: Suggested filename suffix including the dot.
    :ivar source_backends: Explicit supported source backends.
    """

    id: str
    media_type: str
    suffix: str
    source_backends: frozenset[str]


@dataclass(frozen=True, slots=True)
class DBOutputOptions:
    """
    Captured exporter options; destination policy belongs to the host.


    :ivar format_id: Selected format identifier.
    """

    format_id: str


@dataclass(frozen=True, slots=True)
class DBOutputResult:
    """
    Exporter completion, distinct from host publication.

    :ivar format_id: Completed output format.
    :ivar bytes_written: Number of bytes accepted by the sink.
    :ivar source_backend: Source backend reported by the borrowed source.
    :ivar source_view: Explicit view exported.
    """

    format_id: str
    bytes_written: int
    source_backend: str
    source_view: Literal["committed-snapshot", "caller-snapshot"]


class SQLStatementIterator(Protocol):
    """
    Owned, closable iterator of complete SQL statements; closing is idempotent.
    """

    def __iter__(self) -> Self:
        """
        Return this iterator without creating a second source session.


        :return: This iterator.
        """
        ...

    def __next__(self) -> str:
        """
        Read a complete SQL statement, or raise StopIteration on exhaustion.


        :return: Next serialized statement.
        """
        ...

    def close(self) -> None:
        """
        Release iterator-owned resources while leaving the borrowed source open.


        :return: None.
        """
        ...


class DumpSource(Protocol):
    """
    Borrowed snapshot source. The host creates and owns the read session.

    No exporter may commit, roll back or close that session.
    """

    @property
    def backend(self) -> str:
        """
        Return the SQL dialect/backend selector.

        :return: Backend selector.
        """
        ...

    @property
    def view(self) -> Literal["committed-snapshot", "caller-snapshot"]:
        """
        Describe the deliberately acquired source view.

        :return: Snapshot view; never inferred from a bare connection.
        """
        ...

    def sql_statements(self) -> SQLStatementIterator:
        """
        Acquire a closable iterator of complete SQL statements.
        The exporter exhausts or closes this iterator on success, failure or cancellation.
        Closing the iterator leaves the borrowed read session open.


        :return: Owned SQL iterator.
        """
        ...


class DBOutputPlugin[SourceT](Protocol):
    """
    Database dump exporter. Catalogue rendering and binary backups are separate formats.
    """

    @property
    def format(self) -> DBOutputFormat:
        """
        Describe format and supported source capabilities.

        :return: Passive format declaration.
        """
        ...

    # Todo: Support multiple binary sinks in the same export command?
    def export(
        self,
        source: SourceT,
        sink: BinaryIO,
        options: DBOutputOptions,
        context: InvocationContext,
    ) -> DBOutputResult:
        """
        Write incrementally without closing the borrowed source or sink.

        Reject unsupported formats/backends before writing. Failures may leave bytes in
        the sink; only the host can stage and publish output. Return only after completion.

        :param source: Borrowed source providing the declared capabilities.
        :param sink: Borrowed binary output; partial writes must be handled.
        :param options: Captured format options.
        :param context: Borrowed invocation services.
        :return: Exporter completion receipt, not a publication receipt.
        """
        ...
