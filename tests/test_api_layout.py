"""Verify canonical domain imports and the absence of the removed staging package."""

import importlib
import importlib.util
import json
from importlib.resources import files
from pathlib import Path

from LiuXin_alpha_plugins.api import CONTRACT_REVISION


def test_all_relocated_modules_are_canonical_and_old_package_is_absent():
    """Resolve every documented destination without reviving old module aliases."""
    inventory = json.loads(
        files("LiuXin_alpha_plugins.api").joinpath("coverage.json").read_text()
    )
    assert CONTRACT_REVISION == inventory["contract_revision"] == 3
    assert len(inventory["previous_modules"]) == 17
    assert importlib.util.find_spec("LiuXin_alpha_plugins.api.drafts") is None
    assert not files("LiuXin_alpha_plugins.api").joinpath("drafts").is_dir()
    for previous, canonical in inventory["previous_modules"].items():
        assert previous.startswith("LiuXin_alpha_plugins.api.drafts.")
        module = importlib.import_module(canonical)
        assert module.__name__ == canonical
    for row in inventory["families"]:
        assert row["sdk_status"] == "experimental"
        assert row["integration_requirements"]
        for contract in row["contracts"]:
            assert ".drafts." not in contract
            module, name = contract.rsplit(".", 1)
            assert getattr(importlib.import_module(module), name) is not None


def test_overlapping_native_and_inherited_names_remain_distinct():
    """Namespace relocation must not merge native and inherited authoring contracts."""
    from LiuXin_alpha_plugins.api.conversion import InputConversion
    from LiuXin_alpha_plugins.api.database.output import DBOutputPlugin
    from LiuXin_alpha_plugins.api.file_hooks import MetadataReader as HookReader
    from LiuXin_alpha_plugins.api.formats import MetadataReader as FormatReader
    from LiuXin_alpha_plugins.api.formats.conversion import OEBImporter
    from LiuXin_alpha_plugins.api.legacy import FolderStoreBridge

    assert HookReader is not FormatReader
    assert InputConversion is not OEBImporter
    assert DBOutputPlugin.__module__ == "LiuXin_alpha_plugins.api.database.output"
    assert FolderStoreBridge.__module__ == "LiuXin_alpha_plugins.api.legacy"


def test_source_package_contains_no_staging_definitions():
    """Protect package discovery independently of imports from an installed environment."""
    root = Path(__file__).resolve().parents[1]
    assert not (root / "src/LiuXin_alpha_plugins/api/drafts").exists()
    assert (root / "src/LiuXin_alpha_plugins/api/coverage.json").is_file()
