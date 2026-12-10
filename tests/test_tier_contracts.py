"""Exercise independent tier implementations, resource ownership and retained effects."""

import sqlite3
from contextlib import closing
from dataclasses import replace
from io import BytesIO

import pytest
from liuxin_api_example.tier_conversion import Resolver, conversion_demo
from liuxin_api_example.tier_database_output import SQLiteSQL, Statements
from liuxin_api_example.tier_devices import Device
from liuxin_api_example.tier_execution import Context, UppercaseFile
from liuxin_api_example.tier_library import Jobs, MemoryLibrary, Rename
from liuxin_api_example.tier_sources import (
    Cache,
    Shop,
    ShopServices,
    Source,
    Sources,
    Transport,
)
from liuxin_api_example.tier_ui import (
    Actions,
    Document,
    EditorServices,
    SelectedTitles,
    Settings,
    UppercaseTool,
)

from LiuXin_alpha_plugins.api.application_ui import ActionDeclaration
from LiuXin_alpha_plugins.api.conversion import ConversionOption
from LiuXin_alpha_plugins.api.database.output import DBOutputOptions
from LiuXin_alpha_plugins.api.devices import (
    DeviceBookReference,
    DeviceDisconnected,
    DeviceIdentity,
    TransferRequest,
)
from LiuXin_alpha_plugins.api.execution import OperationCancelled
from LiuXin_alpha_plugins.api.library import RecordReference
from LiuXin_alpha_plugins.api.metadata_sources import SourceQuery
from LiuXin_alpha_plugins.api.shops import ShopOffer, ShopQuery


def test_retirement_rejects_context_and_retained_preference_writes(tmp_path):
    context = Context(tmp_path)
    preferences = context.preferences
    context.retire()
    assert preferences.get("label") == "Example"  # Detached reads remain valid.
    with pytest.raises(RuntimeError, match="retired"):
        preferences.set("label", "Too late")
    with pytest.raises(RuntimeError, match="retired"):
        context.check_cancelled()
    assert tmp_path.exists()


def test_file_replacements_preserve_input_and_do_not_collide(tmp_path):
    path = tmp_path / "input.txt"
    path.write_text("MiXeD")
    context = Context(tmp_path)
    first = UppercaseFile().process(path, context)
    second = UppercaseFile().process(path, context)
    assert first.path != second.path != path
    assert first.path.read_bytes() == b"MIXED" and path.read_bytes() == b"MiXeD"
    context.cancelled = True
    before = set(tmp_path.iterdir())
    with pytest.raises(OperationCancelled):
        UppercaseFile().process(path, context)
    assert set(tmp_path.iterdir()) == before


@pytest.mark.parametrize(
    "payload",
    [b"broken json", b"[{}]", b'[{"rank":"nan","title":"bad"}]', b"x" * 65537],
)
def test_source_failures_close_responses(tmp_path, payload):
    transport = Transport(payload)
    services = Sources(Context(tmp_path), transport, Cache())
    with pytest.raises((ValueError, KeyError)):
        Source().identify(SourceQuery(None, (), {}), services)
    assert transport.streams and all(stream.closed for stream in transport.streams)
    assert services.cache.get("last-response") is None


def test_source_cancel_prevents_transport_and_rank_ties_preserve_order(tmp_path):
    context = Context(tmp_path)
    transport = Transport(b'[{"title":"One","rank":1},{"title":"Two","rank":1}]')
    services = Sources(context, transport, Cache())
    matches = Source().identify(SourceQuery(None, (), {}), services)
    assert [match.metadata for match in matches] == ["One", "Two"]
    context.cancelled = True
    count = len(transport.streams)
    with pytest.raises(OperationCancelled):
        Source().identify(SourceQuery(None, (), {}), services)
    assert len(transport.streams) == count


def test_cache_expiry_and_invalid_lifetimes():
    cache = Cache()
    cache.put("key", b"value", ttl=2)
    cache.now = 1
    assert cache.get("key") == b"value"
    cache.now = 2
    assert cache.get("key") is None
    for ttl in (0, -1, float("inf"), float("nan")):
        with pytest.raises(ValueError):
            cache.put("key", b"value", ttl=ttl)


