"""Stabilization fault leads; exact frozen source must refuse substitutions
and reconcile only publisher-owned interrupted metadata/alias preparation."""
import hashlib
import json
import os
from pathlib import Path

import pytest

from zog.image_build import ImageBuild
from zog.image_build.errors import ImageBuildError
from zog.image_build import portable_import as migration
from zog.image_build import provenance
from zog.image_build.portable_adoption import verify_lineage
from zog.image_build.portable_retention import protected_generations
from test_portable_compiler import selected_fixture
from test_portable_import import fixture, invoke, paths


def test_completed_package_canonical_producer_not_substitutable(tmp_path):
    reopen,b,source,target,_,calls=selected_fixture(tmp_path)
    builder=reopen()
    first=builder.ensure(["fixture"],toolchain=builder._select(target))
    second=builder.ensure(["fixture"],toolchain=builder._select(target))
    assert first.generation!=second.generation
    def package(result):
        aid=result.manifest["build_record"]["build_id"].removeprefix("attempt:")
        return b.state/"image-build/attempts"/aid/"packages/fixture"
    a,z=package(first),package(second)
    ar=json.loads((a/"result.json").read_text())
    zr=json.loads((z/"result.json").read_text())
    assert ar["inputs"]==zr["inputs"] and ar["outputs"]==zr["outputs"]
    orig=json.loads((a/"provenance.json").read_text())
    other=json.loads((z/"provenance.json").read_text())
    assert orig["prepared"]!=other["prepared"]
    assert orig["result"]!=other["result"]
    changed=dict(orig,**{k:other[k] for k in ("prepared","inputs","result","output")})
    (a/"provenance.json").write_text(json.dumps(changed))
    # Actual completed-package recovery invokes finish before verify_output.
    # Even matching inputs and outputs cannot authorize another attempt.
    with builder.locked():
        with pytest.raises(ImageBuildError,match="producing|canonical|intent|binding"):
            b.provenance.finish(a,result=ar)
    assert len(calls)==4
    (a/"provenance.json").write_text(json.dumps(orig))
    with builder.locked():
        assert b.provenance.finish(a,result=ar)==orig


@pytest.mark.parametrize("cut",["empty","intent","before-rename"])
def test_interrupted_import_intent_preparation_retries_without_retention_hold(tmp_path,monkeypatch,cut):
    b,source,envelope,data,transfer,opts=fixture(tmp_path)
    original=migration.write_json
    rename=migration.os.rename
    discard=migration.discard_staging
    def write(path,value):
        path=Path(path)
        if path.parent.name.startswith(".preparing-") and path.name=="intent.json":
            if cut=="empty":
                raise OSError("intent cut")
            original(path,value)
            if cut=="intent":
                raise OSError("intent cut")
            return
        original(path,value)
    def cut_rename(a,z):
        if Path(a).name.startswith(".preparing-"):
            raise OSError("intent cut")
        return rename(a,z)
    def leave(path):
        if not Path(path).name.startswith(".preparing-"):
            discard(path)
    with monkeypatch.context() as m:
        m.setattr(migration,"write_json",write)
        m.setattr(migration,"discard_staging",leave)
        if cut=="before-rename":
            m.setattr(migration.os,"rename",cut_rename)
        with pytest.raises(OSError,match="intent cut"):
            invoke(b,envelope,data,opts)
    op,target=paths(b,source.generation)
    assert list(op.parent.glob(".preparing-*")) and not op.exists()
    receipt=invoke(b,envelope,data,opts)
    assert receipt["generation"]==source.generation
    assert not list(op.parent.glob(".preparing-*"))
    assert protected_generations(b.state)=={source.generation}


def test_publisher_link_interruption_reconciles_exact_alias(tmp_path,monkeypatch):
    reopen,b,source,target,receipt,_=selected_fixture(tmp_path)
    subject=receipt["approval"]["subject"]
    # Choose an exact mandatory artifact referenced by the original graph.
    from zog.image_build.artifact_roles import verification_requirements
    bundle=b.provenance.store.bundle([subject["provenance_root"]])
    required,_,_=verification_requirements(bundle,development=True)
    key=sorted(required)[0]
    artifact=b.provenance.root/"artifacts"/key[7:]
    raw=artifact.read_bytes()
    # Reproduce crash after the actual publisher links its digest name.
    # Temporarily remove the fixture's prior name; never affect a real store.
    artifact.unlink()
    original=Path.unlink
    def leave(self,*args,**kwargs):
        if self.parent==artifact.parent and self.name.startswith(".prepared-"):
            return
        return original(self,*args,**kwargs)
    with reopen().locked(),monkeypatch.context() as m:
        m.setattr(Path,"unlink",leave)
        provenance._publish_artifact(b.provenance.root,raw=raw,expected=key)
    assert artifact.stat().st_nlink==2
    aliases=[p for p in artifact.parent.glob(".prepared-*") if p.stat().st_ino==artifact.stat().st_ino]
    assert len(aliases)==1
    verify_lineage(reopen(),[],adopted_generation=source.generation,expected_approval_id=receipt["approval_id"])
    assert artifact.stat().st_nlink==1 and not aliases[0].exists()
    unknown=artifact.parent/"unknown-alias"
    os.link(artifact,unknown)
    with pytest.raises(ImageBuildError,match="alias|custody"):
        verify_lineage(reopen(),[],adopted_generation=source.generation,expected_approval_id=receipt["approval_id"])
    assert unknown.exists() and artifact.stat().st_nlink==2


def test_adopted_generation_capacity_holds_before_new_pipeline(tmp_path):
    reopen,b,source,target,receipt,calls=selected_fixture(tmp_path)
    builder=reopen(maximum_generations=2)
    first=builder.ensure(["fixture"],toolchain=builder._select(target))
    base=b.state/"image-build"
    generations=set((base/"generations").iterdir())
    pipelines=set((base/"pipelines").iterdir())
    attempts=set((base/"attempts").iterdir())
    assert len(generations)==2 and len(calls)==2
    assert builder.resume(first.manifest["inputs"]["adopted_pipeline"]).generation==first.generation
    with pytest.raises(ImageBuildError,match="generation capacity reached"):
        builder.ensure(["fixture"],toolchain=builder._select(first.root.parent))
    assert set((base/"generations").iterdir())==generations
    assert set((base/"pipelines").iterdir())==pipelines
    assert set((base/"attempts").iterdir())==attempts
    assert len(calls)==2
    assert protected_generations(b.state)=={source.generation,first.generation}


def test_exact_import_preparation_refuses_unknown_content(tmp_path,monkeypatch):
    b,source,envelope,data,transfer,opts=fixture(tmp_path)
    real=migration.write_json
    def cut(path,value):
        if Path(path).parent.name.startswith(".preparing-"):
            raise OSError("cut before intent")
        real(path,value)
    with monkeypatch.context() as m:
        m.setattr(migration,"write_json",cut)
        m.setattr(migration,"discard_staging",lambda p:None)
        with pytest.raises(OSError,match="cut before intent"):
            invoke(b,envelope,data,opts)
    journal,target=paths(b,source.generation)
    scratch,=journal.parent.glob(".preparing-*")
    (scratch/"unrecognized").write_text("retain")
    with pytest.raises(ImageBuildError,match="unexpected import preparation"):
        invoke(b,envelope,data,opts)
    assert (scratch/"unrecognized").read_text()=="retain" and not target.exists()
