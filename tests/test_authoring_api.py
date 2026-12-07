"""Exercise external author implementations against the installed SDK contract."""

import inspect
import logging
from dataclasses import dataclass
from pathlib import Path
from uuid import uuid4

import pytest
from liuxin_api_example import (
    DATABASE,
    PROVIDER,
    CopyText,
    CountEvents,
    DatabaseDriverTemplate,
    EchoJob,
    FixedDiscovery,
    HelloCommand,
    HelloLifecycle,
    TextMetadata,
)
from liuxin_api_example.storage import MemoryDriver, MemoryStore

from LiuXin_alpha_plugins.api.database import DatabaseDriverAPI
from LiuXin_alpha_plugins.api.formats import ConversionReport, ProviderContext
from LiuXin_alpha_plugins.api.jobs import (
    JobCancelled,
    JobDeadlineExceeded,
    JobLeaseLost,
    JobProgressUpdate,
    JobRunContext,
)
from LiuXin_alpha_plugins.api.maintenance import MaintenancePluginContext, TickEvent
from LiuXin_alpha_plugins.api.storage import (
    StorageInvalidAddress,
    StorageUnavailable,
    StoreInvalidLocation,
    StoreReadOnly,
)
from LiuXin_alpha_plugins.api.storage.stores import StoreConfiguration


def test_external_driver_owns_addresses_and_lifetime():
    first = MemoryDriver({"book": b"hello"})
    second = MemoryDriver({"book": b"other"})
    address = first.parse_object_address("book")
    with pytest.raises(StorageUnavailable):
        first.stat(address)
    with first:
        with first.open_read(address, offset=1, length=2) as stream:
            assert stream.read() == b"el"
        with second, pytest.raises(StorageInvalidAddress):
            second.stat(address)
    assert not first.status().available


def test_external_store_is_separate_from_raw_address_space():
    config = StoreConfiguration(
        store_uuid=uuid4(),
        store_name="Example",
        store_kind="api_example",
        store_root_uri="example-memory://",
        read_only=True,
    )
    store = MemoryStore(config)
    store.startup()
    with store:
        location = store.location("book.txt")
        assert (
            location.store_ref != store.driver.object_address_checker.address_space_uuid
        )
        assert store.read_file(location) == b"An example book"
        with pytest.raises(StoreReadOnly):
            store.begin_write(location)
        other = MemoryStore(
            StoreConfiguration(
                store_uuid=uuid4(),
                store_name="Other",
                store_kind="api_example",
                store_root_uri="example-memory://",
                read_only=True,
            )
        )
        with pytest.raises(StoreInvalidLocation):
            other.stat(location)
    assert not store.status().available


def test_external_format_and_provider_examples(tmp_path: Path):
    source = tmp_path / "source.txt"
    source.write_text("Example title\nContent", encoding="utf-8")
    target = tmp_path / "result.txt"
    context = ProviderContext(
        tmp_path, {}, logging.getLogger(__name__), ConversionReport()
    )
    fields = TextMetadata().read_calibre_metadata(source, "txt", context)
    assert "Example title" in fields.to_document()
    CopyText().convert(source, "txt", target, "txt", context)
    assert target.read_bytes() == source.read_bytes()
    with PROVIDER.factory("example", {}) as provider:
        assert provider.description.provider_id == "example"


def test_database_template_does_not_claim_a_complete_backend():
    assert issubclass(DatabaseDriverTemplate, DatabaseDriverAPI)
    assert inspect.isabstract(DatabaseDriverTemplate)
    assert DATABASE.driver_attr == "DatabaseDriverTemplate"


def test_maintenance_and_discovery_callbacks():
    result = CountEvents().handle_events(
        MaintenancePluginContext(db=None), [TickEvent()]
    )
    assert result.handled == 1
    urls, logs, observed = [], [], []
    source = FixedDiscovery("https://example.test/book.epub")
    source.startup()
    assert (
        source.discover_urls(
            discovered_url_callback=urls.append,
            log_line_callback=logs.append,
            observed_url_callback=observed.append,
        )
        == urls
    )
    assert len(logs) == 1 and observed == [{"url": source.url, "accepted": True}]


def test_terminal_hooks_are_generic_and_host_owned():
    class Host:
        def __init__(self):
            self.messages = []

        def write(self, text):
            self.messages.append(text)

    host = Host()
    lifecycle = HelloLifecycle()
    lifecycle.on_startup(host)
    assert HelloCommand().execute(host, ["reader"]) is True
    lifecycle.on_shutdown(host, reason="test")
    assert host.messages == ["Example started", "Hello reader", "Example stopped: test"]


@dataclass
class Claim:
    cancel_requested: bool = False


class ReportingHost:
    ledger_uuid = "example-ledger"

    def __init__(self):
        self.claim = Claim()
        self.progress = []
        self.expired = False

    def check_claim(self, run, *, worker_id, lease_token):
        assert (run, worker_id, lease_token) == (2, "worker", "lease")
        if self.expired:
            raise JobLeaseLost("expired")
        return self.claim

    def update_progress(self, run, update, *, worker_id, lease_token):
        self.check_claim(run, worker_id=worker_id, lease_token=lease_token)
        self.progress.append(update)

    def heartbeat(self, run, *, worker_id, lease_token, **kwargs):
        self.check_claim(run, worker_id=worker_id, lease_token=lease_token)

    def append_log(self, run, *, worker_id, lease_token, **kwargs):
        self.check_claim(run, worker_id=worker_id, lease_token=lease_token)


def test_job_context_preserves_fenced_reporting_and_cancellation():
    host = ReportingHost()
    context = JobRunContext(host, 1, 2, "worker", 0, "lease")
    job = EchoJob()
    job.validate_payload('{"message":"hello"}')
    assert job.run(payload_json='{"message":"hello"}', run_context=context) == {
        "echo": {"message": "hello"}
    }
    assert host.progress == [JobProgressUpdate(progress_current=1, progress_total=1)]
    host.claim.cancel_requested = True
    with pytest.raises(JobCancelled):
        context.raise_if_cancel_requested()
    host.claim.cancel_requested = False
    context.deadline_monotonic = 0
    with pytest.raises(JobDeadlineExceeded):
        context.raise_if_cancel_requested()
    host.expired = True
    with pytest.raises(JobLeaseLost):
        context.heartbeat()
