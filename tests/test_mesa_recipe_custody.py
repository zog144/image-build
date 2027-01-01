"""Exact October Mesa custody through the installed PR61 producer.

No LLVM/Mesa compilation, native host, real grant or controller RPC. The
synthetic compiler has the descriptive membership and files necessary for
the graphical preparation/admission interfaces, not executable toolchain bytes.
"""
import hashlib
import io
import json
import os
from pathlib import Path
import platform
import runpy
import shutil
import subprocess
import sys

import pytest

from zog.image_build import ImageBuild, filesystem_transfer
from zog.image_build.compiler_baseline import stage
from zog.image_build.errors import ImageBuildError
from zog.image_build.filesystem import inventory
from zog.image_build.integrity import DEVELOPMENT
from zog.image_build.metadata import identity, load_packages
from zog.image_build.portable_adoption import adopt
from zog.image_build.portable_authority import CurrentSelection
from zog.image_build.provenance import Provenance
from zog.image_build.runner import BoxControlRunner
from test_portable_authority import material, LOCAL_RECORD
from test_shared_compilation import FixtureController

CUSTODY = Path(__file__).resolve().parents[1]/"project/bootstrap/verify-recipe-custody.py"
C = runpy.run_path(str(CUSTODY))

INHERITED = """check-final libevdev-final python-libevdev-final xorgproto-final
libXau-final libXdmcp-final xcb-proto-final libxcb-final xcb-util-final
libpng-final freetype-final fontconfig-final zlib-native-environment
python-final python-setuptools-final python-wheel-final python-installer-final
python-packaging-final python-markupsafe-final expat-final
cmake-final ninja-final meson-final pkgconf-final bison-native-environment
flex-final gcc-final m4-native-verification""".split()


def synthetic_origin(tmp, prep, imported_base):
    # Actual producer publication with deliberately descriptive historical
    # membership only. No canonical historical record store is fabricated.
    root=tmp/"fixture-root"
    paths={p for n,ps in prep["INHERITED_PATHS"].items() if n in INHERITED for p in ps}
    paths.update(("usr/bin/cc","usr/bin/gcc","usr/bin/g++","usr/bin/as","usr/bin/ld",
                  "usr/bin/m4","usr/bin/make","usr/bin/patch","usr/bin/sha256sum",
                  "usr/share/pkgconfig/glproto.pc","usr/include/zlib.h",
                  "usr/lib/libz.so","usr/lib/pkgconfig/zlib.pc","usr/lib/pkgconfig/expat.pc",
                  "usr/include/stdio.h","usr/lib/cc1","usr/lib/collect2","usr/lib/libc.so.6",
                  "usr/lib/libc.so","usr/lib/libgcc.a","usr/lib/crt1.o","lib64/ld-linux-x86-64.so.2"))
    for name in sorted(paths):
        leaf=root/name
        leaf.parent.mkdir(parents=True,exist_ok=True)
        leaf.write_text("synthetic custody fixture: "+name)
    origin=ImageBuild(package_dir=tmp/"unused",state_dir=tmp/"origin/state",integrity_policy=DEVELOPMENT)
    inputs=origin._bind_integrity(dict(schema=2,kind="image",architecture=platform.machine(),
                                       fixture="Mesa custody planning only"))
    members={n:{} for n in INHERITED}
    if imported_base:
        # Independently model the native membership shape without publishing
        # the private native manifest or fabricating historical package records.
        inputs["imported_base_fixture"]=True
        owned_paths=set()
        for name, requirements in C["MESA_BASE_REQUIREMENTS"].items():
            del members[name]
            for path in requirements:
                leaf=root/path
                owned_paths.add(path)
                if path in ("usr/bin/python3","usr/lib/libexpat.so","usr/lib/libz.so"):
                    target=leaf.with_name(leaf.name+".fixture")
                    leaf.rename(target)
                    leaf.symlink_to(target.name)
                    owned_paths.add(target.relative_to(root).as_posix())
                    if path.startswith("usr/bin/"):
                        target.chmod(0o755)
                elif path.startswith("usr/bin/"):
                    leaf.chmod(0o755)
        # Package rows can have historical hashes while development root rows
        # do not. Both are from the actual synthetic test root.
        members[C["MESA_BASE"]]={"outputs":[r for r in inventory(root) if r["path"] in owned_paths]}
    generation=identity(inputs)
    # An explicit fixture pointer, never used as canonical evidence by the
    # filesystem-only baseline branch. No real historical record is claimed.
    pointer=dict(schema=1,host_id="host-a",project_id="project-a",generation=generation,
                 **{k:"0"*64 for k in ("build_id","prepared","inputs","record","result","output")})
    source=origin._publish(root,inputs,"image",dict(packages=members,build_record=pointer))
    return origin,source


