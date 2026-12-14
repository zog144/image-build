"""Adoption approval and review-only exact lineage, no compiler activation."""
import hashlib
import json

import pytest

from zog.image_build import ImageBuild
from zog.image_build.errors import ImageBuildError
from zog.image_build.integrity import DEVELOPMENT, FULL
from zog.image_build.metadata import identity
from zog.image_build.portable_adoption import adopt, inspect_adoption, verify_lineage
from test_portable_import import fixture, invoke, paths, OWNER


def prepared(tmp_path, policy=FULL, ordinary=True, compiler_fixture=False):
    b, source, envelope, data, transfer, opts = fixture(tmp_path, policy, ordinary=ordinary, compiler_fixture=compiler_fixture)
    invoke(b, envelope, data, opts)
    path = tmp_path / "installed-readback.json"
    raw = json.dumps(dict(host_id="host-b", installation_id="selected-installation-b")).encode()
    path.write_bytes(raw)
    options = dict(expected_transfer_id=transfer["transfer_id"], destination_owner=OWNER,
                   controller_peer=OWNER, installation=dict(identity="selected-installation-b",
                   evidence_path=str(path), evidence_sha256=hashlib.sha256(raw).hexdigest()))
    return b, source, transfer, options


def approve(b, source, options):
    subject = inspect_adoption(b, source.generation, **options)
    approval = dict(schema=1, kind="portable-generation-adoption-approval-v1",
                    subject=subject, authority="independent fixture selection")
    return approval, identity(approval)


@pytest.mark.parametrize("policy", [FULL, DEVELOPMENT])
def test_distinct_approval_and_historical_lineage(tmp_path, policy):
    b, source, transfer, options = prepared(tmp_path, policy)
    approval, aid = approve(b, source, options)
    journal, target = paths(b, source.generation)
    assert not (journal / "adoption.json").exists()
    with pytest.raises(ImageBuildError, match="approval differs"):
        adopt(b, source.generation, approval=approval, expected_approval_id="0"*64)
    assert not (journal / "adoption.json").exists()
    receipt = adopt(b, source.generation, approval=approval, expected_approval_id=aid)
    assert adopt(b, source.generation, approval=approval, expected_approval_id=aid) == receipt
    result = verify_lineage(b, [], adopted_generation=source.generation, expected_approval_id=aid)
    assert result["lineage_roots"] == [transfer["provenance_root"]]
    assert set(result["bundle"]["records"]) == set(approval["subject"]["record_ids"])
    omitted = {a["digest"] for a in transfer["artifacts"] if a["transfer"] == "omitted-unavailable"}
    assert {a["digest"] for a in result["archive_availability"] if a["status"] == "omitted-unavailable"} == omitted
    assert result["report"]["authenticity"] == "not-verified"
    assert receipt["approval"]["subject"]["destination_scope"] == ["host-b", "project-b"]
    assert not (target.parent.parent / "active").exists()
    with pytest.raises(ImageBuildError, match="explicit destination adoption"):
        b._select(target)
    with pytest.raises(ImageBuildError, match="scope differs"):
        b.provenance.verify_scope(result["bundle"])


def test_diagnostic_seed_is_not_compiler_input(tmp_path):
    b, source, _, options = prepared(tmp_path, ordinary=False)
    with pytest.raises(ImageBuildError, match="ordinary image"):
        approve(b, source, options)


def test_separate_peer_is_not_inferred_or_granted(tmp_path):
    b, source, _, options = prepared(tmp_path)
    options["controller_peer"] = [OWNER[0]+1, OWNER[1]+1]
    with pytest.raises(ImageBuildError, match="mode-bit access"):
        approve(b, source, options)


@pytest.mark.parametrize("damage", ["approval", "installation", "scope", "record-set", "receipt"])
def test_changed_adoption_binding_refused(tmp_path, damage):
    b, source, _, options = prepared(tmp_path)
    approval, aid = approve(b, source, options)
    adopt(b, source.generation, approval=approval, expected_approval_id=aid)
    journal, _ = paths(b, source.generation)
    path = journal / "adoption.json"
    value = json.loads(path.read_text())
    if damage == "approval":
        value["approval"]["authority"] = "other authority"
    elif damage == "installation":
        from pathlib import Path
        Path(options["installation"]["evidence_path"]).write_text("{}")
    elif damage == "scope":
        b.provenance.project_id = "wrong-project"
    elif damage == "record-set":
        value["approval"]["subject"]["record_ids"].pop()
        aid = identity(value["approval"])
        value["approval_id"] = aid
    else:
        value["status"] = "forged"
    path.write_text(json.dumps(value))
    with pytest.raises(ImageBuildError):
        verify_lineage(b, [], adopted_generation=source.generation, expected_approval_id=aid)


