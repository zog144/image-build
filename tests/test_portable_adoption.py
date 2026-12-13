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


def prepared(tmp_path, policy=FULL, ordinary=True):
    b, source, envelope, data, transfer, opts = fixture(tmp_path, policy, ordinary=ordinary)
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
