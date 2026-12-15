"""Resolve only the nine reviewed XCB recipes before local plan submission.

No producer runtime change. The independently observed effective processor
count is an admission input, never inferred from the preparation machine.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import pprint
import re
import shutil
import tempfile

from zog.image_build.errors import ImageBuildError
from zog.image_build.filesystem import inventory, sync_directory, sync_tree
from zog.image_build.metadata import identity, literal, load_packages, order
from zog.image_build.pins import validate
from zog.image_build.recipe_snapshots import materialize

PIN_SHA = "d3104eeddbbbe63fe3279c58ce9807f3b5250632ecdca4826abc028bcf923b36"
CORE = ("check-final", "libevdev-final", "python-libevdev-final",
        "xorgproto-final", "libXau-final", "libXdmcp-final",
        "xcb-proto-final", "libxcb-final")
UTIL = "xcb-util-final"
MAKE_COUNTS = {"check-final": 3, "libXau-final": 3, "libXdmcp-final": 3,
               "xcb-proto-final": 3, "libxcb-final": 4, UTIL: 2}
MESON = {"libevdev-final", "xorgproto-final"}
CLEAR = ("MAKEFLAGS", "MFLAGS", "GNUMAKEFLAGS", "MAKEOVERRIDES", "MAKELEVEL",
         "MAKE", "MAKEFILES", "NINJAFLAGS", "MESON_NUM_PROCESSES",
         "CMAKE_BUILD_PARALLEL_LEVEL", "CTEST_PARALLEL_LEVEL")


def jobs_for(effective_processors, limit=None):
    if type(effective_processors) is not int or effective_processors < 1:
        raise ImageBuildError("positive independently observed effective processors required")
    if limit is not None and (type(limit) is not int or limit < 1):
        raise ImageBuildError("positive configured jobs limit required")
    return min(effective_processors, limit) if limit is not None else effective_processors


def make_prelude(jobs):
    # Top-level make creates the GNU jobserver. Recursive $(MAKE) and PATH
    # make use the guard without another -j, preserving inherited jobserver
    # descriptors. Explicit recursive overrides fail rather than fork a
    # second independent pool. This is a recipe guard, not a process sandbox.
    return f"""zog_guard=$(mktemp -d)
trap 'rm -rf -- "$zog_guard"' EXIT
cat > "$zog_guard/make" <<'ZOG_RECURSIVE_MAKE'
#!/bin/sh
for arg do
    case "$arg" in
        -j*|-[!-]*j*|--jo*|--jobserver*|MAKEFLAGS=*|MFLAGS=*|GNUMAKEFLAGS=*|MAKEOVERRIDES=*|MAKE=*|MAKEFILES=*)
            echo "Zog: recursive make parallelism override refused" >&2
            exit 125 ;;
    esac
done
for flag in ${{MAKEFLAGS-}}; do
    case "$flag" in
        -j{jobs}) ;;
        -j*|-[!-]*j*|--jo=*|--job=*|--jobs=*)
            echo "Zog: inherited recursive make job limit differs" >&2
            exit 125 ;;
    esac
