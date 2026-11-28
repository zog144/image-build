#!/usr/bin/env python3
"""Read-only Resident B compiler-base Project/operation provenance audit.

The signed compiler capability receipt binds a Host/installation/STATE/Project,
generation and measured execution environment. It does NOT, by itself, contain
the operation that produced the historical image. Do not conflate an assembly
Build Record's attempt ID with a remote operation ID.

CLI runs the exact reviewed compiler_base_acceptance.resolve reader first.
This audit can only report an operation when an original completed pipeline,
its assembly attempt, owner, frozen remote request, binding and result agree.
Missing historical records leave the link unresolved and never mutate it.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import importlib.util
from pathlib import Path
import re
import stat
from types import SimpleNamespace

GENERATION = "3805294fc8ccd9589aa75d3a6c5cb9367b7baf84b6ce131a84adafed7d34f9dc"
RECEIPT = "sha256:a205c07bde4e6cf61e48061affd9a0b40c3a101e18dff67a9871995a3a2afafc"
REVIEWED_READER_BLOB = "3eb562bbf2460fb95af0780a079cb2b058650f80"
REVIEWED_COMPANIONS = {
    "compiler_base_isolation.py": "210a3f81b5796db66a8798ce9d172669e1cf8814",
    "compiler_base_probe.py": "32c36d01d36453df20867945d7535ea117cad774",
}
HEX32 = re.compile(r"[a-f0-9]{32}\Z")
HEX64 = re.compile(r"[a-f0-9]{64}\Z")
MAX_RECORD = 128 * 1024
MAX_PIPELINES = 10000


class ProvenanceHold(ValueError):
    pass


def deny(reason):
    raise ProvenanceHold("Resident B original compiler provenance HOLD: " + reason)


def git_blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def _pairs(items):
    result = {}
    for key, value in items:
        if key in result:
            deny("duplicate persisted JSON field")
        result[key] = value
    return result


def _no_linked_ancestors(path):
    path = Path(path)
    if not path.is_absolute() or ".." in path.parts:
        deny("original evidence path must be absolute and nontraversing")
    for parent in reversed((path, *path.parents)):
        try:
            mode = parent.lstat().st_mode
        except FileNotFoundError:
            return False
        if stat.S_ISLNK(mode):
            deny("original evidence path traverses a symlink: " + str(parent))
    return True


def bounded_bytes(path, *, limit=128 * 1024):
    """Open the file itself with O_NOFOLLOW, then bind bytes to that inode."""
    path = Path(path)
    if not _no_linked_ancestors(path):
        deny("original evidence not present: " + str(path))
    flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC | os.O_NONBLOCK
    try:
        fd = os.open(path, flags)
        try:
            before = os.fstat(fd)
            if (not stat.S_ISREG(before.st_mode) or before.st_nlink != 1
                    or before.st_size > limit):
                deny("original evidence must be bounded, regular and unlinked")
            raw = bytearray()
            while len(raw) <= limit:
                block = os.read(fd, min(32768, limit + 1 - len(raw)))
                if not block:
                    break
                raw.extend(block)
            after = os.fstat(fd)
            path_status = path.lstat()
            keys = ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns")
            if (len(raw) != before.st_size
                    or len(raw) > limit
                    or any(getattr(before, k) != getattr(after, k)
                           or getattr(before, k) != getattr(path_status, k)
                           for k in keys)):
                deny("original file identity or contents changed during read")
            return bytes(raw)
        finally:
            os.close(fd)
    except OSError as exc:
        raise ProvenanceHold("original evidence unavailable: " + str(path)) from exc


def parse_original_json(raw):
    try:
        return json.loads(raw, object_pairs_hook=_pairs,
                          parse_constant=lambda _: deny("nonfinite retained evidence"))
    except ProvenanceHold:
        raise
    except (ValueError, UnicodeDecodeError) as exc:
        raise ProvenanceHold("invalid retained original JSON") from exc


def bounded_json(path):
    return parse_original_json(bounded_bytes(path))


def _record_directory(state, relative):
    path = Path(state)
    if not _no_linked_ancestors(path) or not path.is_dir():
        deny("original state root is missing or linked")
    for piece in relative.split("/"):
        if not piece or piece in (".", ".."):
            deny("invalid original retained directory component")
        path = path / piece
        if not _no_linked_ancestors(path):
            return None
        if not path.is_dir():
            deny("non-directory in original evidence hierarchy")
    return path


def _read_original_bytes(state, relative, *, limit=128 * 1024):
    parts = relative.split("/")
    if any(part in ("", ".", "..") for part in parts):
        deny("invalid original relative evidence path")
    parent = _record_directory(state, "/".join(parts[:-1]))
    if parent is None:
        return None
    leaf = parent / parts[-1]
    if leaf.is_symlink():
        deny("retained evidence file is linked")
    return bounded_bytes(leaf, limit=limit) if leaf.exists() else None


def _read_optional(state, relative):
    raw = _read_original_bytes(state, relative)
    return parse_original_json(raw) if raw is not None else None


def checked_reader():
    """Attest reviewed files BEFORE importing a potentially stale reader."""
    sys.dont_write_bytecode = True  # before any package-resolution imports
    spec = importlib.util.find_spec("zog.image_build")
    if (spec is None or not spec.submodule_search_locations
            or len(spec.submodule_search_locations) != 1):
        deny("installed original reader package origin is ambiguous")
    folder = Path(next(iter(spec.submodule_search_locations)))
    if not _no_linked_ancestors(folder):
        deny("installed original reader package path is linked")
    expected = dict(REVIEWED_COMPANIONS,
                    **{"compiler_base_acceptance.py": REVIEWED_READER_BLOB})
    for filename, blob in expected.items():
        if git_blob(bounded_bytes(folder / filename)) != blob:
            deny("reviewed original reader source differs: " + filename)
    sys.dont_write_bytecode = True
    from zog.image_build import compiler_base_acceptance as reader
    if Path(reader.__file__) != folder / "compiler_base_acceptance.py":
        deny("executed reader origin differs from checked source")
    for filename, blob in expected.items():
        if git_blob(bounded_bytes(folder / filename)) != blob:
            deny("original reader changed during import: " + filename)
    return reader

def trace_records(*, state, manifest, binding):
    """No inferred operation: historical absence and contradictions return null."""
    from zog.image_build import resident_b_original_operation_contract as contract

    if (type(binding) is not dict
            or binding.get("schema") != "image-build-compiler-base-binding-v1"
            or binding.get("status") !=
                "independent-compiler-capability-observed-not-job-authorization"
            or binding.get("generation_id") != GENERATION
            or binding.get("acceptance_receipt_sha256") != RECEIPT):
        deny("original signed compiler capability is not proven")
    if type(manifest) is not dict or type(manifest.get("inputs")) is not dict:
        deny("original generation manifest is incomplete")
    pointer = manifest.get("build_record")
    config = manifest["inputs"].get("provenance")
    if (type(pointer) is not dict or
            pointer.get("project_id") != binding.get("project_id") or
            pointer.get("host_id") != binding.get("host_id") or
            pointer.get("generation") != GENERATION or
            pointer.get("record") != binding.get("generation_record_sha256") or
            type(config) is not dict or
            config.get("host_id") != binding.get("host_id") or
            config.get("project_id") != binding.get("project_id")):
        deny("signed Project/Host differs from original canonical scope")
    report = {
        "schema": "zog-resident-b-original-compiler-provenance-trace-v2",
        "generation": GENERATION,
        "receipt_sha256": RECEIPT,
        "project_id": binding["project_id"],
        "build_record_project_id": pointer["project_id"],
        "build_record_sha256": pointer["record"],
        "assembly_attempt": pointer.get("build_id"),
        "operation_id": None,
        "pipeline_id": None,
        "authenticated_operation": False,
        "native_build_permitted": False,
        "service_activation_permitted": False,
    }
    observed = {}
    def read_bytes(state, relative, *, limit=128 * 1024):
        raw = _read_original_bytes(state, relative, limit=limit)
        if raw is not None:
            observed[relative] = {
                "sha256": "sha256:" + hashlib.sha256(raw).hexdigest(),
                "limit": limit,
            }
        return raw

    def read(state, relative):
        raw = read_bytes(state, relative)
        return parse_original_json(raw) if raw is not None else None

    try:
        result = contract.evaluate(Path(state), manifest, binding,
                                   read, read_bytes, _record_directory)
    except contract.Incomplete as exc:
        report.update(status="HISTORICAL_OPERATION_UNRESOLVED",
                      missing=[str(exc)])
    except contract.Contradiction as exc:
        report.update(status="HISTORICAL_CONTRADICTION_HOLD",
                      missing=[str(exc)])
    else:
        # A caller-supplied dict resembling a signed binding is not proof of
        # Ed25519 authenticity. The pure parser may report a *candidate* only.
        # native_trace() promotes it after the real protected reader and
        # canonical generation verification have both succeeded.
        candidate = result.pop("operation_id")
        report.update(result,
                      status="ORIGINAL_OPERATION_STRUCTURE_LINKED_UNAUTHENTICATED",
                      candidate_operation_id=candidate,
                      operation_id=None, authenticated_operation=False,
                      missing=[])
    # Detect a mutation between the first original read and the final decision;
    # native execution additionally requires a mount made read-only beforehand.
    for relative, original in sorted(observed.items()):
        path = Path(state) / relative
        if ("sha256:" + hashlib.sha256(
                bounded_bytes(path, limit=original["limit"])).hexdigest()
                != original["sha256"]):
            deny("original historical file changed across entire trace")
    report["read_only_record_sha256"] = {
        relative: item["sha256"] for relative, item in observed.items()
    }
    return report

def _protected_policy_directory(path):
    """A private issuer file is insufficient under an untrusted parent."""
    for parent in Path(path).parents:
        mode = parent.lstat()
        if (not stat.S_ISDIR(mode.st_mode)
                or mode.st_uid != 0
                or (stat.S_IMODE(mode.st_mode) & 0o022)):
            deny("protected issuer parent directory is not root-owned and protected")


def _selected_configuration(selected, project):
    """Validate original explicit UID/GID adapter config without constructing it."""
    import math
    required = {
        "project_root", "socket_path", "execution_user_id",
        "execution_group_id", "startup_timeout_seconds",
        "execution_timeout_seconds", "termination_grace_seconds",
        "wait_timeout_seconds", "transport_timeout_seconds", "resource_limits",
    }
    if type(selected) is not dict or set(selected) - {"device_profile"} != required:
        deny("original controller configuration has unknown/missing fields")
    if (selected["project_root"] != str(project)
            or not isinstance(selected["socket_path"], str)
            or not Path(selected["socket_path"]).is_absolute()):
        deny("original controller Project/socket identity differs")
    for key in ("execution_user_id", "execution_group_id"):
        value = selected[key]
        if type(value) is not int or not 0 < value < 2**31:
            deny("original explicit controller account identity is invalid")
    for key in ("startup_timeout_seconds", "execution_timeout_seconds",
                "termination_grace_seconds", "wait_timeout_seconds",
                "transport_timeout_seconds"):
        value = selected[key]
        minimum = 0 if key == "wait_timeout_seconds" else 0.000001
        if type(value) not in (int, float) or not math.isfinite(value) or not minimum <= value <= 604800:
            deny("original controller timeout configuration is invalid")
    limits = selected["resource_limits"]
    if (type(limits) is not dict or
            set(limits) - {"stack-maximum-bytes", "cpu-weight"} !=
                {"thread-count-maximum", "memory-maximum-bytes"} or
            any(type(value) is not int or not 0 < value < 2**63
                for value in limits.values()) or
            ("cpu-weight" in limits and not 1 <= limits["cpu-weight"] <= 10000)):
        deny("original controller resource limits are invalid")
    # Exactly the old adapter's configuration() projection, not a newly
    # invented invocation or an inherited-peer v2 translation.
    keys = (
        "project_root", "socket_path", "execution_user_id",
        "execution_group_id", "startup_timeout_seconds",
        "termination_grace_seconds", "resource_limits",
    )
    return {**({"device_profile": selected["device_profile"]}
               if "device_profile" in selected else {}),
            **{key: selected[key] for key in keys}}


def native_trace(*, project, state, authority, controller):
    """Original receipt readback is permitted only on a protected read-only mount.

    Caller MUST separately attest installed wheel/extension/interpreter bytes,
    original Host/installation/STATE/Project identity and protected issuer.
    This tool does not initialize BoxControl or launch/probe any child.
    """
    # Validate caller-provided paths before resolve() could hide a linked root.
    project, state = Path(project).absolute(), Path(state).absolute()
    authority, controller = Path(authority).absolute(), Path(controller).absolute()
    for value in (project, state, authority, controller):
        if not _no_linked_ancestors(value):
            deny("original source or authority path unavailable")
    if state != project / "state" or not state.is_dir():
        deny("selected controller Project does not own selected STATE")
    if not (os.statvfs(state).f_flag & getattr(os, "ST_RDONLY", 1)):
        deny("original STATE must be mounted read-only for native trace")
    _protected_policy_directory(authority)
    policy_stat = authority.stat()
    if (not stat.S_ISREG(policy_stat.st_mode) or
            policy_stat.st_uid != 0 or
            policy_stat.st_mode & 0o077):
        deny("protected compiler issuer policy not private and root-owned")
    controller_stat = controller.stat()
    if (not stat.S_ISREG(controller_stat.st_mode)
            or controller_stat.st_uid not in (0, project.stat().st_uid)
            or controller_stat.st_mode & 0o022):
        deny("controller configuration is not privately owned/protected")
    original_controller_bytes = bounded_bytes(controller)
    original_authority_bytes = bounded_bytes(authority)
    selected = bounded_json(controller)
    # Pure validation mirrors configured_runner() but does not construct a
    # Project, BoxControl, transport or execution adapter (or write state).
    measured_config = _selected_configuration(selected, project)
    reader = checked_reader()
    from zog.image_build.engine import read_selection
    from zog.image_build.provenance import Provenance
    from zog.image_build.generation_provenance import verify as verify_record
    selection = read_selection(state / "image-build/generations" / GENERATION)
    config = selection.manifest.get("inputs", {}).get("provenance")
    if type(config) is not dict:
        deny("original compiler lacks canonical provenance configuration")
    provenance = Provenance.open_read_only(
        state, host_id=config["host_id"], project_id=config["project_id"],
        pin=config["pin"], retry_of=config["retry_of"],
        generation_contract=config.get("generation_contract"),
    )
    verify_record(provenance, selection)
    closure = provenance._verify([selection.manifest["build_record"]["record"]])
    declared_gaps = sorted(set(gap for record in closure["records"].values()
                                   for gap in record.get("gaps", [])))
    # Signed receipt verifier needs the actual adapter's exact selected
    # configuration bytes, not an independently fabricated job authorization.
    # Reconstruct only its read-only configuration() projection. Work separately
    # attests actual originally installed adapter/wheels and signer purpose.
    execution = SimpleNamespace(configuration=lambda: measured_config)
    builder = SimpleNamespace(
        state=state, runner=SimpleNamespace(execute=execution),
        provenance=provenance,
        compiler_base_authority=reader.native_authority(str(authority)),
    )
    binding = reader.resolve(builder, selection, RECEIPT)
    if binding.get("project_id") != provenance.project_id:
        deny("original signed Project scope differs from canonical Build Record")
    report = trace_records(state=state, manifest=selection.manifest, binding=binding)
    if report["status"] == "ORIGINAL_OPERATION_STRUCTURE_LINKED_UNAUTHENTICATED":
        # This is the ONLY path that may report an authenticated operation.
        # It follows a protected Ed25519 receipt and verified Build Record.
        report["operation_id"] = report.pop("candidate_operation_id")
        report["status"] = "ORIGINAL_PROJECT_AND_OPERATION_LINKED"
        report["authenticated_operation"] = True
    if (bounded_bytes(controller) != original_controller_bytes or
            bounded_bytes(authority) != original_authority_bytes):
        deny("original controller/issuer changed during protected readback")
    report.update(
        host_id=binding["host_id"],
        installation_id=binding["installation_id"],
        state_volume_id=binding["state_volume_id"],
        controller_configuration_sha256="sha256:" +
            hashlib.sha256(original_controller_bytes).hexdigest(),
        protected_policy_sha256="sha256:" +
            hashlib.sha256(original_authority_bytes).hexdigest(),
        canonical_record_ids={
            key: selection.manifest["build_record"][key]
            for key in ("record", "prepared", "inputs", "result", "output")
        },
        canonical_declared_gaps=declared_gaps,
        original_signed_receipt_authenticated=True,
        original_build_record_verified=True,
        native_build_permitted=False,
    )
    return report

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--compiler-project", type=Path, required=True)
    parser.add_argument("--compiler-state", type=Path, required=True)
    parser.add_argument("--authority", type=Path, required=True)
    parser.add_argument("--controller-config", type=Path, required=True)
    options = parser.parse_args()
    report = native_trace(
        project=options.compiler_project, state=options.compiler_state,
        authority=options.authority, controller=options.controller_config,
    )
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
