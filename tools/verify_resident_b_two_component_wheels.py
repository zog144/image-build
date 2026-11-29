#!/usr/bin/env python3
"""#44 Resident B: two separately built component wheels, NOT a zog aggregate.

Source-only byte/RECORD inspector; no accepted wheel, signer, effective import
origin, deployment authority, state binding or native execution is inferred.
"""
from __future__ import annotations

import argparse
import base64
import configparser
import csv
from email import policy as email_policy
from email.parser import BytesParser
import hashlib
import io
import json
import os
from pathlib import Path
import re
import stat

try:
    from tools import verify_resident_b_aggregate_installed as historical
except ModuleNotFoundError as exc:
    if exc.name != "tools":
        raise
    import verify_resident_b_aggregate_installed as historical

ROOT = Path(__file__).resolve().parents[1]
PIN = ROOT / "project/host/resident-b-two-component-wheel-selection-v1.json"
PREFIX = "usr/lib/python3.12/site-packages"
VERSION = "0.1.0"
SOURCE_PINS = ROOT / "project/host/resident-b-aggregate-installed-source-pins-v3.json"
COMPONENTS = {
    "box-control": {
        "dist_info": "box_control-0.1.0.dist-info",
        "entrypoint": "zog.box_control.cli:main",
        "requires_dist": ["image-build==0.2.0.dev5", "dbus-next==0.2.3"],
        "rights": {"LICENSE": "aaf3d5919ea7f2720b7649d4f1e4fd28a54c58425a45dfd736d040a56480578f",
                   "THIRD-PARTY-NOTICES.md": "b6636714adafd8c7c8e9ab1db2d07e3c7efe3b312fa10268bc393b83e1db7036"},
    },
    "root-control": {
        "dist_info": "root_control-0.1.0.dist-info",
        "entrypoint": "zog.root_control.daemon:main",
        "requires_dist": ["box-control==0.1.0", "image-build==0.2.0.dev5",
                          "dbus-next==0.2.3"],
        "rights": {"LICENSE": "421a457ded4d2bf4b853c5ce211f74797292b2ef2f82bc7245304956fb7cf68f",
                   "THIRD-PARTY-NOTICES.md": "b3aa6c652c70db0faecdd42d35723c62bc61282dc53a2c1d19d53d73f637f26e"},
    },
}
MAX_RECORD = 4_000_000
EXTRA = re.compile(r"licenses/LICENSES/[A-Za-z0-9._-]+\.txt\Z")


class ContractHeld(ValueError):
    pass


def deny(message):
    raise ContractHeld("Resident B separate component wheels HOLD: " + message)


def _read(root, path, max_size=MAX_RECORD):
    try:
        return historical._read(root, path, max_size=max_size)
    except (historical.AggregateHeld, OSError) as exc:
        raise ContractHeld("invalid/unavailable installed member: " + path) from exc


def _valid_selection(pins):
    previous = json.loads(SOURCE_PINS.read_text())
    historical._check_selection(previous)
    if (type(pins) is not dict
            or set(pins) != {"schema", "status", "source_predecessor", "runtime",
                             "controllers", "wheels", "dependencies", "native"}
            or pins["schema"] != "zog-resident-b-separate-controller-wheels-v1"
            or pins["status"] != "SOURCE_SELECTED_TWO_COMPONENT_WHEELS_NOT_YET_INSTALLED"
            or pins["source_predecessor"] != {
                "path": "project/host/resident-b-aggregate-installed-source-pins-v3.json",
                "status": "UNSELECTED_AGGREGATE_NO_BUILD_STAGE"}
            or pins["runtime"] != {
                "python": "3.12.16", "binary": "usr/bin/python3.12",
                "install_prefix": PREFIX, "host_python": "3.15.0rc2",
                "host_binary": "usr/bin/python3"}
            or pins["controllers"] != previous["controllers"]
            or set(pins["wheels"]) != set(COMPONENTS)):
        deny("selection changed, unrelated controller source or historical aggregate substituted")
    for name, expected in COMPONENTS.items():
        wheel = pins["wheels"][name]
        if wheel != {
            "name": name, "version": VERSION, "dist_info": expected["dist_info"],
            "script": name, "entrypoint": expected["entrypoint"],
            "requires_dist": expected["requires_dist"],
            "wheel_sha256": None, "installed_record_sha256": None,
            "original_rights_sha256": expected["rights"]
        }:
            deny("component wheel/source/dependency identity is changed: " + name)
    if pins["dependencies"] != {
        "required_wheels": ["image-build==0.2.0.dev5", "dbus-next==0.2.3"],
        "native_dependency_installed_receipts": None,
        "installed_abi_loader_evidence": None,
    } or pins["native"] != {
        "installed_root_generation": None, "host_id": None,
        "installation_id": None, "state_id": None, "applications_id": None,
        "installer_receipt_sha256": None, "source_only": True,
        "installed_accepted": False, "compiler_authorized": False,
    }:
        deny("unreviewed native or dependency evidence promotion")
    return pins