def test_conversion_resolves_precedence_and_rejects_ambiguity(tmp_path):
    resolver = Resolver()
    choices = (
        ConversionOption("mode", "mode", "wrong", 1),
        ConversionOption("mode", "mode", "copy", 3),
    )
    assert resolver.resolve_options(choices, {}) == {"mode": "copy"}
    assert resolver.resolve_options((choices[0],), {"mode": "copy"}) == {"mode": "copy"}
    with pytest.raises(ValueError, match="conflicting"):
        resolver.resolve_options((choices[0], replace(choices[1], level=1)), {})
    with pytest.raises(ValueError, match="unknown"):
        resolver.resolve_options((), {"mode": "copy"})
    with pytest.raises(LookupError):
        resolver.input_profile("nonexistent")
    conversion_demo(tmp_path)


def test_native_conversion_output_failure_preserves_source(tmp_path):
    from liuxin_api_example import CopyText

    from LiuXin_alpha_plugins.api.formats import ConversionReport, ProviderContext

    source = tmp_path / "source.txt"
    source.write_bytes(b"preserve")
    context = Context(tmp_path)
    native = ProviderContext(tmp_path, {}, context.logger, ConversionReport())
    with pytest.raises(OSError):
        CopyText().convert(
            source, "txt", tmp_path / "missing" / "out.txt", "txt", native
        )
    assert source.read_bytes() == b"preserve"


def test_library_identity_replay_and_borrowed_stream_cleanup(tmp_path):
    context = Context(tmp_path)
    library = MemoryLibrary(context)
    reference = RecordReference("fixture-library", "work", "1")
    command = Rename(reference, "Changed")
    first = library.apply(command, request_id="one")
    assert library.apply(command, request_id="one") == first
    with pytest.raises(ValueError, match="conflicting"):
        library.apply(Rename(reference, "Other"), request_id="one")
    for foreign in (
        replace(reference, library_id="foreign"),
        replace(reference, kind="item"),
    ):
        with pytest.raises(ValueError, match="foreign"):
            library.apply(Rename(foreign, "Wrong"), request_id="new")
    assert library.metadata(reference) == "Changed"
    with pytest.raises(RuntimeError):
        with library.open_format(reference, "TXT") as stream:
            assert stream.read() == b"Changed"
            raise RuntimeError("consumer failed")
    assert stream.closed
    with pytest.raises(LookupError):
        with library.open_cover(reference):
            pass
    context.retire()
    with pytest.raises(RuntimeError, match="retired"):
        library.query("")


def test_jobs_report_pending_cancel_and_terminal_results(tmp_path):
    jobs = Jobs(Context(tmp_path))
    cancelled = jobs.submit("cancel me")
    assert jobs.status(cancelled) == "pending" and jobs.result(cancelled) is None
    jobs.cancel(cancelled)
    receipt = jobs.result(cancelled)
    assert receipt is not None and receipt.status == "cancelled"
    with pytest.raises(ValueError, match="terminal"):
        jobs.complete(cancelled, "must not succeed")
    complete = jobs.submit("complete me")
    jobs.complete(complete, "done")
    jobs.cancel(complete)
    assert jobs.status(complete) == "completed"
    with pytest.raises(LookupError):
        jobs.result("missing")


def test_action_selection_is_detached_and_disposal_removes_dispatch(tmp_path):
    services = Actions(Context(tmp_path), [], {})
    action = SelectedTitles()
    results = []
    action.registration = services.register(
        ActionDeclaration("action", "Action", None),
        lambda: results.append(action.invoke(services)),
        lambda: action.enabled(services),
    )
    registration = services.registrations["action"]
    registration.dispatch()
    assert results == []
    services.selected.append("One")
    registration.dispatch()
    services.selected.append("Two")
    assert results == [("One",)]
    action.dispose()
    action.dispose()
    with pytest.raises(RuntimeError, match="closed"):
        registration.dispatch()
    with pytest.raises(RuntimeError, match="disposed"):
        action.invoke(services)