@pytest.mark.parametrize("imported_base",[False,True],ids=["standalone","accepted-python-base"])
def test_mesa_recipe_custody_pr61(tmp_path, imported_base):
    project=Path(os.environ["ZOG_MESA_PROJECT"]).resolve()
    pin=Path(os.environ["ZOG_MESA_MONTHLY_PIN"]).resolve()
    assert C["sha"](pin)==C["MESA_PIN"]
    import zog.image_build
    assert Path(zog.image_build.__file__).is_relative_to(Path(os.environ["ZOG_PR61_WHEEL"]).resolve())
    prep=runpy.run_path(str(project/"bootstrap/prepare-graphical-recipes.py"))
    origin,source=synthetic_origin(tmp_path,prep,imported_base)
    members=set(INHERITED)
    if imported_base:
        members-=set(C["MESA_BASE_REQUIREMENTS"])
        members.add(C["MESA_BASE"])
    expected_suppliers={n:(n if n in members else C["MESA_BASE"]) for n in C["MESA_INHERITED"]}

    owner=(os.geteuid(),os.getegid())
    state=tmp_path/"destination/state";state.mkdir(parents=True)
    stream=io.BytesIO()
    envelope=tmp_path/"envelope"
    transfer=filesystem_transfer.export(origin.state,source.generation,envelope,stream,source_owner=owner)
    staging=state.parent/"received";stream.seek(0)
    filesystem_transfer.receive(envelope,staging,stream,expected_id=transfer["transfer_id"],destination_owner=owner)
    manifest=staging/"manifest.json"
    manifest_sha=C["sha"](manifest)
    reference,selected,other=(tmp_path/n for n in ("reference","selected","one-job"))
    prep_report=prep["prepare"](project,manifest,source.generation,pin,C["MESA_PIN"],reference,["mesa"],2,2)
    separate=prep["prepare"](project,manifest,source.generation,pin,C["MESA_PIN"],selected,["mesa"],2,2)
    assert prep_report==separate
    # Reproduce all three exact preparations on the same manifest and pin.
    # First isolate the old LLVM test/install correction, then the new Mesa
    # configure/test/install and required-output correction.
    prior_project=Path(os.environ["ZOG_MESA_PRIOR_PROJECT"]).resolve()
    prior_prep=runpy.run_path(str(prior_project/"bootstrap/prepare-graphical-recipes.py"))
    prior_ref,prior_selected=(tmp_path/n for n in ("prior-reference","prior-selected"))
    prior=prior_prep["prepare"](prior_project,manifest,source.generation,pin,C["MESA_PIN"],prior_ref,["mesa"],2,2)
    assert prior==prior_prep["prepare"](prior_project,manifest,source.generation,pin,C["MESA_PIN"],prior_selected,["mesa"],2,2)
    llvm_prior_project=Path(os.environ["ZOG_MESA_LLVM_PRIOR_PROJECT"]).resolve()
    llvm_prior_prep=runpy.run_path(str(llvm_prior_project/"bootstrap/prepare-graphical-recipes.py"))
    llvm_prior_ref,llvm_prior_selected=(tmp_path/n for n in ("llvm-prior-reference","llvm-prior-selected"))
    llvm_prior=llvm_prior_prep["prepare"](llvm_prior_project,manifest,source.generation,pin,C["MESA_PIN"],llvm_prior_ref,["mesa"],2,2)
    assert llvm_prior==llvm_prior_prep["prepare"](llvm_prior_project,manifest,source.generation,pin,C["MESA_PIN"],llvm_prior_selected,["mesa"],2,2)
    assert llvm_prior["inventory_identity"]=="84006e768f9b0ba9c1bfc000f35eab6b69e8ad3f3b7f2813af9a01154ad4b6a4"
    assert llvm_prior["recipes"]["llvm-final"]=="56d8bf4917144f98e80c867e995d9db087f9b8c258393024d54abf6263a9240c"
    assert prior["inventory_identity"]=="f7892da2267f060d3fc1f8dd858fcb6a7cea2bdac687f6b55fe7a411b5bb8b38"
    assert prior["recipes"]["mesa-final"]=="8e8fe365358dfc4792be24a927da5faa407f8550283dcc7229eed115cbb3c394"
    assert prep_report["inventory_identity"]=="e1ddc04bada6128c7e736a749ea2d65061efa4012fd35276162d838abd0c1f71"
    assert prep_report["original_recipes"]["llvm-final"]==C["MESA_LLVM_ORIGINAL"]
    assert prep_report["recipes"]["llvm-final"]==C["MESA_LLVM_RESOLVED_2"]
    assert prep_report["original_recipes"]["mesa-final"]==C["MESA_DRIVER_ORIGINAL"]
    assert prep_report["recipes"]["mesa-final"]==C["MESA_DRIVER_RESOLVED_2"]
    for earlier,later,only in ((llvm_prior,prior,"llvm-final"),(prior,prep_report,"mesa-final")):
        assert {k for k in later if later[k]!=earlier[k]}=={"inventory_identity","original_recipes","recipes"}
        for key in ("recipes","original_recipes"):
            assert {n for n in later[key] if later[key][n]!=earlier[key][n]}=={only}
    oldest_f,old_f,new_f=map(C["facts"],(llvm_prior_ref,prior_ref,reference))
    assert oldest_f["source_pins"]==old_f["source_pins"]==new_f["source_pins"]
    assert {n for n in old_f["commands"] if old_f["commands"][n]!=oldest_f["commands"][n]}=={"llvm-final"}
    assert {n for n in new_f["commands"] if new_f["commands"][n]!=old_f["commands"][n]}=={"mesa-final"}
    old_llvm,new_llvm=(f["commands"]["llvm-final"] for f in (oldest_f,new_f))
    assert old_llvm["environment"]==new_llvm["environment"]
    assert {k for k in new_llvm["steps"] if new_llvm["steps"][k]!=old_llvm["steps"][k]}=={"test","install"}
    assert "--shared-mode" not in new_llvm["steps"]["test"][0][-1]
    assert "--link-shared" in new_llvm["steps"]["install"][0][-1]
    assert "libLLVM-21.so" in new_llvm["steps"]["install"][0][-1]
    assert "readelf" in new_llvm["steps"]["test"][0][-1]
    old_mesa,new_mesa=(f["commands"]["mesa-final"] for f in (old_f,new_f))
    assert old_mesa["environment"]==new_mesa["environment"]
    assert {k for k in new_mesa["steps"] if new_mesa["steps"][k]!=old_mesa["steps"][k]}=={"configure","test","install"}
    configure=new_mesa["steps"]["configure"][0][-1]
    for option in ("-Dgbm=enabled","-Dlibgbm-external=false","-Degl=enabled",
                   "-Dglvnd=disabled","-Dgallium-drivers=llvmpipe","-Dshared-llvm=enabled",
                   "-Dplatforms=x11","-Dglx=dri","-Dauto_features=disabled"):
        assert option in configure
    install=new_mesa["steps"]["install"][0][-1]
    for check in ("dri/swrast_dri.so","dri/libdril_dri.so","__driDriverGetExtensions_swrast",
                  "libgallium-25.3.0.so","libLLVM.so.21.1","libEGL.so.1","gbm/dri_gbm.so",
                  "--inhibit-cache","--library-path","--list"):
        assert check in install
    # Byte-level inventory delta: no changes to source inputs, pins, licenses,
    # other stage files, or other recipe output manifests.
    before={row["path"]:row for row in inventory(prior_ref)}
    after={row["path"]:row for row in inventory(reference)}
    assert set(before)==set(after)
    assert {n for n in after if after[n]!=before[n]}=={"mesa-final/build.py","mesa-final/produce-manifest.py"}
    mesa=load_packages(reference)["mesa-final"]
    assert {"usr/lib/dri/swrast_dri.so","usr/lib/dri/libdril_dri.so",
            "usr/lib/libgallium-25.3.0.so","usr/lib/libgbm.so.1","usr/lib/gbm/dri_gbm.so",
            "usr/lib/libEGL.so.1","usr/lib/pkgconfig/gbm.pc","usr/lib/pkgconfig/egl.pc"}<=set(mesa.outputs)
    assert prep_report["monthly_identity"]=="af13c69b3fbd0deb0e494ec4ff3c9724ec44080b50052431afb211c39f73fd98"
    assert prep_report["inherited_dependencies"]==C["MESA_INHERITED"]
    assert prep_report["inherited_dependency_suppliers"]==expected_suppliers
    assert prep_report["monthly_date"]=="2026-10-01"
    assert prep_report["predecessor_manifest_sha256"]==manifest_sha
    assert prep_report["predecessor_package_count"]==len(members)
    assert prep_report["successor_package_count"]==len(members)+len(C["MESA"])
    prep["prepare"](project,manifest,source.generation,pin,C["MESA_PIN"],other,["mesa"],2,1)
    assert set(load_packages(other))==set(C["MESA"])
    def evidence(name,value):
        path=tmp_path/name
        path.write_text(json.dumps(value,sort_keys=True))
        return path,C["sha"](path)
    reference_report,reference_sha=evidence("preparation.json",prep_report)
    def cli(*args,success=True):
        process=subprocess.run([sys.executable,"-B",str(CUSTODY),*map(str,args)],text=True,capture_output=True)
        assert (process.returncode==0)==success,process.stderr
        return json.loads(process.stdout) if success else process.stderr
    report_args=["report","--reference",reference,"--selected",selected,"--monthly-pin",pin,
                 "--workload","mesa","--capacity",2,"--limit",2,"--preparation-report",reference_report,
                 "--preparation-report-sha256",reference_sha,"--predecessor-manifest",manifest,
                 "--predecessor-manifest-sha256",manifest_sha]
    report=cli(*report_args)
    assert report["targets"]==C["MESA"] and report["jobs"]==2
    assert report["preparation_revision"]=="7ffb0115ba2c01ca2b787c6112c3deba49585047"
    assert report["predecessor_package_count"]==len(members)
    assert report["successor_package_count"]==len(members)+len(C["MESA"])
    assert report["source_pins"]=="bb1ff5190e51c4e5c1fc19b96852072c2ad05827e85e740f788d6fc86914c4a4"
    assert report["inherited_dependencies"]==C["MESA_INHERITED"]
    assert report["inherited_dependency_suppliers"]==expected_suppliers
    assert report["recipes"]==prep_report["recipes"]
    assert report["inventory_identity"]==prep_report["inventory_identity"]
    assert "cmake --build build-llvm --parallel 2" in report["commands"]["llvm-final"]["steps"]["build"][0][-1]
    assert "meson compile -C build-mesa -j 2" in report["commands"]["mesa-final"]["steps"]["build"][0][-1]
    assert "independently selected evidence digest differs" in cli(*report_args[:-1],"0"*64,success=False)
    # The previously accepted pair is still auditable at its exact revision,
    # but must never be re-labelled or substituted into corrected custody.
    for old,old_ref,old_selected in ((prior,prior_ref,prior_selected),
                                       (llvm_prior,llvm_prior_ref,llvm_prior_selected)):
        old_report,old_sha=evidence("prior-preparation.json",old)
        wrong=list(report_args)
        for flag,value in (("--reference",old_ref),("--selected",old_selected),
                           ("--preparation-report",old_report),("--preparation-report-sha256",old_sha)):
            wrong[wrong.index(flag)+1]=value
        assert "not exact corrected Mesa LLVM/GBM/EGL preparation" in cli(*wrong,success=False)
        wrong=list(report_args)
        wrong[wrong.index("--selected")+1]=old_selected
        assert "selected recipe facts differ" in cli(*wrong,success=False)
    # Even a report falsely relabelled with the new original fingerprint must
    # not turn an old valid snapshot into corrected custody.
    old=dict(prior,original_recipes=dict(prior["original_recipes"],**{"mesa-final":C["MESA_DRIVER_ORIGINAL"]}))
    old_report,old_sha=evidence("relabelled-preparation.json",old)
    wrong=list(report_args)
    for flag,value in (("--reference",prior_ref),("--selected",prior_selected),
                       ("--preparation-report",old_report),("--preparation-report-sha256",old_sha)):
        wrong[wrong.index(flag)+1]=value
    assert "not exact corrected Mesa LLVM/GBM/EGL preparation" in cli(*wrong,success=False)
    # A freshly selected raw report digest alone does not make inconsistent
    # selector metadata true. Cross-check each new field against independent
    # manifest/pin/recipe facts, including refusal of the former report shape.
    for key, replacement in (("monthly_date","2026-12-01"),
                             ("predecessor_manifest_sha256","0"*64),
                             ("predecessor_package_count",len(members)+1),
                             ("successor_package_count",len(members)+10),
                             ("inherited_dependencies",C["MESA_INHERITED"][:-1]),
                             ("inherited_dependency_suppliers",dict(expected_suppliers,**{"bison-native-environment":"unrelated"}))):
        for change in ("replace","omit"):
            wrong=dict(prep_report)
            if change=="replace":
                wrong[key]=replacement
            else:
                del wrong[key]
            wrong_file,wrong_sha=evidence("wrong-preparation.json",wrong)
            wrong_args=list(report_args)
            wrong_args[wrong_args.index("--preparation-report")+1]=wrong_file
            wrong_args[wrong_args.index("--preparation-report-sha256")+1]=wrong_sha
            assert "independent Mesa preparation facts differ" in cli(*wrong_args,success=False)
    if imported_base:
        # Even a consistently rehashed, changed manifest and report must not
        # establish an unowned, dangling, non-executable or substituted supplier.
        for defect in ("not-owned","changed-link","dangling-link","not-executable","duplicate-owner","missing-standalone"):
            changed=json.loads(manifest.read_bytes())
            owned=changed["packages"][C["MESA_BASE"]]["outputs"]
            root=changed["outputs"]
            if defect=="not-owned":
                owned[:]=[r for r in owned if r["path"]!="usr/bin/bison"]
            elif defect=="changed-link":
                next(r for r in root if r["path"]=="usr/lib/libz.so")["target"]="unrelated"
            elif defect=="dangling-link":
                for rows in (owned,root):
                    rows[:]=[r for r in rows if r["path"]!="usr/bin/python3.fixture"]
            elif defect=="not-executable":
                for rows in (owned,root):
                    next(r for r in rows if r["path"]=="usr/bin/flex")["mode"]=0o644
            elif defect=="duplicate-owner":
                owned.append(dict(owned[0]))
            elif defect=="missing-standalone":
                del changed["packages"]["cmake-final"]
            bad_manifest,bad_sha=evidence("wrong-manifest.json",changed)
            wrong=dict(prep_report,predecessor_manifest=identity(changed),predecessor_manifest_sha256=bad_sha,
                       predecessor_package_count=len(changed["packages"]),
                       successor_package_count=len(changed["packages"])+len(C["MESA"]))
            bad_report,bad_report_sha=evidence("wrong-preparation.json",wrong)
            wrong_args=list(report_args)
            for flag,val in (("--predecessor-manifest",bad_manifest),("--predecessor-manifest-sha256",bad_sha),
                             ("--preparation-report",bad_report),("--preparation-report-sha256",bad_report_sha)):
                wrong_args[wrong_args.index(flag)+1]=val
            assert "Mesa inherited supplier" in cli(*wrong_args,success=False)
    # Valid one-job configuration cannot replace both candidates while retaining
    # the independently selected preparation report.
    shutil.rmtree(reference);shutil.copytree(other,reference)
    shutil.rmtree(selected);shutil.copytree(other,selected)
    assert "independent Mesa preparation facts differ" in cli(*report_args,success=False)
    shutil.rmtree(reference);shutil.rmtree(selected)
    prep["prepare"](project,manifest,source.generation,pin,C["MESA_PIN"],reference,["mesa"],2,2)
    prep["prepare"](project,manifest,source.generation,pin,C["MESA_PIN"],selected,["mesa"],2,2)

    pin_ref=Provenance.capture_pin(state,pin,repository="https://github.com/zog144/image-build",
        revision="ff2d274b63e8ea631b1b538634d7e2adb6848309",repository_path="project/pins/2026-10-01/commit-pin.py")
    p=Provenance(state,host_id="host-b",project_id="project-b",pin=pin_ref)
    b=ImageBuild(package_dir=selected,state_dir=state,provenance=p,integrity_policy=DEVELOPMENT)
    stage(b,staging,expected_id=transfer["transfer_id"],expected_source=["host-a","project-a"],destination_owner=owner)
    readback,readback_sha=evidence("installation-evidence.json",dict(host_id="host-b",installation_id="fixture"))
    opts=dict(expected_transfer_id=transfer["transfer_id"],destination_owner=owner,controller_peer=owner,
              installation=dict(identity="fixture",evidence_path=str(readback),evidence_sha256=readback_sha))
    protected=Path("/etc/zog")/("mesa-custody-ci-"+tmp_path.name+"-"+os.urandom(8).hex())
    def admin(*args):
        subprocess.run(["sudo","-n",*map(str,args)],check=True)
    admin("install","-d","-o","root","-g","root","-m","0755",protected)
    try:
        _,_,target,approval,selector,current=material(tmp_path,protected,
            prepared_fixture=(b,source,transfer,opts),record_updates=LOCAL_RECORD)
        def builder():
            authority=CurrentSelection(current,state=state,package_dir=selected,
                provenance_path=selector["provenance_config"]["path"],
                controller_path=selector["controller_config"]["path"])
            return ImageBuild(package_dir=selected,state_dir=state,provenance=p,
                integrity_policy=DEVELOPMENT,compilation_environment="shared",extend_compiler=True,
                compiler_adoption=selector["selection"],adoption_authority=authority)
        receipt=adopt(builder(),source.generation,approval=approval,expected_approval_id=identity(approval))
        assert receipt["approval_id"]==selector["selection"]["approval_id"]
        selector["phase"]="current"
        temp,_=evidence("current-update.json",selector)
        admin("install","-o","root","-g","root","-m","0444",temp,current)
        b=builder()
        compiler=b._select(target)
        assert set(compiler.manifest["packages"])==members
        report_file,r=evidence("report.json",report)
        rargs=["--report",report_file,"--report-sha256",r]
        assert cli("verify",*rargs)["verified"]
        plan=b.plan_shared_open(C["MESA"],toolchain=compiler)
        assert plan["opening"]["compiler_manifest_identity"]==report["predecessor_manifest"]
        assert plan["compiler_lineage"]["schema"]==2
        plan_file,ps=evidence("plan.json",plan)
        pargs=["--plan",plan_file,"--plan-sha256",ps]
        for field in ("compiler_generation","compiler_manifest_identity"):
            changed=json.loads(json.dumps(plan))
            changed["opening"][field]="a"*64
            wrong,ws=evidence("wrong-plan.json",changed)
            assert "plan is not selected Mesa predecessor" in cli("associate",*rargs,"--plan",wrong,"--plan-sha256",ws,success=False)
        association=cli("associate",*rargs,*pargs)
        assoc_file,a=evidence("association.json",association)
        args=[*rargs,*pargs,"--association",assoc_file,"--association-sha256",a]
        shutil.rmtree(selected);shutil.copytree(other,selected)
        assert "selected recipe facts differ" in cli("verify",*rargs,success=False)
        assert "selected recipe facts differ" in cli("submit",*args,success=False)
        shutil.rmtree(selected);shutil.copytree(reference,selected)
        assert cli("submit",*args)["verified"]
        # Real PR61 admission and immutable pipeline snapshot; no actual
        # execution. The shared controller fixture is never called.
        control=FixtureController(state/"fixture-controller",compiler,DEVELOPMENT,"shared")
        b.runner=BoxControlRunner(execute=control)
        record=b.prepare_pipeline("image",compiler,targets=C["MESA"],shared_open_plan=plan)
        assert not control.calls and record["status"]=="prepared"
        assert record["pipeline_id"]==association["pipeline_id"]
        assert cli("resume",*args,"--state",state)["verified"]
        directory=state/"image-build/pipelines"/record["pipeline_id"]
        shutil.rmtree(selected);shutil.copytree(other,selected)
        assert cli("resume",*args,"--state",state)["verified"]
        snapshot=directory/"package"
        # The old (valid, previously approved) recipe must also be refused
        # even if somebody rewrites the stored inventory to match it.
        for old_ref in (prior_ref,llvm_prior_ref):
            shutil.rmtree(snapshot);shutil.copytree(old_ref,snapshot)
            record["recipes"]=inventory(snapshot)
            (directory/"pipeline.json").write_text(json.dumps(record))
            assert "selected recipe facts differ" in cli("resume",*args,"--state",state,success=False)
        shutil.rmtree(snapshot);shutil.copytree(other,snapshot)
        record["recipes"]=inventory(snapshot)
        (directory/"pipeline.json").write_text(json.dumps(record))
        assert "selected recipe facts differ" in cli("resume",*args,"--state",state,success=False)
        print("MESA_CUSTODY_PR61",json.dumps(dict(report=report,plan=plan["opening"],
              inherited_fixture_packages=len(members),imported_base=imported_base,controller_calls=len(control.calls)),sort_keys=True))
    finally:
        admin("rm","-rf",protected)


