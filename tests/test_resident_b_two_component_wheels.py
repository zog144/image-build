"""#44: real original source bytes in two separate wheel-owned RECORDs.

Synthetic installed-root tests prove the new shape is strict; the CI real-wheel
job independently builds and installs original wheels with pinned upstream
pyprojects, using installer script generation.
"""
import base64
import copy
import csv
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

import pytest

from tools import verify_resident_b_two_component_wheels as verify

ROOT = Path(__file__).resolve().parents[1]
BOX = ROOT / "companions/resident-b-selected-box"
DAEMON = ROOT / "companions/resident-b-selected-root"


def sources():
    if not BOX.is_dir() or not DAEMON.is_dir():
        if os.environ.get("REQUIRE_RESIDENT_AGGREGATE_SOURCES") == "1":
            pytest.fail("the selected Git trees must be checked out exactly")
        pytest.skip("selected original Git trees required for wheel regression")
    return {"box-control": BOX, "root-control": DAEMON}


def pins():
    return json.loads(verify.PIN.read_text())


def _hash(raw):
    return "sha256=" + base64.urlsafe_b64encode(hashlib.sha256(raw).digest()).decode().rstrip("=")


def stage(tmp_path):
    originals = sources()
    selection = verify._valid_selection(pins())
    root = tmp_path / "unpublished-two-original-controller-wheel-root"
    prefix = root / selection["runtime"]["install_prefix"]
    for name, component in selection["wheels"].items():
        selected = selection["controllers"][name]
        contents = {}
        for key, pin in selected["files"].items():
            source = originals[name] / selected["source_prefix"] / key.split("/", 2)[-1]
            data = source.read_bytes()
            assert verify.historical._git_blob(data) == pin["git_blob"]
            contents[key] = (data, int(pin["mode"][-3:], 8))
        dist = component["dist_info"]
        base = [
            "Metadata-Version: 2.3",
            "Name: " + name,
            "Version: 0.1.0",
            "Requires-Python: >=3.11",
            *["Requires-Dist: " + requirement for requirement in component["requires_dist"]],
            "Provides-Extra: test",
            "Requires-Dist: pytest>=8; extra == \"test\"",
            "",
        ]
        contents[dist + "/METADATA"] = ("\n".join(base).encode(), 0o644)
        contents[dist + "/WHEEL"] = (
            b"Wheel-Version: 1.0\nGenerator: selected-original-build\n"
            b"Root-Is-Purelib: true\nTag: py3-none-any\n", 0o644)
        contents[dist + "/entry_points.txt"] = (
            ("[console_scripts]\n" + name + " = " + component["entrypoint"] + "\n").encode(), 0o644)
        contents[dist + "/top_level.txt"] = (b"zog\n", 0o644)
        for leaf in component["original_rights_sha256"]:
            source = originals[name] / ("box-control/" if name == "box-control" else "") / leaf
            data = source.read_bytes()
            assert hashlib.sha256(data).hexdigest() == component["original_rights_sha256"][leaf]
            contents[dist + "/licenses/" + leaf] = (data, 0o644)
        contents["../../../bin/" + name] = (verify._launcher(component["entrypoint"]), 0o755)
        rows = []
        for key, (data, mode) in sorted(contents.items()):
            path = root / ("usr/bin/" + name if key.startswith("../../../bin/") else
                           selection["runtime"]["install_prefix"] + "/" + key)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
            path.chmod(mode)
            rows.append((key, _hash(data), str(len(data))))
        rows.append((dist + "/RECORD", "", ""))
        buffer = io.StringIO()
        csv.writer(buffer, lineterminator="\n").writerows(rows)
        record = prefix / dist / "RECORD"
        record.write_text(buffer.getvalue())
    return root, selection


def rehash(root, name, key):
    prefix = root / verify.PREFIX
    record = prefix / verify.COMPONENTS[name]["dist_info"] / "RECORD"
    rows = list(csv.reader(io.StringIO(record.read_text())))
    path = root / ("usr/bin/" + name if key.startswith("../../../bin/") else verify.PREFIX + "/" + key)
    payload = path.read_bytes()
    for row in rows:
        if row[0] == key:
            row[1:] = [_hash(payload), str(len(payload))]
            break
    else:
        raise AssertionError("RECORD row missing in test")
    output = io.StringIO()
    csv.writer(output, lineterminator="\n").writerows(rows)
    record.write_text(output.getvalue())


def test_source_choice_is_two_wheels_and_not_prior_aggregate():
    selection = verify._valid_selection(pins())
    assert set(selection["wheels"]) == {"box-control", "root-control"}
    assert len(selection["controllers"]["box-control"]["files"]) == 52
    assert len(selection["controllers"]["root-control"]["files"]) == 26
    assert all(selection["wheels"][c]["wheel_sha256"] is None for c in selection["wheels"])
    assert selection["native"]["installed_accepted"] is False
    assert selection["dependencies"]["native_dependency_installed_receipts"] is None


def test_two_source_faithful_wheel_record_owners_never_authenticate_native(tmp_path):
    root, selection = stage(tmp_path)
    result = verify.inspect_installed(root)
    assert result["status"] == "SEPARATE_COMPONENT_BYTES_COHERENT_UNAUTHENTICATED"
    assert set(result["wheel_components"]) == {"box-control", "root-control"}
    assert sum(x["RECORD_members"] for x in result["wheel_components"].values()) > 90
    assert not result["installation_accepted"]
    assert not result["effective_import_origins_verified"]
    assert not result["dependency_receipts_verified"]
    assert not result["native_abi_and_loader_verified"]


