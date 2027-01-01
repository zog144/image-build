"""Local recipe custody checks; not a producer, grant publisher or writer fence."""
import argparse
import hashlib
import json
from pathlib import Path
import posixpath
import re

from zog.image_build.errors import ImageBuildError
from zog.image_build.filesystem import inventory
from zog.image_build.metadata import identity, load_packages, order
from zog.image_build.pins import validate

PREPARATION = {"xcb": "17d933d26509fd005d4829485253a9f990377f8d",
               "fonts": "fb6dfff5e4df4c60deb5f3fe5e75ee00755b534c",
               "mesa": "7ffb0115ba2c01ca2b787c6112c3deba49585047",
               "xvnc": "77ba1bdd5c3b3b7b5aca6fd7d66194cebcd62984"}
FONTS_PIN = "5a147e40f9a2bd5c155ef23a235b87a44b78d53801807ed846605a58104d2369"
XCB_PIN = "d3104eeddbbbe63fe3279c58ce9807f3b5250632ecdca4826abc028bcf923b36"
XCB_INVENTORY = {1: "dc8af7d57199419bd4e4b8ee0c249749d47b3144043b25c585d6cb728226dda7",
                 2: "7903a199ae1b615d95952509df0597f44e8aed329d3fd6c715291c1d0ef95333"}
CORE = ["check-final","libevdev-final","python-libevdev-final","xorgproto-final",
        "libXau-final","libXdmcp-final","xcb-proto-final","libxcb-final"]
FONTS = ["libpng-final","freetype-final","fontconfig-final"]
MESA_PIN = "64b3ad0d5b9e0ade2dc62f566d6aae67ea71e68225b2c6b3cc12ed225d8eb61e"
# Exact corrected PR57 two-job selection (independent actual-manifest
# diagnostic and hosted fixture). This prevents an old, internally consistent
# reference/report pair from being labelled as the corrected preparation.
MESA_INVENTORY_2 = "e1ddc04bada6128c7e736a749ea2d65061efa4012fd35276162d838abd0c1f71"
MESA_LLVM_ORIGINAL = "13fb4dfad73ca3e6d4a3c18a9e63a9ab244554da7de95f1aa2e13118cd7f74bb"
MESA_LLVM_TEST_INSTALL = "5d24846dbf4fa88f8d3bc04f669879288ab3237249772deaa43cf478c7b5fd90"
MESA_LLVM_RESOLVED_2 = "36e2117c5188f7c1c9374b87860d21b6aac2c568cb9a1a771ad4af8bf009dcf6"
MESA_DRIVER_ORIGINAL = "ca038e493588848cfbf74b9b994e4b8a8eee158b1f242cdd7ca55788950baafb"
MESA_DRIVER_RESOLVED_2 = "25c488ed38540105107568d9c5a6c8c6cde92427810564f38e7c04cfc4ec3daa"
# These exact configure/test/install commands and output requirements do not
# vary with the supported one- or two-job limit.
MESA_DRIVER_VERIFICATION = "7a8e32b166e7c8944073e0d3773ab750f9ddf56c44b1d8bcaedc3aceb126ef85"
MESA = ["xtrans-final","libX11-final","libXext-final","libXfixes-final",
        "libXxf86vm-final","libdrm-final","libxshmfence-final","llvm-final",
        "mako-final","pyyaml-final","mesa-final"]
MESA_INHERITED = sorted("""bison-native-environment cmake-final expat-final flex-final
libxcb-final meson-final ninja-final pkgconf-final python-final python-installer-final
python-markupsafe-final python-packaging-final python-setuptools-final python-wheel-final
xorgproto-final zlib-native-environment""".split())
MESA_BASE = "accepted-python-base"
MESA_BASE_REQUIREMENTS = {
    "bison-native-environment": ("usr/bin/bison",),
    "flex-final": ("usr/bin/flex",),
    "python-final": ("usr/bin/python3",),
    "expat-final": ("usr/include/expat.h", "usr/lib/libexpat.so", "usr/lib/pkgconfig/expat.pc"),
    "zlib-native-environment": ("usr/include/zlib.h", "usr/lib/libz.so", "usr/lib/pkgconfig/zlib.pc"),
}


