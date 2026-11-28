"""Contract-level fixtures for original compiler trace, not native authority."""
import copy
import json
import os
import pprint
import shutil
from pathlib import Path
from types import SimpleNamespace

import pytest

from tools import trace_resident_b_compiler_provenance as trace
from zog.image_build.metadata import identity, load_packages
from zog.image_build.filesystem import inventory

ROOT = Path(__file__).resolve().parents[1]
SELECTOR = ROOT / "project/host/resident-b-compiler-provenance-successor-v1.json"
OID = "historical.Original-Operation_17"
PIPE = "c" * 32
GEN = trace.GENERATION
ATTEMPT = "application-image-facilities-oct11-assembly"
SOURCE = {"repository": "zog144/image-build", "revision": "d" * 40}
PARENT = "e" * 64


def _write(root, relative, value):
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, sort_keys=True, separators=(",", ":")))
    return path


def _read(root, relative):
    return json.loads((root / relative).read_text())


def test_reviewed_reader_is_byte_identical():
    from zog.image_build import compiler_base_acceptance as reader
    assert trace.checked_reader() is reader
    assert trace.git_blob(Path(reader.__file__).read_bytes()) == (
        "3eb562bbf2460fb95af0780a079cb2b058650f80")


def test_successor_holds_original_provenance():
    record = json.loads(SELECTOR.read_text())
    assert record["original"]["authenticated_project_id"] is None
    assert record["original"]["authenticated_operation_id"] is None
    assert record["activation"]["native_build_permitted"] is False
    assert record["activation"]["original_operation_replay_permitted"] is False


