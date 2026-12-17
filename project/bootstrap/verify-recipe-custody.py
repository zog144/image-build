"""Local recipe custody checks; not a producer, grant publisher or writer fence."""
import argparse
import hashlib
import json
from pathlib import Path
import re

from zog.image_build.errors import ImageBuildError
from zog.image_build.filesystem import inventory
from zog.image_build.metadata import identity, load_packages, order
from zog.image_build.pins import validate

PREPARATION = {"xcb": "17d933d26509fd005d4829485253a9f990377f8d",
               "fonts": "fb6dfff5e4df4c60deb5f3fe5e75ee00755b534c"}
FONTS_PIN = "5a147e40f9a2bd5c155ef23a235b87a44b78d53801807ed846605a58104d2369"
XCB_PIN = "d3104eeddbbbe63fe3279c58ce9807f3b5250632ecdca4826abc028bcf923b36"
XCB_INVENTORY = {1: "dc8af7d57199419bd4e4b8ee0c249749d47b3144043b25c585d6cb728226dda7",
                 2: "7903a199ae1b615d95952509df0597f44e8aed329d3fd6c715291c1d0ef95333"}
CORE = ["check-final","libevdev-final","python-libevdev-final","xorgproto-final",
        "libXau-final","libXdmcp-final","xcb-proto-final","libxcb-final"]
FONTS = ["libpng-final","freetype-final","fontconfig-final"]


def require(ok, message):
    if not ok:
        raise ImageBuildError("recipe custody: "+message)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def real_dir(path, *, recipe_entries=True):
    path = Path(path)
    require(path.is_absolute() and path.resolve() == path and path.is_dir(),
            "canonical real directory required")
    if recipe_entries:
        require(not any(p.is_symlink() for p in path.rglob("*")), "redirected recipe entry")
    return path


def facts(path):
    path = real_dir(path)
    packages = load_packages(path)
    pin = validate(path, packages)
    return dict(inventory_identity=identity(inventory(path)), source_pins=identity(pin),
                monthly_identity=pin["monthly_identity"], month=pin["date"],
                recipes={n:p.fingerprint for n,p in packages.items()},
                commands={n:dict(steps=p.steps, environment=p.environment)
                          for n,p in packages.items()})


def make_report(reference, selected, monthly_pin, workload, capacity, limit):
    # reference is independently prepared from the exact reviewed checkout.
    # Never generate expected evidence from the mutable selected directory.
    require(type(capacity) is int and capacity > 0 and type(limit) is int
            and 1 <= limit <= 2, "positive capacity and explicit limit 1 or 2 required")
    jobs = min(capacity, limit)
    reference, selected = real_dir(reference), real_dir(selected)
    require(reference != selected, "independent reference directory required")
    f = facts(reference)
    from zog.image_build.pins import load
    original = load(monthly_pin)
    require(identity(original)==f["monthly_identity"] and original["date"]==f["month"],
            "original monthly source lock differs")
    packages = load_packages(reference)
    if workload == "xcb":
        require(sha(monthly_pin)==XCB_PIN and f["inventory_identity"]==XCB_INVENTORY[jobs],
                "not exact reviewed XCB job configuration")
        require(set(packages)==set(CORE+["xcb-util-final"])
                and list(order(packages,CORE))==CORE
                and list(order(packages,["xcb-util-final"]))==["xcb-util-final"], "XCB graph differs")
    elif workload == "fonts":
        require(jobs==2 and sha(monthly_pin)==FONTS_PIN and f["month"]=="2026-11-01"
                and set(packages)==set(FONTS) and list(order(packages,FONTS))==FONTS,
                "reviewed Fonts requires two jobs and exact three stages")
        # Reference must come from first_fonts.prepare at exact PR50;
        # compare all literal bytes, not a newly invented one-job variant.
        from zog.image_build.first_fonts import _review_selected
        _review_selected(packages,original)
        for name,p in packages.items():
            require("make -j2" in p.steps["build"][0][-1]
                    and "make -j2" in p.steps["install"][0][-1], "Fonts job limit differs")
    else:
        raise ImageBuildError("recipe custody: unknown workload")
    report = dict(schema=1, workload=workload, preparation_revision=PREPARATION[workload],
                  package_dir=str(selected), monthly_pin_sha256=sha(monthly_pin),
                  effective_processors=capacity, configured_limit=limit, jobs=jobs, **f)
    verify(report, selected)
    return report


