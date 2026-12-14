"""SDK-only author examples. Importing declares objects without opening resources."""

import json
from argparse import Namespace
from collections.abc import Iterable, Iterator, Mapping
from contextlib import contextmanager
from pathlib import Path
from typing import Protocol

from LiuXin_alpha_plugins.api.cli import CliCommandContext
from LiuXin_alpha_plugins.api.database import DriverRegistration
from LiuXin_alpha_plugins.api.discovery import (
    DiscoveredUrlCallback,
    LogLineCallback,
    ObservedUrlCallback,
)
from LiuXin_alpha_plugins.api.formats import (
    CalibreFields,
    ProviderContext,
)
from LiuXin_alpha_plugins.api.jobs import (
    JobProgressUpdate,
    JobRunContext,
)
from LiuXin_alpha_plugins.api.maintenance import (
    MaintenanceEvent,
    MaintenancePluginContext,
    MaintenancePluginResult,
)
from LiuXin_alpha_plugins.api.providers import (
    ProviderAPI,
    ProviderDescription,
    ProviderPlugin,
)
from LiuXin_alpha_plugins.api.terminal import (
    TerminalCommandAPI,
)
from LiuXin_alpha_plugins.databases import DatabaseDriverBase
from LiuXin_alpha_plugins.discovery import DiscoverySourceBase
from LiuXin_alpha_plugins.formats import CalibreMetadataReaderBase, ConverterBase
from LiuXin_alpha_plugins.jobs import JobHandlerBase
from LiuXin_alpha_plugins.maintenance import MaintenancePluginBase
from LiuXin_alpha_plugins.providers.base import BaseProvider
from LiuXin_alpha_plugins.terminal import TerminalLifecyclePluginBase


class ExampleProvider(BaseProvider):
    def __init__(self, provider_id: str) -> None:
        self.provider_id = provider_id

    @property
    def description(self) -> ProviderDescription:
        return ProviderDescription(self.provider_id, "example", "SDK example")


@contextmanager
def provider_factory(
    provider_id: str, options: Mapping[str, object]
) -> Iterator[ProviderAPI]:
    yield ExampleProvider(provider_id)


PROVIDER = ProviderPlugin("api_example", provider_factory)


class DatabaseDriverTemplate(DatabaseDriverBase[object]):
    """
    Deliberately abstract backend template, not a complete SQL implementation.

    The host tests exercise real SQLite/PostgreSQL drivers against this same base.
    A complete driver must implement every inherited abstract operation.
    """


DATABASE = DriverRegistration("api_example", __name__, "DatabaseDriverTemplate")


class TextMetadata(CalibreMetadataReaderBase):
    provider_id = "example.text.metadata"
    version = "1"
    licence = "GPL-3.0-only"
    calibre_read_formats = frozenset({"txt"})

    def read_calibre_metadata(
        self, source: Path, source_format: str, context: ProviderContext
    ) -> CalibreFields:
        return CalibreFields(
            {"title": source.read_text(encoding="utf-8").splitlines()[0]}
        )


class CopyText(ConverterBase):
    provider_id = "example.text.copy"
    version = "1"
    licence = "GPL-3.0-only"
    conversions = frozenset({("txt", "txt")})

    def convert(
        self,
        source: Path,
        source_format: str,
        target: Path,
        target_format: str,
        context: ProviderContext,
    ) -> None:
        target.write_bytes(source.read_bytes())


class CountEvents(MaintenancePluginBase):
    name = "example-count-events"
    tables = ("works",)

    def handle_events(
        self, context: MaintenancePluginContext, events: Iterable[MaintenanceEvent]
    ) -> MaintenancePluginResult:
        return MaintenancePluginResult(handled=sum(1 for _ in events))


class EchoJob(JobHandlerBase):
    job_kind = "example.echo"

    def validate_payload(self, payload_json: str) -> None:
        if not isinstance(json.loads(payload_json), dict):
            raise ValueError("The payload must be an object")

    def run(
        self, *, payload_json: str, run_context: JobRunContext
    ) -> dict[str, object]:
        run_context.raise_if_cancel_requested()
        run_context.update_progress(
            JobProgressUpdate(progress_current=1, progress_total=1)
        )
        return {"echo": json.loads(payload_json)}


class TerminalHost(Protocol):
    def write(self, text: str) -> None: ...


class HelloCommand(TerminalCommandAPI[TerminalHost]):
    name = "example-hello"

    def execute(self, browser: TerminalHost, args: list[str]) -> bool:
        browser.write("Hello " + " ".join(args))
        return True


class HelloLifecycle(TerminalLifecyclePluginBase[TerminalHost]):
    name = "example-lifecycle"

    def on_startup(self, browser: TerminalHost) -> None:
        browser.write("Example started")

    def on_shutdown(self, browser: TerminalHost, *, reason: str) -> None:
        browser.write("Example stopped: " + reason)


class FixedDiscovery(DiscoverySourceBase):
    def startup(self) -> None:
        pass

    def discover_urls(
        self,
        *,
        force: bool = False,
        log_line_callback: LogLineCallback | None = None,
        discovered_url_callback: DiscoveredUrlCallback | None = None,
        observed_url_callback: ObservedUrlCallback | None = None,
    ) -> list[str]:
        if log_line_callback:
            log_line_callback("Returning the configured example URL")
        if discovered_url_callback:
            discovered_url_callback(self.url)
        if observed_url_callback:
            observed_url_callback({"url": self.url, "accepted": True})
        return [self.url]


def cli_command(args: Namespace, context: CliCommandContext) -> int:
    context.logger.info("Example contribution %s", context.contribution_id)
    return 0
