"""Exact existing XCB recipe/owner-pin graph; no live package build."""
import ast
import hashlib
import json
import os
from pathlib import Path

import pytest

from zog.image_build.metadata import order
from zog.image_build.recipe_snapshots import materialize

ROOT=Path(__file__).resolve().parents[1]/"project"
PIN_SHA="d3104eeddbbbe63fe3279c58ce9807f3b5250632ecdca4826abc028bcf923b36"
XCB=("check-final","libevdev-final","python-libevdev-final","xorgproto-final",
     "libXau-final","libXdmcp-final","xcb-proto-final","libxcb-final")


def test_exact_xcb_plan_and_runtime_composition_boundary(tmp_path):
    # The frozen portability source lacks the monthly catalogue file.
    # Use the independently pinned historical catalogue, not a reconstructed
    # lock generated from these recipes.
    if not os.environ.get("ZOG_XCB_MONTHLY_PIN"):
        pytest.skip("independently pinned XCB monthly catalogue not supplied")
    pin=Path(os.environ["ZOG_XCB_MONTHLY_PIN"])
    assert hashlib.sha256(pin.read_bytes()).hexdigest()==PIN_SHA
    plan=ast.literal_eval((ROOT/"bootstrap/graphics-xcb.py").read_text())
    staged,packages=materialize(ROOT/"package",plan["stages"],tmp_path/"recipes",
                                pin_date="2026-10-01",monthly_pin_path=pin)
    assert tuple(plan["targets"])==XCB
    assert order(packages,plan["targets"])==XCB
    assert order(packages,["xcb-proto-final"])==("xcb-proto-final",)
    assert order(packages,["libxcb-final"])==XCB
    runtime=order(packages,["libxcb-final"],runtime_only=True)
    assert runtime==("xorgproto-final","libXau-final","libXdmcp-final","libxcb-final")
    assert order(packages,plan["targets"],runtime_only=True)==XCB
    print("XCB_PLAN "+json.dumps(dict(pin_sha256=PIN_SHA,monthly_identity=staged["monthly_identity"],
          minimal_targets=["xcb-proto-final"],libxcb_build_order=list(XCB),
          libxcb_runtime=list(runtime),full_profile_runtime=list(XCB),
          sources={n:list(packages[n].sources) for n in XCB}),sort_keys=True))
    # A normal image composition is exactly the runtime closure of selected
    # targets, not its toolchain root plus those outputs.
    assert "gcc-final" not in runtime and "xcb-proto-final" not in runtime


def test_core_then_xcb_util_retains_existing_membership(tmp_path):
    if not os.environ.get("ZOG_XCB_MONTHLY_PIN"):
        pytest.skip("independently pinned XCB monthly catalogue not supplied")
    pin=Path(os.environ["ZOG_XCB_MONTHLY_PIN"])
    assert hashlib.sha256(pin.read_bytes()).hexdigest()==PIN_SHA
    core=ast.literal_eval((ROOT/"bootstrap/graphics-xcb.py").read_text())
    support=ast.literal_eval((ROOT/"bootstrap/graphics-xcb-i3-support.py").read_text())
    util=next(row for row in support["stages"] if row["id"]=="xcb-util-final")
    _,packages=materialize(ROOT/"package",core["stages"]+[util],tmp_path/"recipes",
                           pin_date="2026-10-01",monthly_pin_path=pin)
    assert order(packages,core["targets"])==XCB
    assert order(packages,core["targets"],runtime_only=True)==XCB
    assert order(packages,["xcb-util-final"])==("xcb-util-final",)
    assert order(packages,["xcb-util-final"],runtime_only=True)==("xcb-util-final",)
    build=packages["xcb-util-final"].steps
    assert "xcb" in json.dumps(build).lower()
    print("XCB_SUCCESSOR_PLAN",json.dumps(dict(first=list(XCB),second=["xcb-util-final"],
        cumulative_additions=list(XCB)+["xcb-util-final"],second_source=list(packages["xcb-util-final"].sources)),sort_keys=True))


def test_xcb_resolved_jobs_and_recipe_identities(tmp_path):
    import runpy
    from zog.image_build.errors import ImageBuildError
    from zog.image_build.metadata import load_packages
    if not os.environ.get("ZOG_XCB_MONTHLY_PIN"):
        pytest.skip("independently pinned XCB monthly catalogue not supplied")
    helper=runpy.run_path(str(ROOT/"bootstrap/prepare-xcb-recipes.py"))
    pin=Path(os.environ["ZOG_XCB_MONTHLY_PIN"])
    reports=[]
    for limit, jobs in ((None,2),(1,1),(8,2)):
        dest=tmp_path/str(limit)
        report=helper["prepare"](ROOT,pin,dest,2,limit)
        assert report["jobs"]==jobs
        assert len(report["recipes"])==9
        packages=load_packages(dest)
        assert report["recipes"]=={n:p.fingerprint for n,p in packages.items()}
        for name, package in packages.items():
            commands=[argv for phase in package.steps.values() for argv in phase]
            assert all(argv[0]=="/usr/bin/env" and "MAKEFLAGS" in argv for argv in commands)
            joined=json.dumps(commands)
            if name in helper["MAKE_COUNTS"]:
                assert f"/usr/bin/make -j{jobs} MAKE=" in joined
                assert "recursive make parallelism override refused" in joined
                assert "make -j8" not in joined
            elif name in helper["MESON"]:
                assert f"-j{jobs}" in joined
                assert "--no-rebuild" in joined and "--num-processes" in joined
            else:
                assert "compileall -j1" in joined
        with pytest.raises(ImageBuildError,match="new recipe destination"):
            helper["prepare"](ROOT,pin,dest,2,limit)
        reports.append(report)
        print("XCB_RESOLVED_JOBS",json.dumps(report,sort_keys=True))
    assert reports[0]["recipes"]==reports[2]["recipes"]
    assert reports[0]["inventory_identity"]==reports[2]["inventory_identity"]
    for name in (*XCB,"xcb-util-final"):
        if name!="python-libevdev-final":
            assert reports[0]["recipes"][name]!=reports[1]["recipes"][name]
    for invalid in (0,-1,True):
        with pytest.raises(ImageBuildError):
            helper["jobs_for"](invalid)
        with pytest.raises(ImageBuildError):
            helper["jobs_for"](2,invalid)


