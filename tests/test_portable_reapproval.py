"""Append-only initial single-origin reapproval, no real authority or Host."""
import hashlib
import json
from pathlib import Path

import pytest

from zog.image_build import ImageBuild, portable_adoption as migration
from zog.image_build.errors import ImageBuildError
from zog.image_build.integrity import DEVELOPMENT
from zog.image_build.metadata import identity
from zog.image_build.portable_retention import protected_generations
from test_portable_adoption import prepared, approve
from test_portable_import import paths


def initial(tmp_path):
    b,source,transfer,opts=prepared(tmp_path)
    approval,aid=approve(b,source,opts)
    old=migration.adopt(b,source.generation,approval=approval,expected_approval_id=aid)
    return b,source,opts,old


def successor(b,source,opts,old,monkeypatch):
    original=migration._backing
    def boot(path):
        return dict(original(path),boot_id="fixture-reboot",mount_id=original(path)["mount_id"]+1)
    monkeypatch.setattr(migration,"_backing",boot)
    opts=dict(opts)
    readback=Path(opts["installation"]["evidence_path"]).with_name("new-installation.json")
    raw=json.dumps(dict(host_id="host-b",installation_id="new-installation")).encode()
    readback.write_bytes(raw)
    opts["installation"]=dict(identity="new-installation",evidence_path=str(readback),
                              evidence_sha256=hashlib.sha256(raw).hexdigest())
    subject=migration.inspect_adoption(b,source.generation,**opts)
    approval=dict(schema=1,kind=migration.REAPPROVAL,subject=subject,
                  authority="independent current fixture owner",
                  predecessor_approval_id=old["approval_id"],predecessor_receipt=identity(old))
    return approval,identity(approval)


def test_same_custody_reapproval_preserves_history_and_rejects_old(tmp_path,monkeypatch):
    b,source,opts,old=initial(tmp_path)
    op,target=paths(b,source.generation)
    before={p:(op/p).read_bytes() for p in ("adoption.json","intent.json","verified.json","transfer.json")}
    manifest=(target/"manifest.json").read_bytes()
    approval,aid=successor(b,source,opts,old,monkeypatch)
    with pytest.raises(ImageBuildError,match="binding changed"):
        migration.verify_lineage(b,[],adopted_generation=source.generation,expected_approval_id=old["approval_id"])
    with pytest.raises(ImageBuildError,match="approval differs"):
        migration.reapprove(b,source.generation,approval=approval,expected_approval_id="0"*64)
    receipt=migration.reapprove(b,source.generation,approval=approval,expected_approval_id=aid)
    assert migration.reapprove(b,source.generation,approval=approval,expected_approval_id=aid)==receipt
    assert before=={p:(op/p).read_bytes() for p in before}
    assert (target/"manifest.json").read_bytes()==manifest
    assert migration._receipt_chain(op)==[old,receipt]
    with pytest.raises(ImageBuildError,match="superseded"):
        migration.verify_lineage(b,[],adopted_generation=source.generation,expected_approval_id=old["approval_id"])
    reopened=ImageBuild(package_dir=b.package_dir,state_dir=b.state,provenance=b.provenance,
                        integrity_policy=DEVELOPMENT,
                        compiler_adoption=dict(generation=source.generation,approval_id=aid))
    assert reopened._select(target).generation==source.generation
    assert protected_generations(b.state)=={source.generation}


def test_reapproval_refuses_pending_pipeline(tmp_path,monkeypatch):
    b,source,opts,old=initial(tmp_path)
    op,target=paths(b,source.generation)
    configured=ImageBuild(package_dir=b.package_dir,state_dir=b.state,provenance=b.provenance,
                        integrity_policy=DEVELOPMENT,
                        compiler_adoption=dict(generation=source.generation,approval_id=old["approval_id"]))
    configured.prepare_pipeline("image",configured._select(target),targets=["fixture"])
    approval,aid=successor(b,source,opts,old,monkeypatch)
    with pytest.raises(ImageBuildError,match="terminal released pipelines"):
        migration.reapprove(b,source.generation,approval=approval,expected_approval_id=aid)
    assert migration._receipt_chain(op)==[old]


def test_reapproval_refuses_changed_backing_even_with_new_approval(tmp_path,monkeypatch):
    b,source,opts,old=initial(tmp_path)
    original=migration._backing
    monkeypatch.setattr(migration,"_backing",lambda path:dict(original(path),source="different-backing"))
    subject=migration.inspect_adoption(b,source.generation,**opts)
    approval=dict(schema=1,kind=migration.REAPPROVAL,subject=subject,authority="fixture",
                  predecessor_approval_id=old["approval_id"],predecessor_receipt=identity(old))
    with pytest.raises(ImageBuildError,match="cannot change imported custody"):
        migration.reapprove(b,source.generation,approval=approval,expected_approval_id=identity(approval))


def test_reapproval_refuses_existing_descendants(tmp_path,monkeypatch):
    from test_portable_compiler import selected_fixture
    reopen,b,source,target,old,_=selected_fixture(tmp_path)
    builder=reopen()
    builder.ensure(["fixture"],toolchain=builder._select(target))
    # Even after terminal release evidence, the immutable descendant blocks
    # initial-only reapproval. This test does not change controller state.
    for path in (b.state/"image-build/pipelines").glob("*/pipeline.json"):
        record=json.loads(path.read_text())
        path.write_text(json.dumps(dict(record,status="released",released=True)))
    for path in (b.state/"image-build/attempts").glob("*/status.json"):
        record=json.loads(path.read_text())
        path.write_text(json.dumps(dict(record,status="released")))
    oldsubject=old["approval"]["subject"]
    opts=dict(expected_transfer_id=oldsubject["transfer_id"],destination_owner=oldsubject["destination_owner"],
              controller_peer=oldsubject["controller_peer"],installation=oldsubject["installation"])
    approval,aid=successor(b,source,opts,old,monkeypatch)
    with pytest.raises(ImageBuildError,match="existing adopted descendants"):
        migration.reapprove(b,source.generation,approval=approval,expected_approval_id=aid)


@pytest.mark.parametrize("cut",["before","after"])
def test_reapproval_publication_interruption_reconciles_exact_successor(tmp_path,monkeypatch,cut):
    b,source,opts,old=initial(tmp_path)
    op,target=paths(b,source.generation)
    approval,aid=successor(b,source,opts,old,monkeypatch)
    real=migration.os.link
    def interrupted(a,z):
        if cut=="after":
            real(a,z)
        raise OSError("reapproval publication interruption")
    with monkeypatch.context() as m:
        m.setattr(migration.os,"link",interrupted)
        with pytest.raises(OSError,match="publication interruption"):
            migration.reapprove(b,source.generation,approval=approval,expected_approval_id=aid)
    assert len(migration._receipt_chain(op))==(2 if cut=="after" else 1)
    accepted=migration.reapprove(b,source.generation,approval=approval,expected_approval_id=aid)
    assert migration._receipt_chain(op)==[old,accepted]
    assert (op/"adoption.json").is_file() and target.exists()
