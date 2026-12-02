"""Task #54 receiver CPython native inventory: source-provenance and fail-closed fixtures.

These tests do not run target interpreter or claim release/build authority.
"""
import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil

import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    "receiver_native", ROOT / "tools/inspect_receiver_python312_native.py")
survey = importlib.util.module_from_spec(spec)
spec.loader.exec_module(survey)


@pytest.fixture
def rootfs(tmp_path):
    stage = tmp_path / "staged-root"
    lib = stage / "usr/lib/python3.12"
    for sub in ("encodings", "importlib", "lib-dynload"):
        (lib / sub).mkdir(parents=True)
    for sub in ("encodings", "importlib"):
        (lib / sub / "__init__.py").write_text("# synthetic stdlib\n")
    (stage / "usr/bin").mkdir(parents=True)
    shutil.copy2("/bin/true", stage / "usr/bin/python3.12")
    return stage


def test_pinned_python_and_independent_native_predecessor_sources():
    selected = survey.stage_inputs()
    assert selected["python-resident312"]["sources"] == [{
        "url": "https://www.python.org/ftp/python/3.12.16/Python-3.12.16.tar.xz",
        "sha256": "b5796915dc45ff745cfb4e990a7e7c93d6f546328a102ce31448d69ebc37575c",
        "destination": "upstream", "archive": True}]
    assert set(selected) == {"python-resident312", "glibc", "openssl",
                             "sqlite", "libffi", "expat", "gdbm"}
    assert all(len(x["recipe_sha256"]) == 64 for x in selected.values())


def test_static_elf_inspection_never_promotes_false_python(rootfs):
    report = survey.measure(rootfs, "/usr/bin/x86_64-linux-gnu-readelf")
    assert report["schema"] == survey.SCHEMA
    assert report["status"] == "MEASURED_UNAUTHENTICATED_NATIVE_HOLD"
    assert report["installation_authorized"] is False
    assert report["native_closure_verified"] is False
    assert report["accepted_compiler_generation"] is None
    assert report["wheel_native_extensions"] is None
    assert report["elf"]["usr/bin/python3.12"]["elf_machine"]
    assert report["missing_required"]
    assert report["unresolved_elf"]
    assert report["source_pins"]["python-resident312"]["sources"][0][
        "sha256"] == "b5796915dc45ff745cfb4e990a7e7c93d6f546328a102ce31448d69ebc37575c"
    assert len(report["inventory_sha256"]) == 64


def test_symlink_startup_hook_and_bytecode_are_reported_not_dropped(rootfs):
    lib = rootfs / "usr/lib/python3.12"
    (rootfs / "usr/bin/python3").symlink_to("python3.12")
    (lib / "sitecustomize.py").write_text("raise RuntimeError('not allowed')\n")
    (lib / "encodings/__pycache__").mkdir()
    (lib / "encodings/__pycache__/__init__.cpython-312.pyc").write_bytes(b"p")
    report = survey.measure(rootfs, "/usr/bin/x86_64-linux-gnu-readelf")
    assert report["symlinks_observed"]["usr/bin/python3"]["target"] == "python3.12"
    assert any("startup hook" in x for x in report["unreviewed_runtime"])
    assert any("bytecode" in x for x in report["unreviewed_runtime"])
    assert not report["installation_authorized"]


def test_reject_missing_original_pin_and_wrong_selected_python(tmp_path):
    roots = tmp_path / "project/package/python-resident312/stages/final"
    roots.mkdir(parents=True)
    wrong = [{
        "url": "https://www.python.org/ftp/python/3.12.16/Python-3.12.16.tar.xz",
        "sha256": "f" * 64,
        "destination": "upstream", "archive": True}]
    (roots / "sources.py").write_text(repr(wrong))
    for name in survey.UPSTREAMS:
        if name == "python-resident312":
            continue
        path = tmp_path / "project/package" / name / "stages/final/sources.py"
        path.parent.mkdir(parents=True)
        path.write_text(repr([{
            "url": "https://invalid.test/" + name, "sha256": "a" * 64,
            "destination": "upstream", "archive": True}]))
    with pytest.raises(survey.Hold, match="source differs"):
        survey.stage_inputs(tmp_path)


def test_nested_mount_hardlink_and_named_pipe_refused(rootfs):
    original = rootfs / "usr/lib/python3.12/importlib/__init__.py"
    (rootfs / "usr/lib/python3.12/importlib/duplicate.py").hardlink_to(original)
    with pytest.raises(survey.Hold, match="hard-linked"):
        survey.inventory(rootfs)
    (rootfs / "usr/lib/python3.12/importlib/duplicate.py").unlink()
    fifo = rootfs / "usr/lib/python3.12/importlib/foreign"
    os.mkfifo(fifo)
    with pytest.raises(survey.Hold, match="unsupported runtime inode"):
        survey.inventory(rootfs)


def test_file_digest_and_inventory_modify_when_runtime_bytes_change(rootfs):
    first = survey.inventory(rootfs)
    target = rootfs / "usr/lib/python3.12/encodings/__init__.py"
    target.write_bytes(target.read_bytes() + b"changed")
    second = survey.inventory(rootfs)
    name = "usr/lib/python3.12/encodings/__init__.py"
    assert first[name]["sha256"] != second[name]["sha256"]


def test_elf_runpath_and_unresolved_library_are_reported(rootfs, monkeypatch):
    original = survey.inspect_elf

    def instrument(path, readelf):
        result = original(path, readelf)
        result["search_paths"].append("$ORIGIN/../../host")
        result["needed"].append("libunverified.so.123")
        return result

    monkeypatch.setattr(survey, "inspect_elf", instrument)
    output = survey.measure(rootfs, "/usr/bin/x86_64-linux-gnu-readelf")
    assert any("RPATH/RUNPATH" in x for x in output["unreviewed_runtime"])
    assert any("libunverified.so.123" in x for x in output["unresolved_elf"])