def _normalized_requirements(headers):
    from packaging.requirements import Requirement
    raw = headers.get_all("Requires-Dist", [])
    try:
        parsed = [str(Requirement(value)) for value in raw]
    except Exception as exc:
        raise ContractHeld("malformed component Requires-Dist") from exc
    if len(parsed) != len(set(parsed)):
        deny("duplicate installed component dependency")
    return set(parsed)


def _launcher(entrypoint):
    package, function = entrypoint.split(":")
    assert function == "main"
    # Exact reviewed distlib/installer console-script template, rather than a
    # startswith() interpreter check which accepts python3.12-other or code
    # appended after a comments-only synthetic launcher.
    return (
        "#!/usr/bin/python3.12\n"
        "# -*- coding: utf-8 -*-\n"
        "import re\n"
        "import sys\n"
        "from " + package + " import main\n"
        'if __name__ == "__main__":\n'
        '    sys.argv[0] = re.sub(r"(-script\\.pyw|\\.exe)?$", "", sys.argv[0])\n'
        "    sys.exit(main())\n"
    ).encode("utf-8")


def _parse_record(root, name, component):
    dist = component["dist_info"]
    record_name = dist + "/RECORD"
    record = _read(root, PREFIX + "/" + record_name)
    try:
        lines = list(csv.reader(io.StringIO(record["data"].decode("utf-8"))))
    except (csv.Error, UnicodeError) as exc:
        raise ContractHeld("invalid component RECORD encoding") from exc
    if not lines or len(lines) > 20000:
        deny("component RECORD missing or oversized")
    members = {}
    for row in lines:
        if len(row) != 3:
            deny("malformed component RECORD row")
        key, h, size = row
        if not key.startswith("../../../bin/"):
            historical._relative(key)
        if key in members:
            deny("duplicate component RECORD ownership: " + key)
        if key.startswith("../../../bin/"):
            if key != "../../../bin/" + name:
                deny("foreign component executable in RECORD: " + key)
            rel = "usr/bin/" + name
        else:
            if not key.startswith(("zog/" + name.replace("-", "_") + "/", dist + "/")):
                deny("component wheel RECORD contains foreign module: " + key)
            if key.startswith(dist + "/"):
                part = key[len(dist) + 1:]
                if part not in {"METADATA", "WHEEL", "entry_points.txt", "RECORD",
                                "top_level.txt", "licenses/LICENSE",
                                "licenses/THIRD-PARTY-NOTICES.md"} and not EXTRA.fullmatch(part):
                    deny("unreviewed component dist-info member: " + part)
            rel = PREFIX + "/" + key
        data = _read(root, rel)
        if key == record_name:
            if h or size:
                deny("component RECORD self hash must be empty")
        else:
            if not h.startswith("sha256=") or not size.isdecimal():
                deny("unhashed component RECORD member: " + key)
            digest = base64.urlsafe_b64encode(bytes.fromhex(data["sha256"])).decode().rstrip("=")
            if h != "sha256=" + digest or int(size) != data["size"]:
                deny("component RECORD differs from installed bytes: " + key)
        members[key] = {**{k: data[k] for k in ("sha256", "mode", "size", "uid", "gid")},
                        "path": rel}
    if record_name not in members:
        deny("RECORD missing its own row")
    required = {record_name, dist + "/METADATA", dist + "/WHEEL",
                dist + "/entry_points.txt", "../../../bin/" + name,
                dist + "/licenses/LICENSE", dist + "/licenses/THIRD-PARTY-NOTICES.md"}
    if not required <= set(members):
        deny("component metadata/scripts/licenses missing mandatory RECORD membership")
    return record, members


