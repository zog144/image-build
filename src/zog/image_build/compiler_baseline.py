"""Explicit filesystem-only compiler custody, without historical record resolution."""
import hashlib
import json
import os
import tempfile
from pathlib import Path

from .errors import ImageBuildError
from .filesystem import require_staging_path, sync_directory, write_json
from .integrity import DEVELOPMENT, from_inputs
from .metadata import identity
from .portable_generation import _directory, _hex, _json, _read, _scope, _manifest, MAX_MANIFEST, MAX_ENVELOPE
from .portable_import import (_layout, _owned, _present, _read_json, _receipt,
                              _operation, _reconcile_preparation, _capacity,
                              _no_build_candidate, _publish, RECEIPT)
from .portable_root import _owner, validate_descriptor, verify_received_root

MODE = "filesystem-only"
NAME = "compiler-baseline.json"


def fail(message):
    raise ImageBuildError("trusted compiler baseline: " + message)


def raw_descriptor(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=True, allow_nan=False).encode()


def descriptor_ref(value):
    raw = raw_descriptor(value)
    return dict(name=NAME, digest="sha256:" + hashlib.sha256(raw).hexdigest(), size=len(raw))


def retain_descriptor(op,value):
    """Keep the exact immutable bytes whose hash is independently approved."""
    path=op/NAME
    raw=raw_descriptor(value)
    if _present(path):
        if _read(path,MAX_ENVELOPE)!=raw:
            fail("retained baseline descriptor bytes differ")
        sync_directory(op)
        return
    fd,temp=tempfile.mkstemp(prefix=".baseline-prepared-",dir=op)
    try:
        with os.fdopen(fd,"wb") as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        os.link(temp,path)
        sync_directory(op)
    finally:
        os.unlink(temp)
        sync_directory(op)


def descriptor(transfer, manifest, source_scope):
    return dict(schema=1, kind="owner-trusted-compiler-baseline",
                source_generation=transfer["generation"], source_scope=list(source_scope),
                manifest_sha256=transfer["manifest_sha256"], root_transfer_id=transfer["transfer_id"],
                historical_production="unverified", manifest_identity=identity(manifest),
                inherited_packages=sorted(manifest["packages"]))


def validate(transfer, raw, *, expected_id, source_scope, architecture):
    from .filesystem_transfer import KIND
    if (set(transfer) != {"schema", "kind", "generation", "manifest_sha256", "root", "transfer_id"}
            or transfer["schema"] != 1 or transfer["kind"] != KIND
            or transfer["transfer_id"] != _hex(expected_id)
            or identity({k:v for k,v in transfer.items() if k != "transfer_id"}) != expected_id
            or hashlib.sha256(raw).hexdigest() != transfer["manifest_sha256"]):
        fail("unauthorized filesystem transfer or changed original manifest")
    manifest = _manifest(raw, source_scope, architecture)
    if (manifest["generation"] != _hex(transfer["generation"])
            or manifest["kind"] not in ("image", "toolchain")
            or (manifest["kind"] == "toolchain" and manifest.get("self_hosted") is not True)
            or not isinstance(manifest["packages"], dict) or not manifest["packages"]):
        fail("ineligible compiler manifest")
    from .compiler_extension import compiler_layout
    compiler_layout(manifest)
    validate_descriptor(manifest["outputs"], transfer["root"], expected_id=identity(transfer["root"]))
    return manifest, descriptor(transfer, manifest, source_scope)


