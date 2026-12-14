"""Protected current-selection consumer fixture, no live installation or grant."""
import hashlib
import json
import os
import stat
from pathlib import Path
from types import SimpleNamespace

import pytest

from zog.image_build import ImageBuild
from zog.image_build.errors import ImageBuildError
from zog.image_build.integrity import DEVELOPMENT
from zog.image_build.metadata import identity
from zog.image_build import portable_authority as authority
from zog.image_build.portable_adoption import inspect_adoption, adopt, verify_lineage
from test_portable_adoption import prepared
from test_portable_import import paths


def material(tmp_path):
    b,source,transfer,opts=prepared(tmp_path)
    op,target=paths(b,source.generation)
    subject=inspect_adoption(b,source.generation,**opts)
    p=tmp_path/"authority"
    p.mkdir()
    def write(name,value):
        path=p/name
        path.write_text(json.dumps(value))
        return dict(path=str(path),sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    summary=dict(schema=1,kind="zog-compiler-destination-installation-evidence-v1",
                 host_id="host-b",project_id="project-b",installation_id="installation-selected",
                 purpose="ordinary-compiler-input",result="observed-matches-selected-installation",
                 boot_id=authority._boot(),execution_authorized=False,grant_authorized=False,
                 native_compiler_accepted=False,
                 owner_selection=dict(project_path=str(b.state.parent),state_path=str(b.state),
                    project_owner=opts["destination_owner"],controller_peer=opts["controller_peer"]),
                 backing={k:subject["backing"][k] for k in ("project","state")},
                 reports={k:{} for k in ("accounts","storage","runtime","services","journal","identity","fence")})
    ref=write("installation.json",summary)
    descriptor=dict(identity=summary["installation_id"],evidence_path=ref["path"],evidence_sha256=ref["sha256"])
    opts=dict(opts,installation=descriptor)
    subject=inspect_adoption(b,source.generation,**opts)
    approval=dict(schema=1,kind="portable-generation-adoption-approval-v1",subject=subject,authority="fixture independent owner")
    selector=dict(schema=1,kind=authority.KIND,phase="pending",boot_id=authority._boot(),
                  state_path=str(b.state),package_dir=str(b.package_dir.resolve()),
                  selection=dict(generation=source.generation,approval_id=identity(approval)),
                  approval=write("approval.json",approval),installation=descriptor,
                  provenance_config=write("provenance.json",b.provenance.configuration()),
                  controller_config=write("controller.json",dict(project_root=str(b.state.parent),
                    socket_path=str(tmp_path/"unused.sock"),startup_timeout_seconds=10,
                    execution_timeout_seconds=10,termination_grace_seconds=2,wait_timeout_seconds=1,
                    transport_timeout_seconds=10,resource_limits={"thread-count-maximum":64,"memory-maximum-bytes":1073741824})))
    current=p/"current.json"
    current.write_text(json.dumps(selector))
    return b,source,target,approval,selector,current


def test_protected_pending_and_current_phase_and_drift(tmp_path,monkeypatch):
    b,source,target,approval,selector,current=material(tmp_path)
    # The ordinary test worker owns tmp_path, so actual custody must refuse.
    with pytest.raises(ImageBuildError,match="authority custody"):
        authority.protected_bytes(current)
    # Isolate the custody check only for schema/phase/drift tests.
    monkeypatch.setattr(authority,"protected_bytes",lambda path,maximum=authority.MAX_ENVELOPE:Path(path).read_bytes())
    def load():
        return authority.CurrentSelection(current,state=b.state,package_dir=b.package_dir,
                  provenance_path=selector["provenance_config"]["path"],controller_path=selector["controller_config"]["path"])
    def builder(selected):
        return ImageBuild(package_dir=b.package_dir,state_dir=b.state,provenance=b.provenance,
                  integrity_policy=DEVELOPMENT,compiler_adoption=selector["selection"],adoption_authority=selected)
    pending=load()
    with pytest.raises(ImageBuildError,match="wrong phase"):
        pending.recheck(phase="current")
    receipt=adopt(builder(pending),source.generation,approval=approval,expected_approval_id=identity(approval))
    with pytest.raises(ImageBuildError,match="wrong phase"):
        builder(pending)._select(target)
    selector["phase"]="current"
    current.write_text(json.dumps(selector))
    selected=load()
    assert builder(selected)._select(target).generation==source.generation
    with pytest.raises(ImageBuildError,match="wrong phase"):
        adopt(builder(selected),source.generation,approval=approval,expected_approval_id=identity(approval))
    # Current selection disappears/revokes or changes under a running caller.
    selector["phase"]="pending"
    current.write_text(json.dumps(selector))
    with pytest.raises(ImageBuildError,match="changed or wrong phase"):
        builder(selected)._select(target)
    selector["phase"]="current"
    current.write_text(json.dumps(selector))
    Path(selector["controller_config"]["path"]).write_text("{}")
    with pytest.raises(ImageBuildError,match="digest differs"):
        builder(selected)._select(target)


@pytest.mark.parametrize("uid,mode,links",[(1,0o100444,1),(0,0o100664,1),(0,0o100444,2)])
def test_authority_custody_refuses(uid,mode,links):
    with pytest.raises(ImageBuildError,match="authority custody"):
        authority._trusted(SimpleNamespace(st_uid=uid,st_mode=mode,st_nlink=links),False)