def _metadata(root, name, component, members):
    dist = component["dist_info"]
    prefix = PREFIX + "/" + dist + "/"
    raw = _read(root, prefix + "METADATA")["data"]
    metadata = BytesParser(policy=email_policy.default).parsebytes(raw)
    if metadata["Name"] != name or metadata["Version"] != VERSION:
        deny("installed wheel Name/Version differs: " + name)
    expected = set(component["requires_dist"])
    extras = set(metadata.get_all("Provides-Extra", []))
    if extras != {"test"}:
        deny("component optional dependency/extra metadata changed")
    actual = _normalized_requirements(metadata)
    expected_with_extra = expected | {'pytest>=8; extra == "test"'}
    if actual != expected_with_extra:
        deny("component dependency closure differs: " + name)
    wheel = BytesParser(policy=email_policy.default).parsebytes(
        _read(root, prefix + "WHEEL")["data"])
    if (wheel["Root-Is-Purelib"] != "true" or wheel.get_all("Tag", []) != ["py3-none-any"]
            or wheel["Wheel-Version"] != "1.0"):
        deny("component wheel runtime/ABI metadata differs: " + name)
    entry = configparser.ConfigParser(interpolation=None, strict=True)
    try:
        entry.read_string(_read(root, prefix + "entry_points.txt")["data"].decode())
    except (ValueError, UnicodeError, configparser.Error) as exc:
        raise ContractHeld("invalid component entrypoint configuration") from exc
    if set(entry.sections()) != {"console_scripts"} or dict(entry["console_scripts"]) != {
        name: component["entrypoint"]}:
        deny("unreviewed entrypoint or additional executable: " + name)
    script = _read(root, "usr/bin/" + name)
    if script["mode"] != 0o755 or script["data"] != _launcher(component["entrypoint"]):
        deny("controller launcher interpreter/template/entrypoint differs: " + name)
    for leaf, digest in component["original_rights_sha256"].items():
        rel = dist + "/licenses/" + leaf
        if members[rel]["sha256"] != digest:
            deny("component installed license/notice differs: " + name)
    if dist + "/top_level.txt" in members and _read(root, prefix + "top_level.txt")["data"] != b"zog\n":
        deny("unreviewed Python top-level namespace declaration")
    return {"metadata_sha256": hashlib.sha256(raw).hexdigest(),
            "dependencies": sorted(actual), "entrypoint": component["entrypoint"]}


def _complete_installed_ownership(root, owners):
    # File names are examined even when not in RECORD, including .pyc,
    # foreign extra controller imports and another wheel's metadata.
    for dirname, owned in owners.items():
        base = Path(root) / PREFIX / dirname
        if not base.is_dir() or base.is_symlink():
            deny("controller package or dist-info missing/linked: " + dirname)
        actual = set()
        for path in base.rglob("*"):
            if path.is_symlink():
                deny("symlinked installed controller/metadata path: " + str(path))
            if path.is_file():
                actual.add(path.relative_to(Path(root) / PREFIX).as_posix())
            elif not path.is_dir():
                deny("unsupported installed controller inode")
        if actual != owned:
            extra, missing = sorted(actual - owned), sorted(owned - actual)
            deny("unexpected, unrecorded, missing or shadow controller import/metadata: "
                 + dirname + " extra=" + repr(extra[:15]) + " missing=" + repr(missing[:15]))
    namespace = Path(root) / PREFIX / "zog"
    if (namespace / "__init__.py").exists() or (namespace / "__init__.py").is_symlink():
        deny("controller implicit namespace shadowed by unowned zog/__init__.py")
    for rel in ("usr/bin/box-control", "usr/bin/root-control"):
        if (Path(root) / rel).is_symlink():
            deny("linked controller script")