@pytest.fixture
def sample(tmp_path):
    """Real source parser/recipe/pin/inventory, full original result contract."""
    state = tmp_path / "project" / "state"
    state.mkdir(parents=True)
    pointer = {
        "schema": 1,
        "host_id": "fixture-host",
        "project_id": "fixture-project",
        "generation": GEN,
        "build_id": "attempt:" + ATTEMPT,
        "prepared": "sha256:" + "1" * 64,
        "inputs": "sha256:" + "2" * 64,
        "record": "sha256:" + "3" * 64,
        "result": "sha256:" + "4" * 64,
        "output": "sha256:" + "5" * 64,
    }
    binding = {
        "schema": "image-build-compiler-base-binding-v1",
        "status": "independent-compiler-capability-observed-not-job-authorization",
        "generation_id": GEN, "acceptance_receipt_sha256": trace.RECEIPT,
        "generation_record_sha256": pointer["record"],
        "project_id": pointer["project_id"], "host_id": pointer["host_id"],
        "installation_id": "fixture-installation",
        "state_volume_id": "fixture-state-volume",
    }
    manifest = {
        "kind": "image", "build_record": pointer,
        "inputs": {"provenance": {
            "host_id": pointer["host_id"], "project_id": pointer["project_id"],
            "pin": {}, "retry_of": {}, "generation_contract": "rootfs-v1"}},
        "outputs": [],
    }
    _write(state, "image-build/attempts/" + ATTEMPT + "/assembly/generation.json", pointer)
    _write(state, "image-build/attempts/" + ATTEMPT + "/status.json",
           {"status": "complete", "generation": GEN, "pipeline_id": PIPE})
    # Real image-build package and pin loaders inspect literal files, not
    # caller-provided invented fingerprints. Source files are synthetic bytes.
    snaproot = state / "image-build/recipe-snapshots/snapshots"
    preparation = tmp_path / "snapshot-preparation" / "package"
    package = preparation / "unit"
    package.mkdir(parents=True)
    sources = [{"url": "recipe:unit", "sha256": "f" * 64,
                "destination": "unit", "archive": False}]
    (package / "sources.py").write_text(repr(sources))
    (package / "dependencies.py").write_text(repr({"build": [], "runtime": []}))
    (package / "build.py").write_text(
        repr({"build": [["true"]], "install": [["true"]]}))
    (package / "produce-manifest.py").write_text(repr(["usr/bin/unit"]))
    pin = {"schema": 1, "date": "2026-10-01", "monthly_identity": "a" * 64,
           "packages": {"unit": {"sources": sources}}}
    (preparation / "commit-pin.py").write_text(
        "# Frozen test pin\n" + pprint.pformat(pin) + "\n")
    packages = load_packages(preparation)
    manifest["inputs"].update(
        kind="image", toolchain=PARENT, targets=["unit"],
        recipes={"unit": packages["unit"].fingerprint},
    )
    manifest_snap = {
        "schema": 1, "contract": "image-build-recipe-snapshot-v1",
        "snapshot": "",
        "source": SOURCE, "pin_date": pin["date"],
        "monthly_identity": "sha256:" + pin["monthly_identity"],
        "entries": [{"id": "unit", "project": "unit", "recipe": "unit/stages/final"}],
        "packages": {name: item.fingerprint for name, item in packages.items()},
        "inventory": inventory(preparation),
    }
    snapid = "sha256:" + identity({
        k: v for k, v in manifest_snap.items() if k != "snapshot"})
    manifest_snap["snapshot"] = snapid
    snapdir = snaproot / snapid[7:]
    snapdir.mkdir(parents=True)
    shutil.copytree(preparation, snapdir / "package")
    _write(snapdir, "manifest.json", manifest_snap)
    folder = state / "image-build/pipelines" / PIPE
    folder.mkdir(parents=True)
    shutil.copytree(preparation, folder / "package")
    owner = {
        "contract": "image-build-remote-operation-v1",
        "operation_id": OID,
        "source_repository": SOURCE["repository"],
        "source_revision": SOURCE["revision"],
        "recipe_snapshot": snapid,
    }
    policy = {"test": "synthetic-no-authority"}
    rec = {
        "schema": 1, "pipeline_id": PIPE, "operation": "image",
        "status": "complete", "generation": GEN, "attempts": {"image": ATTEMPT},
        "owner": owner, "selection": str(state / "image-build/generations" / PARENT),
        "arguments": {"targets": ["unit"]},
        "recipes": inventory(preparation),
        "source_pins": identity(pin), "policy": policy,
    }
    _write(state, "image-build/pipelines/" + PIPE + "/pipeline.json", rec)
    request = {
        "schema": "image-build-remote-operation-v1",
        "operation_id": OID, "operation": "pipeline.submit", "source": SOURCE,
        "arguments": {
            "mode": "image", "selection": PARENT, "targets": ["unit"],
            "recipe_snapshot": snapid,
        },
    }
    binding_data = {"pipeline_id": PIPE, "recipe_snapshot": snapid}
    evidence = {
        "contract": "image-build-remote-execution-evidence-v1",
        "pipeline_id": PIPE, "pipeline_operation": "image",
        "pipeline_status": "complete", "pipeline_record_sha256": None,
        "pipeline_owner": owner, "recipe_snapshot": snapid,
        "source_pins": rec["source_pins"],
        "selection_generation": PARENT,
        "policy_identity": "sha256:" + identity(policy),
        "attempt_ids": [ATTEMPT], "controller_jobs": [],
        "output_generation": GEN, "observation_snapshot": None,
    }
    result = {
        "schema": "image-build-remote-result-v1",
        "operation_id": OID, "operation_type": "pipeline.submit",
        "source_repository": SOURCE["repository"],
        "source_revision": SOURCE["revision"],
        "recipe_identity": snapid, "pipeline_id": PIPE,
        "attempt_ids": [ATTEMPT], "selected_generation": GEN,
        "package": None, "stage": None, "phase": None,
        "status": "completed", "terminal_outcome": "success",
        "failure": None, "controller_jobs": [], "log_locators": [],
        "artifacts": {
            "recipe_snapshot": snapid,
            "generation_manifest":
                "image-build/generations/" + GEN + "/manifest.json",
            "generation_inventory_digest": "sha256:" + identity(manifest["outputs"]),
            "execution_evidence": evidence,
        },
        "provenance": {"build_record": pointer},
        "uncertainty": False, "missing_evidence": [],
        "allowed_next_operations": ["pipeline.inspect"], "predecessor": None,
    }
    opdir = "image-build/remote-operations/" + OID
    _write(state, opdir + "/request.json", request)
    _write(state, opdir + "/binding.json", binding_data)
    _write(state, opdir + "/result.json", result)
    return SimpleNamespace(
        state=state, project=state.parent, pointer=pointer,
        manifest=manifest, binding=binding, record=rec,
        request=request, frozen=binding_data, result=result,
        opdir=opdir, snapdir=snapdir, package=preparation,
        snapshot_id=snapid,
    )