def verify(report, directory):
    actual = facts(directory)
    require(all(report.get(k)==v for k,v in actual.items()), "selected recipe facts differ")
    return actual


def read_expected(path, expected):
    require(re.fullmatch("[0-9a-f]{64}",expected or "") is not None
            and sha(path)==expected, "independently selected evidence digest differs")
    return json.loads(Path(path).read_bytes())


def associate(report, report_sha, plan, plan_sha):
    opening=plan["opening"]
    targets=opening["package_order"]
    allowed=[CORE,["xcb-util-final"]] if report["workload"]=="xcb" else [FONTS]
    require(targets in allowed and plan.get("extend_compiler") is True,
            "plan is not selected additive workload")
    return dict(schema=1, report_sha256=report_sha, plan_sha256=plan_sha,
                pipeline_id=opening["pipeline_id"], targets=targets,
                package_dir=report["package_dir"])


def gate(report, association, plan, report_sha, plan_sha, *, state=None):
    require(association==associate(report,report_sha,plan,plan_sha),
            "approved report/plan association differs")
    if state is None:
        verify(report,report["package_dir"])
    else:
        # STATE includes compiler root filesystems with legitimate symlinks.
        # Check only the selected path and pipeline record, not unrelated state.
        state=real_dir(state, recipe_entries=False)
        pid=association["pipeline_id"]
        require(re.fullmatch("[0-9a-f]{32}",pid) is not None,"invalid pipeline identity")
        directory=state/"image-build/pipelines"/pid
        real_dir(directory, recipe_entries=False)
        record_path=directory/"pipeline.json"
        require(record_path.is_file() and not record_path.is_symlink(),
                "redirected pipeline record")
        record=json.loads(record_path.read_bytes())
        require(record["pipeline_id"]==pid and record["adopted_open_plan"]==plan
                and record["shared_open_plan"]==plan["opening"]
                and record["arguments"]["targets"]==association["targets"]
                and record["policy"].get("extend_compiler") is True,
                "retained pipeline intent differs")
        snapshot=directory/"package"
        verify(report,snapshot)
        require(record["recipes"]==inventory(snapshot)
                and record["source_pins"]==report["source_pins"],
                "retained pipeline snapshot binding differs")


def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="op",required=True)
    q=sub.add_parser("report")
    for key in ("reference","selected","monthly-pin"):
        q.add_argument("--"+key,type=Path,required=True)
    q.add_argument("--workload",choices=("fonts","xcb"),required=True)
    q.add_argument("--capacity",type=int,required=True)
    q.add_argument("--limit",type=int,required=True)
    for op in ("verify","associate","submit","resume"):
        q=sub.add_parser(op)
        q.add_argument("--report",type=Path,required=True)
        q.add_argument("--report-sha256",required=True)
        if op!="verify":
            q.add_argument("--plan",type=Path,required=True)
            q.add_argument("--plan-sha256",required=True)
        if op in ("submit","resume"):
            q.add_argument("--association",type=Path,required=True)
            q.add_argument("--association-sha256",required=True)
        if op=="resume":
            q.add_argument("--state",type=Path,required=True)
    a=p.parse_args()
    if a.op=="report":
        result=make_report(a.reference,a.selected,a.monthly_pin,a.workload,a.capacity,a.limit)
    else:
        report=read_expected(a.report,a.report_sha256)
        if a.op=="verify":
            verify(report,report["package_dir"])
            result={"verified":True}
        else:
            plan=read_expected(a.plan,a.plan_sha256)
            if a.op=="associate":
                verify(report,report["package_dir"])
                result=associate(report,a.report_sha256,plan,a.plan_sha256)
            else:
                association=read_expected(a.association,a.association_sha256)
                gate(report,association,plan,a.report_sha256,a.plan_sha256,
                     state=getattr(a,"state",None))
                result={"verified":True}
    print(json.dumps(result,sort_keys=True,indent=2))


if __name__=="__main__":
    main()