# Exact published post-Mesa two-job selection, reproduced from the original
# 77-package manifest. Keep the previous Mesa and historical pins unchanged.
XVNC_PIN = MESA_PIN
XVNC_INVENTORY_2 = "9e60e0375abc33cf9ff0061fd42c736a708aaf4cad768e68a54778f7fe83a938"
XVNC_SOURCE_PINS = "11762af46c9330c53c7da5f774728dc4663f3cd167752582e4224bc2ded081be"
XVNC = """bdftopcf-final libfontenc-final mkfontscale-final basic-font-final
libXfont2-final libjpeg-turbo-final libxkbfile-final pixman-final terminus-final
xkbcomp-final xkeyboard-config-final turbovnc-final mesa-demos-final""".split()
XVNC_BASE_REQUIREMENTS = {
    "openssl-final": ("usr/include/openssl/ssl.h", "usr/lib/libssl.so", "usr/lib/libcrypto.so",
                      "usr/lib/pkgconfig/openssl.pc", "usr/lib/pkgconfig/libssl.pc",
                      "usr/lib/pkgconfig/libcrypto.pc"),
    "perl-native-environment": ("usr/bin/perl",),
    "python-final": MESA_BASE_REQUIREMENTS["python-final"],
    "zlib-native-environment": MESA_BASE_REQUIREMENTS["zlib-native-environment"],
}
XVNC_REQUIREMENTS = {
    "cmake-final": ("usr/bin/cmake",),
    "freetype-final": ("usr/include/freetype2/ft2build.h", "usr/lib/libfreetype.so",
                       "usr/lib/pkgconfig/freetype2.pc"),
    "libX11-final": ("usr/lib/libX11.so", "usr/lib/libX11-xcb.so",
                     "usr/lib/pkgconfig/x11.pc", "usr/lib/pkgconfig/x11-xcb.pc"),
    "libXau-final": ("usr/lib/libXau.so", "usr/lib/pkgconfig/xau.pc"),
    "libXdmcp-final": ("usr/lib/libXdmcp.so", "usr/lib/pkgconfig/xdmcp.pc"),
    "libXext-final": ("usr/lib/libXext.so", "usr/lib/pkgconfig/xext.pc"),
    "llvm-final": ("usr/bin/llvm-config", "usr/lib/libLLVM.so", "usr/lib/libLLVM-21.so",
                   "usr/lib/libLLVM.so.21.1"),
    "mesa-final": ("usr/lib/libGL.so", "usr/lib/libGL.so.1", "usr/lib/pkgconfig/gl.pc",
                   "usr/lib/pkgconfig/dri.pc", "usr/include/GL/internal/dri_interface.h",
                   "usr/lib/dri/swrast_dri.so", "usr/lib/dri/libdril_dri.so",
                   "usr/lib/libgallium-25.3.0.so", "usr/lib/libgbm.so.1",
                   "usr/lib/gbm/dri_gbm.so", "usr/lib/libEGL.so.1",
                   "usr/lib/pkgconfig/egl.pc", "usr/lib/pkgconfig/gbm.pc"),
    "meson-final": ("usr/bin/meson",),
    "ninja-final": ("usr/bin/ninja",),
    "pkgconf-final": ("usr/bin/pkgconf", "usr/bin/pkg-config"),
    "xorgproto-final": ("usr/include/X11/X.h", "usr/share/pkgconfig/xproto.pc",
                       "usr/share/pkgconfig/glproto.pc", "usr/share/pkgconfig/kbproto.pc"),
    "xtrans-final": ("usr/share/pkgconfig/xtrans.pc",),
}
XVNC_INHERITED = sorted(set(XVNC_REQUIREMENTS) | set(XVNC_BASE_REQUIREMENTS))
XVNC_MOUNT_MODES = {"tmp": 0o755, "tmp/.X11-unix": 0o1777}
XVNC_ORIGINAL_RECIPES = {'basic-font-final': 'e6d61f60d779b7c95b5677fb48c0b643275def32a3bbe5a4d7c4fbbcb9d80f6c',
 'bdftopcf-final': 'c2e84c14458d1205c9d852f6ecf4431efebcaca240d03be8a3cf1deb1dd1eecb',
 'libXfont2-final': '5b806342b4e45da5fd49371ac2303394e7c89cd22a2b8f0fdec8f8abdfb647de',
 'libfontenc-final': '3ee7d873332dc8411312d3d11eeee9fbe8c0bcc0c26a3c808d921fcaed0ff6d4',
 'libjpeg-turbo-final': '8d1940fcafa84842e57a5d8f85475adedd07ce3811eb0ffa3de213eb134b11d0',
 'libxkbfile-final': '3658d6a4ddf08b2f041d0724315a08cfc6f0335cd819a3b699e0c4b333fa234a',
 'mesa-demos-final': 'f96f39864db8daa2c25e8bf19927ce823afbef588839f7a088cc1eb3f5998cf0',
 'mkfontscale-final': '09f48be58a69bf8f471e972692f6d36fe32d58816dc3e28d666ab49ae0e2a574',
 'pixman-final': '0dba9e9f94352c2bf47eece27505d74021491ed4c028a6099dec5cc232f39946',
 'terminus-final': '6ca82ef732b282f122af8dd8314cbfce9a48883c0ef3d58e45f64c45cfb069fb',
 'turbovnc-final': '27a0dbac8eb9183d50b6550fe53e94b21fe029ac8e2cab2fd8a672e613eca90e',
 'xkbcomp-final': 'b59632e94dea02f6335433d8d61e28efadea1f0d072f74a96c424e4eff8ab8e3',
 'xkeyboard-config-final': '5202a2b6c6237381c3c53d84f3c62be8fbdc6d057057c94063695d67ebeec67d'}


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


