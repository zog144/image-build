"""ACL-free search-only ancestor regression, in disposable Linux CI only.

The CI runner publishes fixture evidence as root; the consumer subprocesses
permanently drop to the selected numeric UID/GID with no supplementary groups.
No sudo permission, ACL, or root capability is granted to those subprocesses.
"""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

import pytest

OWNER = 24201


def worker(operation, prefix, *args):
    from zog.image_build import ImageBuild, portable_authority as authority
    from zog.image_build.integrity import DEVELOPMENT
    from zog.image_build.metadata import identity
    from zog.image_build.provenance import Provenance

    assert os.getresuid() == os.getresgid() == (OWNER,) * 3
    assert not os.getgroups()
    assert int(next(line.split()[1] for line in Path("/proc/self/status").read_text().splitlines()
                    if line.startswith("CapEff:")),16) == 0
    assert Path(sys.modules["zog.image_build"].__file__).is_relative_to(
        Path(os.environ["ZOG_PORTABLE_WHEEL_TARGET"]))
    protected = prefix / "authority"
    current = protected / "current.json"
    if operation == "prepare":
        from test_portable_authority import material, prepared_filesystem, LOCAL_RECORD
        from test_compiler_extension import write_recipes
        b,source,transfer,opts = prepared_filesystem(prefix)
        package,p = write_recipes(prefix,b.state)
        b = ImageBuild(package_dir=package,state_dir=b.state,provenance=p,
                       integrity_policy=DEVELOPMENT)
        material(prefix,prepared_fixture=(b,source,transfer,opts),record_updates=LOCAL_RECORD)
        return {"generation":source.generation}

    if operation == "probe":
        return authority._bound({"path":str(prefix / args[0]),"sha256":args[1]},int(args[2]))

    # Real search permissions, not merely a mode-bit or mocked open assertion.
    assert prefix.stat().st_uid == prefix.stat().st_gid == 0
    assert prefix.stat().st_mode & 0o7777 == 0o701
    assert "system.posix_acl_access" not in os.listxattr(prefix)
    with pytest.raises(PermissionError):
        os.listdir(prefix)
    selector = json.loads(current.read_bytes())
    common = [sys.executable,"-B","-m","zog.image_build",
              "--state-dir",selector["state_path"],"--package-dir",selector["package_dir"],
              "--provenance-config",selector["provenance_config"]["path"],
              "--controller-config",selector["controller_config"]["path"],
              "--protected-adoption-selection",str(current),"--integrity-policy","development",
              "--compilation-environment","shared","--extend-compiler"]
    def cli(*argv,success=True):
        result = subprocess.run(common+list(map(str,argv)),capture_output=True,text=True)
        if success:
            assert result.returncode == 0,result.stderr
            return json.loads(result.stdout)
        assert result.returncode != 0
        return result.stderr

    aid = selector["selection"]["approval_id"]
    generation = selector["selection"]["generation"]
    if operation in ("adopt","reapprove"):
        assert "wrong phase" in cli("generation-select",generation,success=False)
        receipt = cli("generation-"+operation,generation,"--approval",
                      selector["approval"]["path"],"--expected-approval-id",aid)
        assert receipt["approval_id"] == aid
        if operation == "reapprove":
            # Exact pending receipt replay must be idempotent.
            assert cli("generation-reapprove",generation,"--approval",
                       selector["approval"]["path"],"--expected-approval-id",aid) == receipt
        return receipt

    if operation == "build":
        from test_shared_compilation import FixtureController
        from zog.image_build.runner import BoxControlRunner, BuildExecutionResult
        import shutil

        selected = authority.CurrentSelection(current,state=selector["state_path"],
            package_dir=selector["package_dir"],provenance_path=selector["provenance_config"]["path"],
            controller_path=selector["controller_config"]["path"])
        p = Provenance.from_configuration(selector["state_path"],selected.provenance)
        builder = ImageBuild(package_dir=selector["package_dir"],state_dir=selector["state_path"],
                    provenance=p,integrity_policy=DEVELOPMENT,compilation_environment="shared",
                    compiler_adoption=selector["selection"],adoption_authority=selected,extend_compiler=True)
        target = builder.state/"image-build/generations"/generation
        compiler = builder._select(target)
        chain = cli("generation-select",generation)["compiler_lineage"]
        assert chain["approval_id"] == aid and chain["schema"] == 2
        plan = cli("plan-shared",target,"alpha")
        assert plan["compiler_lineage"] == chain and plan["extend_compiler"] is True
        # Same protected producer admission as native build, with the existing
        # disposable shared controller adapter. Execute the actual imported
        # GCC driver; host cc1/linker are intentional fixture dependencies.
        class Control(FixtureController):
            def execute_for_attempt(self,req,checkpoint):
                phase,name = req.command
                assert name == "alpha" and os.geteuid() == OWNER
                if phase == "compile":
                    cc1 = Path(subprocess.check_output(["gcc","-print-prog-name=cc1"],text=True).strip())
                    subprocess.run([str(self.root/"usr/bin/gcc"),"-B"+str(cc1.parent)+"/",
                        "-fPIC","-shared",str(req.source/"source.c"),"-o",str(req.source/"libalpha.so")],
                        check=True)
                else:
                    dest = req.output/"usr/lib/libalpha.so"
                    dest.parent.mkdir(parents=True,exist_ok=True)
                    shutil.copy2(req.source/"libalpha.so",dest)
                    header = req.output/"usr/include/alpha.h"
                    header.parent.mkdir(parents=True,exist_ok=True)
                    header.write_text("int alpha(void);\n")
                return BuildExecutionResult("fixture","search-only-"+phase,0,True,"journal")
        control = Control(builder.state/"search-only-controller",compiler,DEVELOPMENT,"shared")
        builder.runner = BoxControlRunner(execute=control)
        result = builder.ensure(["alpha"],toolchain=compiler,shared_open_plan=plan)
        assert control.copies == 1 and control.integrated == ["alpha"]
        assert set(result.manifest["packages"]) == {"fixture","alpha"}
        assert (result.root/"usr/lib/libalpha.so").read_bytes()[:4] == b"\x7fELF"
        assert builder._select(result.root.parent).generation == result.generation
        next_plan = cli("plan-shared",result.root.parent,"beta")
        assert next_plan["compiler_lineage"]["approval_id"] == aid
        assert next_plan["compiler_lineage"]["local_roots"] == [result.manifest["build_record"]["record"]]
        return {"generation":result.generation,"approval_id":aid,"uid":os.geteuid(),
                "packages":sorted(result.manifest["packages"]),"next_plan":next_plan["opening"]["package_order"]}
    raise AssertionError(operation)


