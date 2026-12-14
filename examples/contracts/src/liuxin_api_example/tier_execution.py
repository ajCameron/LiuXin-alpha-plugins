"""Offline invocation services and replacement-file processing for disposable data."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

from LiuXin_alpha_plugins.api.execution import (
    InvocationContext,
    OperationCancelled,
)
from LiuXin_alpha_plugins.api.file_hooks import FileProcessor, FileProcessResult
from LiuXin_alpha_plugins.api.jobs.models import JobProgressUpdate
from LiuXin_alpha_plugins.api.preferences import (
    PreferenceScope,
)
from LiuXin_alpha_plugins.preferences import PluginPreferencesClient


class SettingsTransport:
    """Minimal revision-aware preference fixture; not a persistence service."""

    def __init__(self) -> None:
        self.values: dict[str, Any] = {"label": "Example"}
        self.revision = 0
        self.closed = False

    def query(self, name: str, payload: dict[str, Any] | None = None) -> Any:
        """Return one detached fixture settings snapshot."""
        if self.closed:
            raise RuntimeError("retired")
        if name != "preferences.describe" or payload is None:
            raise ValueError(name)
        return {
            "target": {k: payload[k] for k in ("contribution", "instance", "profile")},
            "values": dict(self.values),
            "application": {},
            "revision": str(self.revision),
            "selection_revision": None,
            "schema_revision": "fixture-1",
            "application_revision": None,
            "durable_writes": True,
        }

    def command(
        self,
        name: str,
        payload: dict[str, Any] | None = None,
        *,
        command_id: str | None = None,
    ) -> Any:
        """Apply fixture updates only when their captured revision remains current."""
        if self.closed:
            raise RuntimeError("retired")
        if name != "preferences.update" or payload is None:
            raise ValueError(name)
        if payload["expected_revision"] != str(self.revision):
            raise ValueError("stale settings")
        self.values.update(payload["values"])
        self.revision += 1
        return {"revision": str(self.revision)}


class Context:
    """Test host context with cooperative cancellation and explicit retirement."""

    def __init__(self, workspace: Path) -> None:
        self._workspace = workspace
        self.cancelled = False
        self.active = True
        self.updates: list[JobProgressUpdate] = []
        self.transport = SettingsTransport()
        self._preferences = PluginPreferencesClient(
            self.transport, PreferenceScope("extension:tier-example", profile="default")
        )

    def _live(self) -> None:
        """Reject use after invocation retirement."""
        if not self.active:
            raise RuntimeError("retired invocation")

    @property
    def preferences(self) -> PluginPreferencesClient:
        """Borrow the fixture preference client."""
        self._live()
        return self._preferences

    @property
    def logger(self) -> logging.Logger:
        """Borrow a logger without changing logging configuration."""
        self._live()
        return logging.getLogger("liuxin.example.tiers")

    @property
    def workspace(self) -> Path:
        """Borrow the externally owned workspace."""
        self._live()
        return self._workspace

    def check_cancelled(self) -> None:
        """Reject retired contexts and acknowledge cooperative cancellation."""
        self._live()
        if self.cancelled:
            raise OperationCancelled()

    def report(self, update: JobProgressUpdate) -> None:
        """Record progress without declaring completion."""
        self._live()
        self.updates.append(update)

    def retire(self) -> None:
        """Retire services while leaving workspace cleanup with the caller."""
        self.active = False
        self.transport.closed = True


class UppercaseFile:
    """Create a replacement without rewriting the borrowed input."""

    def process(self, source: Path, context: InvocationContext) -> FileProcessResult:
        """Write a unique workspace replacement and keep it readable for the caller."""
        from tempfile import NamedTemporaryFile

        context.check_cancelled()
        content = source.read_text(encoding="utf-8").upper().encode("utf-8")
        context.check_cancelled()
        replacement: Path | None = None
        try:
            with NamedTemporaryFile(
                dir=context.workspace, suffix=".txt", delete=False
            ) as sink:
                replacement = Path(sink.name)
                sink.write(content)
        except BaseException:
            if replacement is not None:
                replacement.unlink(missing_ok=True)
            raise
        return FileProcessResult(replacement, True)


def execution_demo(root: Path) -> None:
    """Exercise context lifetime, preference capture and replacement ownership."""
    concrete = Context(root)
    context: InvocationContext = concrete
    original = root / "input.txt"
    original.write_text("Hello", encoding="utf-8")
    processor: FileProcessor = UppercaseFile()
    result = processor.process(original, context)
    assert result.replaced and result.path.read_text() == "HELLO"
    assert original.read_text() == "Hello"
    assert context.preferences.get("label") == "Example"
    concrete.retire()
    assert result.path.exists()
