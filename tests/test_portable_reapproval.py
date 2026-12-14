"""Append-only same-custody local reapproval, no real authority or Host."""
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


@pytest.mark.parametrize('mode',['isolated','shared'])
def test_reapproval_after_success_preserves_descendant_and_allows_reuse(tmp_path,monkeypatch,mode):
    from test_portable_compiler import selected_fixture
    from zog.image_build.runner import BoxControlRunner
    reopen,b,source,target,old,calls=selected_fixture(tmp_path)
    builder=reopen(compilation_environment=mode)
    callback=builder.runner.execute
    controls=[]
    def build_with(selected_builder,selection):
        if mode=="isolated":
            return selected_builder.ensure(["fixture"],toolchain=selection)
        from dataclasses import replace
        from test_shared_compilation import FixtureController
        from zog.image_build.runner import BoxControlRunner
        class Control(FixtureController):
            def execute_for_attempt(self,req,checkpoint):
                return callback(replace(req,root=self.root))
        control=Control(tmp_path,selection,DEVELOPMENT,"shared")
        controls.append(control)
        selected_builder.runner=BoxControlRunner(execute=control)
        plan=selected_builder.plan_shared_open(["fixture"],toolchain=selection)
        return selected_builder.ensure(["fixture"],toolchain=selection,shared_open_plan=plan)
    first=build_with(builder,builder._select(target))
    op,_=paths(b,source.generation)
    original_receipt=(op/"adoption.json").read_bytes()
    original_manifest=(target/"manifest.json").read_bytes()
    first_manifest=(first.root.parent/"manifest.json").read_bytes()
    first_root=(first.root/"usr/share/fixture").read_bytes()
    first_key=first.manifest["build_record"]["record"]
    canonical_before=b.provenance.store.bundle([first_key,old["approval"]["subject"]["provenance_root"]])
    oldsubject=old["approval"]["subject"]
    opts=dict(expected_transfer_id=oldsubject["transfer_id"],destination_owner=oldsubject["destination_owner"],
              controller_peer=oldsubject["controller_peer"],installation=oldsubject["installation"])
    approval,aid=successor(b,source,opts,old,monkeypatch)
    with pytest.raises(ImageBuildError,match="binding changed"):
        reopen()._select(first.root.parent)
    fresh=migration.reapprove(b,source.generation,approval=approval,expected_approval_id=aid)
    assert migration._receipt_chain(op)==[old,fresh]
    with pytest.raises(ImageBuildError,match="superseded"):
        reopen()._select(first.root.parent)
    current=ImageBuild(package_dir=b.package_dir,state_dir=b.state,provenance=b.provenance,
                       integrity_policy=DEVELOPMENT,runner=BoxControlRunner(execute=callback),
                       compilation_environment=mode,
                       compiler_adoption=dict(generation=source.generation,approval_id=aid))
    selected=current._select(first.root.parent)
    binding=current._selection_lineage(selected)
    assert binding["approval_id"]==aid and binding["local_roots"]==[first_key]
    second=build_with(current,selected)
    if mode=="shared":
        assert [c.copies for c in controls]==[1,1]
    assert second.manifest["inputs"]["toolchain"]==first.generation
    assert second.manifest["inputs"]["compiler_lineage"]["approval_id"]==aid
    assert second.manifest["inputs"]["compiler_lineage"]["local_roots"]==[first_key]
    assert first.manifest["inputs"]["compiler_lineage"]["approval_id"]==old["approval_id"]
    assert len(calls)==4
    assert (op/"adoption.json").read_bytes()==original_receipt
    assert (target/"manifest.json").read_bytes()==original_manifest
    assert (first.root.parent/"manifest.json").read_bytes()==first_manifest
    assert (first.root/"usr/share/fixture").read_bytes()==first_root
    assert b.provenance.store.bundle([first_key,oldsubject["provenance_root"]])==canonical_before
    assert current._select(second.root.parent).generation==second.generation
    assert protected_generations(b.state)=={source.generation,second.generation}
    # Historical lineage is still bound, not an authorization to replay an old
    # pipeline. A fresh opening would use the new current receipt identity.
    old_pipeline=first.manifest["inputs"]["adopted_pipeline"]
    with pytest.raises(ImageBuildError,match="policy changed"):
        current.resume(old_pipeline)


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
