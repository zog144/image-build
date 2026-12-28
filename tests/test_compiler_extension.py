"""A real hosted C toolchain in a transferred root, not a native Zog Host.

Compile and link inside a chroot of the disposable shared-root fixture.
No host cc1, linker, system headers or dynamic libraries are used at execution.
The distro-derived toolchain is fixture input only, not Fonts acceptance.
"""
from copy import deepcopy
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
    for name in ("gamma","delta","epsilon"):
        codes[name]=codes["beta"]
        outputs[name]=["usr/bin/"+name]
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


def real_compiler_origin(tmp_path):
    """Reuse the complete actual hosted C compiler selection in adoption tests."""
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
    return s,a,cc1


@pytest.mark.parametrize("mode",["strict","trusted-historical","filesystem-only"])
def test_compiler_descendant_real_compile_link_reapproval_and_next_input(tmp_path,monkeypatch,mode):
    trusted_historical=mode=="trusted-historical"
    filesystem_only=mode=="filesystem-only"
    if os.environ.get("ZOG_REAL_COMPILER_FIXTURE")!="1":
        pytest.skip("explicit disposable hosted chroot fixture only")
    assert run("sudo","-n","true")==""
    s,a,cc1=real_compiler_origin(tmp_path)
    # Transfer exactly A, not the original retained per-package output tree.
    envelope=tmp_path/"transfer"
    state=tmp_path/"destination/state";state.mkdir(parents=True)
    package,p=write_recipes(tmp_path,state)
    owner=(os.geteuid(),os.getegid())
    importer=ImageBuild(package_dir=package,state_dir=state,provenance=p,integrity_policy=DEVELOPMENT)
    if trusted_historical:
        bundle=s.provenance.store.bundle([a.manifest["build_record"]["record"]])
        from zog.image_build.artifact_roles import verification_requirements
        required,_,_=verification_requirements(bundle,development=True)
        # Omit actual assembly recipe and inventory plus other historical evidence.
        inputs=bundle["records"][a.manifest["build_record"]["inputs"]]["data"]
        root=bundle["records"][a.manifest["build_record"]["record"]]["data"]
        absent={inputs["recipe"]["digest"],root["inventory"]["digest"]}
        for digest in absent:
            (s.provenance.root/"artifacts"/digest[7:]).unlink()
        with tempfile.TemporaryFile() as stream,pytest.raises((ImageBuildError,FileNotFoundError)):
            export(s.builder,a.generation,tmp_path/"strict-incomplete",stream,source_owner=owner)
        present=next(d for d in sorted(required-absent))
        path=s.provenance.root/"artifacts"/present[7:]
        original=path.read_bytes();path.write_bytes(b"corrupt")
        try:
            with tempfile.TemporaryFile() as stream,pytest.raises(ImageBuildError,match="artifact missing or changed"):
                export(s.builder,a.generation,tmp_path/"corrupt",stream,source_owner=owner,trusted_historical=True)
        finally:
            path.write_bytes(original)
    if filesystem_only:
        from zog.image_build import filesystem_transfer
        from zog.image_build.compiler_baseline import stage
        from zog.build_record.model import RecordError
        shutil.rmtree(s.provenance.root)
        assert not s.provenance.root.exists()
        with tempfile.TemporaryFile() as stream,pytest.raises(RecordError):
            export(s.builder,a.generation,tmp_path/"strict-incomplete",stream,source_owner=owner)
        with tempfile.TemporaryFile() as stream:
            descriptor=filesystem_transfer.export(s.builder.state,a.generation,envelope,stream,source_owner=owner)
            stream.seek(0)
            staging=tmp_path/"received"
            filesystem_transfer.receive(envelope,staging,stream,expected_id=descriptor["transfer_id"],destination_owner=owner)
        stage_args=dict(expected_id=descriptor["transfer_id"],expected_source=["host-a","project-a"],destination_owner=owner)
        # Alter actual filesystem bytes while preserving metadata and timestamp.
        leaf=staging/"root/usr/bin/gcc"
        oldbytes=leaf.read_bytes();st=leaf.stat()
        leaf.write_bytes(bytes([oldbytes[0]^1])+oldbytes[1:]);os.utime(leaf,ns=(st.st_atime_ns,st.st_mtime_ns))
        with pytest.raises(ImageBuildError,match="root content differs"):
            stage(importer,staging,**stage_args)
        leaf.write_bytes(oldbytes);os.utime(leaf,ns=(st.st_atime_ns,st.st_mtime_ns))
        with pytest.raises(ImageBuildError,match="unauthorized"):
            stage(importer,staging,**dict(stage_args,expected_id="0"*64))
        # Simulate the destination filesystem assigning labels; no source
        # archive metadata supplied, no policy change or label stripping.
        old_listxattr=os.listxattr
        def labels(path,*args,**kwargs):
            attrs=old_listxattr(path,*args,**kwargs)
            if "/root" in str(path):
                return list(set(attrs)|{"security.selinux"})
            return attrs
        monkeypatch.setattr(os,"listxattr",labels)
        # Lost reply after the atomic custody move: recover the exact inode,
        # never re-extract or remove the only compiler filesystem.
        from zog.image_build import compiler_baseline
        from zog.image_build.portable_import import recover_import
        original_complete=compiler_baseline.complete_candidate
        with monkeypatch.context() as patch:
            def interrupted(*args,**kwargs):
                raise OSError("fixture interruption after custody move")
            patch.setattr(compiler_baseline,"complete_candidate",interrupted)
            with pytest.raises(OSError,match="custody move"):
                stage(importer,staging,**stage_args)
        assert compiler_baseline.complete_candidate is original_complete
        recovered=recover_import(importer,a.generation,expected_id=descriptor["transfer_id"],destination_owner=owner)
        assert recovered["mode"]=="filesystem-only"
        assert not staging.exists()
        assert not s.provenance.root.exists()
        assert not any(p.store.directory.iterdir())
        with pytest.raises(ImageBuildError,match="explicit destination adoption"):
            importer._select(state/"image-build/generations"/a.generation)
    else:
        with tempfile.TemporaryFile() as stream:
            descriptor=export(s.builder,a.generation,envelope,stream,source_owner=owner,trusted_historical=trusted_historical)
            if trusted_historical:
                assert {row["digest"] for row in descriptor["historical_omissions"]}>=absent
                from zog.image_build.portable_generation import inspect
                opts0=dict(expected_id=descriptor["transfer_id"],expected_source=["host-a","project-a"],architecture=a.manifest["inputs"]["architecture"])
                with pytest.raises(ImageBuildError,match="explicit trusted"):
                    inspect(envelope,**opts0)
                assert inspect(envelope,**opts0,trusted_historical=True)["bundle"]==bundle
                # The historical inventory itself is approved absent, yet its
                # canonical assembly descriptor must still agree with the original
                # generation's manifest. Keep every other envelope binding
                # internally consistent, including its recomputed transfer ID.
                manifest_path=envelope/"manifest.json"
                transfer_path=envelope/"transfer.json"
                original_manifest=manifest_path.read_bytes()
                original_transfer=transfer_path.read_bytes()
                altered_manifest=deepcopy(json.loads(original_manifest))
                directory_row=next(row for row in altered_manifest["outputs"] if row["kind"]=="directory")
                directory_row["mode"]=0o700 if directory_row["mode"]!=0o700 else 0o755
                altered_raw=json.dumps(altered_manifest,sort_keys=True,separators=(",",":"),
                                       ensure_ascii=True,allow_nan=False).encode()
                altered_transfer=deepcopy(descriptor)
                altered_transfer["manifest_sha256"]=hashlib.sha256(altered_raw).hexdigest()
                altered_transfer["manifest_identity"]=identity(altered_manifest)
                altered_transfer["root"]["inventory"]=identity(altered_manifest["outputs"])
                altered_transfer["transfer_id"]=identity({k:v for k,v in altered_transfer.items()
                                                         if k!="transfer_id"})
                manifest_path.write_bytes(altered_raw)
                transfer_path.write_text(json.dumps(altered_transfer))
                try:
                    with pytest.raises(ImageBuildError,match="original canonical inventory descriptor differs"):
                        inspect(envelope,**dict(opts0,expected_id=altered_transfer["transfer_id"]),
                                trusted_historical=True)
                finally:
                    manifest_path.write_bytes(original_manifest)
                    transfer_path.write_bytes(original_transfer)
                included=next(row for row in descriptor["artifacts"] if row["transfer"]=="included")
                path=envelope/"artifacts"/included["digest"][7:]
                saved=path.read_bytes();path.unlink()
                try:
                    with pytest.raises(ImageBuildError,match="missing or unexpected"):
                        inspect(envelope,**opts0,trusted_historical=True)
                finally:
                    path.write_bytes(saved)
                # An exact, independently supplied transfer ID is not replaceable
                # by an envelope with a changed omission catalogue.
                transfer_path=envelope/"transfer.json"
                saved=transfer_path.read_bytes();changed=deepcopy(descriptor)
                changed["historical_omissions"].pop()
                transfer_path.write_text(json.dumps(changed))
                try:
                    with pytest.raises(ImageBuildError,match="unauthorized"):
                        inspect(envelope,**opts0,trusted_historical=True)
                    changed["transfer_id"]=identity({k:v for k,v in changed.items() if k!="transfer_id"})
                    transfer_path.write_text(json.dumps(changed))
                    with pytest.raises(ImageBuildError,match="occurrence set differs"):
                        inspect(envelope,**dict(opts0,expected_id=changed["transfer_id"]),trusted_historical=True)
                finally:
                    transfer_path.write_bytes(saved)
                # Change a real file byte in the root stream (not its metadata).
                import tarfile
                from zog.image_build.portable_generation import receive
                stream.seek(0)
                with tarfile.open(fileobj=stream,mode="r:") as archive:
                    member=next(m for m in archive if m.isfile() and m.size>0)
                    offset=member.offset_data
                stream.seek(offset);oldbyte=stream.read(1);stream.seek(offset)
                stream.write(bytes([oldbyte[0]^1]));stream.seek(0)
                try:
                    with pytest.raises(ImageBuildError,match="root.*digest|content.*differs|hash"):
                        receive(envelope,stream,tmp_path/"changed-root",**opts0,
                                destination_owner=owner,trusted_historical=True)
                finally:
                    stream.seek(offset);stream.write(oldbyte)
            stream.seek(0)
            import_generation(importer,envelope,stream,expected_id=descriptor["transfer_id"],
                              expected_source=["host-a","project-a"],destination_owner=owner,trusted_historical=trusted_historical)
    target=state/"image-build/generations"/a.generation
    raw=(target/"manifest.json").read_bytes()
    evidence=tmp_path/"installation.json"
    evidence.write_text(json.dumps(dict(host_id="host-b",installation_id="fixture")))
    opts=dict(expected_transfer_id=descriptor["transfer_id"],destination_owner=owner,controller_peer=owner,
              installation=dict(identity="fixture",evidence_path=str(evidence),
                                evidence_sha256=hashlib.sha256(evidence.read_bytes()).hexdigest()))
    protected=None
    if filesystem_only:
        from test_portable_authority import material, LOCAL_RECORD
        from zog.image_build import portable_authority
        _,_,_,approval,selector,current_path=material(tmp_path,prepared_fixture=(importer,a,descriptor,opts),
                                                           record_updates=LOCAL_RECORD)
        opts=dict(opts,installation=selector["installation"])
        # Actual selector consumer and phase/byte validation; only protected
        # file custody is injected for this disposable fixture.
        monkeypatch.setattr(portable_authority,"protected_bytes",
            lambda path,maximum=portable_authority.MAX_ENVELOPE:Path(path).read_bytes())
        def selected_authority():
            return portable_authority.CurrentSelection(current_path,state=state,package_dir=package,
                       provenance_path=selector["provenance_config"]["path"],
                       controller_path=selector["controller_config"]["path"])
        protected=selected_authority()
        subject=approval["subject"]
    else:
        subject=inspect_adoption(importer,a.generation,**opts)
        approval=dict(schema=1,kind="portable-generation-adoption-approval-v1",subject=subject,authority="fixture owner")
    aid=identity(approval)
    if trusted_historical:
        assert subject["trusted_historical"] is True
        assert subject["historical_omissions"]==descriptor["historical_omissions"]
        altered=deepcopy(approval);altered["subject"]["historical_omissions"]=[]
        with pytest.raises(ImageBuildError):
            adopt(importer,a.generation,approval=altered,expected_approval_id=aid)
    if filesystem_only:
        assert subject["mode"]=="filesystem-only"
        assert subject["baseline"]["historical_production"]=="unverified"
        assert "provenance_root" not in subject
        assert subject["baseline"]["inherited_packages"]==["fixture"]
        path=state/"image-build/imports"/a.generation/"compiler-baseline.json"
        exact=path.read_bytes()
        assert hashlib.sha256(exact).hexdigest()==subject["baseline_id"]
        path.write_bytes(exact+b"\n")
        try:
            with pytest.raises(ImageBuildError,match="baseline identity differs"):
                inspect_adoption(importer,a.generation,**opts)
        finally:
            path.write_bytes(exact)
        changed=deepcopy(approval);changed["subject"]["baseline_id"]="0"*64
        with pytest.raises(ImageBuildError):
            adopt(importer,a.generation,approval=changed,expected_approval_id=aid)
    adopter=importer
    if filesystem_only:
        adopter=ImageBuild(package_dir=package,state_dir=state,provenance=p,integrity_policy=DEVELOPMENT,
                           compiler_adoption=dict(generation=a.generation,approval_id=aid),adoption_authority=protected)
        leaf=target/"root/usr/bin/gcc"
        saved=leaf.read_bytes();st=leaf.stat()
        leaf.write_bytes(bytes([saved[0]^1])+saved[1:]);os.utime(leaf,ns=(st.st_atime_ns,st.st_mtime_ns))
        with pytest.raises(ImageBuildError,match="root content differs"):
            adopt(adopter,a.generation,approval=approval,expected_approval_id=aid)
        leaf.write_bytes(saved);os.utime(leaf,ns=(st.st_atime_ns,st.st_mtime_ns))
    old=adopt(adopter,a.generation,approval=approval,expected_approval_id=aid)
    if filesystem_only:
        with pytest.raises(ImageBuildError,match="wrong phase"):
            adopter._select(target)
        selector["phase"]="current"
        current_path.write_text(json.dumps(selector))
        protected=selected_authority()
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
                dest=req.output/("usr/lib/libalpha.so" if name=="alpha" else "usr/bin/"+name)
                dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(req.source/"program",dest)
                if name=="alpha":
                    header=req.output/"usr/include/alpha.h"
                    header.parent.mkdir(parents=True,exist_ok=True);header.write_text("int alpha(void);\n")
            return BuildExecutionResult("fixture","destination-"+phase+"-"+name,0,True,"journal")
    def build(selection_path, approval_id, name, extend):
        kwargs=dict(package_dir=package,state_dir=state,provenance=p,integrity_policy=DEVELOPMENT,
                    compilation_environment="shared",compiler_adoption=dict(generation=a.generation,approval_id=approval_id),
                    extend_compiler=extend)
        if filesystem_only and approval_id==aid:
            kwargs["adoption_authority"]=protected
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
        if filesystem_only:
            pipeline=plan["opening"]["pipeline_id"]
            assert builder.resume(pipeline).generation==result.generation
            assert control.copies==1
        return result,builder
    if not filesystem_only:
        partial,_=build(target,aid,"alpha",False)
        assert set(partial.manifest["packages"])=={"alpha"} and not (partial.root/"usr/bin/gcc").exists()
    b,builder=build(target,aid,"alpha",True)
    if not filesystem_only:
        with pytest.raises(ImageBuildError,match="lacks required GCC C compiler closure"):
            builder.plan_shared_open(["beta"],toolchain=builder._select(partial.root.parent))
    assert set(b.manifest["packages"])=={"fixture","alpha"}
    assert b.manifest["packages"]["fixture"]==a.manifest["packages"]["fixture"]
    for path in ("usr/bin/gcc","usr/bin/cc","usr/bin/as","usr/bin/ld","usr/include/stdio.h",cc1):
        assert (b.root/path).is_file()
        assert (b.root/path).read_bytes()==(target/"root"/path).read_bytes()
    assert (b.root/"usr/lib/libalpha.so").is_file()
    if filesystem_only:
        from zog.image_build.compiler_baseline import descriptor_ref
        root=p.store.get(b.manifest["build_record"]["record"])["data"]
        assert root["packages"]==[b.manifest["packages"]["alpha"]["provenance"]]
        captured=p.store.get(b.manifest["build_record"]["inputs"])["data"]
        assert descriptor_ref(subject["baseline"]) in captured["materials"]
    else:
        check_inherited_edge_guard(p,a,b)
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
    if filesystem_only:
        root=p.store.get(c.manifest["build_record"]["record"])["data"]
        assert root["packages"]==[c.manifest["packages"][n]["provenance"] for n in ("alpha","beta")]
        # Mandatory local material stays mandatory even without historical records.
        ref=p.store.get(b.manifest["build_record"]["inputs"])["data"]["recipe"]
        path=p.root/"artifacts"/ref["digest"][7:]
        saved=path.read_bytes();path.unlink()
        try:
            with pytest.raises((ImageBuildError,FileNotFoundError)):
                current._select(c.root.parent)
        finally:
            path.write_bytes(saved)
    if trusted_historical:
        bundle_c=p.store.bundle([c.manifest["build_record"]["record"]])
        # The new record is local and independently reachable; the recipe
        # descriptor deliberately aliases an approved absent historical one.
        alpha=b.manifest["packages"]["alpha"]["provenance"]
        start=deepcopy(bundle_c["records"][bundle_c["records"][alpha["result"]]["data"]["attempt"]])
        local_inputs=deepcopy(bundle_c["records"][start["data"]["inputs"]])
        local_inputs["data"]["recipe"]=inputs["recipe"]
        start["data"]["inputs"]=p.store.put(local_inputs)
        start["data"]["attempt_id"]=json.dumps(["host-b","project-b","digest-collision","alpha"],separators=(",",":"))
        local_start=p.store.put(start)
        from zog.image_build.portable_adoption import verify_lineage
        with pytest.raises(ImageBuildError,match="required or locally referenced lineage artifact unavailable"):
            verify_lineage(current,[local_start],adopted_generation=a.generation,expected_approval_id=fresh_id)
        local_recipe=bundle_c["records"][c.manifest["build_record"]["inputs"]]["data"]["recipe"]
        path=p.root/"artifacts"/local_recipe["digest"][7:]
        original=path.read_bytes();path.unlink()
        try:
            with pytest.raises((ImageBuildError,FileNotFoundError)):
                current._select(c.root.parent)
        finally:
            path.write_bytes(original)
    assert {a.generation,c.generation}<=protected_generations(state)
    with pytest.raises(ImageBuildError,match="disjoint new runtime membership"):
        current.plan_shared_open(["alpha"],toolchain=current._select(c.root.parent))
    if filesystem_only:
        from zog.image_build.portable_retention import retire_generations, physical_count
        from zog.image_build.cleanup import delete_attempts, abandoned_workspaces
        d,current=build(c.root.parent,fresh_id,"gamma",True)
        e,current=build(d.root.parent,fresh_id,"delta",True)
        store=target.parent
        assert physical_count(store)==5
        original_inode=(target/"root").stat().st_ino
        record_key=e.manifest["build_record"]["record"]
        canonical_before=p.store.bundle([record_key])
        # Four actual additive generations, then prune two oldest physical
        # roots, finally keep just the latest two. Imported custody is an
        # empty inode anchor, not a retained root filesystem.
        first=retire_generations(current,keep=3)
        assert set(first["candidates"])=={a.generation,b.generation}
        assert retire_generations(current,keep=3,apply=True)["removed"]==first["candidates"]
        assert physical_count(store)==3
        assert (target/"root").stat().st_ino==original_inode
        assert list((target/"root").iterdir())==[]
        assert not b.root.exists()
        assert retire_generations(current,keep=2,apply=True)["removed"]==[c.generation]
        assert physical_count(store)==2
        assert p.store.bundle([record_key])==canonical_before
        assert (target/"manifest.json").read_bytes()==raw
        with pytest.raises(ImageBuildError,match="physical root retired"):
            current._select(target)
        with pytest.raises(ImageBuildError,match="selected"):
            retire_generations(current,generation=e.generation,apply=True)
        attempts=state/"image-build/attempts"
        report=delete_attempts(current,apply=True)
        assert len(report["removed"])==4 and not list(attempts.iterdir())
        assert abandoned_workspaces(current,apply=True)["blocked"]==[]
        assert delete_attempts(current,apply=True)["removed"]==[]
        # Exact completed output may be replayed even when its preceding
        # physical root and work tree were intentionally removed.
        assert current.resume(d.manifest["inputs"]["adopted_pipeline"]).generation==d.generation
        # Renew same custody once more, without original physical compiler
        # bytes or any predecessor attempt. Then genuinely compile in E.
        from zog.image_build import portable_adoption as migration
        newest,newest_id=successor(importer,a,opts,
            migration._receipt_chain(state/"image-build/imports"/a.generation)[-1],monkeypatch)
        reapprove(importer,a.generation,approval=newest,expected_approval_id=newest_id)
        f,current=build(e.root.parent,newest_id,"epsilon",True)
        assert set(f.manifest["packages"])=={"fixture","alpha","beta","gamma","delta","epsilon"}
        assert chroot(f.root,"/usr/bin/epsilon")=="42"
        assert current._select(f.root.parent).generation==f.generation
        print("PHYSICAL_PRUNING_ADDITIVE_REUSE_PASS",json.dumps(dict(
            removed=[a.generation,b.generation,c.generation],retained=[d.generation,e.generation],
            next=f.generation,packages=sorted(f.manifest["packages"]))))
    print("COMPILER_DESCENDANT",json.dumps(dict(a=a.generation,b=b.generation,c=c.generation,
        memberships=[sorted(x.manifest["packages"]) for x in (a,b,c)],
        execution="chroot GCC + cc1 + assembler + linker + libc + headers; B builds C; C beta prints 42",
        roots=[str(x.root) for x in (a,b,c)]),sort_keys=True))