def check_retained(builder, op, intent, *, candidate=None, content=False):
    """Validate original immutable metadata and, on approval, actual transfer bytes."""
    candidate = candidate or builder.state/"image-build/generations"/intent["generation"]
    transfer = _read_json(op/"transfer.json")
    raw = _read(candidate/"manifest.json", MAX_MANIFEST)
    manifest, baseline = validate(transfer, raw, expected_id=intent["transfer_id"],
                                  source_scope=intent["source_scope"],
                                  architecture=intent["destination"]["architecture"])
    if (intent["mode"] != MODE or intent["baseline_id"] != descriptor_ref(baseline)["digest"][7:]
            or intent["manifest_sha256"] != baseline["manifest_sha256"]
            or _read(op/NAME,MAX_ENVELOPE) != raw_descriptor(baseline)):
        fail("retained baseline identity differs")
    if content:
        verify_received_root(candidate/"root", manifest["outputs"], transfer["root"],
                             destination_owner=intent["destination"]["owner"])
    return baseline, manifest


def stage(builder, staging, *, expected_id, expected_source, destination_owner):
    """Move verified private staging into inactive import custody; never approve it.

    The original PR54/55 files are unchanged. The operator supplies the exact
    independent transfer identity and source scope. No archive is recreated.
    """
    owner = _owner(destination_owner)
    source = _scope(expected_source)
    if builder.integrity_policy != DEVELOPMENT:
        fail("explicit development consumption required")
    with builder.locked():
        staging = Path(staging).absolute()
        require_staging_path(staging)
        staging = _directory(staging)
        if set(p.name for p in staging.iterdir()) != {"manifest.json", "transfer.json", "root"}:
            fail("expected private filesystem receive staging")
        transfer = _read_json(staging/"transfer.json")
        generation = _hex(transfer["generation"])
        base, imports, store, op, destination = _layout(builder,generation,owner)
        raw = _read(staging/"manifest.json", MAX_MANIFEST)
        manifest, baseline = validate(transfer,raw,expected_id=expected_id,source_scope=source,
                                      architecture=destination["architecture"])
        if source == destination["scope"]:
            fail("explicit distinct source scope required")
        reserved=[base/n for n in ("generations","imports","publication","attempts","pipelines")]
        if staging==base or base.is_relative_to(staging) or any(staging.is_relative_to(r) or r.is_relative_to(staging) for r in reserved):
            fail("receive staging overlaps retained execution or import custody")
        _owned(staging,owner)
        _owned(staging/"root",owner)
        if staging.stat().st_dev != store.stat().st_dev:
            fail("receive staging and destination must share filesystem")
        from .cleanup import validate_cleanup_mounts
        validate_cleanup_mounts(builder.state)
        # Refuse a mounted subtree before moving any custody.
        import re
        for line in Path("/proc/self/mountinfo").read_text().splitlines():
            mount = Path(re.sub(r"\\([0-7]{3})",lambda m:chr(int(m[1],8)),line.split()[4]))
            if mount == staging or staging in mount.parents:
                fail("mount within receive staging")
        intent = dict(schema=1,kind="portable-generation-import-intent-v1",mode=MODE,
                      generation=generation,transfer_id=expected_id,source_scope=source,
                      destination=destination,original_policy=from_inputs(manifest["inputs"]),
                      manifest_sha256=transfer["manifest_sha256"],
                      baseline_id=descriptor_ref(baseline)["digest"][7:],
                      staging_inode=_owned(staging,owner))
        target, candidate = store/generation, op/generation
        if _present(target) or _present(candidate):
            fail("generation custody already exists; use recovery for verified checkpoint")
        _no_build_candidate(base,generation)
        _capacity(builder,store)
        # Verify even development-only original manifests using the *actual*
        # transport hash; no historical evidence is required.
        verify_received_root(staging/"root",manifest["outputs"],transfer["root"],destination_owner=owner)
        _reconcile_preparation(op,intent,transfer,owner)
        _operation(op,intent,transfer,owner)
        retain_descriptor(op,baseline)
        os.rename(staging,candidate)
        sync_directory(staging.parent)
        sync_directory(op)
        return complete_candidate(builder,base,store,op,intent,owner,verified_here=True)


