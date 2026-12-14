"""Action, preference and editor hosts simulated with ordinary Python objects."""

from __future__ import annotations

from collections.abc import Callable, Iterator, Sequence
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

from LiuXin_alpha_plugins.api.application_ui import (
    ActionContext,
    ActionDeclaration,
    ActionRegistration,
    ExecutableAction,
    PreferencesSession,
)
from LiuXin_alpha_plugins.api.editor import (
    DocumentEdits,
    DocumentSession,
    EditorContext,
    EditorTool,
)
from LiuXin_alpha_plugins.api.execution import InvocationContext
from LiuXin_alpha_plugins.api.preferences import PluginPreferencesClientAPI
from liuxin_api_example.tier_execution import Context


class Registration:
    """Removable synchronous fixture registration; no event loop is provided."""

    def __init__(self, invoke: Callable[[], None], enabled: Callable[[], bool]) -> None:
        self.invoke = invoke
        self.enabled = enabled
        self.closed = False

    def dispatch(self) -> None:
        """Invoke only a live and enabled registration."""
        if self.closed:
            raise RuntimeError("closed registration")
        if self.enabled():
            self.invoke()

    def close(self) -> None:
        """Release both retained callbacks idempotently."""
        self.closed = True
        self.invoke = lambda: None
        self.enabled = lambda: False


@dataclass
class Actions:
    """Capture selections and register callbacks without Qt."""

    invocation: InvocationContext
    selected: list[str]
    registrations: dict[str, Registration]

    def selection(self) -> Sequence[str]:
        """Return a detached selection snapshot."""
        self.invocation.check_cancelled()
        return tuple(self.selected)

    def register(
        self,
        declaration: ActionDeclaration,
        invoke: Callable[[], None],
        enabled: Callable[[], bool],
    ) -> ActionRegistration:
        """Install one unique fixture action without invoking it."""
        self.invocation.check_cancelled()
        previous = self.registrations.get(declaration.id)
        if previous is not None and not previous.closed:
            raise ValueError("duplicate action")
        registration = Registration(invoke, enabled)
        self.registrations[declaration.id] = registration
        return registration


class SelectedTitles:
    """Return selected values through an executable action contract."""

    def __init__(self) -> None:
        self.disposed = False
        self.registration: ActionRegistration | None = None

    def enabled(self, context: ActionContext[str]) -> bool:
        """Inspect availability without modifying selection."""
        return not self.disposed and bool(context.selection())

    def invoke(self, context: ActionContext[str]) -> tuple[str, ...]:
        """Capture the selection for this invocation."""
        if self.disposed:
            raise RuntimeError("disposed action")
        context.invocation.check_cancelled()
        return tuple(context.selection())

    def dispose(self) -> None:
        """Close the owned registration and reject subsequent invocations."""
        if self.registration is not None:
            self.registration.close()
        self.disposed = True


class Settings:
    """Demonstrate validation, scoped persistence and explicit snapshot refresh."""

    def __init__(self, client: PluginPreferencesClientAPI) -> None:
        self.client = client
        self.pending: str | None = None

    def validate(self, values: str) -> Sequence[str]:
        """Validate without writing settings."""
        return () if values.strip() else ("Label must not be blank",)

    def apply(self, values: str) -> None:
        """Persist only valid values and adopt the new captured revision."""
        if self.validate(values):
            raise ValueError("blank label")
        self.client.set("label", values)
        self.client.refresh()
        self.pending = None

    def cancel(self) -> None:
        """Discard unapplied values without reverting a previous apply."""
        self.pending = None


class Edits:
    """Stage changes until an explicit commit produces one undo record."""

    def __init__(self, document: Document) -> None:
        self.document = document
        self.values = dict(document.values)
        self.finished = False
        self.committed = False

    def _active(self) -> None:
        """Reject stale edit handles."""
        if self.finished:
            raise RuntimeError("finished edit group")

    def write(self, name: str, content: bytes) -> None:
        """Stage one normalized resource."""
        self._active()
        self.document.check_name(name)
        self.values[name] = content

    def delete(self, name: str) -> None:
        """Stage removal of an existing resource."""
        self._active()
        self.document.check_name(name)
        if name not in self.values:
            raise LookupError(name)
        del self.values[name]

    def commit(self) -> None:
        """Publish the complete staged group to the in-memory document."""
        self._active()
        self.document.history.append(dict(self.document.values))
        self.document.future.clear()
        self.document.values = dict(self.values)
        self.finished = self.committed = True

    def abort(self) -> None:
        """Discard staged changes; never undo a committed group."""
        if self.committed:
            raise RuntimeError("already committed")
        self.finished = True


