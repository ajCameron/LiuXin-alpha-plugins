"""
Experimental library contracts; no host execution or registration.
"""

from __future__ import annotations

__stability__ = "experimental"

from collections.abc import Sequence
from contextlib import AbstractContextManager
from dataclasses import dataclass
from typing import BinaryIO, Literal, Protocol

from LiuXin_alpha_plugins.api.execution import InvocationContext


@dataclass(frozen=True, slots=True)
class RecordReference:
    """
    Opaque record identity. Equal IDs in different libraries or entity kinds differ.


    :ivar library_id: Owning library identity.
    :ivar kind: Entity kind selected by the host, for example a work or item.
    :ivar record_id: Opaque identifier; never a filesystem path.
    """

    library_id: str
    kind: str
    record_id: str


@dataclass(frozen=True, slots=True)
class MutationReceipt[ResultT]:
    """
    Detached outcome; cancellation and failure may retain effects.


    :ivar status: Overall operation status.
    :ivar result: Domain-specific completed effects and result.
    :ivar diagnostics: Human-readable diagnostics, without secrets.
    """

    status: Literal["completed", "cancelled", "failed"]
    result: ResultT
    diagnostics: tuple[str, ...]


class LibraryRead[QueryT, MetadataT, FieldsT](Protocol):
    """
    Read-only library services. No calibre cache or raw SQL connection is exposed.
    Host adapters reject references belonging to another library or unsupported entity kind.
    """

    def query(self, request: QueryT) -> Sequence[RecordReference]:
        """
        Resolve a typed host query.


        :param request: Query in the chosen host schema.
        :return: Detached references in host-defined query order.
        """
        ...

    def metadata(self, reference: RecordReference) -> MetadataT:
        """
        Read detached metadata for one record.


        :param reference: Scoped record identity.
        :return: Metadata snapshot.
        """
        ...

    def custom_fields(self, reference: RecordReference) -> FieldsT:
        """
        Read custom-field definitions and values in the host-selected schema.


        :param reference: Scoped record identity.
        :return: Detached field snapshot.
        """
        ...

    def formats(self, reference: RecordReference) -> Sequence[str]:
        """
        List available format selectors.


        :param reference: Scoped record identity.
        :return: Detached format names.
        """
        ...

    def open_format(
        self, reference: RecordReference, format: str
    ) -> AbstractContextManager[BinaryIO]:
        """
        Open content; the returned context owns and closes its stream.


        :param reference: Scoped record identity.
        :param format: Requested format selector.
        :return: Context manager for read-only bytes.
        """
        ...

    def open_cover(
        self, reference: RecordReference
    ) -> AbstractContextManager[BinaryIO]:
        """
        Open cover content or raise LookupError when absent.


        :param reference: Scoped record identity.
        :return: Context manager for read-only cover bytes.
        """
        ...


class LibraryMutations[CommandT, ResultT](Protocol):
    """
    Explicit mutation service. The host owns transactions and replay semantics.
    """

    def apply(self, command: CommandT, *, request_id: str) -> MutationReceipt[ResultT]:
        """
        Apply captured intent and return a receipt of effects.
        The host defines replay handling for request_id. Reusing it for different intent
        must fail. No implicit commit or rollback of caller-owned transactions is permitted.


        :param command: Typed mutation intent.
        :param request_id: Caller-provided stable identity for this intent.
        :return: Mutation status and effects.
        """
        ...


class JobSubmission[RequestT, ResultT](Protocol):
    """
    Submission-side service; worker execution remains JobHandlerAPI.
    Status and results are snapshots; this interface does not create a worker.
    """

    def submit(self, request: RequestT) -> str:
        """
        Submit captured work; never retain live operation contexts.


        :param request: Detached typed job request.
        :return: Opaque job identifier.
        """
        ...

    def status(
        self, job_id: str
    ) -> Literal["pending", "running", "completed", "cancelled", "failed"]:
        """
        Read the current job state or raise LookupError.


        :param job_id: Opaque submitted job identity.
        :return: Current status snapshot.
        """
        ...

    def result(self, job_id: str) -> MutationReceipt[ResultT] | None:
        """
        Read a terminal outcome; None means work is not terminal.


        :param job_id: Opaque submitted job identity.
        :return: Detached terminal receipt or None.
        """
        ...

    def cancel(self, job_id: str) -> None:
        """
        Request cancellation; acceptance is not proof of stopped work.


        :param job_id: Opaque submitted job identity.
        :return: None.
        """
        ...


class LibraryOperationContext[ReadT, MutationsT, JobsT](Protocol):
    """
    Capability composition chosen by the host. Use None for an unavailable service.
    Library reads and mutation calls are borrowed for this invocation only.
    """

    @property
    def invocation(self) -> InvocationContext:
        """
        Return common services.


        :return: Borrowed invocation context.
        """
        ...

    @property
    def library(self) -> ReadT:
        """
        Return the declared library read interface.


        :return: Borrowed read service.
        """
        ...

    @property
    def mutations(self) -> MutationsT:
        """
        Return the declared mutation capability.


        :return: Borrowed mutation service, or None.
        """
        ...

    @property
    def jobs(self) -> JobsT:
        """
        Return the declared job submission capability.


        :return: Borrowed submission service, or None.
        """
        ...


class LibraryOperation[RequestT, ContextT, ResultT](Protocol):
    """
    A headless operation usable by CLI, GUI or a job adapter.
    Request and result types are explicit; no UI object is part of the contract.
    """

    def run(self, request: RequestT, context: ContextT) -> ResultT:
        """
        Run captured intent through the supplied services.
        Return partial receipts where effects remain; do not translate cancellation into success.


        :param request: Typed operation request.
        :param context: Borrowed capability-specific context.
        :return: Typed detached outcome.
        """
        ...