def synthetic_xvnc_origin(tmp):
    """77 illustrative members and real fixture paths; not the private manifest."""
    root=tmp/"xvnc-fixture-root"
    requirements={k:set(v) for k,v in C["XVNC_REQUIREMENTS"].items()}
    requirements[C["MESA_BASE"]]=set(path for paths in C["XVNC_BASE_REQUIREMENTS"].values()
                                      for path in paths)
    links={"usr/lib/dri/swrast_dri.so":"libdril_dri.so",
           "usr/lib/libLLVM.so":"libLLVM.so.21.1",
           "usr/lib/libLLVM-21.so":"libLLVM.so.21.1",
           "usr/lib/libssl.so":"libssl.so.4", "usr/lib/libcrypto.so":"libcrypto.so.4",
           "usr/bin/python3":"python3.15", "usr/lib/libz.so":"libz.so.1.3.2",
           "usr/bin/pkg-config":"pkgconf"}
    for paths in requirements.values():
        for path in tuple(paths):
            if path in links:
                paths.add(str(Path(path).parent/links[path]))
    required=set().union(*requirements.values())
    required.update(("usr/bin/cc","usr/bin/gcc","usr/bin/g++","usr/bin/as","usr/bin/ld",
                     "usr/include/stdio.h","usr/lib/cc1","usr/lib/collect2","usr/lib/libc.so.6",
                     "usr/lib/libc.so","usr/lib/libgcc.a","usr/lib/crt1.o",
                     "lib64/ld-linux-x86-64.so.2"))
    for path in sorted(required):
        leaf=root/path
        leaf.parent.mkdir(parents=True,exist_ok=True)
        if path in links:
            leaf.symlink_to(links[path])
        else:
            leaf.write_text("synthetic Xvnc custody fixture: "+path)
            if path.startswith("usr/bin/"):
                leaf.chmod(0o755)
    (root/"tmp").mkdir(mode=0o755)
    (root/"tmp").chmod(0o755)
    rows=inventory(root)
    members={k:dict(outputs=[r for r in rows if r["path"] in paths])
             for k,paths in requirements.items()}
    for i in range(77-len(members)):
        members["fixture-inherited-%02d"%i]={}
    origin=ImageBuild(package_dir=tmp/"unused",state_dir=tmp/"origin/state",integrity_policy=DEVELOPMENT)
    inputs=origin._bind_integrity(dict(schema=2,kind="image",architecture=platform.machine(),
                                       fixture="Xvnc custody planning only"))
    generation=identity(inputs)
    pointer=dict(schema=1,host_id="host-a",project_id="project-a",generation=generation,
                 **{k:"0"*64 for k in ("build_id","prepared","inputs","record","result","output")})
    return origin,origin._publish(root,inputs,"image",dict(packages=members,build_record=pointer))