def _trace(item):
    return trace.trace_records(
        state=item.state, manifest=item.manifest, binding=item.binding)


def test_real_contract_shape_links_only_original_successful_submit(sample):
    r = _trace(sample)
    assert r["status"] == "ORIGINAL_OPERATION_STRUCTURE_LINKED_UNAUTHENTICATED"
    assert r["operation_id"] is None
    assert r["candidate_operation_id"] == OID
    assert r["pipeline_id"] == PIPE
    assert r["source_revision"] == SOURCE["revision"]
    assert r["recipe_snapshot"] == sample.snapshot_id
    assert r["authenticated_operation"] is False
    assert r["native_build_permitted"] is False
    assert r["read_only_record_sha256"]
    assert all(str(name).startswith("image-build/")
               for name in r["read_only_record_sha256"])


def test_no_pipeline_never_infers_operation_from_assembly(sample):
    shutil.rmtree(sample.state / "image-build/pipelines")
    r = _trace(sample)
    assert r["status"] == "HISTORICAL_OPERATION_UNRESOLVED"
    assert r["operation_id"] is None
    assert r["authenticated_operation"] is False


@pytest.mark.parametrize("field,value", [
    ("schema", "image-build-remote-operation-request-v1"),
    ("operation", "pipeline.inspect"),
    ("source", {"repository": "foreign", "revision": "d" * 40}),
    ("arguments", {"mode": "image"}),
])
def test_wrong_remote_request_contract_never_authenticates(sample, field, value):
    request = copy.deepcopy(sample.request)
    request[field] = value
    _write(sample.state, sample.opdir + "/request.json", request)
    r = _trace(sample)
    assert r["operation_id"] is None
    assert r["status"] in ("HISTORICAL_CONTRADICTION_HOLD",
                            "HISTORICAL_OPERATION_UNRESOLVED")