def owned_requirements(manifest, supplier, requirements, label):
    rows=manifest["outputs"]
    owned=manifest["packages"][supplier].get("outputs",[])
    root={r["path"]:r for r in rows}
    base={r["path"]:r for r in owned}
    require(len(root)==len(rows) and len(base)==len(owned),
            label+" output paths duplicated")
    for required in requirements:
        path=required
        seen=set()
        while True:
            r,b=root.get(path),base.get(path)
            require(path not in seen and r is not None and b is not None
                    and r.get("kind") in ("file","symlink")
                    and all(b.get(k)==v for k,v in r.items()),
                    label+" output differs: "+path)
            if r["kind"]=="file":
                require(not required.startswith("usr/bin/")
                        or (type(r.get("mode")) is int and r["mode"] & 0o111),
                        label+" tool not executable: "+path)
                break
            seen.add(path)
            target=r.get("target")
            require(isinstance(target,str) and bool(target),
                    label+" symlink differs: "+path)
            path=posixpath.normpath(target.lstrip("/") if target.startswith("/")
                                   else posixpath.join(posixpath.dirname(path),target))
            require(path!=".." and not path.startswith("../"),
                    label+" symlink escapes root")


def mesa_suppliers(manifest):
    # Derive the exact logical dependency suppliers from the independently
    # selected manifest, never from a submitted preparation report. Only the
    # five reviewed historical capabilities can resolve to accepted-python-base.
    inherited=manifest["packages"]
    aliases=set(MESA_INHERITED)-set(inherited)
    require(aliases <= set(MESA_BASE_REQUIREMENTS)
            and (not aliases or MESA_BASE in inherited),
            "Mesa inherited supplier membership differs")
    if aliases:
        owned_requirements(manifest,MESA_BASE,
                           (path for name in sorted(aliases) for path in MESA_BASE_REQUIREMENTS[name]),
                           "Mesa inherited supplier")
    return {name:MESA_BASE if name in aliases else name for name in MESA_INHERITED}


