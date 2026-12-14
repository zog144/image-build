"""Actual component-wheel publisher/consumer pending boundary, disposable CI.

The installation summary is a fixture, not real Host-install evidence.
No freshness stub, no current promotion, no grant or compilation.
"""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import uuid

from test_portable_authority import material


def test_actual_publisher_pending_and_verifier_hold(tmp_path):
    assert os.environ.get("GITHUB_ACTIONS")=="true"
    root=Path("/etc/zog/compiler-adoption")
    verifier=Path("/usr/libexec/zog/compiler-installation-verify-current")
    assert not root.exists() and not verifier.exists()
    # Disposable runner: make the protected parent exist, not the verifier.
    subprocess.run(["sudo","install","-d","-o","root","-g","root","-m","0755",str(verifier.parent)],check=True)
    subprocess.run(["sudo","install","-d","-o","root","-g","root","-m","0755",str(root)],check=True)
    evidence=Path("/etc/zog")/("portable-integration-"+uuid.uuid4().hex)
    subprocess.run(["sudo","install","-d","-o","root","-g","root","-m","0755",str(evidence)],check=True)
    b,source,target,approval,selector,_=material(tmp_path,evidence)
    descriptor=selector["installation"]
    summary=json.loads(Path(descriptor["evidence_path"]).read_bytes())
    subject=approval["subject"]
    interpreter=Path("/usr/bin/python3").resolve()
    decision=dict(schema=1,kind="zog-compiler-adoption-owner-decision-v1",
                  source_scope=subject["source_scope"],transfer_id=subject["transfer_id"],
                  destination_scope=subject["destination_scope"],generation=source.generation,
                  owner_selection=summary["owner_selection"],
                  approval_id=selector["selection"]["approval_id"],approval=approval,
                  provenance_config=json.loads(Path(selector["provenance_config"]["path"]).read_bytes()),
                  controller_config=json.loads(Path(selector["controller_config"]["path"]).read_bytes()),
                  installation=descriptor,installation_selection_sha256=summary["selection_sha256"],
                  package_dir=selector["package_dir"],interpreter=dict(path=str(interpreter),
                       sha256=hashlib.sha256(interpreter.read_bytes()).hexdigest()),
                  verifier_sha256="0"*64,fence_reference="disposable fixture, no actual authority")
    raw=json.dumps(decision,sort_keys=True,separators=(",",":")).encode()
    stage=tmp_path/"decision.json";stage.write_bytes(raw)
    protected=evidence/"owner-decision.json"
    subprocess.run(["sudo","install","-o","root","-g","root","-m","0400",str(stage),str(protected)],check=True)
    wheel=Path(os.environ["ZOG_PORTABLE_WHEEL_TARGET"])
    env=os.environ.copy()
    env["PYTHONPATH"]=os.pathsep.join([str(wheel)]+[p for p in env.get("PYTHONPATH","").split(os.pathsep)
                           if p and p!=str(Path.cwd()/"src")])
    env["PYTHONDONTWRITEBYTECODE"]="1"
    def module(name):
        path=subprocess.check_output([sys.executable,"-B","-c",f"import {name} as m; print(m.__file__)"],
                                    cwd=tmp_path,env=env,text=True).strip()
        assert Path(path).is_relative_to(wheel)
    module("zog.image_build");module("zog.host_deploy.compiler_adoption_authority")
    def publisher(*args):
        return subprocess.run(["sudo","env","PYTHONPATH="+env["PYTHONPATH"],sys.executable,"-B","-m",
                          "zog.host_deploy.compiler_adoption_authority",*map(str,args)],
                          cwd=tmp_path,capture_output=True,text=True)
    published=publisher("prepare",protected,"--expected-decision-sha256",hashlib.sha256(raw).hexdigest())
    assert published.returncode==0,published.stderr
    pending=json.loads(published.stdout)
    assert pending["phase"]=="pending" and pending["selection"]==selector["selection"]
    assert json.loads((root/"current.json").read_bytes())==pending
    read=subprocess.run([sys.executable,"-B","-m","zog.image_build","--package-dir",pending["package_dir"],
                   "--state-dir",pending["state_path"],"--provenance-config",pending["provenance_config"]["path"],
                   "--controller-config",pending["controller_config"]["path"],
                   "--protected-adoption-selection",str(root/"current.json"),"--integrity-policy","development",
                   "--compilation-environment","shared","generation-select",source.generation],
                   cwd=tmp_path,env=env,capture_output=True,text=True)
    assert read.returncode!=0 and "wrong phase" in read.stderr,read.stderr
    refused=publisher("complete")
    assert refused.returncode!=0 and verifier.name in refused.stderr,refused.stderr
    assert json.loads((root/"current.json").read_bytes())==pending
    assert not (b.state/"image-build/imports"/source.generation/"adoption.json").exists()
    assert not (b.state/"image-build/active").exists()
    invalidated=publisher("invalidate")
    assert invalidated.returncode==0,invalidated.stderr
    assert not (root/"current.json").exists()
    print("ACTUAL_PUBLISHER_PENDING_HOLD: installed component CLI schema accepted; pending admission refused; missing real verifier prevented receipt/promotion; invalidation succeeded")