@pytest.mark.parametrize("name", ["box-control", "root-control"])
@pytest.mark.parametrize("missing", ["METADATA", "WHEEL", "entry_points.txt", "LICENSE", "THIRD-PARTY-NOTICES.md"])
def test_mandatory_metadata_and_rights_rows_cannot_be_omitted(tmp_path, name, missing):
    root, selection = stage(tmp_path)
    dist = selection["wheels"][name]["dist_info"]
    record = root / verify.PREFIX / dist / "RECORD"
    key = dist + "/" + (("licenses/" + missing) if missing in
                        ("LICENSE", "THIRD-PARTY-NOTICES.md") else missing)
    data = list(csv.reader(io.StringIO(record.read_text())))
    data = [row for row in data if row[0] != key]
    output = io.StringIO()
    csv.writer(output, lineterminator="\n").writerows(data)
    record.write_text(output.getvalue())
    with pytest.raises(verify.ContractHeld, match="mandatory RECORD membership"):
        verify.inspect_installed(root)


@pytest.mark.parametrize("name", ["box-control", "root-control"])
@pytest.mark.parametrize("replacement", [
    "#!/usr/bin/python3.12-other\n",
    "#!/usr/bin/python3.15\n",
    "#!/usr/bin/python3.12\n# no import or invocation\n",
    None,
])
def test_changed_or_rehashed_launcher_body_and_mode_never_accepted(tmp_path, name, replacement):
    root, selection = stage(tmp_path)
    script = root / "usr/bin" / name
    if replacement is None:
        script.chmod(0o644)
    else:
        script.write_bytes(replacement.encode())
        rehash(root, name, "../../../bin/" + name)
    with pytest.raises(verify.ContractHeld, match="launcher"):
        verify.inspect_installed(root)


@pytest.mark.parametrize("path", [
    "zog/box_control/extra.py",
    "zog/root_control/__pycache__/daemon.cpython-312.pyc",
    "root_control-0.1.0.dist-info/RECORD.bak",
])
def test_unrecorded_import_or_metadata_shadow_bytes_refused(tmp_path, path):
    root, selection = stage(tmp_path)
    location = root / verify.PREFIX / path
    location.parent.mkdir(parents=True, exist_ok=True)
    location.write_bytes(b"unexpected")
    with pytest.raises(verify.ContractHeld, match="unrecorded"):
        verify.inspect_installed(root)


def test_duplicate_record_ownership_and_foreign_module_refused(tmp_path):
    root, selection = stage(tmp_path)
    record = root / verify.PREFIX / "root_control-0.1.0.dist-info/RECORD"
    with record.open("a") as out:
        out.write("zog/box_control/cli.py,sha256=abc,3\n")
    with pytest.raises(verify.ContractHeld, match="foreign module"):
        verify.inspect_installed(root)


def test_rehashed_original_source_change_does_not_override_git_pin(tmp_path):
    root, selection = stage(tmp_path)
    name = "root-control"
    key = "zog/root_control/daemon.py"
    location = root / verify.PREFIX / key
    location.write_bytes(location.read_bytes() + b"\n# substituted code\n")
    rehash(root, name, key)
    with pytest.raises(verify.ContractHeld, match="source bytes"):
        verify.inspect_installed(root)


def test_aggregate_and_source_revision_and_native_promotion_refused():
    p = pins()
    p["wheels"]["root-control"]["dist_info"] = "zog-0.1.1.dev20261128.dist-info"
    with pytest.raises(verify.ContractHeld, match="wheel/source"):
        verify._valid_selection(p)
    p = pins()
    p["native"]["installed_accepted"] = True
    with pytest.raises(verify.ContractHeld, match="promotion"):
        verify._valid_selection(p)
    p = pins()
    p["controllers"]["root-control"]["revision"] = "f" * 40
    with pytest.raises(verify.ContractHeld, match="unrelated controller"):
        verify._valid_selection(p)


def test_changed_rehashed_dependency_metadata_does_not_authorize(tmp_path):
    root, selection = stage(tmp_path)
    key = "root_control-0.1.0.dist-info/METADATA"
    location = root / verify.PREFIX / key
    location.write_bytes(location.read_bytes().replace(
        b"box-control==0.1.0", b"box-control>=0.1.0"))
    rehash(root, "root-control", key)
    with pytest.raises(verify.ContractHeld, match="dependency closure"):
        verify.inspect_installed(root)


def test_original_configure_cwd_identity_and_exact_source_hashes(tmp_path):
    import ast
    for name in ("box-control", "root-control"):
        source = (ROOT / "project/package" / name / "stages/final/build.py").read_text()
        recipe = ast.literal_eval(source)
        configure = recipe["configure"][0][-1]
        assert 'p=pathlib.Path.cwd().resolve(strict=True)' in configure
        assert ('assert p.name=="box-control"' if name == "box-control" else
                'assert p.name=="zog144-root-control-4d1e3c0"') in configure
        assert 'assert p.parent.name=="upstream"' in configure or (
            'p.parent.name=="zog144-box-control-b590377"' in configure)
        assert "assert digest(\"pyproject.toml\")" in configure