def check_inherited_edge_guard(p,a,b):
    """Exercise the real A/B graph, with independently introduced local edges."""
    from zog.build_record.model import canonical
    from zog.image_build.compiler_extension import assembly_parts, binding, local_records
    from zog.image_build.compiler_extension import _asset
    akey=a.manifest["build_record"]["record"]
    bkey=b.manifest["build_record"]["record"]
    records=p.store.bundle([akey,bkey])["records"]
    directory=p.root/"artifacts"
    allowed={akey,bkey}
    inherited=a.manifest["packages"]["fixture"]["provenance"]
    alpha=b.manifest["packages"]["alpha"]["provenance"]
    alpha_start=records[records[alpha["result"]]["data"]["attempt"]]
    alpha_input=records[alpha_start["data"]["inputs"]]
    assembly_start=records[b.manifest["build_record"]["prepared"]]
    assembly_input=records[assembly_start["data"]["inputs"]]

    def put(graph,row):
        key="sha256:"+hashlib.sha256(canonical(row)).hexdigest()
        graph[key]=row
        return key

    valid=local_records(records,[bkey],directory,allowed)
    p.verify_scope({"records":valid})
    assert inherited["result"] not in valid
    start_key=b.manifest["build_record"]["prepared"]
    input_key=b.manifest["build_record"]["inputs"]
    p.verify_scope({"records":local_records(records,[start_key],directory,{akey},
                                         current_assembly=(start_key,input_key))})
    with pytest.raises(ImageBuildError,match="outside admitted assembly"):
        local_records(records,[start_key],directory,{akey})

    # New local package independently reaches the foreign output/result
    # pair that the genuine assembly is permitted to inherit.
    for marked in (False,True):
        graph=dict(records)
        inputs=deepcopy(assembly_input if marked else alpha_input)
        if marked:
            inputs["data"]["package"]="alpha"
        else:
            inputs["data"]["dependencies"]=[inherited]
        start=deepcopy(alpha_start)
        start["data"]["inputs"]=put(graph,inputs)
        local_start=put(graph,start)
        result=deepcopy(records[alpha["result"]])
        result["data"]["attempt"]=local_start
        output=deepcopy(records[alpha["output"]])
        output["data"]["attempt"]=local_start
        result["data"]["outputs"]=[put(graph,output)]
        local_result=put(graph,result)
        consumer=deepcopy(alpha_input)
        consumer["data"]["dependencies"]=[dict(output=result["data"]["outputs"][0],
                                                  result=local_result)]
        consumer_start=deepcopy(alpha_start)
        consumer_start["data"]["inputs"]=put(graph,consumer)
        consumer_key=put(graph,consumer_start)
        if marked:
            with pytest.raises(ImageBuildError,match="outside admitted assembly"):
                local_records(graph,[bkey,consumer_key],directory,allowed)
            with pytest.raises(ImageBuildError,match="outside assembly"):
                assembly_parts(inputs["data"],directory,allowed,graph)
        else:
            walked=local_records(graph,[bkey,consumer_key],directory,allowed)
            assert inherited["result"] in walked
            with pytest.raises(ImageBuildError,match="attempt scope differs"):
                p.verify_scope({"records":walked})

    # Even a copied reserved assembly input cannot exempt a second attempt
    # merely because it has the exact same input identity.
    graph=dict(records)
    alternate=deepcopy(assembly_start)
    owner=json.loads(alternate["data"]["attempt_id"])
    owner[2]+="-unbound"
    alternate["data"]["attempt_id"]=json.dumps(owner)
    alternate_key=put(graph,alternate)
    with pytest.raises(ImageBuildError,match="outside admitted assembly"):
        local_records(graph,[bkey,alternate_key],directory,allowed)

    # Supply a different canonical output/result for the same inherited
    # package name, with self-consistent manifest and recipe bindings.
    graph=dict(records)
    original_result=records[inherited["result"]]
    start=deepcopy(records[original_result["data"]["attempt"]])
    owner=json.loads(start["data"]["attempt_id"])
    owner[2]+="-substitute"
    start["data"]["attempt_id"]=json.dumps(owner)
    start_key=put(graph,start)
    output=deepcopy(records[inherited["output"]])
    output["data"]["attempt"]=start_key
    output_key=put(graph,output)
    result=deepcopy(original_result)
    result["data"]["attempt"]=start_key
    result["data"]["outputs"]=[output_key]
    substituted=dict(output=output_key,result=put(graph,result))
    forged=deepcopy(a.manifest)
    forged["packages"]["fixture"]["provenance"]=substituted
    inputs=deepcopy(assembly_input["data"])
    recipe=_asset(directory,inputs["recipe"])
    owner=recipe["owner_inputs"]
    owner["compiler_extension"]=binding(forged,["alpha"])
    inputs["options"]["owner_generation"]=identity(owner)
    inputs["dependencies"][0]=substituted
    recipe["packages"]=inputs["dependencies"]
    inputs["recipe"]=p._bytes("assembly-recipe.json",recipe)
    inputs["materials"]=[p._bytes("toolchain-manifest.json",forged)
                         if row["name"]=="toolchain-manifest.json" else row
                         for row in inputs["materials"]]
    with pytest.raises(ImageBuildError,match="canonical inherited package set differs"):
        assembly_parts(inputs,directory,allowed,graph)


