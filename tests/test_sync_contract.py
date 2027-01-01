"""``tools/sync_contract.py`` vendors the contract and records only what is known about its source."""

from __future__ import annotations

import hashlib
import importlib.util
import json

import pytest
from conftest import ROOT, load_json


@pytest.fixture
def sync(tmp_path, monkeypatch):
    """The tool, writing into a temporary folder instead of ``contracts/``."""
    spec = importlib.util.spec_from_file_location("sync_contract", ROOT / "tools" / "sync_contract.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    monkeypatch.setattr(module, "CONTRACTS", tmp_path / "vendored")
    return module


def _sdk(folder, source: dict):
    """A minimal scrawl-sdk checkout whose contract manifest has SOURCE."""
    data = b"[]\n"
    contracts = folder / "sdk" / "contracts"
    contracts.mkdir(parents=True)
    (contracts / "mcp_tools.json").write_bytes(data)
    (contracts / "MANIFEST.json").write_text(json.dumps({
        "digest": "sha256:0", "source": source,
        "files": {"mcp_tools.json": {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}}}))
    return folder / "sdk"


@pytest.mark.parametrize(("source", "expected"), [
    ({"backend_version": "unknown"}, None), ({}, None), ({"backend_version": "9.9.9"}, "9.9.9")])
def test_a_backend_version_is_recorded_only_when_known(sync, tmp_path, source, expected) -> None:
    assert sync.main([str(_sdk(tmp_path, source))]) == 0
    assert load_json(tmp_path / "vendored" / "MANIFEST.json")["source"].get("backend_version") == expected


def test_the_manifest_holds_no_placeholder() -> None:
    source = load_json(ROOT / "contracts" / "MANIFEST.json")["source"]
    assert source and all(value and value != "unknown" for value in source.values())