def inspect_installed(rootfs, *, pins=None, require_root_owned=False):
    pins = _valid_selection(json.loads(PIN.read_text()) if pins is None else pins)
    root = Path(rootfs)
    if root.is_symlink() or not root.is_dir():
        deny("unavailable/linked output root")
    ownership = {}
    reports = {}
    all_members = {}
    for name, definition in COMPONENTS.items():
        component = pins["wheels"][name]
        record, members = _parse_record(root, name, component)
        expected = set(pins["controllers"][name]["files"])
        observed = {p for p in members if p.startswith("zog/" + name.replace("-", "_") + "/")}
        if observed != expected:
            deny("controller wheel code members differ from exactly pinned source tree")
        for module, entry in pins["controllers"][name]["files"].items():
            item = members[module]
            content = _read(root, item["path"], max_size=128 * 1024 * 1024)
            if (historical._git_blob(
                (Path(root) / item["path"]).read_bytes()) != entry["git_blob"]
                    or item["mode"] != int(entry["mode"][-3:], 8)):
                deny("controller source bytes or executable mode differs: " + module)
        for recorded, data in members.items():
            if data["path"] in all_members:
                deny("two component wheels claim same installed member")
            all_members[data["path"]] = name
        reports[name] = {"RECORD_sha256": record["sha256"],
                         "RECORD_members": len(members),
                         **_metadata(root, name, component, members)}
        namespace = "zog/" + name.replace("-", "_")
        ownership[namespace] = {p for p in members if p.startswith(namespace + "/")}
        ownership[component["dist_info"]] = {
            p for p in members if p.startswith(component["dist_info"] + "/")}
    _complete_installed_ownership(root, ownership)
    if require_root_owned:
        if os.geteuid() != 0:
            deny("root ownership admission needs protected root verification")
        for relative in all_members:
            st = (root / relative).lstat()
            if st.st_uid != 0 or st.st_gid != 0:
                deny("component installed bytes are not root-owned")
    return {"schema": "zog-resident-b-two-component-installed-observation-v1",
            "status": "SEPARATE_COMPONENT_BYTES_COHERENT_UNAUTHENTICATED",
            "wheel_components": reports, "installed_member_owners": all_members,
            "source_revisions": {n: pins["controllers"][n]["revision"]
                                 for n in COMPONENTS},
            "dependency_receipts_verified": False, "effective_import_origins_verified": False,
            "native_abi_and_loader_verified": False, "generation_accepted": False,
            "installation_accepted": False, "root_owned_files_checked": require_root_owned}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--rootfs", type=Path)
    p.add_argument("--pins", type=Path, default=PIN)
    p.add_argument("--box-source", type=Path, required=True)
    p.add_argument("--root-source", type=Path, required=True)
    p.add_argument("--require-root-ownership", action="store_true")
    args = p.parse_args()
    pins = _valid_selection(json.loads(args.pins.read_text()))
    sources = historical.verify_sources(args.box_source, args.root_source,
                                        pins=json.loads(SOURCE_PINS.read_text()))
    if args.rootfs is None:
        print(json.dumps({"status": "SOURCE_PINNED_TWO_WHEELS_UNBUILT",
                          "sources": sources, "native_accepted": False}, sort_keys=True))
    else:
        print(json.dumps(inspect_installed(args.rootfs, pins=pins,
                                           require_root_owned=args.require_root_ownership),
                         sort_keys=True))


if __name__ == "__main__":
    main()