def complete_candidate(builder,base,store,op,intent,owner,*,verified_here=False):
    """Finish an interrupted move from the exact inode in the durable intent."""
    candidate=op/intent["generation"]
    if _owned(candidate,owner)!=intent["staging_inode"]:
        fail("received staging inode differs")
    verify=op/"verified.json"
    if _present(verify):
        return _publish(builder,base,store,op,intent,owner,recovery=True)
    if set(p.name for p in candidate.iterdir()) not in (
            {"root","manifest.json","transfer.json"},{"root","manifest.json"},
            {"root","manifest.json",RECEIPT}):
        fail("unexpected baseline candidate entries")
    check_retained(builder,op,intent,candidate=candidate,content=not verified_here)
    if _present(candidate/"transfer.json"):
        if _read_json(candidate/"transfer.json")!=_read_json(op/"transfer.json"):
            fail("received transfer descriptor differs")
        (candidate/"transfer.json").unlink()
    receipt=_receipt(intent,candidate)
    if _present(candidate/RECEIPT) and _read_json(candidate/RECEIPT)!=receipt:
        fail("baseline candidate receipt differs")
    write_json(candidate/RECEIPT,receipt)
    sync_directory(candidate)
    write_json(verify,receipt)
    return _publish(builder,base,store,op,intent,owner)


def material_from_subject(subject):
    baseline = subject["baseline"]
    ref = descriptor_ref(baseline)
    if (subject.get("mode") != MODE or ref["digest"][7:] != subject["baseline_id"]
            or baseline["historical_production"] != "unverified"):
        fail("approved baseline descriptor differs")
    return ref


def capture(p, subject):
    ref = p._bytes(NAME,subject["baseline"])
    if ref != material_from_subject(subject):
        fail("baseline material differs from approved identity")
    return ref


def check_material(inputs, subject):
    ref = material_from_subject(subject)
    if [r for r in inputs["materials"] if r["name"] == NAME] != [ref]:
        fail("exact approved baseline material required")


def verify_manifest_chain(manifest, bundle, directory, receipts):
    """Validate every original predecessor material from the actual local chain.

    No inherited canonical pointers are interpreted. Each previous local
    assembly proves its exact ordered local outputs and additive inventory.
    The original normalized manifest must match the approved descriptor.
    """
    from .compiler_extension import check_manifest, _asset
    from .portable_adoption import _historical_binding, _material
    lineage=manifest["inputs"]["compiler_lineage"]
    roots=lineage["local_roots"]+[manifest["build_record"]["record"]]
    if len(set(roots))!=len(roots):
        fail("baseline descendant lineage cycle")
    records=bundle["records"]
    current=manifest
    for index in reversed(range(len(roots))):
        key=roots[index]
        pointer=current["build_record"]
        if key!=pointer["record"]:
            fail("baseline descendant predecessor root differs")
        root=records[key]["data"]
        inputs=records[pointer["inputs"]]["data"]
        recipe=_asset(directory,inputs["recipe"])
        binding=current["inputs"]["compiler_lineage"]
        _,receipt=_historical_binding(receipts,binding,roots[:index])
        subject=receipt["approval"]["subject"]
        check_material(inputs,subject)
        if (_material(None,receipt,binding) not in inputs["materials"]
                or recipe["owner_inputs"]!=current["inputs"]
                or root["packages"]!=inputs["dependencies"]
                or json.loads(root["generation_id"])!=[pointer["host_id"],pointer["project_id"],current["generation"]]
                or root["assembly_result"]!=pointer["result"]
                or _asset(directory,root["inventory"])!={"schema":1,"integrity":current["filesystem_integrity"],"entries":current["outputs"]}):
            fail("baseline local assembly differs")
        if current["inputs"].get("compiler_extension") is None:
            fail("baseline compiler descendants must be additive")
        current,_=check_manifest(current,inputs,directory,set(roots[:index]),records)
    if identity(current)!=receipts[0]["approval"]["subject"]["baseline"]["manifest_identity"]:
        fail("baseline ancestry does not terminate at approved original manifest")