def test_xvnc_recipe_custody_pr61(tmp_path):
    project=Path(os.environ["ZOG_XVNC_PROJECT"]).resolve()
    pin=Path(os.environ["ZOG_MESA_MONTHLY_PIN"]).resolve()
    prep=runpy.run_path(str(project/"bootstrap/prepare-graphical-recipes.py"))
    import zog.image_build
    assert Path(zog.image_build.__file__).is_relative_to(Path(os.environ["ZOG_PR61_WHEEL"]).resolve())
    origin,source=synthetic_xvnc_origin(tmp_path)
    owner=(os.geteuid(),os.getegid())
    state=tmp_path/"destination/state";state.mkdir(parents=True)
    stream=io.BytesIO()
    transfer=filesystem_transfer.export(origin.state,source.generation,tmp_path/"envelope",stream,source_owner=owner)
    staging=state.parent/"received";stream.seek(0)
    filesystem_transfer.receive(tmp_path/"envelope",staging,stream,expected_id=transfer["transfer_id"],
                                destination_owner=owner)
    manifest=staging/"manifest.json"; manifest_sha=C["sha"](manifest)
    reference,selected,other=(tmp_path/n for n in ("reference","selected","one-job"))
    def prepare(path,limit):
        return prep["prepare"](project,manifest,source.generation,pin,C["XVNC_PIN"],path,["xvnc"],2,limit)
    prepared=prepare(reference,2)
    assert prepared==prepare(selected,2)
    other_prepared=prepare(other,1)
    assert prepared["targets"]==C["XVNC"]
    assert prepared["predecessor_package_count"]==77 and prepared["successor_package_count"]==90
    assert prepared["workspace_mount_modes"]==C["XVNC_MOUNT_MODES"]
    assert prepared["inherited_dependency_suppliers"]==C["xvnc_suppliers"](json.loads(manifest.read_bytes()))
    assert prepared["inherited_dependency_suppliers"]["llvm-final"]=="llvm-final"
    assert prepared["inherited_dependency_suppliers"]["mesa-final"]=="mesa-final"
    assert prepared["inventory_identity"]==C["XVNC_INVENTORY_2"]
    assert other_prepared["inventory_identity"]!=C["XVNC_INVENTORY_2"]
    def evidence(name,value):
        path=tmp_path/name
        path.write_text(json.dumps(value,sort_keys=True))
        return path,C["sha"](path)
    def cli(*args,success=True):
        process=subprocess.run([sys.executable,"-B",str(CUSTODY),*map(str,args)],text=True,capture_output=True)
        assert (process.returncode==0)==success,process.stderr
        return json.loads(process.stdout) if success else process.stderr
    prepfile,q=evidence("preparation.json",prepared)
    report_args=["report","--reference",reference,"--selected",selected,"--monthly-pin",pin,
                 "--workload","xvnc","--capacity",2,"--limit",2,"--preparation-report",prepfile,
                 "--preparation-report-sha256",q,"--predecessor-manifest",manifest,
                 "--predecessor-manifest-sha256",manifest_sha]
    report=cli(*report_args)
    assert report["source_pins"]==C["XVNC_SOURCE_PINS"] and report["jobs"]==2
    assert report["recipes"]==prepared["recipes"]
    assert report["preparation_revision"]==C["PREPARATION"]["xvnc"]
    assert report["targets"]==C["XVNC"]
    assert len(report["inherited_dependency_suppliers"])==17
    assert "libXrender-final" not in report["targets"]
    assert "openssl-final" not in report["targets"] and "llvm-final" not in report["targets"]
    assert "cmake --build build-xvnc --parallel 2" in report["commands"]["turbovnc-final"]["steps"]["build"][0][-1]
    install=report["commands"]["turbovnc-final"]["steps"]["install"][0][-1]
    for check in ("swrast_dri.so","libLLVM","RTLD_NOW","fonts.dir","fonts.alias","dri_gbm.so","libEGL.so.1",
                  "xkbcomp -I/usr/share/xkeyboard-config-2","no-remote-resize"):
        assert check in install

    # Old candidate omitted LLVM from the report despite checking its paths.
    # Even an independently rehashed altered report cannot relabel it.
    earlier=dict(prepared,inherited_dependencies=[n for n in C["XVNC_INHERITED"] if n!="llvm-final"],
                 inherited_dependency_suppliers={k:v for k,v in prepared["inherited_dependency_suppliers"].items()
                                                 if k!="llvm-final"})
    for wrong in (earlier,dict(prepared,successor_package_count=91),
                  dict(prepared,workspace_mount_modes={"tmp":0o777,"tmp/.X11-unix":0o1777})):
        bad,bad_q=evidence("bad-preparation.json",wrong)
        args=list(report_args)
        args[args.index("--preparation-report")+1]=bad
        args[args.index("--preparation-report-sha256")+1]=bad_q
        assert "independent Xvnc preparation facts differ" in cli(*args,success=False)
    assert "independently selected evidence digest differs" in cli(*report_args[:-1],"0"*64,success=False)

    # Exact paths in the root alone are insufficient; refuse unowned or
    # substituted historical/bundled supplier evidence, even rehashed.
    for defect in ("missing-owner","wrong-link","missing-target","wrong-mode","missing-member","mount-content"):
        changed=json.loads(manifest.read_bytes())
        owned=changed["packages"][C["MESA_BASE"]]["outputs"]
        if defect=="missing-owner":
            owned[:]=[r for r in owned if r["path"]!="usr/lib/libssl.so.4"]
        elif defect=="wrong-link":
            next(r for r in changed["outputs"] if r["path"]=="usr/lib/dri/swrast_dri.so")["target"]="other"
        elif defect=="missing-target":
            for rows in (changed["outputs"],changed["packages"]["llvm-final"]["outputs"]):
                rows[:]=[r for r in rows if r["path"]!="usr/lib/libLLVM.so.21.1"]
        elif defect=="wrong-mode":
            for rows in (changed["outputs"],owned):
                next(r for r in rows if r["path"]=="usr/bin/perl")["mode"]=0o644
        elif defect=="missing-member":
            del changed["packages"]["mesa-final"]
            changed["packages"]["replacement"]={}
        else:
            changed["outputs"].append(dict(path="tmp/.X11-unix/X0",kind="file",mode=0o644))
        fake,fake_sha=evidence("fake-manifest.json",changed)
        wrong=dict(prepared,predecessor_manifest=identity(changed),predecessor_manifest_sha256=fake_sha)
        bad,bad_sha=evidence("fake-preparation.json",wrong)
        args=list(report_args)
        for flag,value in (("--predecessor-manifest",fake),("--predecessor-manifest-sha256",fake_sha),
                           ("--preparation-report",bad),("--preparation-report-sha256",bad_sha)):
            args[args.index(flag)+1]=value
        failure=cli(*args,success=False)
        assert "Xvnc inherited supplier" in failure or "Xvnc workspace mount target not empty" in failure
    shutil.rmtree(reference);shutil.copytree(other,reference)
    shutil.rmtree(selected);shutil.copytree(other,selected)
    assert "independent Xvnc preparation facts differ" in cli(*report_args,success=False)
    shutil.rmtree(reference);shutil.rmtree(selected)
    assert prepared==prepare(reference,2)==prepare(selected,2)

    pin_ref=Provenance.capture_pin(state,pin,repository="https://github.com/zog144/image-build",
        revision="ff2d274b63e8ea631b1b538634d7e2adb6848309",repository_path="project/pins/2026-10-01/commit-pin.py")
    p=Provenance(state,host_id="host-b",project_id="project-b",pin=pin_ref)
    b=ImageBuild(package_dir=selected,state_dir=state,provenance=p,integrity_policy=DEVELOPMENT)
    stage(b,staging,expected_id=transfer["transfer_id"],expected_source=["host-a","project-a"],destination_owner=owner)
    readback,readback_sha=evidence("installation-evidence.json",dict(host_id="host-b",installation_id="fixture"))
    opts=dict(expected_transfer_id=transfer["transfer_id"],destination_owner=owner,controller_peer=owner,
              installation=dict(identity="fixture",evidence_path=str(readback),evidence_sha256=readback_sha))
    protected=Path("/etc/zog")/("xvnc-custody-ci-"+tmp_path.name+"-"+os.urandom(8).hex())
    def admin(*args):
        subprocess.run(["sudo","-n",*map(str,args)],check=True)
    admin("install","-d","-o","root","-g","root","-m","0755",protected)
    try:
        _,_,target,approval,selector,current=material(tmp_path,protected,
            prepared_fixture=(b,source,transfer,opts),record_updates=LOCAL_RECORD)
        def builder():
            authority=CurrentSelection(current,state=state,package_dir=selected,
                provenance_path=selector["provenance_config"]["path"],
                controller_path=selector["controller_config"]["path"])
            return ImageBuild(package_dir=selected,state_dir=state,provenance=p,
                integrity_policy=DEVELOPMENT,compilation_environment="shared",extend_compiler=True,
                compiler_adoption=selector["selection"],adoption_authority=authority)
        receipt=adopt(builder(),source.generation,approval=approval,expected_approval_id=identity(approval))
        assert receipt["approval_id"]==selector["selection"]["approval_id"]
        selector["phase"]="current"
        temp,_=evidence("current-update.json",selector)
        admin("install","-o","root","-g","root","-m","0444",temp,current)
        b=builder()
        compiler=b._select(target)
        assert len(compiler.manifest["packages"])==77
        report_file,r=evidence("report.json",report)
        rargs=["--report",report_file,"--report-sha256",r]
        assert cli("verify",*rargs)["verified"]
        plan=b.plan_shared_open(C["XVNC"],toolchain=compiler)
        assert plan["opening"]["compiler_manifest_identity"]==report["predecessor_manifest"]
        assert plan["compiler_lineage"]["schema"]==2
        plan_file,ps=evidence("plan.json",plan)
        pargs=["--plan",plan_file,"--plan-sha256",ps]
        for field in ("compiler_generation","compiler_manifest_identity","integrity_policy"):
            changed=json.loads(json.dumps(plan))
            changed["opening"][field]="a"*64
            wrong,ws=evidence("wrong-plan.json",changed)
            assert "plan is not selected Xvnc predecessor" in cli("associate",*rargs,"--plan",wrong,"--plan-sha256",ws,success=False)
        association=cli("associate",*rargs,*pargs)
        assoc_file,a=evidence("association.json",association)
        args=[*rargs,*pargs,"--association",assoc_file,"--association-sha256",a]
        shutil.rmtree(selected);shutil.copytree(other,selected)
        assert "selected recipe facts differ" in cli("verify",*rargs,success=False)
        assert "selected recipe facts differ" in cli("submit",*args,success=False)
        shutil.rmtree(selected);shutil.copytree(reference,selected)
        assert cli("submit",*args)["verified"]
        control=FixtureController(state/"fixture-controller",compiler,DEVELOPMENT,"shared")
        b.runner=BoxControlRunner(execute=control)
        record=b.prepare_pipeline("image",compiler,targets=C["XVNC"],shared_open_plan=plan)
        assert not control.calls and record["status"]=="prepared"
        assert record["pipeline_id"]==association["pipeline_id"]
        assert cli("resume",*args,"--state",state)["verified"]
        directory=state/"image-build/pipelines"/record["pipeline_id"]
        shutil.rmtree(selected);shutil.copytree(other,selected)
        assert cli("resume",*args,"--state",state)["verified"]
        snapshot=directory/"package"
        shutil.rmtree(snapshot);shutil.copytree(other,snapshot)
        record["recipes"]=inventory(snapshot)
        (directory/"pipeline.json").write_text(json.dumps(record))
        assert "selected recipe facts differ" in cli("resume",*args,"--state",state,success=False)
        print("XVNC_CUSTODY_PR61",json.dumps(dict(report=report,plan=plan["opening"],
              inherited_fixture_packages=77,controller_calls=len(control.calls)),sort_keys=True))
    finally:
        admin("rm","-rf",protected)
