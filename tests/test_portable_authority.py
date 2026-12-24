"""Protected current-selection consumer fixture, no live installation or grant."""
import hashlib
import json
import os
import platform
import time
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


LOCAL_RECORD = dict(host_identity_reference=None,host_public_fingerprint=None,
                    fresh_identity_binding_sha256=None)


def producer_local_record(write,installed,installation,owner):
    """Call exact pinned Host-install local_installation, with controlled readbacks.

    The fixture stands in for independently protected native record/STATE reads,
    never for the producer's record construction or the consumer's validation.
    """
    from contextlib import nullcontext
    from unittest.mock import patch
    from zog.host_install import compiler_installation_evidence as observer, state_inspect
    assert Path(observer.__file__).resolve().is_relative_to(
        Path(os.environ["ZOG_HOST_INSTALL_SOURCE"]).resolve())
    selection=dict(installation_id=installation["installation_id"],owner_selection=owner)
    volume="fixture-state-volume"
    association=write("state-association.json",dict(schema=1,
        installation_id=installation["installation_id"],state_volume_id=volume,owner_selection=owner))
    record_ref=dict(path="/etc/zog/host-install/installation.json",sha256=installed["sha256"])
    # Preserve the native producer's canonical record name but use only
    # explicitly selected disposable fixture bytes, never real /etc STATE.
    def readback(ref):
        assert ref in (record_ref,association)
        selected=installed if ref==record_ref else association
        raw=Path(selected["path"]).read_bytes()
        assert hashlib.sha256(raw).hexdigest()==ref["sha256"]
        return raw,dict(ref)
    bundle=dict(installation=installation,bootstrap={"state":{"state_volume_id":volume}})
    observation=SimpleNamespace(bundle=bundle,recheck=lambda:None)
    cfg=dict(record=record_ref,host_reference=None,state_reference=association)
    with patch.object(observer,"bound",side_effect=readback), \
            patch.object(state_inspect,"inspect_live",return_value=nullcontext(observation)):
        record,details=observer.local_installation(cfg,selection)
    assert details["scope"]=="local-installation-only"
    assert {k:record[k] for k in LOCAL_RECORD}==LOCAL_RECORD
    print("PINNED_HOST_INSTALL_LOCAL_RECORD",json.dumps(sorted(record)))
    return record,details


