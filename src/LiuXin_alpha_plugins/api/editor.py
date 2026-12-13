"""
Experimental editor contracts; no host execution or registration.
"""

from __future__ import annotations

__stability__ = "experimental"

from collections.abc import Sequence
from contextlib import AbstractContextManager
from typing import Protocol

from LiuXin_alpha_plugins.api.execution import InvocationContext


class DocumentEdits(Protocol):
    """
    A host-owned transaction for one undoable edit group.
    Leaving its context without commit aborts. Committed edits remain undoable.
    """

    def write(self, name: str, content: bytes) -> None:
        """
        Stage complete content for a named document resource.


        :param name: Normalized document-relative resource name.
        :param content: Detached replacement bytes.
        :return: None.
        """
        ...

    def delete(self, name: str) -> None:
        """
        Stage removal; reject missing resources with LookupError.


        :param name: Normalized document-relative resource name.
        :return: None.
        """
        ...

    def commit(self) -> None:
        """
        Commit the group atomically in the document model and create one undo record.
        This does not save the document to disk.


        :return: None.
        """
        ...

    def abort(self) -> None:
        """
        Discard staged changes idempotently; committed groups cannot be aborted.


        :return: None.
        """
        ...


class DocumentSession(Protocol):
    """
    Borrowed editor document. The host owns parsing, validation, UI and disk persistence.
    """

    def resources(self) -> Sequence[str]:
        """
        List normalized document-relative resource names.


        :return: Detached names.
        """
        ...

    def read(self, name: str) -> bytes:
        """
        Read content or raise LookupError.


        :param name: Normalized document-relative resource name.
        :return: Detached bytes.
        """
        ...

    def edit(self, label: str) -> AbstractContextManager[DocumentEdits]:
        """
        Open a non-nested edit group. Reject concurrent groups.
        Context exit aborts unless commit succeeded, including on exceptions.


        :param label: Undo history label.
        :return: Owned group scope borrowing the document.
        """
        ...

    def undo(self) -> bool:
        """
        Undo the latest committed group when no edit is active.


        :return: True if a group was undone.
        """
        ...

    def redo(self) -> bool:
        """
        Redo an undone group when no edit is active.


        :return: True if a group was reapplied.
        """
        ...

    def request_save(self) -> None:
        """
        Ask the host to save; return is not proof of durable disk publication.


        :return: None.
        """
        ...


class EditorContext(Protocol):
    """
    Services borrowed for one tool invocation on the owning editor thread.
    """

    @property
    def invocation(self) -> InvocationContext:
        """
        Return execution services.


        :return: Borrowed invocation context.
        """
        ...

    @property
    def document(self) -> DocumentSession:
        """
        Return the current document session.


        :return: Borrowed document.
        """
        ...


class EditorTool(Protocol):
    """
    Executable companion to EditorToolDeclaration; not a working editor host.
    """

    def enabled(self, context: EditorContext) -> bool:
        """
        Inspect applicability without changing the document.


        :param context: Borrowed editor context.
        :return: Whether invocation is available.
        """
        ...

    def run(self, context: EditorContext) -> None:
        """
        Apply edits through explicit undo groups; leave saving to the host.


        :param context: Borrowed editor context.
        :return: None.
        """
        ...
