"""A real hosted C toolchain in a transferred root, not a native Zog Host.

Compile and link inside a chroot of the disposable shared-root fixture.
No host cc1, linker, system headers or dynamic libraries are used at execution.
The distro-derived toolchain is fixture input only, not Fonts acceptance.
"""
import hashlib
import json
import os
import platform
import re
import shutil
import stat
import subprocess
import tempfile
from pathlib import Path

import pytest

from zog.image_build import ImageBuild
from zog.image_build.errors import ImageBuildError
from zog.image_build.integrity import DEVELOPMENT
from zog.image_build.metadata import identity
from zog.image_build.portable_adoption import adopt, inspect_adoption
from zog.image_build.portable_generation import export
from zog.image_build.portable_import import import_generation
from zog.image_build.portable_retention import protected_generations
from zog.image_build.provenance import Provenance
from zog.image_build.runner import BoxControlRunner, BuildExecutionResult
from test_provenance import Scenario
from test_generation_provenance import promoted_fixture
from test_shared_compilation import FixtureController
from test_portable_reapproval import successor


def run(*args, **kw):
    return subprocess.check_output(list(map(str,args)),text=True,**kw).strip()


def actual_toolchain(root):
    """Retain the concrete x86_64 C compile/link/run closure from this fixture."""
    gcc=shutil.which("gcc")
    if not gcc or platform.machine()!="x86_64":
        pytest.fail("hosted fixture requires x86_64 GCC")
    def capture(source,destination=None):
        source=Path(os.path.normpath(source))
        dst=root/str(destination or source).lstrip("/")
        if dst.exists():
            return
        dst.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(source,dst)
        dst.chmod(stat.S_IMODE(source.stat().st_mode))
    def linked(executable,destination=None):
        capture(executable,destination)
        for path in re.findall(r"(?<!\S)/[^\s()]+",run("ldd",executable)):
            capture(path)
    linked(gcc,"/usr/bin/gcc")
    capture(gcc,"/usr/bin/cc")
    triplet=run(gcc,"-dumpmachine")
    for name in ("cc1","collect2"):
        tool=run(gcc,"-print-prog-name="+name)
        assert Path(tool).is_absolute()
        linked(tool)
    for name in ("as","ld"):
        linked(shutil.which(name),"/usr/bin/"+name)
        prefixed=shutil.which(triplet+"-"+name)
        if prefixed:
            linked(prefixed,"/usr/bin/"+triplet+"-"+name)
    for name in ("libgcc.a","libgcc_eh.a","libgcc_s.so","libgcc_s.so.1",
                 "liblto_plugin.so","crtbeginS.o","crtendS.o","crtbegin.o","crtend.o",
                 "Scrt1.o","crt1.o","crti.o","crtn.o","libc.so","libc_nonshared.a"):
        path=run(gcc,"-print-file-name="+name)
        assert Path(path).is_absolute(),(name,path)
        capture(path)
        # glibc's linker script names the dynamic loader and runtime by
        # absolute rootfs paths. Retain those actual paths as well.
        if name=="libc.so":
            for p in re.findall(r"/[^\s()]+",Path(path).read_text()):
                if Path(p).is_file():
                    capture(p)
    includes=run(gcc,"-M","-x","c","-",input="#include <stdio.h>\n#include <stdint.h>\n")
    for p in re.findall(r"(?<!\S)/[^\s\\]+",includes):
        capture(p)
    assert (root/"usr/include/stdio.h").is_file()
    return Path(run(gcc,"-print-prog-name=cc1")).relative_to("/").as_posix()


def write_recipes(tmp, state):
    package=tmp/"package";package.mkdir()
    monthly=dict(schema=1,date="2026-10-01",packages={})
    selected=dict(schema=1,date=monthly["date"],packages={})
    codes={
        "alpha":"#include <stdint.h>\nint alpha(void){return (int)(uint32_t)42;}\n",
        "beta":"#include <stdio.h>\n#include <alpha.h>\nint main(void){printf(\"%d\\n\",alpha());return alpha()!=42;}\n"}
    outputs={"alpha":["usr/lib/libalpha.so","usr/include/alpha.h"],"beta":["usr/bin/beta"]}
    for name,code in codes.items():
        directory=package/name;directory.mkdir()
        payload=tmp/(name+".c");payload.write_text(code)
        sources=[dict(url=payload.as_uri(),sha256=hashlib.sha256(payload.read_bytes()).hexdigest(),
                      destination="source.c",archive=False)]
        # beta intentionally consumes the already installed capability in B,
        # like xcb-util consumes inherited libxcb, rather than rebuilding alpha.
        for leaf,value in {"sources.py":sources,"dependencies.py":{"build":[],"runtime":[]},
                           "build.py":{"build":[["compile",name]],"install":[["install",name]]},
                           "produce-manifest.py":outputs[name]}.items():
            (directory/leaf).write_text(repr(value))
        monthly["packages"][name]={"recipes":{"stage":sources}}
        selected["packages"][name]=dict(sources=sources,project=name,recipe="stage")
    selected["monthly_identity"]=identity(monthly)
    (package/"commit-pin.py").write_text(repr(selected))
    pinfile=tmp/"monthly.py";pinfile.write_text(repr(monthly))
    pin=Provenance.capture_pin(state,pinfile,repository="fixture:compiler-extensions",revision="2"*40,
                               repository_path="pins/2026-10-01/commit-pin.py")
    return package,Provenance(state,host_id="host-b",project_id="project-b",pin=pin)