def material(tmp_path,protected_dir=None,*,prepared_fixture=None,record_updates=None,record_omit=(),
             producer_local=False):
    b,source,transfer,opts=prepared(tmp_path) if prepared_fixture is None else prepared_fixture
    op,target=paths(b,source.generation)
    subject=inspect_adoption(b,source.generation,**opts)
    p=protected_dir if protected_dir is not None else tmp_path/"authority"
    if protected_dir is None:
        p.mkdir()
    def write(name,value):
        path=p/name
        if protected_dir is None:
            path.write_text(json.dumps(value))
        else:
            import subprocess
            temp=tmp_path/("stage-"+name)
            temp.write_text(json.dumps(value))
            subprocess.run(["sudo","install","-o","root","-g","root","-m","0444",str(temp),str(path)],check=True)
        return dict(path=str(path),sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    reports={}
    for role in ("accounts","storage","runtime","services","journal","identity","fence"):
        if producer_local and role=="identity":
            continue
        ref=write(role+".json",{"fixture":role})
        reports[role]=dict(ref,size=Path(ref["path"]).stat().st_size)
    installation=dict(record_id="00000000-0000-4000-8000-000000000001",
                      installation_id="installation-selected")
    installed=write("installed-record.json",installation)
    owner=dict(project_path=str(b.state.parent),state_path=str(b.state),
        project_owner=list(opts["destination_owner"]),controller_peer=list(opts["controller_peer"]),
        state_backing=dict(backend="root-directory",filesystem_uuid="fixture",partition_uuid="fixture",
                           device_identity="fixture",mount_path="/",mount_root="/"))
    if producer_local:
        assert record_updates is None and not record_omit
        record,details=producer_local_record(write,installed,installation,owner)
        ref=write("identity.json",details)
        reports["identity"]=dict(ref,size=Path(ref["path"]).stat().st_size)
    else:
        record=dict(installed,record_id=installation["record_id"],
                    host_identity_reference="/run/host-install/identity-consumed.json",
                    host_public_fingerprint="2"*64,state_identity_reference="/etc/zog/compiler-state.json")
        if record_updates is not None:
            record.update(record_updates)
        for key in record_omit:
            del record[key]
    summary=dict(schema=1,kind="zog-compiler-destination-installation-evidence-v1",
                 observed_at=int(time.time()),architecture=platform.machine(),selection_sha256="1"*64,
                 installation_record=record,
                 host_id="host-b",project_id="project-b",installation_id="installation-selected",
                 purpose="ordinary-compiler-input",result="observed-matches-selected-installation",
                 boot_id=authority._boot(),execution_authorized=False,grant_authorized=False,
                 native_compiler_accepted=False,
                 owner_selection=owner,
                 backing={k:subject["backing"][k] for k in ("project","state")},
                 reports=reports)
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
    current=Path(write("current.json",selector)["path"])
    return b,source,target,approval,selector,current


@pytest.mark.parametrize("record_updates",[{},LOCAL_RECORD,
    {"fresh_identity_binding_sha256":None},{"fresh_identity_binding_sha256":"3"*64}],
    ids=["legacy","local-null","existing-identity","fresh-identity"])
def test_protected_pending_and_current_phase_and_drift(tmp_path,monkeypatch,record_updates):
    b,source,target,approval,selector,current=material(tmp_path,record_updates=record_updates)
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
    # A different record identity/binding cannot be substituted under the
    # previously approved descriptor even when its new shape is valid.
    evidence=Path(selector["installation"]["evidence_path"])
    raw=evidence.read_bytes()
    changed=json.loads(raw)
    changed["installation_record"]["record_id"]="00000000-0000-4000-8000-000000000002"
    evidence.write_text(json.dumps(changed))
    with pytest.raises(ImageBuildError,match="protected file digest differs"):
        selected.recheck(phase="current")
    with pytest.raises(ImageBuildError,match="destination installation evidence changed"):
        builder(selected)._select(target)
    evidence.write_bytes(raw)
    Path(selector["controller_config"]["path"]).write_text("{}")
    with pytest.raises(ImageBuildError,match="digest differs"):
        builder(selected)._select(target)


@pytest.mark.parametrize("updates,omit,reason",[
    ({"unexpected":None},(),"installation record reference differs"),
    (LOCAL_RECORD,("record_id",),"installation record reference differs"),
    ({"fresh_identity_binding_sha256":"not-a-digest"},(),"invalid SHA256 identity"),
    (dict(LOCAL_RECORD,fresh_identity_binding_sha256="3"*64),(),"installation record identity binding differs"),
    ({"host_identity_reference":None},(),"installation record identity binding differs"),
    ({"host_public_fingerprint":None},(),"installation record identity binding differs"),
    ({"record_id":None},(),"installation record identity differs"),
    ({"state_identity_reference":None},(),"installation record identity differs"),
])
def test_installation_record_refusal_before_adoption(tmp_path,monkeypatch,updates,omit,reason):
    b,source,target,approval,selector,current=material(
        tmp_path,record_updates=updates,record_omit=omit)
    monkeypatch.setattr(authority,"protected_bytes",lambda path,maximum=authority.MAX_ENVELOPE:Path(path).read_bytes())
    with pytest.raises(ImageBuildError,match=reason):
        authority.CurrentSelection(current,state=b.state,package_dir=b.package_dir,
            provenance_path=selector["provenance_config"]["path"],controller_path=selector["controller_config"]["path"])
    assert not (paths(b,source.generation)[0]/"adoption.json").exists()


def prepared_filesystem(tmp_path):
    """Small actual filesystem-only transfer, with no historical store available."""
    import io
    import shutil
    from zog.image_build import filesystem_transfer
    from zog.image_build.compiler_baseline import stage
    from zog.image_build.provenance import Provenance
    from test_portable_generation import OWNER, SCOPE
    from test_compiler_extension import real_compiler_origin
    origin,source,_=real_compiler_origin(tmp_path)
    shutil.rmtree(origin.provenance.root)
    envelope=tmp_path/"filesystem-metadata"
    stream=io.BytesIO()
    transfer=filesystem_transfer.export(origin.builder.state,source.generation,envelope,stream,source_owner=OWNER)
    state=tmp_path/"destination"/"state"
    state.mkdir(parents=True)
    staging=state.parent/"staging"
    stream.seek(0)
    filesystem_transfer.receive(envelope,staging,stream,expected_id=transfer["transfer_id"],destination_owner=OWNER)
    pin=Provenance.capture_pin(state,origin.original,repository="fixture:catalogue",
        revision="1"*40,repository_path="pins/2026-10-01/commit-pin.py")
    p=Provenance(state,host_id="host-b",project_id="project-b",pin=pin)
    b=ImageBuild(package_dir=origin.builder.package_dir,state_dir=state,provenance=p,integrity_policy=DEVELOPMENT)
    stage(b,staging,expected_id=transfer["transfer_id"],expected_source=SCOPE,destination_owner=OWNER)
    evidence=tmp_path/"installed-readback.json"
    evidence.write_text(json.dumps(dict(host_id="host-b",installation_id="fixture")))
    opts=dict(expected_transfer_id=transfer["transfer_id"],destination_owner=OWNER,controller_peer=OWNER,
              installation=dict(identity="fixture",evidence_path=str(evidence),
                                evidence_sha256=hashlib.sha256(evidence.read_bytes()).hexdigest()))
    return b,source,transfer,opts


@pytest.mark.parametrize("uid,mode,links",[(1,0o100444,1),(0,0o100664,1),(0,0o100444,2)])
def test_authority_custody_refuses(uid,mode,links):
    with pytest.raises(ImageBuildError,match="authority custody"):
        authority._trusted(SimpleNamespace(st_uid=uid,st_mode=mode,st_nlink=links),False)


@pytest.mark.skipif(not os.environ.get("ZOG_PORTABLE_WHEEL_TARGET"),reason="explicit disposable hosted wheel test")
@pytest.mark.parametrize("filesystem_only",[False,True],ids=["legacy","local-filesystem-baseline"])
def test_installed_cli_consumes_root_owned_current_selector(tmp_path,filesystem_only):
    """Actual component-wheel CLI, pinned companion sources, disposable CI only."""
    import subprocess
    import sys
    import uuid
    target_dir=Path(os.environ["ZOG_PORTABLE_WHEEL_TARGET"]).resolve()
    protected=Path("/etc/zog")/("portable-ci-"+uuid.uuid4().hex)
    subprocess.run(["sudo","install","-d","-o","root","-g","root","-m","0755",str(protected)],check=True)
    b,source,target,approval,selector,current=material(tmp_path,protected,
        prepared_fixture=prepared_filesystem(tmp_path) if filesystem_only else None,
        producer_local=filesystem_only)
    if filesystem_only:
        assert approval["subject"]["mode"]=="filesystem-only"
        assert approval["subject"]["baseline"]["historical_production"]=="unverified"
    env=os.environ.copy()
    env["PYTHONPATH"]=os.pathsep.join([str(target_dir)]+[p for p in env.get("PYTHONPATH","").split(os.pathsep)
                        if p and p!=str(Path.cwd()/"src")])
    env["PYTHONDONTWRITEBYTECODE"]="1"
    module=subprocess.check_output([sys.executable,"-B","-c","import zog.image_build; print(zog.image_build.__file__)"],
                                   cwd=tmp_path,env=env,text=True).strip()
    assert Path(module).is_relative_to(target_dir)
    common=[sys.executable,"-B","-m","zog.image_build","--package-dir",str(b.package_dir),
            "--state-dir",str(b.state),"--provenance-config",selector["provenance_config"]["path"],
            "--controller-config",selector["controller_config"]["path"],
            "--protected-adoption-selection",str(current),"--integrity-policy","development",
            "--compilation-environment","shared"]
    def run(*args,success=True):
        result=subprocess.run(common+list(map(str,args)),cwd=tmp_path,env=env,
                              capture_output=True,text=True)
        if success:
            assert result.returncode==0,result.stderr
            return json.loads(result.stdout)
        assert result.returncode!=0
        return result.stderr
    assert "wrong phase" in run("generation-select",source.generation,success=False)
    receipt=run("generation-adopt",source.generation,"--approval",selector["approval"]["path"],
                "--expected-approval-id",selector["selection"]["approval_id"])
    selector["phase"]="current"
    temp=tmp_path/"new-current.json"
    temp.write_text(json.dumps(selector))
    subprocess.run(["sudo","install","-o","root","-g","root","-m","0444",str(temp),str(current)],check=True)
    selected=run("generation-select",source.generation)
    assert selected["activated"] is False
    assert selected["compiler_lineage"]["adoption_receipt"]==identity(receipt)
    if filesystem_only:
        assert selected["compiler_lineage"]["schema"]==2
        assert selected["compiler_lineage"]["baseline_id"]==approval["subject"]["baseline_id"]
    else:
        plan=run("plan-shared",target,"fixture")
        assert plan["compiler_lineage"]==selected["compiler_lineage"]
    assert not (b.state/"image-build/active").exists()
    # No controller calls. The protected grant and native runtime are not present.
    report=run("generation-lineage",source.generation)
    assert report["compiler_lineage"]==selected["compiler_lineage"]
    selector["boot_id"]="stale-boot"
    temp.write_text(json.dumps(selector))
    subprocess.run(["sudo","install","-o","root","-g","root","-m","0444",str(temp),str(current)],check=True)
    assert "stale or wrong Project" in run("generation-select",source.generation,success=False)