def mesa_reference(reference, monthly_pin, original, f, packages, capacity, limit,
                   preparation_report, preparation_report_sha256,
                   predecessor_manifest, predecessor_manifest_sha256):
    # Both raw digests are independently selected under the existing writer
    # fence. The reference is produced by the exact PR57 graphical preparer,
    # not by copying the live package directory or trusting a caller's job label.
    require(sha(monthly_pin)==MESA_PIN and f["month"]=="2026-10-01",
            "not exact canonical October Mesa pin")
    require(preparation_report is not None and predecessor_manifest is not None,
            "independent Mesa preparation report and predecessor required")
    prepared=read_expected(preparation_report,preparation_report_sha256)
    manifest=read_expected(predecessor_manifest,predecessor_manifest_sha256)
    generation=manifest["generation"]
    require(identity(manifest["inputs"])==generation
            and isinstance(manifest["packages"],dict) and manifest["packages"]
            and not set(MESA)&set(manifest["packages"]),
            "Mesa predecessor membership or identity differs")
    require(set(packages)==set(MESA) and list(order(packages,MESA))==MESA
            and list(order(packages,MESA,runtime_only=True))==MESA,
            "Mesa additive graph differs")
    suppliers=mesa_suppliers(manifest)
    expected=dict(status="source-preparation-only",groups=["mesa"],predecessor=generation,
                  inherited_dependencies=MESA_INHERITED,inherited_dependency_suppliers=suppliers,
                  predecessor_manifest=identity(manifest),
                  predecessor_manifest_sha256=predecessor_manifest_sha256,
                  predecessor_package_count=len(manifest["packages"]),
                  successor_package_count=len(manifest["packages"])+len(packages),
                  monthly_date=f["month"],effective_processors=capacity,
                  configured_limit=limit,jobs=min(capacity,limit),pin_sha256=MESA_PIN,
                  monthly_identity=f["monthly_identity"],targets=MESA,
                  recipes=f["recipes"],inventory_identity=f["inventory_identity"],
                  workspace_mount_modes=None)
    require(all(prepared.get(k)==v for k,v in expected.items())
            and all(type(prepared[k]) is int for k in ("predecessor_package_count","successor_package_count")),
            "independent Mesa preparation facts differ")
    driver=packages["mesa-final"]
    require(isinstance(prepared.get("original_recipes"),dict)
            and prepared["original_recipes"].get("llvm-final")==MESA_LLVM_ORIGINAL
            and prepared["original_recipes"].get("mesa-final")==MESA_DRIVER_ORIGINAL
            and identity(dict(steps={phase:driver.steps[phase]
                                      for phase in ("configure","test","install")},
                              outputs=driver.outputs,trees=driver.output_trees))==MESA_DRIVER_VERIFICATION
            and identity({phase:packages["llvm-final"].steps[phase]
                          for phase in ("test","install")})==MESA_LLVM_TEST_INSTALL
            and (expected["jobs"]!=2 or
                 (f["inventory_identity"]==MESA_INVENTORY_2
                  and f["recipes"]["llvm-final"]==MESA_LLVM_RESOLVED_2
                  and f["recipes"]["mesa-final"]==MESA_DRIVER_RESOLVED_2)),
            "not exact corrected Mesa LLVM/GBM/EGL preparation")
    # The snapshot's declared monthly_identity alone is not enough: bind each
    # literal source list to its exact canonical catalogue mapping.
    pin=validate(reference,packages)
    require(set(pin["packages"])==set(MESA), "Mesa source entries differ")
    for name,p in packages.items():
        project=name[:-6]
        recipe=project+"/stages/final"
        require(pin["packages"][name]==dict(project=project,recipe=recipe,
                    sources=original["packages"][project]["recipes"][recipe])
                and pin["packages"][name]["sources"]==list(p.sources),
                "Mesa canonical source mapping differs: "+name)
    require(sum(len(p.sources) for p in packages.values())==17,
            "Mesa source input count differs")
    return dict(predecessor=generation,predecessor_manifest=identity(manifest),
                predecessor_manifest_sha256=predecessor_manifest_sha256,
                predecessor_package_count=expected["predecessor_package_count"],
                successor_package_count=expected["successor_package_count"],
                inherited_dependencies=MESA_INHERITED,inherited_dependency_suppliers=suppliers,
                preparation_report_sha256=preparation_report_sha256,targets=MESA)