def chroot(root,*argv):
    executable=shutil.which("chroot",path="/usr/bin:/usr/sbin:/bin:/sbin")
    assert executable, "hosted fixture chroot is missing"
    return run("sudo","-n","/usr/bin/env","-i","PATH=/usr/bin:/bin","LC_ALL=C",
               executable,f"--userspec={os.geteuid()}:{os.getegid()}",
               "--groups=",root,*argv)


def test_compiler_descendant_real_compile_link_reapproval_and_next_input(tmp_path,monkeypatch):
    if os.environ.get("ZOG_REAL_COMPILER_FIXTURE")!="1":
        pytest.skip("explicit disposable hosted chroot fixture only")
    assert run("sudo","-n","true")==""
    base=tmp_path/"toolchain";base.mkdir()
    cc1=actual_toolchain(base)
    s=Scenario(tmp_path/"origin")
    recipe=s.builder.package_dir/"fixture/produce-manifest.py"
    recipe.write_text(repr(dict(trees=["usr","lib","lib64"],
                           required=["usr/bin/gcc","usr/bin/as","usr/bin/ld","usr/include/stdio.h",cc1])))
    def origin_execute(req):
        if req.command[-1]=="install":
            shutil.copytree(base,req.output,dirs_exist_ok=True)
        return BuildExecutionResult("fixture","origin-"+req.command[-1],0,True,"journal")
    s.builder=ImageBuild(package_dir=s.builder.package_dir,state_dir=s.builder.state,
                         provenance=s.provenance,runner=BoxControlRunner(execute=origin_execute),
                         integrity_policy=DEVELOPMENT)
    a=s.builder.ensure(["fixture"],toolchain=promoted_fixture(s))
    # Transfer exactly A, not the original retained per-package output tree.
    envelope=tmp_path/"transfer"
    state=tmp_path/"destination/state";state.mkdir(parents=True)
    package,p=write_recipes(tmp_path,state)
    owner=(os.geteuid(),os.getegid())
    importer=ImageBuild(package_dir=package,state_dir=state,provenance=p,integrity_policy=DEVELOPMENT)
    with tempfile.TemporaryFile() as stream:
        descriptor=export(s.builder,a.generation,envelope,stream,source_owner=owner)
        stream.seek(0)
        import_generation(importer,envelope,stream,expected_id=descriptor["transfer_id"],
                          expected_source=["host-a","project-a"],destination_owner=owner)
    target=state/"image-build/generations"/a.generation
    raw=(target/"manifest.json").read_bytes()
    evidence=tmp_path/"installation.json"
    evidence.write_text(json.dumps(dict(host_id="host-b",installation_id="fixture")))
    opts=dict(expected_transfer_id=descriptor["transfer_id"],destination_owner=owner,controller_peer=owner,
              installation=dict(identity="fixture",evidence_path=str(evidence),
                                evidence_sha256=hashlib.sha256(evidence.read_bytes()).hexdigest()))
    subject=inspect_adoption(importer,a.generation,**opts)
    approval=dict(schema=1,kind="portable-generation-adoption-approval-v1",subject=subject,authority="fixture owner")
    aid=identity(approval)
    old=adopt(importer,a.generation,approval=approval,expected_approval_id=aid)
    controls=[]
    class Control(FixtureController):
        def execute_for_attempt(self,req,checkpoint):
            phase,name=req.command
            root=self.root
            work=root/"tmp"
            if phase=="compile":
                work.mkdir(exist_ok=True)
                try:
                    shutil.copyfile(req.source/"source.c",work/"input.c")
                    if name=="alpha":
                        chroot(root,"/usr/bin/gcc","-fPIC","-shared","/tmp/input.c","-o","/tmp/program")
                    else:
                        assert (root/"usr/include/alpha.h").is_file()
                        assert (root/"usr/lib/libalpha.so").is_file()
                        chroot(root,"/usr/bin/gcc","/tmp/input.c","-L/usr/lib","-lalpha","-Wl,-rpath,/usr/lib","-o","/tmp/program")
                        assert chroot(root,"/tmp/program")=="42"
                    shutil.copy2(work/"program",req.source/"program")
                finally:
                    for leaf in ("input.c","program"):
                        (work/leaf).unlink(missing_ok=True)
                    if not list(work.iterdir()):
                        work.rmdir()
            else:
                dest=req.output/("usr/lib/libalpha.so" if name=="alpha" else "usr/bin/beta")
                dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(req.source/"program",dest)
                if name=="alpha":
                    header=req.output/"usr/include/alpha.h"
                    header.parent.mkdir(parents=True,exist_ok=True);header.write_text("int alpha(void);\n")
            return BuildExecutionResult("fixture","destination-"+phase+"-"+name,0,True,"journal")
    def build(selection_path, approval_id, name, extend):
        kwargs=dict(package_dir=package,state_dir=state,provenance=p,integrity_policy=DEVELOPMENT,
                    compilation_environment="shared",compiler_adoption=dict(generation=a.generation,approval_id=approval_id),
                    extend_compiler=extend)
        builder=ImageBuild(**kwargs)
        selected=builder._select(selection_path)
        control=Control(tmp_path/("shared-"+str(len(controls))),selected,DEVELOPMENT,"shared")
        controls.append(control);builder.runner=BoxControlRunner(execute=control)
        plan=builder.plan_shared_open([name],toolchain=selected)
        assert plan.get("extend_compiler",False)==extend
        if extend:
            with pytest.raises(ImageBuildError,match="extension|plan"):
                builder.ensure([name],toolchain=selected,shared_open_plan={k:v for k,v in plan.items() if k!="extend_compiler"})
        result=builder.ensure([name],toolchain=selected,shared_open_plan=plan)
        assert control.copies==1 and not control.root.exists()
        return result,builder
    partial,_=build(target,aid,"alpha",False)
    assert set(partial.manifest["packages"])=={"alpha"} and not (partial.root/"usr/bin/gcc").exists()
    b,builder=build(target,aid,"alpha",True)
    with pytest.raises(ImageBuildError,match="lacks required GCC C compiler closure"):
        builder.plan_shared_open(["beta"],toolchain=builder._select(partial.root.parent))
    assert set(b.manifest["packages"])=={"fixture","alpha"}
    assert b.manifest["packages"]["fixture"]==a.manifest["packages"]["fixture"]
    for path in ("usr/bin/gcc","usr/bin/cc","usr/bin/as","usr/bin/ld","usr/include/stdio.h",cc1):
        assert (b.root/path).is_file()
        assert (b.root/path).read_bytes()==(target/"root"/path).read_bytes()
    assert (b.root/"usr/lib/libalpha.so").is_file()
    old_b=(b.root.parent/"manifest.json").read_bytes()
    manifest_path=b.root.parent/"manifest.json"
    changed=json.loads(old_b);del changed["packages"]["fixture"]
    manifest_path.write_text(json.dumps(changed))
    try:
        with pytest.raises(ImageBuildError,match="package|recipe|membership"):
            builder._select(b.root.parent)
    finally:
        manifest_path.write_bytes(old_b)
    with tempfile.TemporaryFile() as stream,pytest.raises(ImageBuildError,match="local-only"):
        export(builder,b.generation,tmp_path/"not-an-export",stream,source_owner=owner)
    # Independent fresh permission on original custody; B stays historical.
    fresh,fresh_id=successor(importer,a,opts,old,monkeypatch)
    from zog.image_build.portable_adoption import reapprove
    reapprove(importer,a.generation,approval=fresh,expected_approval_id=fresh_id)
    with pytest.raises(ImageBuildError,match="superseded"):
        builder._select(b.root.parent)
    c,current=build(b.root.parent,fresh_id,"beta",True)
    assert c.manifest["inputs"]["toolchain"]==b.generation
    assert set(c.manifest["packages"])=={"fixture","alpha","beta"}
    for name in ("fixture","alpha"):
        assert c.manifest["packages"][name]==b.manifest["packages"][name]
    assert chroot(c.root,"/usr/bin/beta")=="42"
    assert (target/"manifest.json").read_bytes()==raw
    assert (b.root.parent/"manifest.json").read_bytes()==old_b
    assert current._select(c.root.parent).generation==c.generation
    assert {a.generation,c.generation}<=protected_generations(state)
    with pytest.raises(ImageBuildError,match="disjoint new runtime membership"):
        current.plan_shared_open(["alpha"],toolchain=current._select(c.root.parent))
    print("COMPILER_DESCENDANT",json.dumps(dict(a=a.generation,b=b.generation,c=c.generation,
        memberships=[sorted(x.manifest["packages"]) for x in (a,b,c)],
        execution="chroot GCC + cc1 + assembler + linker + libc + headers; B builds C; C beta prints 42",
        roots=[str(x.root) for x in (a,b,c)]),sort_keys=True))