def test_unrelated_foreign_root_refused(tmp_path):
    b, source, transfer, options = prepared(tmp_path)
    approval, aid = approve(b, source, options)
    adopt(b, source.generation, approval=approval, expected_approval_id=aid)
    with pytest.raises(ImageBuildError, match="scope differs"):
        verify_lineage(b, [transfer["provenance_root"]], adopted_generation=source.generation,
                       expected_approval_id=aid)


def test_missing_included_artifact_is_not_an_omission(tmp_path):
    b, source, transfer, options = prepared(tmp_path)
    approval, aid = approve(b, source, options)
    adopt(b, source.generation, approval=approval, expected_approval_id=aid)
    asset = next(a for a in transfer["artifacts"] if a["role"] == "required")
    (b.provenance.root / "artifacts" / asset["digest"][7:]).unlink()
    with pytest.raises(ImageBuildError, match="artifact unavailable"):
        verify_lineage(b, [], adopted_generation=source.generation, expected_approval_id=aid)


def test_local_and_historical_roots_and_local_archive_role(tmp_path):
    import platform
    from zog.image_build.runner import BoxControlRunner, BuildExecutionResult
    b, source, transfer, options = prepared(tmp_path)
    approval, aid = approve(b, source, options)
    adopt(b, source.generation, approval=approval, expected_approval_id=aid)
    # Independent local compiler fixture, NOT execution from imported root.
    seed = tmp_path / "local-compiler"
    seed.mkdir()
    (seed / "local-compiler").write_text("independent local fixture")
    plain = ImageBuild(package_dir=b.package_dir, state_dir=b.state)
    toolchain = plain._publish(seed, dict(schema=2, kind="toolchain", stage=2,
                        architecture=platform.machine(), fixture="local"), "toolchain",
                        dict(stage=2, self_hosted=True))
    def execute(req):
        if req.command[-1] == "install":
            out = req.output / "usr/share/fixture"
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text("destination output")
        return BuildExecutionResult("runtime", "local-"+req.command[-1], 0, True, "journal")
    b.runner = BoxControlRunner(execute=execute)
    local = b.ensure(["fixture"], toolchain=toolchain)
    root = local.manifest["build_record"]["record"]
    combined = verify_lineage(b, [root], adopted_generation=source.generation, expected_approval_id=aid)
    assert combined["lineage_roots"] == [root, transfer["provenance_root"]]
    assert combined["bundle"]["records"][root]["data"]["generation_id"].startswith('["host-b","project-b",')
    assert combined["bundle"]["records"][transfer["provenance_root"]]["data"]["generation_id"].startswith('["host-a","project-a",')
    from zog.image_build.artifact_roles import verification_requirements
    local_bundle = b.provenance.store.bundle([root])
    _, archives, _ = verification_requirements(local_bundle, development=True)
    old_omissions = {a["digest"] for a in transfer["artifacts"] if a["transfer"] == "omitted-unavailable"}
    shared = archives & old_omissions
    assert shared
    digest = next(iter(shared))
    path = b.provenance.root / "artifacts" / digest[7:]
    raw = path.read_bytes()
    path.unlink()
    with pytest.raises(ImageBuildError, match="locally referenced"):
        verify_lineage(b, [root], adopted_generation=source.generation, expected_approval_id=aid)
    path.write_bytes(raw)
    # Real canonical graph adds a mandatory material occurrence of the same
    # digest. The omission cannot exempt even same-size corrupt local bytes.
    pointer = local.manifest["build_record"]
    records = local_bundle["records"]
    inputs = dict(records[pointer["inputs"]]["data"])
    from zog.build_record.model import artifact_references
    asset = next(a for row in local_bundle["records"].values()
                 for a in artifact_references(row) if a["digest"] == digest)
    inputs["materials"] = inputs["materials"] + [asset]
    new_inputs = b.provenance._record("build-inputs", inputs)
    start = dict(records[pointer["prepared"]]["data"], inputs=new_inputs)
    owner = json.loads(start["attempt_id"])
    owner[2] = "independent-overlap-test"
    start["attempt_id"] = json.dumps(owner, separators=(",", ":"))
    local_start = b.provenance._record("attempt-start", start)
    path.write_bytes(bytes([raw[0] ^ 1]) + raw[1:])
    with pytest.raises(ImageBuildError, match="mandatory artifact content"):
        verify_lineage(b, [local_start], adopted_generation=source.generation, expected_approval_id=aid)


def test_full_consumption_not_implicitly_downgraded(tmp_path):
    b, source, _, options = prepared(tmp_path)
    b.integrity_policy = FULL
    with pytest.raises(ImageBuildError, match="explicit development consumption"):
        approve(b, source, options)