def test_preferences_validate_cancel_apply_and_stale_failure(tmp_path):
    context = Context(tmp_path)
    settings = Settings(context.preferences)
    assert settings.validate("")
    with pytest.raises(ValueError):
        settings.apply("")
    settings.pending = "discarded"
    settings.cancel()
    assert context.preferences.get("label") == "Example"
    settings.apply("Saved")
    settings.cancel()
    assert context.preferences.get("label") == "Saved"
    context.transport.revision += 1
    with pytest.raises(ValueError, match="stale"):
        settings.apply("Lost update")
    assert context.transport.values["label"] == "Saved"


def test_editor_abort_undo_redo_and_stale_handles():
    document = Document()
    with pytest.raises(RuntimeError, match="failure"):
        with document.edit("failed group") as group:
            group.write("text/chapter.xhtml", b"bad")
            raise RuntimeError("failure")
    assert document.read("text/chapter.xhtml") == b"hello"
    with pytest.raises(RuntimeError, match="finished"):
        group.write("text/chapter.xhtml", b"late")
    with document.edit("committed") as committed:
        committed.write("text/chapter.xhtml", b"good")
        committed.commit()
    assert document.undo() and document.read("text/chapter.xhtml") == b"hello"
    assert document.redo() and document.read("text/chapter.xhtml") == b"good"
    with pytest.raises(RuntimeError, match="committed"):
        committed.abort()
    assert not document.save_requested
    document.request_save()
    assert document.save_requested


@pytest.mark.parametrize(
    "name", ["../outside", "/absolute", "x/../y", "x\\y", "", "x//y"]
)
def test_editor_rejects_escaping_names_and_nested_groups(name):
    document = Document()
    with document.edit("group") as group:
        with pytest.raises(ValueError):
            group.write(name, b"bad")
        with pytest.raises(ValueError):
            with document.edit("nested"):
                pass
        with pytest.raises(RuntimeError):
            document.undo()
    assert document.resources() == ("text/chapter.xhtml",)


def test_editor_cancellation_aborts_staged_changes(tmp_path):
    class CancelDuringEdit(Context):
        """Request cancellation after the first resource has been staged."""

        def __init__(self, root):
            super().__init__(root)
            self.checks = 0

        def check_cancelled(self):
            self.checks += 1
            if self.checks == 3:
                self.cancelled = True
            super().check_cancelled()

    document = Document()
    with pytest.raises(OperationCancelled):
        UppercaseTool().run(EditorServices(CancelDuringEdit(tmp_path), document))
    assert document.read("text/chapter.xhtml") == b"hello" and not document.history


def test_shop_bounds_and_foreign_offer_rejection(tmp_path):
    services = ShopServices(Sources(Context(tmp_path), Transport(), Cache()), [])
    shop = Shop()
    assert len(shop.search(ShopQuery("example", 1), services)) == 1
    assert shop.search(ShopQuery("absent", 1), services) == ()
    with pytest.raises(ValueError):
        shop.search(ShopQuery("example", 0), services)
    with pytest.raises(ValueError, match="foreign"):
        shop.open(
            ShopOffer(
                "foreign", "id", "Title", "https://example.invalid/offer/id", None, ()
            ),
            services,
        )
    assert services.opened == []


def test_device_disconnect_returns_partial_effects_and_borrows_input(tmp_path):
    device = Device()
    device.disconnect_after = 4
    stream = BytesIO(b"abcdefgh")
    result = device.upload(
        TransferRequest("book.txt", "TXT", 8), stream, Context(tmp_path)
    )
    assert result.status == "failed" and result.bytes_transferred == 4
    assert result.book is not None and device.contents[result.book.book_id] == b"abcd"
    assert not stream.closed
    with pytest.raises(DeviceDisconnected):
        device.books()
    device.close()
    device.close()


def test_device_cancel_preserves_receipt_and_foreign_delete_has_no_effects(tmp_path):
    context = Context(tmp_path)

    class CancelOnRead(BytesIO):
        """Signal cancellation after one chunk is handed to the device."""

        def read(self, size=-1):
            result = super().read(size)
            context.cancelled = True
            return result

    device = Device()
    stream = CancelOnRead(b"abcdefgh")
    result = device.upload(TransferRequest("book.txt", "TXT", 8), stream, context)
    assert (
        result.status == "cancelled"
        and result.bytes_transferred == 4
        and not stream.closed
    )
    context.cancelled = False
    assert result.book is not None
    foreign = DeviceBookReference(DeviceIdentity("other", "one", "Other"), "1")
    with pytest.raises(ValueError, match="foreign"):
        device.delete((result.book, foreign), context)
    assert result.book.book_id in device.contents