done
unset GNUMAKEFLAGS
exec /usr/bin/make "$@"
ZOG_RECURSIVE_MAKE
chmod 700 "$zog_guard/make"
export PATH="$zog_guard:$PATH"
zog_make() {{
    /usr/bin/make -j{jobs} MAKE="$zog_guard/make" "$@"
}}
"""


def resolve_build(name, build, jobs):
    # Only the audited nine definitions are admitted. No generic rewriting of
    # shell or arbitrary recipe metadata. Refuse drift in expected entrypoints.
    import copy
    build = copy.deepcopy(build)
    if name not in (*CORE, UTIL):
        raise ImageBuildError("not an XCB workload recipe")
    if set(build.get("environment", {})) & set(CLEAR):
        raise ImageBuildError("recipe parallel environment override")
    counts = {"make": 0, "ninja": 0, "test": 0, "install": 0, "python": 0}
    for phase in ("prepare", "configure", "build", "test", "install"):
        for i, argv in enumerate(build.get(phase, [])):
            if argv[:5] == ["/bin/bash", "-eu", "-o", "pipefail", "-c"] and len(argv) == 6:
                script = argv[5]
                if name in MAKE_COUNTS:
                    script, n = re.subn(r"(?m)(^|(?<=\|\| ))make(?: -j8)?(?= |$)", r"\1zog_make", script)
                    counts["make"] += n
                    if n:
                        script = make_prelude(jobs) + script
                if name in MESON:
                    script, n = re.subn(r"\bninja -C build\b", f"ninja -j{jobs} -C build", script)
                    counts["ninja"] += n
                    script, n = re.subn(r"\bmeson test -C build\b", f"meson test -C build --no-rebuild --num-processes {jobs}", script)
                    counts["test"] += n
                    script, n = re.subn(r"\bmeson install -C build(?: --no-rebuild)?", "meson install -C build --no-rebuild", script)
                    counts["install"] += n
                if name == "python-libevdev-final":
                    script, n = re.subn(r"\bpython3 -m compileall -q\b", "python3 -m compileall -j1 -q", script)
                    counts["python"] += n
                if re.search(r"\bmake -j8\b", script):
                    raise ImageBuildError("unresolved eight-job make command")
                argv[5] = script
            elif name in MESON and argv[:3] == ["ninja", "-C", "build"]:
                argv = ["ninja", f"-j{jobs}", *argv[1:]]
                counts["ninja"] += 1
            elif name in MESON and argv[:2] == ["meson", "test"]:
                argv = [*argv[:2], "--no-rebuild", "--num-processes", str(jobs), *argv[2:]]
                counts["test"] += 1
            elif name in MESON and argv[:2] == ["meson", "setup"]:
                pass
            else:
                raise ImageBuildError("unexpected XCB command shape")
            # The runner already constructs an explicit environment; also
            # remove make/test parallelism inputs at the command boundary.
            build[phase][i] = ["/usr/bin/env", *[v for key in CLEAR for v in ("-u", key)], *argv]
    expected = {"make": MAKE_COUNTS.get(name, 0),
                "ninja": int(name in MESON), "test": int(name in MESON),
                "install": int(name in MESON), "python": int(name == "python-libevdev-final")}
    if counts != expected:
        raise ImageBuildError(f"XCB recipe entrypoints differ: {name}: {counts}")
    return build


def prepare(project, monthly_pin, destination, effective_processors, limit=None):
    jobs = jobs_for(effective_processors, limit)
    project, monthly_pin, destination = map(Path, (project, monthly_pin, destination))
    if hashlib.sha256(monthly_pin.read_bytes()).hexdigest() != PIN_SHA:
        raise ImageBuildError("independent October monthly pin bytes differ")
    core = literal(project / "bootstrap/graphics-xcb.py")
    support = literal(project / "bootstrap/graphics-xcb-i3-support.py")
    entries = core["stages"] + [next(x for x in support["stages"] if x["id"] == UTIL)]
    if tuple(core["targets"]) != CORE or tuple(x["id"] for x in entries) != (*CORE, UTIL):
        raise ImageBuildError("selected XCB sequence differs")
    if destination.exists() or destination.is_symlink():
        raise ImageBuildError("new recipe destination required; never edit a retained snapshot")
    # The caller owns the destination parent and exclusive preparation window.
    candidate = Path(tempfile.mkdtemp(prefix=".xcb-recipes-", dir=destination.parent))
    try:
        pin, before = materialize(project / "package", entries, candidate,
                                  pin_date="2026-10-01", monthly_pin_path=monthly_pin)
        for name in (*CORE, UTIL):
            path = candidate / name / "build.py"
            resolved = resolve_build(name, literal(path), jobs)
            path.write_text("# Resolved XCB recipe; literal metadata.\n" + pprint.pformat(resolved, sort_dicts=False) + "\n")
        after = load_packages(candidate)
        validate(candidate, after)
        if order(after, CORE) != CORE or order(after, [UTIL]) != (UTIL,):
            raise ImageBuildError("XCB dependency graph differs")
        report = dict(effective_processors=effective_processors, configured_limit=limit,
                      jobs=jobs, pin_sha256=PIN_SHA, monthly_identity=pin["monthly_identity"],
                      recipes={name: after[name].fingerprint for name in (*CORE, UTIL)},
                      original_recipes={name: before[name].fingerprint for name in (*CORE, UTIL)},
                      inventory_identity=identity(inventory(candidate)))
        sync_tree(candidate)
        if destination.exists() or destination.is_symlink():
            raise ImageBuildError("recipe destination appeared during preparation")
        os.rename(candidate, destination)
        sync_directory(destination.parent)
        return report
    finally:
        if candidate.exists():
            shutil.rmtree(candidate)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--monthly-pin", type=Path, required=True)
    parser.add_argument("--destination", type=Path, required=True)
    parser.add_argument("--effective-processors", type=int, required=True)
    parser.add_argument("--jobs-limit", type=int)
    args = parser.parse_args()
    print(json.dumps(prepare(args.project, args.monthly_pin, args.destination,
                             args.effective_processors, args.jobs_limit), sort_keys=True))