@pytest.mark.parametrize("jobs",[1,2])
def test_xcb_recursive_make_guard(tmp_path,jobs):
    import runpy
    import subprocess
    helper=runpy.run_path(str(ROOT/"bootstrap/prepare-xcb-recipes.py"))
    # Actual GNU make recursion; no package build or controller/Host access.
    (tmp_path/"Makefile").write_text("all:\n\t+$(MAKE) -f child.mk\n")
    (tmp_path/"child.mk").write_text("all:\n\t@printf '%s\\n' '$(MAKEFLAGS)'\n")
    script=helper["make_prelude"](jobs)+"zog_make"
    env=dict(os.environ)
    for key in helper["CLEAR"]:
        env[key]="-j99"
    command=["/usr/bin/env",*[v for key in helper["CLEAR"] for v in ("-u",key)],
             "/bin/bash","-eu","-o","pipefail","-c",script]
    run=subprocess.run(command,cwd=tmp_path,env=env,text=True,capture_output=True)
    assert run.returncode==0,run.stderr
    assert "-j99" not in run.stdout
    assert "jobserver unavailable" not in run.stderr
    if jobs==2:
        assert "-j2" in run.stdout and "--jobserver" in run.stdout
    for call in ("$(MAKE) -j8", "make --jobs=8"):
        (tmp_path/"Makefile").write_text("all:\n\t+"+call+" -f child.mk\n")
        refused=subprocess.run(command,cwd=tmp_path,env=env,text=True,capture_output=True)
        assert refused.returncode!=0
        assert "recursive make parallelism override refused" in refused.stderr

def test_recipe_custody_substitution_and_resume(tmp_path):
    import runpy
    import shutil
    from zog.image_build.errors import ImageBuildError
    from zog.image_build.filesystem import inventory
    from zog.image_build.metadata import identity
    if not os.environ.get("ZOG_XCB_MONTHLY_PIN"):
        pytest.skip("independent pin missing")
    pin=Path(os.environ["ZOG_XCB_MONTHLY_PIN"])
    helper=runpy.run_path(str(ROOT/"bootstrap/prepare-xcb-recipes.py"))
    c=runpy.run_path(str(ROOT/"bootstrap/verify-recipe-custody.py"))
    two,one,selected,original=[tmp_path/n for n in ("two","one","selected","original")]
    helper["prepare"](ROOT,pin,two,2,2)
    helper["prepare"](ROOT,pin,one,2,1)
    shutil.copytree(two,selected)
    report=c["make_report"](two,selected,pin,"xcb",2,2)
    core=ast.literal_eval((ROOT/"bootstrap/graphics-xcb.py").read_text())
    support=ast.literal_eval((ROOT/"bootstrap/graphics-xcb-i3-support.py").read_text())
    materialize(ROOT/"package",core["stages"]+[support["stages"][0]],original,
                pin_date="2026-10-01",monthly_pin_path=pin)
    pid="a"*32
    plan=dict(extend_compiler=True,opening=dict(pipeline_id=pid,package_order=list(XCB)))
    rs,ps=identity(report),identity(plan)
    assoc=c["associate"](report,rs,plan,ps)
    c["gate"](report,assoc,plan,rs,ps)
    for replacement in (one,original):
        shutil.rmtree(selected)
        shutil.copytree(replacement,selected)
        with pytest.raises(ImageBuildError,match="selected recipe facts differ"):
            c["verify"](report,selected)
        with pytest.raises(ImageBuildError,match="selected recipe facts differ"):
            c["gate"](report,assoc,plan,rs,ps)
    shutil.rmtree(selected)
    shutil.copytree(one,selected)
    one_report=c["make_report"](one,selected,pin,"xcb",2,1)
    shutil.rmtree(selected)
    shutil.copytree(two,selected)
    with pytest.raises(ImageBuildError,match="selected recipe facts differ"):
        c["verify"](one_report,selected)
    state=tmp_path/"state"
    directory=state/"image-build/pipelines"/pid
    snapshot=directory/"package"
    shutil.copytree(two,snapshot)
    record=dict(pipeline_id=pid,adopted_open_plan=plan,shared_open_plan=plan["opening"],
                arguments=dict(targets=list(XCB)),policy=dict(extend_compiler=True),
                recipes=inventory(snapshot),source_pins=report["source_pins"])
    (directory/"pipeline.json").write_text(json.dumps(record))
    c["gate"](report,assoc,plan,rs,ps,state=state)
    shutil.rmtree(snapshot)
    shutil.copytree(one,snapshot)
    record["recipes"]=inventory(snapshot)
    (directory/"pipeline.json").write_text(json.dumps(record))
    with pytest.raises(ImageBuildError,match="selected recipe facts differ"):
        c["gate"](report,assoc,plan,rs,ps,state=state)
    print("RECIPE_CUSTODY: exact accepted; one/two/original substitutions and internally consistent altered snapshot refused")