def test_device_validation_precedes_writes_and_zero_byte_transfer(tmp_path):
    device = Device()
    context = Context(tmp_path)
    for request in (
        TransferRequest("../bad", "TXT", 1),
        TransferRequest("bad", "PDF", 1),
        TransferRequest("bad", "TXT", -1),
    ):
        with pytest.raises(ValueError):
            device.upload(request, BytesIO(b"x"), context)
    assert not device.contents
    result = device.upload(TransferRequest("empty", "TXT", 0), BytesIO(), context)
    assert result.status == "completed" and result.bytes_transferred == 0


def test_dump_short_writes_restore_unicode_null_and_binary(tmp_path):
    class ShortSink(BytesIO):
        """Accept at most three bytes per write."""

        def write(self, data):
            return super().write(data[:3])

    source = Statements(
        (
            "CREATE TABLE t(value, blob);",
            "INSERT INTO t VALUES ('café' || char(0), X'00FF');",
        )
    )
    sink = ShortSink()
    result = SQLiteSQL().export(
        source, sink, DBOutputOptions("sqlite-sql"), Context(tmp_path)
    )
    assert result.bytes_written == len(sink.getvalue())
    assert source.iterator_closed and not source.session_closed and not sink.closed
    with closing(sqlite3.connect(":memory:")) as restored:
        restored.executescript(sink.getvalue().decode())
        assert restored.execute("SELECT * FROM t").fetchone() == (
            "café\x00",
            b"\x00\xff",
        )


@pytest.mark.parametrize("failure", ["raise", "zero", "none"])
def test_dump_sink_failures_close_iterator_and_preserve_borrowed_resources(
    tmp_path, failure
):
    class BrokenSink(BytesIO):
        """Simulate disk failure and invalid write progress."""

        def write(self, data):
            if failure == "raise":
                raise OSError("disk full")
            return 0 if failure == "zero" else None

    source = Statements(("SELECT 1;", "SELECT 2;"))
    sink = BrokenSink()
    with pytest.raises(OSError):
        SQLiteSQL().export(
            source, sink, DBOutputOptions("sqlite-sql"), Context(tmp_path)
        )
    assert source.iterator_closed and not source.session_closed and not sink.closed


def test_dump_cancel_between_writes_closes_iterator(tmp_path):
    context = Context(tmp_path)

    class CancellingSink(BytesIO):
        """Cancel after accepting the first statement."""

        def write(self, data):
            context.cancelled = True
            return super().write(data)

    source = Statements(("SELECT 1;", "SELECT 2;"))
    sink = CancellingSink()
    with pytest.raises(OperationCancelled):
        SQLiteSQL().export(source, sink, DBOutputOptions("sqlite-sql"), context)
    assert sink.getvalue() == b"SELECT 1;\n" and source.iterator_closed
    assert not sink.closed and not source.session_closed


def test_dump_source_failure_and_unsupported_format(tmp_path):
    class BrokenStatements(Statements):
        """Fail after the first complete statement."""

        def sql_statements(self):
            try:
                yield "SELECT 1;"
                raise OSError("source failed")
            finally:
                self.iterator_closed = True

    source = BrokenStatements(())
    sink = BytesIO()
    with pytest.raises(OSError, match="source failed"):
        SQLiteSQL().export(
            source, sink, DBOutputOptions("sqlite-sql"), Context(tmp_path)
        )
    assert source.iterator_closed and sink.getvalue() == b"SELECT 1;\n"
    for backend, format_id in (("postgres", "sqlite-sql"), ("sqlite", "sqlite-backup")):
        unsupported = Statements(("SELECT 1;",))
        unsupported.backend = backend
        untouched = BytesIO(b"preserve")
        with pytest.raises(ValueError):
            SQLiteSQL().export(
                unsupported, untouched, DBOutputOptions(format_id), Context(tmp_path)
            )
        assert untouched.getvalue() == b"preserve" and not unsupported.opened
