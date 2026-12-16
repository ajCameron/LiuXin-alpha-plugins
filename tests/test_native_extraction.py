"""Verify the extracted bases are usable without application imports or state."""

import pickle

import pytest

from LiuXin_alpha_plugins.api.application import PluginHostUnavailable
from LiuXin_alpha_plugins.api.jobs.backends import JobBackend, JobExecution, JobRequest
from LiuXin_alpha_plugins.application import PluginBase
from LiuXin_alpha_plugins.conversion import (
    InputFormatPluginBase,
    LegacyConversionOption,
)
from LiuXin_alpha_plugins.file_hooks import FileTypePluginBase
from LiuXin_alpha_plugins.profiles import IOProfilePluginBase


def test_detached_native_plugin_has_no_implicit_host():
    """Passive construction cannot discover a host or acquire runtime resources."""
    plugin = PluginBase(None)
    assert plugin.settings is None
    assert plugin.prefs.defaults == {}
    with pytest.raises(PluginHostUnavailable):
        plugin.operation()
    with pytest.raises(PluginHostUnavailable):
        plugin.load_resources(["payload"])


def test_native_defaults_and_profile_calculations_are_standalone():
    """Author helpers remain useful with no installed application."""
    assert FileTypePluginBase(None).run("book.epub") == "book.epub"
    assert InputFormatPluginBase(None).name == "Trivial Plugin"
    profile = IOProfilePluginBase(None)
    assert profile.width_pts == profile.width * 72 / profile.dpi
    assert profile.fnames["medium"] == 12
    assert len(profile.fkey) == 9


def test_legacy_options_keep_copy_and_comparison_behaviour():
    """Mutable recommendations remain distinct from passive SDK descriptions."""
    from LiuXin_alpha_plugins.api.conversion import ConversionOption

    option = LegacyConversionOption("font_size", "Font size")
    clone = option.clone()
    assert clone == option
    assert clone is not option
    assert option.long_switch == "font-size"
    assert not isinstance(option, ConversionOption)
    assert pickle.loads(pickle.dumps(option)) == option


def test_external_callable_backend_uses_sdk_records():
    """Backend authors need no application manager, worker or preferences module."""

    class Echo(JobBackend):
        name = "sdk-echo"

        def run(self, request, *, timeout, no_output, heartbeat, abort, log_path=None):
            return JobExecution(True, request.args, log_path=log_path)

    execution = Echo().run(
        JobRequest("example", "call", args=("雪",)),
        timeout=1,
        no_output=True,
        heartbeat=None,
        abort=None,
    )
    assert execution.ok
    assert execution.result == ("雪",)


def test_independent_cache_child_retains_snapshots_after_detach():
    """An installed author example keeps attachment ownership with its caller."""
    from liuxin_api_example.native_cache import SnapshotTable

    attachment = object()
    table = SnapshotTable(attachment, {1: {"id": 1, "title": "雪"}})
    assert table.catalog is attachment
    assert table.get_values_for("title") == ("雪",)
    snapshot = table.get_row_snapshot(1)
    snapshot["title"] = "changed"
    table.catalog = None
    assert table.get_row_snapshot(1)["title"] == "雪"
    with pytest.raises(RuntimeError, match="No database is attached"):
        table._require_attachment()
