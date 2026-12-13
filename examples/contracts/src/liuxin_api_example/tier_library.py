"""Typed in-memory library operations and job submission; no Core or database host."""

from __future__ import annotations

from collections.abc import Iterator, Mapping, Sequence
from contextlib import contextmanager
from dataclasses import dataclass
from io import BytesIO
from pathlib import Path
from typing import BinaryIO, Literal

from LiuXin_alpha_plugins.api.execution import InvocationContext
from LiuXin_alpha_plugins.api.library import (
    JobSubmission,
    LibraryMutations,
    LibraryOperation,
    LibraryOperationContext,
    LibraryRead,
    MutationReceipt,
    RecordReference,
)
from liuxin_api_example.tier_execution import Context


@dataclass(frozen=True)
class Rename:
    """Captured mutation intent for one scoped record."""

    reference: RecordReference
    title: str


class MemoryLibrary:
    """Single-library fixture with explicit reads and revision-independent replay receipts."""

    def __init__(self, context: InvocationContext) -> None:
        self.context = context
        self.titles = {"1": "Example", "2": "Another"}
        self.receipts: dict[str, tuple[Rename, MutationReceipt[str]]] = {}

    def _record(self, reference: RecordReference) -> str:
        """Validate scope before reading or mutating any record."""
        self.context.check_cancelled()
        if reference.library_id != "fixture-library" or reference.kind != "work":
            raise ValueError("foreign record")
        if reference.record_id not in self.titles:
            raise LookupError(reference.record_id)
        return reference.record_id

    def query(self, request: str) -> Sequence[RecordReference]:
        """Find titles containing the fixture query, preserving insertion order."""
        self.context.check_cancelled()
        return tuple(
            RecordReference("fixture-library", "work", key)
            for key, title in self.titles.items()
            if request.casefold() in title.casefold()
        )

    def metadata(self, reference: RecordReference) -> str:
        """Return a detached title."""
        return self.titles[self._record(reference)]

    def custom_fields(self, reference: RecordReference) -> Mapping[str, str]:
        """Return a detached custom-field snapshot."""
        self._record(reference)
        return {"fixture-category": "example"}

    def formats(self, reference: RecordReference) -> Sequence[str]:
        """Advertise only the fixture text format."""
        self._record(reference)
        return ("TXT",)

    @contextmanager
    def open_format(
        self, reference: RecordReference, format: str
    ) -> Iterator[BinaryIO]:
        """Close the owned stream after consuming the detached text."""
        key = self._record(reference)
        if format != "TXT":
            raise LookupError(format)
        with BytesIO(self.titles[key].encode("utf-8")) as stream:
            yield stream

    @contextmanager
    def open_cover(self, reference: RecordReference) -> Iterator[BinaryIO]:
        """Report absent covers without acquiring a stream."""
        self._record(reference)
        raise LookupError("no fixture cover")
        yield  # pragma: no cover

    def apply(self, command: Rename, *, request_id: str) -> MutationReceipt[str]:
        """Apply a rename once; conflicting reuse of a request ID is rejected."""
        key = self._record(command.reference)
        previous = self.receipts.get(request_id)
        if previous:
            if previous[0] != command:
                raise ValueError("conflicting replay")
            return previous[1]
        if not command.title.strip() or not request_id:
            raise ValueError("title and request ID required")
        self.titles[key] = command.title
        receipt = MutationReceipt("completed", command.title, ())
        self.receipts[request_id] = (command, receipt)
        return receipt


class Jobs:
    """Manual fixture job queue. Submission never secretly runs a worker."""

    def __init__(self, context: InvocationContext) -> None:
        self.context = context
        self.requests: dict[str, str] = {}
        self.outcomes: dict[str, MutationReceipt[str]] = {}

    def submit(self, request: str) -> str:
        """Capture a detached request and return an opaque identifier."""
        self.context.check_cancelled()
        job_id = f"job-{len(self.requests) + 1}"
        self.requests[job_id] = request
        return job_id

    def _known(self, job_id: str) -> None:
        """Reject unknown jobs and retired invocation services."""
        self.context.check_cancelled()
        if job_id not in self.requests:
            raise LookupError(job_id)

    def status(
        self, job_id: str
    ) -> Literal["pending", "running", "completed", "cancelled", "failed"]:
        """Return a detached state snapshot."""
        self._known(job_id)
        outcome = self.outcomes.get(job_id)
        return outcome.status if outcome else "pending"

    def result(self, job_id: str) -> MutationReceipt[str] | None:
        """Return a terminal receipt, or None before completion."""
        self._known(job_id)
        return self.outcomes.get(job_id)

    def cancel(self, job_id: str) -> None:
        """Cancel a pending fixture job, preserving any terminal result."""
        self._known(job_id)
        self.outcomes.setdefault(job_id, MutationReceipt("cancelled", "", ()))

    def complete(self, job_id: str, result: str) -> None:
        """Simulate a worker finishing a pending job."""
        self._known(job_id)
        if job_id in self.outcomes:
            raise ValueError("already terminal")
        self.outcomes[job_id] = MutationReceipt("completed", result, ())


Read = LibraryRead[str, str, Mapping[str, str]]
Writes = LibraryMutations[Rename, str]
Submissions = JobSubmission[str, str]
Services = LibraryOperationContext[Read, Writes, Submissions]


@dataclass
class OperationServices:
    """Compose the exact library capabilities needed by the example."""

    invocation: InvocationContext
    library: Read
    mutations: Writes
    jobs: Submissions


class FindTitles:
    """A headless read operation callable from any future surface adapter."""

    def run(self, request: str, context: Services) -> tuple[str, ...]:
        """Return matching titles without reaching into a GUI or raw database."""
        context.invocation.check_cancelled()
        return tuple(
            context.library.metadata(ref) for ref in context.library.query(request)
        )


def library_demo(root: Path) -> None:
    """Exercise independent implementations through typed service contracts."""
    context = Context(root)
    library = MemoryLibrary(context)
    jobs = Jobs(context)
    services: Services = OperationServices(context, library, library, jobs)
    operation: LibraryOperation[str, Services, tuple[str, ...]] = FindTitles()
    assert operation.run("example", services) == ("Example",)
    reference = services.library.query("example")[0]
    receipt = services.mutations.apply(
        Rename(reference, "Changed"), request_id="rename-1"
    )
    assert receipt.status == "completed"
    with services.library.open_format(reference, "TXT") as stream:
        assert stream.read() == b"Changed"
    assert stream.closed
    job_id = services.jobs.submit("count-pages")
    assert services.jobs.result(job_id) is None
    jobs.complete(job_id, "42")
    assert services.jobs.result(job_id) == MutationReceipt("completed", "42", ())
