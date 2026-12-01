#!/usr/bin/env python3
"""CI-only four genuine wheel archive/installed RECORD interop, not native evidence."""
import ast
import base64
import csv
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import subprocess
import sys
import tarfile
import urllib.request
import zipfile
from email.parser import BytesParser

ROOT = Path(__file__).resolve().parents[1]
PREFIX = "usr/lib/python3.12/site-packages/"
VERSIONS = {"box-control": "0.1.0", "root-control": "0.1.0",
            "image-build": "0.2.0.dev5", "dbus-next": "0.2.3"}
MODULES = {"box-control": "zog/box_control", "root-control": "zog/root_control",
           "image-build": "zog/image_build", "dbus-next": "dbus_next"}

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def entry(raw):
    return ("sha256=" + base64.urlsafe_b64encode(hashlib.sha256(raw).digest()).decode().rstrip("="),
            str(len(raw)))

def record(raw):
    result = {}
    for row in csv.reader(io.StringIO(raw.decode()), strict=True):
        assert len(row) == 3 and row[0] not in result, row
        result[row[0]] = tuple(row[1:])
    return result

def dependency(name, scratch, root):
    stage = ROOT / "project/package" / ("resident312-" + name) / "stages/final"
    source, = ast.literal_eval((stage / "sources.py").read_text())
    req = urllib.request.Request(source["url"], headers={"User-Agent": "Zog-source-CI/1"})
    with urllib.request.urlopen(req, timeout=90) as response:
        raw = response.read(32 * 1024 * 1024 + 1)
    assert len(raw) <= 32 * 1024 * 1024 and sha(raw) == source["sha256"], name
    work = scratch / name
    upstream = work / "upstream"
    upstream.mkdir(parents=True)
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:gz") as archive:
        members = archive.getmembers()
        assert sum(m.size for m in members) < 256 * 1024 * 1024
        assert all(m.isfile() or m.isdir() for m in members)
        archive.extractall(upstream, filter="data")
    recipe = ast.literal_eval((stage / "build.py").read_text())
    assert "--no-compile-bytecode" in recipe["install"][0][-1]
    # Build and wheel-test exact selected recipe. Only CI interpreter and install
    # prefix differ. Do not claim the CP312.16 native configure probe ran.
    for phase in ("build", "test", "install"):
        command, = recipe[phase]
        adapted = command[-1].replace("/usr/bin/python3.12", sys.executable)
        if phase == "install":
            adapted = adapted.replace("--no-compile-bytecode --destdir",
                                      "--no-compile-bytecode --prefix=/usr --destdir")
        subprocess.run([*command[:-1], adapted], cwd=work,
                       env={**os.environ, "DESTDIR": str(root)}, check=True)
    wheel, = upstream.glob("*/dist/*.whl")
    return wheel

def audit(root, archives, output):
    owners = {}
    components = {}
    for name, wheel in archives.items():
        dist = name.replace("-", "_") + "-" + VERSIONS[name] + ".dist-info/"
        rec = dist + "RECORD"
        with zipfile.ZipFile(wheel) as z:
            members = z.namelist()
            assert len(members) == len(set(members))
            assert all(not PurePosixPath(p).is_absolute() and
                       ".." not in PurePosixPath(p).parts and not p.endswith("/") for p in members)
            rows = record(z.read(rec))
            assert set(rows) == set(members) and rows[rec] == ("", "")
            for p in members:
                assert p.startswith((MODULES[name] + "/", dist)), (name, p)
                assert not p.endswith(".pyc") and "__pycache__" not in p.split("/")
                if p != rec:
                    assert rows[p] == entry(z.read(p)), (name, p)
            metadata = BytesParser().parsebytes(z.read(dist + "METADATA"))
            assert metadata["Name"].replace("_", "-").lower() == name
            assert metadata["Version"] == VERSIONS[name]
            installed_raw = (root / PREFIX / rec).read_bytes()
            installed = record(installed_raw)
            script = "../../../bin/" + name
            expected = set(members) | ({script} if name in ("box-control", "root-control") else set())
            assert set(installed) == expected and installed[rec] == ("", ""), (name, set(installed) ^ expected)
            for p, hashes in installed.items():
                target = "usr/bin/" + name if p == script else PREFIX + p
                file = root / target
                assert file.is_file() and not file.is_symlink() and target not in owners
                owners[target] = name
                if p != rec:
                    assert hashes == entry(file.read_bytes()), (name, p)
                    if p != script:
                        assert file.read_bytes() == z.read(p), (name, p)
            components[name] = {"archive_sha256": sha(wheel.read_bytes()),
                                "record_sha256": sha(installed_raw),
                                "record_members": len(installed)}
        if name in ("box-control", "root-control"):
            shutil.copy2(root / "usr/bin" / name, output / (name + ".runner-launcher"))
        shutil.copy2(wheel, output / wheel.name)
        (output / (name + ".installed.RECORD")).write_bytes(installed_raw)
    observed = {p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file() or p.is_symlink()}
    assert observed == set(owners), sorted(observed ^ set(owners))
    return {"schema": "zog-resident-b-four-wheel-ci-observation-v1",
            "status": "RUNNER_ONLY_NOT_NATIVE", "components": components,
            "installed_member_owners": owners,
            "generation_accepted": False, "installation_accepted": False}

def main():
    scratch = Path(os.environ["RUNNER_TEMP"])
    root = scratch / "installed-controller-root"
    out = scratch / "resident-b-four-wheel-ci"
    out.mkdir()
    archives = {name: next((scratch / (short + "-wheels")).glob("*.whl"))
                for name, short in (("box-control", "box"), ("root-control", "root"))}
    for name in ("image-build", "dbus-next"):
        archives[name] = dependency(name, scratch, root)
    observation = audit(root, archives, out)
    (out / "observation.json").write_text(json.dumps(observation, sort_keys=True) + "\n")
    print("FOUR_REAL_WHEEL_CI_ONLY", json.dumps(observation["components"], sort_keys=True))

if __name__ == "__main__":
    main()