@pytest.mark.parametrize("integrity_policy",[DEVELOPMENT,"full"])
def test_approved_absent_inventory_descriptor_matches_original_canonical_json(tmp_path,integrity_policy):
    """The missing artifact never licenses inconsistent assembly output rows."""
    from zog.image_build.generation_provenance import FORMAT
    from zog.image_build.integrity import FULL, describe
    from zog.image_build.portable_generation import _evidence
    manifest=dict(inputs=dict(integrity_policy=integrity_policy),packages={},
                  outputs=[dict(path="usr",kind="directory",mode=0o755)])
    if integrity_policy==FULL:
        expected=dict(schema=1,format=FORMAT,
                      entries=[dict(row,uid=0,gid=0) for row in manifest["outputs"]])
    else:
        expected=dict(schema=1,integrity=describe(integrity_policy),
                      entries=manifest["outputs"])
    # Mirror Provenance._bytes exactly, including ASCII escaping and compact JSON.
    raw=json.dumps(expected,sort_keys=True,separators=(",",":"),
                   ensure_ascii=True,allow_nan=False).encode()
    descriptor=dict(name="rootfs-content.json" if integrity_policy==FULL
                    else "development-rootfs-inventory.json",
                    digest="sha256:"+hashlib.sha256(raw).hexdigest(),size=len(raw))
    recipe=dict(name="assembly-recipe.json",digest="sha256:"+"f"*64,size=123)
    root={"content_manifest" if integrity_policy==FULL else "inventory":descriptor}
    omissions=[dict(digest=recipe["digest"]),dict(digest=descriptor["digest"])]
    # The valid historical missing-inventory case remains accepted. Nothing is
    # written to or recovered into the artifact store.
    _evidence(manifest,{},root,dict(recipe=recipe),tmp_path,
              historical_omissions=omissions)
    assert list(tmp_path.iterdir())==[]
    contradictory=deepcopy(manifest)
    contradictory["outputs"][0]["mode"]=0o700
    with pytest.raises(ImageBuildError,match="original canonical inventory descriptor differs"):
        _evidence(contradictory,{},root,dict(recipe=recipe),tmp_path,
                  historical_omissions=omissions)
    wrong_size=deepcopy(root)
    wrong_size["content_manifest" if integrity_policy==FULL else "inventory"]=dict(descriptor,size=len(raw)+1)
    with pytest.raises(ImageBuildError,match="original canonical inventory descriptor differs"):
        _evidence(manifest,{},wrong_size,dict(recipe=recipe),tmp_path,
                  historical_omissions=omissions)
    # Omission remains opt-in: strict mode does not treat missing bytes as valid.
    with pytest.raises(FileNotFoundError):
        _evidence(manifest,{},root,dict(recipe=recipe),tmp_path)