@pytest.mark.parametrize("mutation", [
    "missing_evidence", "missing_field", "wrong_schema", "foreign_generation",
    "foreign_record", "foreign_source", "missing_attempt", "failure",
    "uncertainty", "wrong_recipe", "wrong_pin", "wrong_selection",
    "wrong_target", "wrong_execution_owner", "wrong_execution_policy",
    "publication_gap",
])
def test_incomplete_or_conflicting_terminal_evidence_has_no_operation(sample, mutation):
    result = copy.deepcopy(sample.result)
    rec = copy.deepcopy(sample.record)
    if mutation == "missing_evidence":
        result["missing_evidence"] = [{"kind": "generation", "locator": GEN}]
    elif mutation == "missing_field":
        result.pop("missing_evidence")
    elif mutation == "wrong_schema":
        result["schema"] = "foreign-remote-result"
    elif mutation == "foreign_generation":
        result["selected_generation"] = "a" * 64
    elif mutation == "foreign_record":
        result["provenance"]["build_record"]["record"] = "sha256:" + "b" * 64
    elif mutation == "foreign_source":
        result["source_revision"] = "f" * 40
    elif mutation == "missing_attempt":
        result["attempt_ids"] = []
    elif mutation == "failure":
        result["failure"] = {"type": "failure"}
    elif mutation == "uncertainty":
        result["uncertainty"] = True
    elif mutation == "wrong_recipe":
        result["recipe_identity"] = "sha256:" + "f" * 64
    elif mutation == "wrong_pin":
        rec["source_pins"] = "e" * 64
    elif mutation == "wrong_selection":
        rec["selection"] = str(sample.state / "image-build/generations" / ("f" * 64))
    elif mutation == "wrong_target":
        rec["arguments"]["targets"] = ["unreviewed"]
    elif mutation == "wrong_execution_owner":
        result["artifacts"]["execution_evidence"]["pipeline_owner"]["operation_id"] = "wrong"
    elif mutation == "wrong_execution_policy":
        result["artifacts"]["execution_evidence"]["policy_identity"] = "sha256:" + "f" * 64
    else:
        sample.manifest["publication_recovery"] = {"operation": "recovery"}
    _write(sample.state, sample.opdir + "/result.json", result)
    _write(sample.state, "image-build/pipelines/" + PIPE + "/pipeline.json", rec)
    answer = _trace(sample)
    assert answer["operation_id"] is None, mutation
    assert not answer["authenticated_operation"], mutation


def test_wrong_role_and_foreign_assembly_link(sample):
    rec = copy.deepcopy(sample.record)
    rec["attempts"] = {"bootstrap": ATTEMPT}
    _write(sample.state, "image-build/pipelines/" + PIPE + "/pipeline.json", rec)
    answer = _trace(sample)
    assert answer["operation_id"] is None


def test_competing_pipeline_with_same_generation_but_other_attempt_blocks(sample):
    rec = copy.deepcopy(sample.record)
    rec["pipeline_id"] = "a" * 32
    rec["attempts"] = {"image": "another-assembly"}
    rec["owner"]["operation_id"] = "other"
    _write(sample.state, "image-build/pipelines/" + rec["pipeline_id"] + "/pipeline.json", rec)
    answer = _trace(sample)
    assert answer["status"] == "HISTORICAL_CONTRADICTION_HOLD"
    assert answer["operation_id"] is None


def test_same_remote_operation_on_other_generation_or_pipeline_blocks(sample):
    rec = copy.deepcopy(sample.record)
    rec["pipeline_id"] = "b" * 32
    rec["attempts"] = {"image": "other-assembly"}
    rec["generation"] = "f" * 64
    _write(sample.state, "image-build/pipelines/" + rec["pipeline_id"] + "/pipeline.json", rec)
    answer = _trace(sample)
    assert answer["status"] == "HISTORICAL_CONTRADICTION_HOLD"
    assert answer["operation_id"] is None


def test_competing_frozen_operation_binding_blocks(sample):
    other = "another.Operation_2"
    _write(sample.state, "image-build/remote-operations/" + other + "/binding.json",
           {"pipeline_id": PIPE, "recipe_snapshot": sample.snapshot_id})
    answer = _trace(sample)
    assert answer["status"] == "HISTORICAL_CONTRADICTION_HOLD"
    assert answer["operation_id"] is None


def test_missing_original_result_not_repaired_from_current_generation(sample):
    (sample.state / sample.opdir / "result.json").unlink()
    answer = _trace(sample)
    assert answer["status"] == "HISTORICAL_OPERATION_UNRESOLVED"
    assert answer["operation_id"] is None


def test_missing_or_tampered_assembly_pointer_never_authenticates(sample):
    pointer_path = sample.state / "image-build/attempts" / ATTEMPT / "assembly/generation.json"
    pointer_path.unlink()
    assert _trace(sample)["operation_id"] is None
    _write(sample.state, "image-build/attempts/" + ATTEMPT + "/assembly/generation.json",
           dict(sample.pointer, record="sha256:" + "f" * 64))
    assert _trace(sample)["operation_id"] is None


