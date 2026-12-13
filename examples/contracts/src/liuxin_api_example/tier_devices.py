"""In-memory device capabilities with explicit partial-transfer receipts."""

from __future__ import annotations

from collections.abc import Iterable, Iterator
from contextlib import contextmanager
from io import BytesIO
from pathlib import Path
from typing import BinaryIO

from LiuXin_alpha_plugins.api.devices import (
    DeviceBookReference,
    DeviceCapabilities,
    DeviceChangeResult,
    DeviceDeletion,
    DeviceDisconnected,
    DeviceIdentity,
    DeviceReader,
    DeviceSession,
    DeviceSynchronisation,
    DeviceWriter,
    TransferRequest,
    TransferResult,
)
from LiuXin_alpha_plugins.api.execution import (
    InvocationContext,
    OperationCancelled,
)
from liuxin_api_example.tier_execution import Context


class Device:
    """Simulate a session; this is neither a USB transport nor a hardware driver."""

    def __init__(self) -> None:
        self.identity = DeviceIdentity("fixture", "reader-1", "Simulated reader")
        self.capabilities = DeviceCapabilities(True, True, True)
        self.contents: dict[str, bytes] = {}
        self.metadata: dict[str, tuple[str, tuple[str, ...]]] = {}
        self.closed = False
        self.disconnect_after: int | None = None

    def _live(self) -> None:
        """Reject access after explicit close or simulated disconnection."""
        if self.closed:
            raise DeviceDisconnected("device session closed")

    def _reference(self, book: DeviceBookReference) -> None:
        """Reject foreign and missing book identities before mutation."""
        self._live()
        if book.device != self.identity:
            raise ValueError("foreign device")
        if book.book_id not in self.contents:
            raise LookupError(book.book_id)

    def books(self) -> Iterable[DeviceBookReference]:
        """Return a detached inventory while the session is open."""
        self._live()
        return tuple(DeviceBookReference(self.identity, key) for key in self.contents)

    def close(self) -> None:
        """Close the fixture session idempotently."""
        self.closed = True

    @contextmanager
    def open_book(
        self, book: DeviceBookReference, context: InvocationContext
    ) -> Iterator[BinaryIO]:
        """Yield an owned read stream while borrowing the session."""
        context.check_cancelled()
        self._reference(book)
        with BytesIO(self.contents[book.book_id]) as stream:
            yield stream

    def upload(
        self, request: TransferRequest, source: BinaryIO, context: InvocationContext
    ) -> TransferResult:
        """Accept four-byte chunks and report any retained partial upload."""
        self._live()
        context.check_cancelled()
        if (
            request.format != "TXT"
            or not request.name
            or "/" in request.name
            or "\\" in request.name
            or request.name in {".", ".."}
        ):
            raise ValueError("unsupported format or name")
        if request.expected_bytes is not None and request.expected_bytes < 0:
            raise ValueError("negative size")
        key = str(len(self.contents) + 1)
        while key in self.contents:
            key += "x"
        book = DeviceBookReference(self.identity, key)
        payload = bytearray()
        try:
            while True:
                context.check_cancelled()
                self._live()
                chunk = source.read(4)
                if not chunk:
                    break
                payload.extend(chunk)
                self.contents[key] = bytes(payload)
                if (
                    self.disconnect_after is not None
                    and len(payload) >= self.disconnect_after
                ):
                    self.closed = True
                    raise DeviceDisconnected("simulated cable removal")
            if (
                request.expected_bytes is not None
                and len(payload) != request.expected_bytes
            ):
                raise OSError("size mismatch")
        except (OperationCancelled, OSError) as error:
            if not payload:
                raise
            return TransferResult(
                "cancelled" if isinstance(error, OperationCancelled) else "failed",
                book,
                len(payload),
                (str(error) or type(error).__name__,),
            )
        self.contents[key] = bytes(payload)
        return TransferResult("completed", book, len(payload), ())

    def delete(
        self, books: tuple[DeviceBookReference, ...], context: InvocationContext
    ) -> DeviceChangeResult:
        """Validate all identities before changing anything; report partial cancellation."""
        self._live()
        for book in books:
            self._reference(book)
        changed: list[DeviceBookReference] = []
        try:
            for book in dict.fromkeys(books):
                context.check_cancelled()
                self._live()
                del self.contents[book.book_id]
                self.metadata.pop(book.book_id, None)
                changed.append(book)
        except (OperationCancelled, DeviceDisconnected) as error:
            if not changed:
                raise
            return DeviceChangeResult(
                "cancelled" if isinstance(error, OperationCancelled) else "failed",
                tuple(changed),
                (str(error),),
            )
        return DeviceChangeResult("completed", tuple(changed), ())

    def update(
        self,
        book: DeviceBookReference,
        metadata: str,
        collections: tuple[str, ...],
        context: InvocationContext,
    ) -> DeviceChangeResult:
        """Replace fixture metadata/collections atomically in memory."""
        context.check_cancelled()
        self._reference(book)
        self.metadata[book.book_id] = (metadata, collections)
        return DeviceChangeResult("completed", (book,), ())


def device_demo(root: Path) -> None:
    """Compose optional capabilities and exercise inventory, read, update and delete."""
    device = Device()
    session: DeviceSession[DeviceBookReference] = device
    writer: DeviceWriter = device
    reader: DeviceReader = device
    deletion: DeviceDeletion = device
    sync: DeviceSynchronisation[str] = device
    context = Context(root)
    source = BytesIO(b"hello")
    result = writer.upload(TransferRequest("book.txt", "TXT", 5), source, context)
    assert (
        result.status == "completed" and not source.closed and result.book is not None
    )
    assert tuple(session.books()) == (result.book,)
    with reader.open_book(result.book, context) as stream:
        assert stream.read() == b"hello"
    assert stream.closed
    assert sync.update(result.book, "Title", ("Reading",), context).changed == (
        result.book,
    )
    assert deletion.delete((result.book,), context).changed == (result.book,)
    session.close()
    session.close()