@pytest.mark.skipif(os.environ.get("ZOG_SEARCH_ONLY_AUTHORITY")!="1",
                    reason="explicit disposable hosted privileged fixture")
def test_search_only_protected_reapproval_and_compilation(tmp_path):
    import uuid
    import shutil
    import tempfile
    import time
    from zog.image_build.metadata import identity

    base = Path("/etc/zog")/("search-only-ci-"+uuid.uuid4().hex)
    prefix = base/"prefixes"
    protected = prefix/"authority"
    def admin(*args):
        return subprocess.check_output(["sudo","-n",*map(str,args)],text=True)
    env = os.environ.copy()
    # The GitHub runner's home is private; stage only the exact installed
    # wheel, test sources and selected dependency import paths outside it.
    # No ACL or mode change to the checkout or the authority fixture.
    inputs = Path(tempfile.mkdtemp(prefix="zog-search-only-inputs-",dir="/tmp"))
    inputs.chmod(0o755)
    wheel = inputs/"wheel"
    shutil.copytree(env["ZOG_PORTABLE_WHEEL_TARGET"],wheel)
    tests = inputs/"tests"
    shutil.copytree(Path(__file__).parent,tests,ignore=shutil.ignore_patterns("__pycache__"))
    deps = []
    for i,source in enumerate(env.get("PYTHONPATH","").split(os.pathsep)):
        if source and Path(source).resolve()!=Path.cwd()/"src":
            dest = inputs/("dep-"+str(i))
            shutil.copytree(source,dest,ignore=shutil.ignore_patterns("__pycache__"))
            deps.append(str(dest))
    env["PYTHONPATH"] = os.pathsep.join([str(wheel),str(tests),*deps])
    def run(operation,*args,refusal=None):
        result = subprocess.run(["sudo","-n","env","PATH="+env["PATH"],
            "PYTHONPATH="+env["PYTHONPATH"],"ZOG_PORTABLE_WHEEL_TARGET="+str(wheel),
            "setpriv","--reuid="+str(OWNER),"--regid="+str(OWNER),"--clear-groups",
            "--no-new-privs",sys.executable,"-B",str(tests/Path(__file__).name),operation,str(prefix),*map(str,args)],
            cwd=inputs,capture_output=True,text=True)
        if refusal is not None:
            assert result.returncode != 0 and refusal in result.stderr,result.stderr
            return
        assert result.returncode == 0,result.stderr
        return json.loads(result.stdout.splitlines()[-1])
    def put(path,value):
        temp = tmp_path/"staged.json"
        raw = json.dumps(value).encode()
        temp.write_bytes(raw)
        admin("install","-o","root","-g","root","-m","0444",temp,path)
        return hashlib.sha256(raw).hexdigest()
    def read(path):
        return json.loads(admin("cat",path))
    admin("install","-d","-o","root","-g","root","-m","0755",base)
    try:
        admin("install","-d","-o",OWNER,"-g",OWNER,"-m","0700",prefix)
        assert run("prepare")["generation"]
        admin("chown","-R","root:root",protected)
        admin("chmod","0755",protected)
        admin("find",protected,"-type","f","-exec","chmod","0444","{}","+")
        admin("chown","root:root",prefix)
        admin("chmod","0701",prefix)
        old = run("adopt")
        selector = read(protected/"current.json")
        approval = dict(old["approval"],
                        authority="fixture independent reapproval",predecessor_approval_id=old["approval_id"],
                        predecessor_receipt=identity(old))
        # Same custody still requires a genuinely new observation. Publish
        # a distinct fixture installation summary, retaining the original bytes.
        prior = selector["installation"]
        summary = read(prior["evidence_path"])
        summary["observed_at"] = int(time.time())
        summary_path = protected/"installation-renewed.json"
        descriptor = dict(prior,evidence_path=str(summary_path),
                          evidence_sha256=put(summary_path,summary))
        selector["installation"] = descriptor
        approval["subject"] = dict(approval["subject"],installation=descriptor)
        # Publish the new exact protected approval and pending selector as root.
        from zog.image_build.portable_adoption import REAPPROVAL
        approval["kind"] = REAPPROVAL
        new = protected/"reapproval.json"
        selector["approval"] = dict(path=str(new),sha256=put(new,approval))
        selector["selection"]["approval_id"] = identity(approval)
        put(protected/"current.json",selector)
        receipt = run("reapprove")
        assert receipt["approval_id"] == identity(approval)
        selector["phase"] = "current"
        put(protected/"current.json",selector)
        observed = run("build")
        assert observed["uid"] == OWNER and observed["approval_id"] == receipt["approval_id"]
        print("SEARCH_ONLY_PROTECTED_REAPPROVAL_BUILD_PASS",json.dumps(observed,sort_keys=True))

        probe = protected/"probe.json"
        sha = put(probe,{"fixture":"readable"})
        assert run("probe","authority/probe.json",sha,4096) == {"fixture":"readable"}
        run("probe","authority/probe.json","0"*64,4096,refusal="protected file digest differs")
        run("probe","authority/probe.json",sha,1,refusal="authority record exceeds bound")
        admin("chmod","0400",probe)
        run("probe","authority/probe.json",sha,4096,refusal="PermissionError")
        admin("chmod","0664",probe)
        run("probe","authority/probe.json",sha,4096,refusal="writable or untrusted authority custody")
        admin("chmod","0444",probe)
        admin("chown",OWNER,probe)
        run("probe","authority/probe.json",sha,4096,refusal="writable or untrusted authority custody")
        admin("chown","root:root",probe)
        admin("ln",probe,protected/"hard.json")
        run("probe","authority/probe.json",sha,4096,refusal="writable or untrusted authority custody")
        admin("rm",protected/"hard.json")
        admin("ln","-s",probe,protected/"link.json")
        run("probe","authority/link.json",sha,4096,refusal="authority path must be canonical absolute")
        admin("ln","-s",protected,prefix/"redirect")
        run("probe","redirect/probe.json",sha,4096,refusal="authority path must be canonical absolute")
        admin("chmod","0721",prefix)
        run("probe","authority/probe.json",sha,4096,refusal="writable or untrusted authority custody")
        admin("chmod","0700",prefix)
        run("probe","authority/probe.json",sha,4096,refusal="PermissionError")
        admin("chmod","0701",prefix)
        admin("chown",OWNER,prefix)
        run("probe","authority/probe.json",sha,4096,refusal="writable or untrusted authority custody")
        admin("chown","root:root",prefix)
        assert run("probe","authority/probe.json",sha,4096) == {"fixture":"readable"}
    finally:
        admin("rm","-rf",base)
        shutil.rmtree(inputs)


if __name__ == "__main__":
    print(json.dumps(worker(sys.argv[1],Path(sys.argv[2]),*sys.argv[3:])))