def xvnc_suppliers(manifest):
    inherited=manifest["packages"]
    require(set(XVNC_REQUIREMENTS) <= set(inherited)
            and MESA_BASE in inherited
            and not set(XVNC_BASE_REQUIREMENTS) & set(inherited),
            "Xvnc inherited supplier membership differs")
    for supplier,paths in XVNC_REQUIREMENTS.items():
        owned_requirements(manifest,supplier,paths,"Xvnc inherited supplier "+supplier)
    owned_requirements(manifest,MESA_BASE,
                       (path for paths in XVNC_BASE_REQUIREMENTS.values() for path in paths),
                       "Xvnc inherited supplier "+MESA_BASE)
    return {name:MESA_BASE if name in XVNC_BASE_REQUIREMENTS else name for name in XVNC_INHERITED}


def xvnc_reference(reference, monthly_pin, original, f, packages, capacity, limit,
                   preparation_report, preparation_report_sha256,
                   predecessor_manifest, predecessor_manifest_sha256):
    require(capacity==2 and limit==2 and sha(monthly_pin)==XVNC_PIN
            and f["month"]=="2026-10-01", "not exact canonical two-job October Xvnc pin")
    require(preparation_report is not None and predecessor_manifest is not None,
            "independent Xvnc preparation report and predecessor required")
    prepared=read_expected(preparation_report,preparation_report_sha256)
    manifest=read_expected(predecessor_manifest,predecessor_manifest_sha256)
    generation=manifest["generation"]
    require(identity(manifest["inputs"])==generation
            and isinstance(manifest["packages"],dict) and len(manifest["packages"])==77
            and not set(XVNC)&set(manifest["packages"]),
            "Xvnc predecessor membership or identity differs")
    require(set(packages)==set(XVNC) and list(order(packages,XVNC))==XVNC
            and list(order(packages,XVNC,runtime_only=True))==XVNC,
            "Xvnc additive graph differs")
    suppliers=xvnc_suppliers(manifest)
    rows=manifest["outputs"]
    root={r["path"]:r for r in rows}
    require(len(root)==len(rows), "Xvnc predecessor paths duplicated")
    for name,mode in XVNC_MOUNT_MODES.items():
        r=root.get(name)
        require((r is None and mode==0o1777) or
                (r is not None and r.get("kind")=="directory" and r.get("mode")==mode),
                "Xvnc workspace mount mode differs: "+name)
    require(not any(path.startswith("tmp/.X11-unix/") for path in root),
            "Xvnc workspace mount target not empty")
    expected=dict(status="source-preparation-only",groups=["xvnc"],predecessor=generation,
                  inherited_dependencies=XVNC_INHERITED,inherited_dependency_suppliers=suppliers,
                  predecessor_manifest=identity(manifest),
                  predecessor_manifest_sha256=predecessor_manifest_sha256,
                  predecessor_package_count=77,successor_package_count=90,
                  monthly_date=f["month"],effective_processors=capacity,
                  configured_limit=limit,jobs=2,pin_sha256=XVNC_PIN,
                  monthly_identity=f["monthly_identity"],targets=XVNC,
                  recipes=f["recipes"],inventory_identity=f["inventory_identity"],
                  workspace_mount_modes=XVNC_MOUNT_MODES)
    require(all(prepared.get(k)==v for k,v in expected.items())
            and all(type(prepared[k]) is int for k in ("predecessor_package_count","successor_package_count")),
            "independent Xvnc preparation facts differ")
    require(prepared.get("original_recipes")==XVNC_ORIGINAL_RECIPES
            and f["inventory_identity"]==XVNC_INVENTORY_2
            and f["source_pins"]==XVNC_SOURCE_PINS,
            "not exact reviewed Xvnc preparation")
    pin=validate(reference,packages)
    require(set(pin["packages"])==set(XVNC), "Xvnc source entries differ")
    for name,p in packages.items():
        project=name[:-6]
        recipe=project+"/stages/final"
        require(pin["packages"][name]==dict(project=project,recipe=recipe,
                    sources=original["packages"][project]["recipes"][recipe])
                and pin["packages"][name]["sources"]==list(p.sources),
                "Xvnc canonical source mapping differs: "+name)
    require(sum(len(p.sources) for p in packages.values())==13,
            "Xvnc source input count differs")
    return dict(predecessor=generation,predecessor_manifest=identity(manifest),
                predecessor_manifest_sha256=predecessor_manifest_sha256,
                predecessor_package_count=77,successor_package_count=90,
                inherited_dependencies=XVNC_INHERITED,inherited_dependency_suppliers=suppliers,
                workspace_mount_modes=XVNC_MOUNT_MODES,
                preparation_report_sha256=preparation_report_sha256,targets=XVNC)