def test_frozen_recipe_inventory_and_monthly_pin_tampering_refused(sample):
    (sample.snapdir / "package" / "unit" / "build.py").write_text(
        repr({"build": [["false"]], "install": [["true"]]}))
    assert _trace(sample)["operation_id"] is None


def test_wrong_signed_project_and_host_are_not_substituted(sample):
    sample.binding["project_id"] = "foreign"
    with pytest.raises(trace.ProvenanceHold):
        _trace(sample)


def test_duplicate_json_and_dangling_symlink_do_not_become_absent(sample):
    request = sample.state / sample.opdir / "request.json"
    request.write_text('{"schema":"x","schema":"x"}')
    with pytest.raises(trace.ProvenanceHold, match="duplicate"):
        _trace(sample)
    request.unlink()
    request.symlink_to(sample.state / "nonexistent")
    with pytest.raises(trace.ProvenanceHold, match="linked"):
        _trace(sample)


def test_path_replacement_or_read_race_refused(sample, monkeypatch):
    original = trace.bounded_bytes
    count = {"n": 0}
    def changed(path):
        raw = original(path)
        if str(path).endswith("request.json"):
            count["n"] += 1
            if count["n"] > 2:
                return raw + b" "  # changed across the trace
        return raw
    monkeypatch.setattr(trace, "bounded_bytes", changed)
    with pytest.raises(trace.ProvenanceHold, match="changed"):
        _trace(sample)


def test_native_entry_refuses_writable_original_state_without_import_or_network(
        sample, tmp_path, monkeypatch):
    controller = tmp_path / "controller.json"
    controller.write_text('{"project_root":"' + str(sample.project) + '"}')
    policy = tmp_path / "policy.json"
    policy.write_text("{}")
    calls = []
    monkeypatch.setattr(trace, "checked_reader", lambda: calls.append("reader"))
    with pytest.raises(trace.ProvenanceHold, match="read-only"):
        trace.native_trace(project=sample.project, state=sample.state,
                           authority=policy, controller=controller)
    assert calls == []