class Document:
    """In-memory editor document with atomic groups and undo/redo snapshots."""

    def __init__(self) -> None:
        self.values = {"text/chapter.xhtml": b"hello"}
        self.history: list[dict[str, bytes]] = []
        self.future: list[dict[str, bytes]] = []
        self.editing = False
        self.save_requested = False

    @staticmethod
    def check_name(name: str) -> None:
        """Require normalized relative POSIX resource names."""
        path = PurePosixPath(name)
        if (
            not name
            or path.is_absolute()
            or ".." in path.parts
            or "\\" in name
            or str(path) != name
            or name == "."
        ):
            raise ValueError("invalid resource name")

    def resources(self) -> Sequence[str]:
        """Return detached resource names."""
        return tuple(self.values)

    def read(self, name: str) -> bytes:
        """Return detached bytes from the committed document."""
        self.check_name(name)
        return self.values[name]

    @contextmanager
    def edit(self, label: str) -> Iterator[DocumentEdits]:
        """Abort unfinished groups on normal or exceptional context exit."""
        if self.editing or not label:
            raise ValueError("nested edit or blank label")
        self.editing = True
        group = Edits(self)
        try:
            yield group
        finally:
            if not group.finished:
                group.abort()
            self.editing = False

    def undo(self) -> bool:
        """Restore the previous complete group."""
        if self.editing:
            raise RuntimeError("active edit")
        if not self.history:
            return False
        self.future.append(dict(self.values))
        self.values = self.history.pop()
        return True

    def redo(self) -> bool:
        """Reapply the most recently undone group."""
        if self.editing:
            raise RuntimeError("active edit")
        if not self.future:
            return False
        self.history.append(dict(self.values))
        self.values = self.future.pop()
        return True

    def request_save(self) -> None:
        """Record intent without pretending to save anything to disk."""
        self.save_requested = True


@dataclass
class EditorServices:
    """Compose a document with borrowed invocation services."""

    invocation: InvocationContext
    document: DocumentSession


class UppercaseTool:
    """Group all resource transformations into one undoable editor operation."""

    def enabled(self, context: EditorContext) -> bool:
        """Inspect whether the fixture document contains resources."""
        return bool(context.document.resources())

    def run(self, context: EditorContext) -> None:
        """Commit transformed resources without requesting a save."""
        context.invocation.check_cancelled()
        with context.document.edit("Uppercase") as edits:
            for name in context.document.resources():
                context.invocation.check_cancelled()
                edits.write(name, context.document.read(name).upper())
            context.invocation.check_cancelled()
            edits.commit()


def action_demo(root: Path) -> None:
    """Dispatch an action, dispose its registration and edit scoped preferences."""
    concrete = SelectedTitles()
    action: ExecutableAction[ActionContext[str], tuple[str, ...]] = concrete
    services = Actions(Context(root), ["First"], {})
    results: list[tuple[str, ...]] = []
    concrete.registration = services.register(
        ActionDeclaration("selection", "Selection", None),
        lambda: results.append(action.invoke(services)),
        lambda: action.enabled(services),
    )
    services.registrations["selection"].dispatch()
    assert results == [("First",)]
    action.dispose()
    assert services.registrations["selection"].closed
    preferences: PreferencesSession[str] = Settings(services.invocation.preferences)
    preferences.apply("Changed")
    preferences.cancel()
    assert services.invocation.preferences.get("label") == "Changed"


def editor_demo(root: Path) -> None:
    """Run an executable tool and exercise grouped undo/redo and implicit abort."""
    document = Document()
    services = EditorServices(Context(root), document)
    tool: EditorTool = UppercaseTool()
    assert tool.enabled(services)
    tool.run(services)
    assert document.read("text/chapter.xhtml") == b"HELLO"
    assert document.undo() and document.read("text/chapter.xhtml") == b"hello"
    assert document.redo() and document.read("text/chapter.xhtml") == b"HELLO"
    with document.edit("Uncommitted") as edits:
        edits.write("text/chapter.xhtml", b"discarded")
    assert document.read("text/chapter.xhtml") == b"HELLO"
    assert not document.save_requested
