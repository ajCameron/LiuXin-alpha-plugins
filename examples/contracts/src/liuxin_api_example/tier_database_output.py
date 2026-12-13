"""Stream supplied SQLite SQL into UTF-8 output; no live snapshot service is provided."""

from __future__ import annotations

import sqlite3
from collections.abc import Generator
from contextlib import closing
from io import BytesIO
from pathlib import Path
from typing import BinaryIO, Literal

from LiuXin_alpha_plugins.api.database.output import (
    DBOutputFormat,
    DBOutputOptions,
    DBOutputPlugin,
    DBOutputResult,
    DumpSource,
)
from LiuXin_alpha_plugins.api.execution import InvocationContext
from liuxin_api_example.tier_execution import Context


class Statements:
    """Detached SQL fixture representing a deliberately supplied caller snapshot."""

    backend = "sqlite"
    view: Literal["committed-snapshot", "caller-snapshot"] = "caller-snapshot"

    def __init__(self, statements: tuple[str, ...]) -> None:
        self.statements = statements
        self.iterator_closed = False
        self.opened = False
        self.session_closed = False

    def sql_statements(self) -> Generator[str, None, None]:
        """Yield complete statements and record release of the owned iterator."""
        self.opened = True
        try:
            yield from self.statements
        finally:
            self.iterator_closed = True


class SQLiteSQL:
    """Example exporter consuming SQL already serialized by its source."""

    @property
    def format(self) -> DBOutputFormat:
        """Describe SQLite SQL text separately from binary backup formats."""
        return DBOutputFormat(
            "sqlite-sql", "application/sql", ".sql", frozenset({"sqlite"})
        )

    def export(
        self,
        source: DumpSource,
        sink: BinaryIO,
        options: DBOutputOptions,
        context: InvocationContext,
    ) -> DBOutputResult:
        """Encode and write incrementally, handling short writes and all cleanup paths."""
        if (
            options.format_id != self.format.id
            or source.backend not in self.format.source_backends
        ):
            raise ValueError("unsupported format/backend")
        if source.view not in {"committed-snapshot", "caller-snapshot"}:
            raise ValueError("unsupported source view")
        context.check_cancelled()
        total = 0
        iterator = source.sql_statements()
        # The draft source promises a closable iterator, rather than any iterable.
        with closing(iterator):
            for statement in iterator:
                context.check_cancelled()
                encoded = (statement.rstrip("\n") + "\n").encode("utf-8")
                offset = 0
                while offset < len(encoded):
                    context.check_cancelled()
                    written = sink.write(encoded[offset:])
                    if (
                        written is None
                        or written <= 0
                        or written > len(encoded) - offset
                    ):
                        raise OSError("sink made no valid write progress")
                    offset += written
                    total += written
        return DBOutputResult(self.format.id, total, source.backend, source.view)


def database_output_demo(root: Path) -> None:
    """Restore supplied schema/data SQL, preserving Unicode and binary values."""
    source = Statements(
        (
            "BEGIN TRANSACTION;",
            "CREATE TABLE example (title TEXT, payload BLOB);",
            "INSERT INTO example VALUES ('café', X'00FF');",
            "COMMIT;",
        )
    )
    sink = BytesIO()
    exporter: DBOutputPlugin[DumpSource] = SQLiteSQL()
    result = exporter.export(source, sink, DBOutputOptions("sqlite-sql"), Context(root))
    assert result.bytes_written == len(sink.getvalue())
    assert source.iterator_closed and not source.session_closed and not sink.closed
    with closing(sqlite3.connect(":memory:")) as restored:
        restored.executescript(sink.getvalue().decode("utf-8"))
        assert restored.execute("SELECT * FROM example").fetchone() == (
            "café",
            b"\x00\xff",
        )
