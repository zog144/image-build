"""Prepare source-only graphical stages using existing literal snapshot machinery.

The caller supplies the independently selected predecessor manifest and source lock.
No Host access, controller calls, source downloads or compilation occur here.
The output is a preparation candidate, not authorization to submit or publish.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import os
from pathlib import Path
import posixpath
import pprint
import re
import runpy
import shutil
import tempfile

from zog.image_build.errors import ImageBuildError
from zog.image_build.filesystem import digest, inventory, sync_directory, sync_tree
from zog.image_build.metadata import identity, literal, load_packages, order
from zog.image_build.pins import load as load_pin, validate
from zog.image_build.recipe_snapshots import materialize

# Reuse the exact PR51 helper. It does not run its CLI when imported.
_xcb = runpy.run_path(str(Path(__file__).with_name("prepare-xcb-recipes.py")))
jobs_for, make_prelude, CLEAR = (_xcb[k] for k in ("jobs_for", "make_prelude", "CLEAR"))

# PR57 extends the existing October root filesystem, not a December version.
MONTHLY_DATE = "2026-10-01"

TARGETS = {"llvm": ("llvm-final",),
           "mesa": ("mesa-final",),
           "xvnc": ("turbovnc-final", "mesa-demos-final"),
           "xterm": ("xterm-final",),
           "i3": ("i3-final",)}
# Existing recipes whose definitions omit dependencies explicitly supplied by
# the inherited XCB/X11 compiler. Add edges only in the new selected snapshot.
EDGES = {
    "libXext-final": ("libX11-final", "xorgproto-final"),
    "llvm-final": ("cmake-final", "ninja-final"),
    "mesa-final": ("meson-final", "ninja-final", "pkgconf-final"),
    "turbovnc-final": ("cmake-final", "ninja-final", "pkgconf-final", "llvm-final"),
    "i3-final": ("meson-final", "ninja-final", "pkgconf-final"),
    "xcb-util-image-final": ("libxcb-final",),
    "xcb-util-keysyms-final": ("libxcb-final",),
    "xcb-util-wm-final": ("libxcb-final",),
    "xcb-util-xrm-final": ("libxcb-final",),
    "xcb-util-cursor-final": ("libxcb-final",),
}
STAGES = frozenset("""xtrans libX11 libXext libXfixes libxkbfile libfontenc libXfont2 libICE
libSM libXt xcb-util-image xcb-util-keysyms xcb-util-wm xcb-util-xrm
llvm mesa mesa-demos libdrm libxshmfence libXxf86vm mako pyyaml
basic-font bdftopcf cairo fribidi glib harfbuzz libXaw libXft libXmu
libXpm libXrender libev libjpeg-turbo libxkbcommon luit mkfontscale
pango pixman startup-notification xcb-util-cursor xcb-util-renderutil
xkbcomp xkeyboard-config xterm yajl i3 turbovnc terminus pcre2""".split())

XCB_EXTENSIONS = ("glx", "randr", "shm", "xkb", "xinerama", "shape",
                  "render", "dri2", "dri3", "present", "sync", "xfixes")
XCB_GROUP_EXTENSIONS = {"llvm": set(),
                        "mesa": {"glx", "randr", "shm", "dri2", "dri3", "present", "sync", "xfixes"},
                        "xvnc": {"glx", "randr", "shm", "dri2", "dri3", "present", "sync", "xfixes"},
                        "i3": {"xkb", "xinerama", "randr", "shape", "render"},
                        "xterm": set()}
XCB_CORE_PATHS = ("usr/include/xcb/xcb.h", "usr/lib/libxcb.so", "usr/lib/pkgconfig/xcb.pc")
INHERITED_PATHS = {
    "libxcb-final": XCB_CORE_PATHS + tuple(p for x in XCB_EXTENSIONS for p in
                          (f"usr/include/xcb/{x}.h", f"usr/lib/libxcb-{x}.so",
                           f"usr/lib/pkgconfig/xcb-{x}.pc")),
    "freetype-final": ("usr/include/freetype2/ft2build.h", "usr/lib/libfreetype.so",
                       "usr/lib/pkgconfig/freetype2.pc"),
    "fontconfig-final": ("usr/lib/libfontconfig.so", "usr/lib/pkgconfig/fontconfig.pc"),
    "libXau-final": ("usr/lib/libXau.so", "usr/lib/pkgconfig/xau.pc"),
    "libXdmcp-final": ("usr/lib/libXdmcp.so", "usr/lib/pkgconfig/xdmcp.pc"),
    "xtrans-final": ("usr/share/pkgconfig/xtrans.pc",),
    "libXext-final": ("usr/lib/libXext.so", "usr/lib/pkgconfig/xext.pc"),
    "mesa-final": ("usr/lib/libGL.so", "usr/lib/libGL.so.1",
                   "usr/lib/pkgconfig/gl.pc", "usr/lib/pkgconfig/dri.pc",
                   "usr/include/GL/internal/dri_interface.h",
                   "usr/lib/dri/swrast_dri.so", "usr/lib/dri/libdril_dri.so",
                   "usr/lib/libgallium-25.3.0.so", "usr/lib/libgbm.so.1",
                   "usr/lib/gbm/dri_gbm.so", "usr/lib/libEGL.so.1"),
    "llvm-final": ("usr/bin/llvm-config", "usr/lib/libLLVM.so"),
    "libpng-final": ("usr/include/png.h", "usr/lib/libpng16.so"),
    "libX11-final": ("usr/lib/libX11.so", "usr/lib/libX11-xcb.so",
                     "usr/lib/pkgconfig/x11-xcb.pc"),
    "libXfixes-final": ("usr/include/X11/extensions/Xfixes.h", "usr/lib/libXfixes.so",
                       "usr/lib/pkgconfig/xfixes.pc"),
    "xorgproto-final": ("usr/include/X11/X.h", "usr/share/pkgconfig/xproto.pc"),
    "bison-native-environment": ("usr/bin/bison",),
    "perl-native-environment": ("usr/bin/perl",),
    "python-final": ("usr/bin/python3",),
    "flex-final": ("usr/bin/flex",),
    "cmake-final": ("usr/bin/cmake",),
    "ninja-final": ("usr/bin/ninja",),
    "meson-final": ("usr/bin/meson",),
    "pkgconf-final": ("usr/bin/pkgconf", "usr/bin/pkg-config"),
    "expat-final": ("usr/include/expat.h", "usr/lib/libexpat.so"),
    "openssl-final": ("usr/include/openssl/ssl.h", "usr/lib/libssl.so", "usr/lib/libcrypto.so"),
    "ncurses-temporary": ("usr/bin/infocmp",),
    "util-linux-native-environment": ("usr/lib/libuuid.so", "usr/lib/pkgconfig/uuid.pc"),
}

# The imported compiler retains these historical dependencies as outputs of
# accepted-python-base, not independent package records. Only this explicit
# capability list may be resolved through that record; no arbitrary fallback
# to an unowned path, Host executable or invented package membership.
BASE_SUPPLIER = "accepted-python-base"
BASE_REQUIREMENTS = {
    "bison-native-environment": ("usr/bin/bison",),
    "flex-final": ("usr/bin/flex",),
    "python-final": ("usr/bin/python3",),
    "expat-final": ("usr/include/expat.h", "usr/lib/libexpat.so", "usr/lib/pkgconfig/expat.pc"),
    "zlib-native-environment": ("usr/include/zlib.h", "usr/lib/libz.so", "usr/lib/pkgconfig/zlib.pc"),
    "perl-native-environment": ("usr/bin/perl",),
    "openssl-final": ("usr/include/openssl/ssl.h", "usr/lib/libssl.so",
                      "usr/lib/libcrypto.so", "usr/lib/pkgconfig/openssl.pc"),
}


def fail(message):
    raise ImageBuildError("graphical preparation: " + message)


def dependencies(catalogue, name):
    if not name.endswith("-final") or name[:-6] not in STAGES:
        fail("missing inherited package or selected graphical recipe: " + name)
    path = catalogue / name[:-6] / "stages/final"
    deps = literal(path / "dependencies.py")
    for key in ("build", "runtime"):
        added = EDGES.get(name, ())
        if key == "runtime":
            added = tuple(n for n in added if n not in {"cmake-final", "ninja-final", "meson-final", "pkgconf-final"})
        deps[key] = list(dict.fromkeys(deps[key] + list(added)))
    return deps


def plan(catalogue, inherited, groups, base_requirements=()):
    visiting, visited, selected, used = set(), set(), [], set()
    if not groups or any(group not in TARGETS for group in groups):
        fail("select llvm, mesa, xvnc, xterm and/or i3")
    def visit(name):
        if name in inherited or name in base_requirements:
            used.add(name)
            return
        if name in visiting:
            fail("dependency cycle: " + name)
        if name in visited:
            return
        visiting.add(name)
        d = dependencies(catalogue, name)
        for dep in sorted(set(sum((d.get(k, []) for k in ("build", "runtime", "test")), []))):
            visit(dep)
        visiting.remove(name)
        visited.add(name)
        selected.append(name)
    for group in groups:
        for target in TARGETS[group]:
            visit(target)
    if not selected:
        fail("all requested packages are already inherited")
    return selected, used


def check_base_requirements(manifest, used):
    aliases = sorted(set(used) - set(manifest["packages"]))
    if not aliases:
        return {}
    supplier = manifest["packages"].get(BASE_SUPPLIER, {})
    owned = supplier.get("outputs", [])
    root = {r["path"]: r for r in manifest["outputs"]}
    base = {r["path"]: r for r in owned}
    if len(base) != len(owned):
        fail("duplicate inherited base output path")

    def require_path(name, path):
        seen = set()
        while True:
            r, b = root.get(path), base.get(path)
            # Development integrity omits root file hashes, not the original
            # package output records. Compare all recorded root row fields.
            if (path in seen or not r or not b
                    or r.get("kind") not in {"file", "symlink"}
                    or any(b.get(k) != v for k, v in r.items())):
                fail(name + " inherited base output absent or inconsistent: " + path)
            if r["kind"] == "file":
                if path.startswith("usr/bin/") and not r.get("mode", 0) & 0o111:
                    fail(name + " inherited base tool is not executable: " + path)
                return
            seen.add(path)
            target = r.get("target")
            if not isinstance(target, str) or not target:
                fail(name + " invalid inherited base symlink: " + path)
            path = posixpath.normpath(target.lstrip("/") if target.startswith("/")
                                      else posixpath.join(posixpath.dirname(path), target))
            if path == ".." or path.startswith("../"):
                fail(name + " inherited base symlink escapes root")

    for name in aliases:
        if name not in BASE_REQUIREMENTS or BASE_SUPPLIER not in manifest["packages"]:
            fail("missing inherited package: " + name)
        for path in BASE_REQUIREMENTS[name]:
            require_path(name, path)
    return {name: BASE_SUPPLIER for name in aliases}


def check_inherited(manifest, used, groups):
    paths = {r["path"] for r in manifest["outputs"] if r["kind"] in ("file", "symlink")}
    checks = dict(INHERITED_PATHS)
    relevant = set().union(*(XCB_GROUP_EXTENSIONS[g] for g in groups))
    checks["libxcb-final"] = XCB_CORE_PATHS + tuple(
        p for x in sorted(relevant) for p in
        (f"usr/include/xcb/{x}.h", f"usr/lib/libxcb-{x}.so", f"usr/lib/pkgconfig/xcb-{x}.pc"))
    if "xvnc" in groups:
        checks["xorgproto-final"] += ("usr/share/pkgconfig/glproto.pc", "usr/share/pkgconfig/kbproto.pc")
        # Mesa is already published in the Xvnc-only batch. Its DRI loader
        # dlopens the Gallium driver and shared LLVM; neither need appear
        # directly in Xvnc's ELF NEEDED list. The originating package records
        # must be inherited rather than synthesized into the next generation.
        if "mesa-final" in used:
            if "llvm-final" not in manifest["packages"]:
                fail("inherited Mesa has no shared LLVM package")
            used = set(used) | {"llvm-final"}
    if {"mesa", "llvm"} & set(groups):
        # These are actual command/configure requirements, not additions to
        # the inherited compiler's package set or a different toolchain.
        tools = {"usr/bin/cc", "usr/bin/g++"}
        checks["zlib-native-environment"] = ("usr/include/zlib.h", "usr/lib/libz.so")
        if "mesa" in groups:
            tools.update(("usr/bin/m4", "usr/bin/make", "usr/bin/patch", "usr/bin/sha256sum"))
            checks["zlib-native-environment"] += ("usr/lib/pkgconfig/zlib.pc",)
            if "xvnc" not in groups:
                checks["xorgproto-final"] += ("usr/share/pkgconfig/glproto.pc",)
            checks["expat-final"] += ("usr/lib/pkgconfig/expat.pc",)
            checks["libX11-final"] += ("usr/lib/pkgconfig/x11.pc",)
            checks["libXext-final"] = ("usr/lib/libXext.so", "usr/lib/pkgconfig/xext.pc")
            checks["libXxf86vm-final"] = ("usr/lib/libXxf86vm.so", "usr/lib/pkgconfig/xxf86vm.pc")
            checks["libxshmfence-final"] = ("usr/lib/libxshmfence.so", "usr/lib/pkgconfig/xshmfence.pc")
            checks["libdrm-final"] = ("usr/lib/libdrm.so", "usr/lib/pkgconfig/libdrm.pc")
            checks["llvm-final"] = ("usr/bin/llvm-config", "usr/bin/llvm-tblgen",
                                     "usr/lib/libLLVM.so", "usr/lib/cmake/llvm/LLVMConfig.cmake",
                                     "usr/include/llvm/IR/Module.h")
        # Inherited capability suppliers may have historical package IDs.
        # Check paths without pretending to know the actual native manifest.
        if tools - paths:
            fail("inherited compiler tool path(s) absent: " + ", ".join(sorted(tools - paths)))
    missing = {n: sorted(set(checks[n]) - paths) for n in sorted(used)
               if n in checks and set(checks[n]) - paths}
    if missing:
        fail("inherited output(s) absent from manifest: " + json.dumps(missing, sort_keys=True))
    # A manifest only measures recorded paths. Actual in-root capability and
    # link checks occur in recipe configure/install under the selected root.


def workspace_mount_modes(manifest):
    """Preserve inherited directory modes; never hide existing X11 content."""
    records = {r["path"]: r for r in manifest["outputs"]}
    if len(records) != len(manifest["outputs"]):
        fail("duplicate predecessor inventory path")
    result = {}
    for name in ("tmp", "tmp/.X11-unix"):
        r = records.get(name)
        mode = 0o1777 if r is None else r.get("mode")
        if (r is not None and r.get("kind") != "directory") or type(mode) is not int or not 0 <= mode <= 0o7777:
            fail("workspace mount target or parent is redirected or invalid: " + name)
        result[name] = mode
    if any(path.startswith("tmp/.X11-unix/") for path in records):
        fail("inherited workspace X11 mount target is not empty")
    return result


def resolve_build(build, jobs, mount_modes=None):
    """Bound all supported entrypoints; refuse unexpected command forms."""
    if type(jobs) is not int or jobs < 1:
        fail("positive compilation job count required")
    result = copy.deepcopy(build)
    if set(result.get("environment", {})) & set(CLEAR):
        fail("parallel environment override")
    for phase in ("prepare", "configure", "build", "test", "install"):
        for i, argv in enumerate(result.get(phase, [])):
            if argv[:5] != ["/bin/bash", "-eu", "-o", "pipefail", "-c"] or len(argv) != 6:
                fail("unexpected graphical recipe command shape")
            script = argv[-1]
            if mount_modes is not None and phase == "install":
                for path, mode in mount_modes.items():
                    old = f'install -d -m 1777 "$DESTDIR/{path}"'
                    if script.count(old) != 1:
                        fail("workspace mount output template differs: " + path)
                    script = script.replace(old, f'install -d -m {mode:o} "$DESTDIR/{path}"')
            # Match the audited shell entrypoints (including the existing
            # libxshmfence's '; make -C ...'). Do not rewrite heredoc contents.
            script, count = re.subn(r"(?m)(^|(?<=; )|(?<=\|\| ))make(?= |$)([^\n;]*)",
                lambda m: m[1] + "zog_make" + re.sub(r" -j\s*\d+\b", "", m[2]), script)
            if count:
                script = make_prelude(jobs) + script
            script = re.sub(r"\bninja -C (\S+) test\b",
                            rf"meson test -C \1 --no-rebuild --num-processes {jobs}", script)
            script = re.sub(r"\bninja -C (\S+) install\b", r"meson install -C \1 --no-rebuild", script)
            script = re.sub(r"(?m)^ninja -C (\S+)$", rf"ninja -j{jobs} -C \1", script)
            script = re.sub(r"\bmeson compile -C (\S+)(?: -j\s*\d+)?",
                            rf"meson compile -C \1 -j {jobs}", script)
            script = re.sub(r"\bmeson install -C (\S+)(?: --no-rebuild)?",
                            r"meson install -C \1 --no-rebuild", script)
            # Avoid duplicate --no-rebuild when replacing ninja install.
            script = script.replace("--no-rebuild --no-rebuild", "--no-rebuild")
            script = re.sub(r"\bcmake --build ([^\n;]*?) (?:--parallel |-j\s*)\d+\b",
                            rf"cmake --build \1 --parallel {jobs}", script)
            script = re.sub(r"\bctest ([^\n;]*)(?=$|\n|;)",
                            lambda m: "ctest " + re.sub(r"\s+-j\s*\d+\b", "", m[1]) + f" -j {jobs}", script)
            # These reviewed recipes use no unbounded compiler/test/install
            # commands. Keep future drift out of selected snapshots.
            for line in script.splitlines():
                if re.search(r"(^|; |\|\| )make(?: |$)", line) or re.search(r"\bninja -C\b", line):
                    fail("unresolved make/Ninja entrypoint")
                if "cmake --build " in line and f"--parallel {jobs}" not in line:
                    fail("unbounded CMake build")
                if "ctest " in line and f"-j {jobs}" not in line:
                    fail("unbounded CTest")
                if "meson compile " in line and f"-j {jobs}" not in line:
                    fail("unbounded Meson build")
                if "meson test " in line and f"--num-processes {jobs}" not in line:
                    fail("unbounded Meson test")
            result[phase][i] = ["/usr/bin/env", *[v for key in CLEAR for v in ("-u", key)],
                                *argv[:-1], script]
    return result


def prepare(project, predecessor_manifest, generation, monthly_pin, pin_sha256,
            destination, groups, effective_processors, limit=None):
    jobs = jobs_for(effective_processors, limit)
    project, monthly_pin, destination = map(Path, (project, monthly_pin, destination))
    if destination.exists() or destination.is_symlink():
        fail("new recipe destination required")
    if digest(monthly_pin) != pin_sha256:
        fail("independently selected source lock differs")
    monthly = load_pin(monthly_pin)
    if monthly["date"] != MONTHLY_DATE:
        fail("PR57 requires the canonical October monthly pin")
    manifest_bytes = Path(predecessor_manifest).read_bytes()
    manifest = json.loads(manifest_bytes)
    if manifest["generation"] != generation or identity(manifest["inputs"]) != generation:
        fail("predecessor manifest identity differs")
    inherited = manifest["packages"]
    if not isinstance(inherited, dict) or not inherited:
        fail("predecessor membership missing")
    paths = [row["path"] for row in manifest["outputs"]]
    if len(set(paths)) != len(paths):
        fail("duplicate predecessor inventory path")
    catalogue = project / "package"
    selected, used = plan(catalogue, inherited, groups,
                          BASE_REQUIREMENTS if BASE_SUPPLIER in inherited else ())
    base_suppliers = check_base_requirements(manifest, used)
    check_inherited(manifest, used, groups)
    mount_modes = workspace_mount_modes(manifest) if "turbovnc-final" in selected else None
    entries = [{"id": n, "project": n[:-6], "recipe": n[:-6]+"/stages/final"}
               for n in selected]
    candidate = Path(tempfile.mkdtemp(prefix=".graphics-recipes-", dir=destination.parent))
    try:
        pin, before = materialize(catalogue, entries, candidate,
                                  pin_date=MONTHLY_DATE, monthly_pin_path=monthly_pin)
        if (pin["monthly_identity"] != identity(monthly)
                or digest(monthly_pin) != pin_sha256):
            fail("independently selected source lock changed during preparation")
        for name in selected:
            deps = dependencies(catalogue, name)
            deps = {k: [n for n in v if n not in inherited and n not in base_suppliers]
                    for k, v in deps.items()}
            for file, data in [("dependencies.py", deps),
                               ("build.py", resolve_build(literal(candidate/name/"build.py"), jobs,
                                   mount_modes if name == "turbovnc-final" else None))]:
                (candidate/name/file).write_text("# Resolved graphical recipe; literal metadata.\n"
                    + pprint.pformat(data, sort_dicts=False) + "\n")
        packages = load_packages(candidate)
        validate(candidate, packages)
        # All stages become explicit runtime targets, including build-only
        # tools; otherwise the successor would not contain a usable compiler.
        actual = order(packages, selected)
        if set(actual) != set(selected) or set(packages) & set(inherited):
            fail("additive closure differs")
        if set(order(packages, selected, runtime_only=True)) != set(selected):
            fail("new runtime membership differs")
        report = {"status": "source-preparation-only", "predecessor": generation,
                  "predecessor_manifest": identity(manifest),
                  "predecessor_manifest_sha256": hashlib.sha256(manifest_bytes).hexdigest(),
                  "predecessor_package_count": len(inherited),
                  "successor_package_count": len(inherited) + len(packages),
                  "groups": list(groups),
                  "effective_processors": effective_processors, "configured_limit": limit,
                  "jobs": jobs, "workspace_mount_modes": mount_modes, "pin_sha256": pin_sha256, "monthly_date": pin["date"], "monthly_identity": pin["monthly_identity"],
                  "inherited_dependencies": sorted(used),
                  "inherited_dependency_suppliers": {n: base_suppliers.get(n, n) for n in sorted(used)},
                  "targets": list(actual),
                  "original_recipes": {n: before[n].fingerprint for n in actual},
                  "recipes": {n: packages[n].fingerprint for n in actual},
                  "inventory_identity": identity(inventory(candidate))}
        sync_tree(candidate)
        if destination.exists() or destination.is_symlink():
            fail("destination appeared during preparation")
        os.rename(candidate, destination)
        sync_directory(destination.parent)
        return report
    finally:
        if candidate.exists():
            shutil.rmtree(candidate)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--project", type=Path, default=Path(__file__).resolve().parents[1])
    p.add_argument("--predecessor-manifest", type=Path, required=True)
    p.add_argument("--generation", required=True)
    p.add_argument("--monthly-pin", type=Path, required=True)
    p.add_argument("--pin-sha256", required=True)
    p.add_argument("--destination", type=Path, required=True)
    p.add_argument("--groups", nargs="+", choices=TARGETS, required=True)
    p.add_argument("--effective-processors", type=int, required=True)
    p.add_argument("--jobs-limit", type=int)
    a = p.parse_args()
    print(json.dumps(prepare(a.project, a.predecessor_manifest, a.generation, a.monthly_pin,
                             a.pin_sha256, a.destination, a.groups, a.effective_processors,
                             a.jobs_limit), sort_keys=True))