def make_report(reference, selected, monthly_pin, workload, capacity, limit, *,
                preparation_report=None, preparation_report_sha256=None,
                predecessor_manifest=None, predecessor_manifest_sha256=None):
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
    extra={}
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
    elif workload == "mesa":
        extra=mesa_reference(reference,monthly_pin,original,f,packages,capacity,limit,
                             preparation_report,preparation_report_sha256,
                             predecessor_manifest,predecessor_manifest_sha256)
    elif workload == "xvnc":
        extra=xvnc_reference(reference,monthly_pin,original,f,packages,capacity,limit,
                             preparation_report,preparation_report_sha256,
                             predecessor_manifest,predecessor_manifest_sha256)
    else:
        raise ImageBuildError("recipe custody: unknown workload")
    report = dict(schema=1, workload=workload, preparation_revision=PREPARATION[workload],
                  package_dir=str(selected), monthly_pin_sha256=sha(monthly_pin),
                  effective_processors=capacity, configured_limit=limit, jobs=jobs, **f, **extra)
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
    allowed={"xcb":[CORE,["xcb-util-final"]],"fonts":[FONTS],"mesa":[MESA],"xvnc":[XVNC]}[report["workload"]]
    if report["workload"] in ("mesa","xvnc"):
        require(opening.get("compiler_generation")==report["predecessor"]
                and opening.get("compiler_manifest_identity")==report["predecessor_manifest"]
                and opening.get("integrity_policy")=="development",
                "plan is not selected "+("Mesa" if report["workload"]=="mesa" else "Xvnc")+" predecessor")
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
    q.add_argument("--workload",choices=("fonts","xcb","mesa","xvnc"),required=True)
    q.add_argument("--capacity",type=int,required=True)
    q.add_argument("--limit",type=int,required=True)
    q.add_argument("--preparation-report",type=Path)
    q.add_argument("--preparation-report-sha256")
    q.add_argument("--predecessor-manifest",type=Path)
    q.add_argument("--predecessor-manifest-sha256")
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
        result=make_report(a.reference,a.selected,a.monthly_pin,a.workload,a.capacity,a.limit,
                           preparation_report=a.preparation_report,
                           preparation_report_sha256=a.preparation_report_sha256,
                           predecessor_manifest=a.predecessor_manifest,
                           predecessor_manifest_sha256=a.predecessor_manifest_sha256)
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

