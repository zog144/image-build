#!/usr/bin/env python3
"""Candidate CPython 3.12 receiver ELF and filesystem survey (no target execution).

Records ALL observed files, links, dynamic PT_INTERP/DT_NEEDED/SONAME/RPATH
and native modules from an existing independently provisioned staged root.
Never follows links, resolves a library through the host, or asserts authority.
A build receipt must be established independently; this is a measurement.
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess

ROOT = Path(__file__).resolve().parents[1]
VERSION = "3.12.16"
SOABI = "cpython-312-x86_64-linux-gnu"
MAX_ENTRIES = 200000
MAX_BYTES = 12 * 1024**3
SOURCE_STAGE = "project/package/python-resident312/stages/final"
UPSTREAMS = ("python-resident312", "glibc", "openssl", "sqlite",
             "libffi", "expat", "gdbm")
SCHEMA = "zog-receiver-cpython312-native-inventory-v1"
ELF = b"\x7fELF"
NEEDED = re.compile(r"\(NEEDED\).*?\[(.*?)\]")
SONAME = re.compile(r"\(SONAME\).*?\[(.*?)\]")
RPATH = re.compile(r"\((?:RPATH|RUNPATH)\).*?\[(.*?)\]")
INTERP = re.compile(r"Requesting program interpreter:\s*(.*?)\]")
MACHINE = re.compile(r"Machine:\s*(.*)")
HEXDIGEST = re.compile(r"[a-f0-9]{64}\Z")


class Hold(ValueError):
    pass


def require(test, message):
    if not test:
        raise Hold(message)


def canonical(data):
    return json.dumps(data, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=True, allow_nan=False).encode("ascii")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def stage_inputs(root=ROOT):
    result = {}
    for name in UPSTREAMS:
        src = root / "project/package" / name / "stages/final/sources.py"
        require(src.is_file() and not src.is_symlink(),
                "missing protected source selection: " + name)
        original = ast.literal_eval(src.read_text())
        require(type(original) is list and bool(original),
                "invalid selected source-stage catalogue: " + name)
        for item in original:
            require(type(item) is dict and set(item) == {
                "url", "sha256", "destination", "archive"
            } and type(item["sha256"]) is str and HEXDIGEST.fullmatch(
                item["sha256"]), "invalid original source digest: " + name)
        result[name] = {
            "recipe_path": str(src.relative_to(root)),
            "recipe_sha256": sha(src.read_bytes()),
            "sources": original,
        }
    original_python = result["python-resident312"]["sources"]
    require(len(original_python) == 1 and original_python[0]["url"] ==
            "https://www.python.org/ftp/python/3.12.16/Python-3.12.16.tar.xz"
            and original_python[0]["sha256"] ==
            "b5796915dc45ff745cfb4e990a7e7c93d6f546328a102ce31448d69ebc37575c",
            "receiver CPython source differs from selected 3.12.16 recipe")
    return result


def _read_regular(path, st):
    digest, size = hashlib.sha256(), 0
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC |
                 os.O_NONBLOCK)
    try:
        prior = os.fstat(fd)
        require(stat.S_ISREG(prior.st_mode) and prior.st_nlink == st.st_nlink
                and prior.st_dev == st.st_dev and prior.st_ino == st.st_ino
                and prior.st_size == st.st_size,
                "file changed while opening: " + str(path))
        while chunk := os.read(fd, 1024 * 1024):
            size += len(chunk)
            require(size <= MAX_BYTES, "file exceeded bounded inventory")
            digest.update(chunk)
        after = os.fstat(fd)
        current = path.lstat()
        attrs = ("st_dev", "st_ino", "st_mtime_ns", "st_ctime_ns", "st_size")
        require(size == prior.st_size and all(
            getattr(prior, attr) == getattr(after, attr) ==
            getattr(current, attr) for attr in attrs),
            "file changed during inventory: " + str(path))
    finally:
        os.close(fd)
    return {"sha256": digest.hexdigest(), "size": size}


def inventory(root):
    root = Path(root)
    require(root.is_absolute() and root.is_dir() and not root.is_symlink(),
            "staged root must exist and not be a symlink")
    rows = {}
    total = 0
    base_device = root.lstat().st_dev

    def walk(folder):
        nonlocal total
        for path in sorted(folder.iterdir(), key=lambda p: p.name):
            rel = path.relative_to(root).as_posix()
            require(len(rows) < MAX_ENTRIES, "too many staged runtime entries")
            require(".." not in Path(rel).parts and not path.name.startswith(".wh."),
                    "unsafe staged file path")
            before = path.lstat()
            require(before.st_dev == base_device, "nested mount inside runtime")
            mode = stat.S_IMODE(before.st_mode)
            if stat.S_ISDIR(before.st_mode):
                rows[rel] = {"kind": "directory", "mode": mode}
                walk(path)
            elif stat.S_ISLNK(before.st_mode):
                target = os.readlink(path)
                rows[rel] = {"kind": "symlink", "mode": mode, "target": target}
            elif stat.S_ISREG(before.st_mode):
                require(before.st_nlink == 1, "hard-linked runtime file: " + rel)
                data = _read_regular(path, before)
                total += data["size"]
                require(total <= MAX_BYTES, "runtime exceeds byte limit")
                rows[rel] = {"kind": "file", "mode": mode, **data}
            else:
                raise Hold("unsupported runtime inode: " + rel)
    walk(root)
    return rows


def inspect_elf(path, readelf):
    # The selected target binary is never executed or imported.
    result = subprocess.run([readelf, "-W", "-h", "-l", "-d", str(path)],
                            check=False, capture_output=True, text=True,
                            timeout=30)
    require(result.returncode == 0, "trusted readelf rejected target: " +
            str(path) + " " + result.stderr[:120])
    content = result.stdout
    arch = MACHINE.search(content)
    require(arch and "X86-64" in arch.group(1), "non-x86_64 ELF in receiver")
    interpreter = INTERP.search(content)
    return {
        "elf_machine": arch.group(1).strip(),
        "interpreter": interpreter.group(1).strip()
        if interpreter else None,
        "needed": sorted(set(NEEDED.findall(content))),
        "soname": (SONAME.search(content).group(1)
                   if SONAME.search(content) else None),
        "search_paths": sorted(set(RPATH.findall(content))),
    }


def _readelf_identity(path):
    p = Path(path)
    require(p.is_absolute() and p.is_file() and not p.is_symlink(),
            "readelf executable must be a trusted absolute regular file")
    return {"path": str(p), "sha256": _read_regular(p, p.stat())["sha256"]}


def measure(root, readelf="/usr/bin/readelf", *, source_root=ROOT):
    root = Path(root).absolute()
    pins = stage_inputs(source_root)
    rows = inventory(root)
    executable = "usr/bin/python3.12"
    stdlib = "usr/lib/python3.12"
    dynload = stdlib + "/lib-dynload"
    expected = ast.literal_eval((source_root / SOURCE_STAGE /
                                 "produce-manifest.py").read_text())["required"]
    missing = sorted(p for p in expected if
                     p not in rows or rows[p]["kind"] != "file")
    missing += [p for p in (stdlib, dynload, stdlib + "/encodings/__init__.py",
                           stdlib + "/importlib/__init__.py")
                if p not in rows]
    unreviewed = []
    for name, row in sorted(rows.items()):
        if row["kind"] == "symlink":
            unreviewed.append("symlink requires approved resolution: " +
                              name + " -> " + row["target"])
        elif name.endswith((".pyc", ".pyo")) or "/__pycache__/" in name:
            unreviewed.append("bytecode in runtime: " + name)
        elif name.endswith((".pth", ".egg-link")) or name.endswith("sitecustomize.py") or name.endswith("usercustomize.py"):
            unreviewed.append("Python startup hook: " + name)
        elif name.startswith("usr/local/"):
            unreviewed.append("unselected /usr/local path: " + name)
    readelf_info = _readelf_identity(readelf)
    elf_rows = {}
    symlinks = {name: row for name, row in rows.items()
                if row["kind"] == "symlink"}
    regular = {name: row for name, row in rows.items()
               if row["kind"] == "file"}
    by_name = {}
    for name, row in sorted(regular.items()):
        with (root / name).open("rb") as f:
            head = f.read(4)
        if head != ELF:
            continue
        elf = inspect_elf(root / name, readelf)
        elf_rows[name] = elf
        for key in (Path(name).name, elf["soname"]):
            if key:
                by_name.setdefault(key, []).append(name)
        for value in elf["search_paths"]:
            unreviewed.append("ELF RPATH/RUNPATH requires explicit review: " +
                              name + "=" + value)
    unresolved, ambiguous = [], []
    for name, elf in sorted(elf_rows.items()):
        target = elf["interpreter"]
        if target is not None:
            require(target.startswith("/"), "relative ELF loader: " + name)
            rel = target.lstrip("/")
            if rel not in regular:
                unresolved.append(name + ": PT_INTERP " + target)
        for needed in elf["needed"]:
            candidates = by_name.get(needed, [])
            if len(candidates) == 0:
                unresolved.append(name + ": DT_NEEDED " + needed)
            elif len(candidates) > 1:
                ambiguous.append(name + ": DT_NEEDED " + needed +
                                 " -> " + ",".join(sorted(candidates)))
    for row in ("etc/nsswitch.conf", "etc/ssl/certs/ca-certificates.crt"):
        if row not in regular:
            unreviewed.append("runtime NSS/CA configuration absent: " + row)
    if not any("libnss_" in p for p in regular):
        unreviewed.append("glibc dynamically loaded NSS modules not identified")
    if not any(p.startswith(dynload + "/") and p.endswith(".so")
               for p in elf_rows):
        missing.append("compiled Python stdlib lib-dynload extension inventory")
    report = {
        "schema": SCHEMA,
        "status": "MEASURED_UNAUTHENTICATED_NATIVE_HOLD",
        "scope": "interpreter-stdlib-native-loader-only",
        "python_version": VERSION,
        "soabi": SOABI,
        "machine": "linux-x86_64",
        "root_source": str(root),
        "interpreter": executable,
        "standard_library": stdlib,
        "extension_directory": dynload,
        "source_pins": pins,
        "trusted_inspector_binary": readelf_info,
        "filesystem": rows,
        "elf": elf_rows,
        "symlinks_observed": symlinks,
        "missing_required": sorted(set(missing)),
        "unresolved_elf": sorted(set(unresolved)),
        "ambiguous_elf": sorted(set(ambiguous)),
        "unreviewed_runtime": sorted(set(unreviewed)),
        "wheel_native_extensions": None,
        "accepted_compiler_generation": None,
        "accepted_provenance_receipt": None,
        "native_closure_verified": False,
        "installation_authorized": False,
    }
    report["inventory_sha256"] = sha(canonical({
        "filesystem": report["filesystem"], "elf": report["elf"]}))
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rootfs", type=Path, required=True)
    parser.add_argument("--readelf", default="/usr/bin/readelf")
    parser.add_argument("--out", type=Path)
    arguments = parser.parse_args(argv)
    report = measure(arguments.rootfs, arguments.readelf)
    raw = json.dumps(report, indent=2, sort_keys=True) + "\n"
    if arguments.out:
        arguments.out.write_text(raw)
    else:
        print(raw, end="")
    # Not an authority decision. Zero means only that a complete measurement
    # was made, including all recorded missing links and unsupported objects.
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