@pytest.mark.parametrize("canonical_failure", [None, "missing-closure", "tampered-artifact"])
def test_native_entry_synthetic_read_only_projection_no_job_execution(
        sample, tmp_path, monkeypatch, canonical_failure):
    from zog.image_build import engine, generation_provenance, provenance
    controller = tmp_path / "controller.json"
    config = {
        "project_root": str(sample.project), "socket_path": "/run/fake.sock",
        "execution_user_id": 2001, "execution_group_id": 2001,
        "startup_timeout_seconds": 2.0, "termination_grace_seconds": 2.0,
        "execution_timeout_seconds": 50.0,
        "transport_timeout_seconds": 3.0,
        "wait_timeout_seconds": 1.0,
        "resource_limits": {"thread-count-maximum": 32, "memory-maximum-bytes": 1024},
    }
    controller.write_text(json.dumps(config))
    policy = tmp_path / "protected-policy.json"
    policy.write_text("{}")
    policy.chmod(0o600)
    original_statvfs = trace.os.statvfs
    monkeypatch.setattr(trace.os, "statvfs",
                        lambda path: SimpleNamespace(f_flag=getattr(os, "ST_RDONLY", 1)))
    real_stat = Path.stat
    def fake_stat(path, *args, **kwargs):
        info = real_stat(path, *args, **kwargs)
        if Path(path) == policy and kwargs.get("follow_symlinks", True) is not False:
            simulated = list(info)
            simulated[4] = 0  # synthetic root-owned protected issuer policy
            return os.stat_result(simulated)
        return info
    monkeypatch.setattr(Path, "stat", fake_stat)
    selected = SimpleNamespace(manifest=sample.manifest, generation=GEN)
    monkeypatch.setattr(engine, "read_selection", lambda path: selected)
    dummy = SimpleNamespace(project_id=sample.binding["project_id"],
                            _verify=lambda roots: {"records": {
                                sample.pointer["record"]: {"gaps": ["original-gap"]}}},
                            )
    monkeypatch.setattr(provenance.Provenance, "open_read_only",
                        classmethod(lambda cls, *args, **kwargs: dummy))
    def verify_graph(p, selection):
        if canonical_failure == "missing-closure":
            raise ValueError("canonical generation references missing")
    monkeypatch.setattr(generation_provenance, "verify", verify_graph)
    if canonical_failure == "tampered-artifact":
        dummy._verify = lambda roots: (_ for _ in ()).throw(
            ValueError("canonical assembly artifact digest mismatch"))
    called = []
    fake_reader = SimpleNamespace(
        native_authority=lambda path: ("policy", path),
        resolve=lambda builder, selection, receipt: (
            called.append(("resolve", builder.runner.execute.configuration(),
                           receipt)) or sample.binding))
    monkeypatch.setattr(trace, "checked_reader", lambda: fake_reader)
    # A real policy lives below protected root-owned ancestors, unlike a
    # pytest fixture under /tmp. The native path guard has its own negative
    # check below; only this synthetic execution tests the trace projection.
    monkeypatch.setattr(trace, "_protected_policy_directory", lambda path: None)
    if canonical_failure is not None:
        with pytest.raises(ValueError, match="canonical"):
            trace.native_trace(project=sample.project, state=sample.state,
                               authority=policy, controller=controller)
        assert called == []  # No synthetic signed-authority resolver ran
        return
    report = trace.native_trace(project=sample.project, state=sample.state,
                                authority=policy, controller=controller)
    assert report["status"] == "ORIGINAL_PROJECT_AND_OPERATION_LINKED"
    assert report["canonical_declared_gaps"] == ["original-gap"]
    assert report["original_signed_receipt_authenticated"]
    assert report["native_build_permitted"] is False
    assert len(called) == 1
    assert called[0][1] == {
        key: value for key, value in config.items()
        if key not in ("execution_timeout_seconds", "transport_timeout_seconds",
                       "wait_timeout_seconds")
    }
    assert called[0][2] == trace.RECEIPT
    assert not (sample.state / "image-build" / "new-operation").exists()
    monkeypatch.setattr(trace.os, "statvfs", original_statvfs)


def test_policy_directory_protection_rejects_user_writable_parent(tmp_path):
    policy = tmp_path / "issuer.json"
    policy.write_text("{}")
    with pytest.raises(trace.ProvenanceHold, match="issuer parent directory"):
        trace._protected_policy_directory(policy)


def test_malformed_old_controller_config_does_not_construct_runtime():
    config = {
        "project_root": "/original/project",
        "socket_path": "/run/original.sock",
        "execution_user_id": 2001, "execution_group_id": 2001,
        "startup_timeout_seconds": 2.0, "termination_grace_seconds": 1.0,
        "execution_timeout_seconds": 10.0, "wait_timeout_seconds": 1.0,
        "transport_timeout_seconds": 2.0,
        "resource_limits": {"thread-count-maximum": 32,
                            "memory-maximum-bytes": 1048576},
    }
    assert trace._selected_configuration(config, Path("/original/project")) == {
        k: v for k, v in config.items()
        if k not in ("execution_timeout_seconds", "wait_timeout_seconds",
                     "transport_timeout_seconds")
    }
    for changes in ({"execution_user_id": 0},
                    {"project_root": "/foreign/project"},
                    {"execution_timeout_seconds": float("nan")},
                    {"unexpected": "unreviewed"},
                    {"socket_path": "not-absolute"},
                    {"resource_limits": {"memory-maximum-bytes": 1048576}}):
        candidate = dict(config, **changes)
        with pytest.raises(trace.ProvenanceHold):
            trace._selected_configuration(candidate, Path("/original/project"))
