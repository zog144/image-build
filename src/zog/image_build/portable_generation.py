"""Portable generation envelope, separate from publication and adoption.

The metadata directory contains only the original manifest, canonical graph,
digest-named artifacts and transfer.json. The root TAR is a separate stream.
An inspect result establishes transfer evidence, never compiler eligibility.
"""
import hashlib
import json
import os
import re
import stat
import tempfile
from pathlib import Path

from .artifact_roles import artifact_occurrences, verification_requirements
from .engine import SCHEMA, read_selection
from .errors import ImageBuildError
from .filesystem import discard_staging, sync_directory, write_json
from .generation_provenance import ASSEMBLY_PACKAGE, FORMAT
from .integrity import DEVELOPMENT, FULL, FINAL, describe, from_inputs, validate_rows
from .metadata import identity
from .portable_root import CHUNK, FORMAT as ROOT_FORMAT, write_root, receive_root, validate_descriptor

FORMAT_VERSION = "image-build-generation-transfer-v1"
LINEAGE_FORMAT = "image-build-generation-transfer-v2"
TRUSTED_FORMAT = "image-build-generation-trusted-historical-v1"
MAX_MANIFEST = 256 * 1024 * 1024
MAX_ENVELOPE = 32 * 1024 * 1024


def _fail(message):
    raise ImageBuildError(message)


def _hash(raw):
    return hashlib.sha256(raw).hexdigest()


def _hex(value):
    if not isinstance(value, str) or not re.fullmatch("[0-9a-f]{64}", value):
        _fail("invalid SHA256 identity")
    return value


def _scope(value):
    if (not isinstance(value, (list, tuple)) or len(value) != 2
            or any(not isinstance(v, str) or not v or len(v) > 256 for v in value)):
        _fail("explicit source Host/Project identity required")
    return list(value)


def _read(path, maximum):
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as stream:
        before = os.fstat(stream.fileno())
        if not stat.S_ISREG(before.st_mode) or before.st_size > maximum:
            _fail("unsupported metadata file or size")
        raw = stream.read(maximum + 1)
        after = os.fstat(stream.fileno())
        if len(raw) > maximum or len(raw) != before.st_size or _stamp(before) != _stamp(after):
            _fail("metadata changed or exceeds limit")
        return raw


def _stamp(info):
    return (info.st_dev, info.st_ino, info.st_mode, info.st_size,
            info.st_mtime_ns, info.st_ctime_ns)


def _json(raw):
    def pairs(items):
        result = {}
        for k, v in items:
            if k in result:
                _fail("duplicate JSON field")
            result[k] = v
        return result
    def constant(value):
        _fail("nonfinite JSON value")
    return json.loads(raw, object_pairs_hook=pairs, parse_constant=constant)


def _write(path, raw):
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())


def _directory(path):
    path = Path(path).absolute()
    if not path.is_dir() or path.resolve() != path or path.is_symlink():
        _fail("metadata directory must be canonical and real")
    return path


def _manifest(raw, expected_scope, architecture):
    m = _json(raw)
    inputs = m["inputs"]
    if (m["schema"] != SCHEMA or m["kind"] != inputs["kind"]
            or m["generation"] != identity(inputs)):
        _fail("invalid original generation identity")
    if inputs["architecture"] != architecture:
        _fail("incompatible generation architecture")
    if m["kind"] == "toolchain" and (m.get("stage") != inputs["stage"]
            or m.get("self_hosted") != (inputs["stage"] == 2)):
        _fail("invalid toolchain stage")
    from .rootfs_compatibility import validate_manifest
    from .runtime_facilities import validate_manifest as validate_runtime
    from .application_data_targets import validate_manifest as validate_data
    validate_manifest(inputs, m)
    validate_runtime(inputs, m)
    validate_data(inputs, m)
    policy = from_inputs(inputs)
    if (policy != FULL or "filesystem_integrity" in m) and m.get("filesystem_integrity") != describe(policy):
        _fail("original integrity metadata differs")
    validate_rows(m["outputs"], hashes=policy in (FULL, FINAL))
    pointer = m["build_record"]
    if (set(pointer) != {"schema", "host_id", "project_id", "generation", "build_id",
                        "prepared", "inputs", "record", "result", "output"}
            or type(pointer["schema"]) is not int or pointer["schema"] != 1
            or [pointer["host_id"], pointer["project_id"]] != expected_scope
            or pointer["generation"] != m["generation"]):
        _fail("original provenance pointer scope differs")
    return m


def _graph(manifest, bundle, scope, *, _historical_ids=()):
    from zog.build_record import inspect
    report = inspect(bundle)
    pointer = manifest["build_record"]
    records = bundle["records"]
    if (bundle["roots"] != [pointer["record"]] or report["missing_records"]
            or set(report["records"]) != set(records)):
        _fail("incomplete or extraneous canonical record closure")
    # First migration accepts only a single original scope. No foreign
    # ancestry exemption is installed by this transport implementation.
    for key,row in records.items():
        if row["kind"] == "attempt-start":
            owner = _json(row["data"]["attempt_id"])
            if not isinstance(owner, list) or len(owner) != 4 or (owner[:2] != scope and key not in _historical_ids):
                _fail("foreign attempt outside original export scope")
    def get(key, kind):
        row = records[key]
        if row["kind"] != kind:
            _fail("canonical pointer record kind differs")
        return row["data"]
    value = from_inputs(manifest["inputs"])
    root = get(pointer["record"], "generation" if value == FULL else "development-generation")
    result = get(pointer["result"], "attempt-result")
    start = get(pointer["prepared"], "attempt-start")
    inputs = get(pointer["inputs"], "build-inputs")
    output = get(pointer["output"], "package-output")
    owner = _json(start["attempt_id"])
    if (root["generation_id"] != json.dumps(scope + [manifest["generation"]], separators=(",", ":"))
            or root["assembly_result"] != pointer["result"]
            or result["attempt"] != pointer["prepared"] or result["outcome"] != "succeeded"
            or result["outputs"] != [pointer["output"]]
            or start["inputs"] != pointer["inputs"] or owner[3] != ASSEMBLY_PACKAGE
            or pointer["build_id"] != "attempt:" + owner[2]
            or inputs["purpose"] != "assembly" or inputs["package"] != ASSEMBLY_PACKAGE
            or inputs["target"] != manifest["inputs"]["architecture"]
            or inputs["options"]["owner_generation"] != manifest["generation"]
            or output["package"] != ASSEMBLY_PACKAGE or output["attempt"] != pointer["prepared"]
            or root["packages"] != inputs["dependencies"]):
        _fail("original canonical assembly binding differs")
    if value == FULL:
        if output["artifacts"] != [root["artifact"], root["content_manifest"]]:
            _fail("full generation archive binding differs")
    elif (root["integrity_policy"] != value or inputs["options"]["integrity_policy"] != value
            or output["artifacts"] != [root["inventory"]]):
        _fail("development generation integrity binding differs")
    packages = manifest["packages"]
    by_name = {}
    for binding in root["packages"]:
        package = get(binding["output"], "package-output")["package"]
        if package in by_name:
            _fail("duplicate original package binding")
        by_name[package] = binding
    if by_name != {name: row["provenance"] for name, row in packages.items()}:
        _fail("original installed package bindings differ")
    # Bind every installed package inventory and owner inputs just as the
    # normal producer verifier does, without reopening omitted archive bytes.
    for name, package in packages.items():
        binding = by_name[name]
        data = get(binding["output"], "package-output")
        if binding["result"] is not None:
            final = get(binding["result"], "attempt-result")
            if (final["outcome"] != "succeeded" or final["outputs"] != [binding["output"]]
                    or final["attempt"] != data["attempt"]):
                _fail("original package result differs")
            prep = get(data["attempt"], "attempt-start")
            captured = get(prep["inputs"], "build-inputs")
            if captured["options"].get("owner_inputs") != identity(package["inputs"]):
                _fail("original package inputs differ")
            asset_name = "package-output-inventory.json"
        else:
            if data["attempt"] is not None:
                _fail("original package result missing")
            asset_name = "legacy-output-inventory.json"
        raw = json.dumps(package["outputs"], sort_keys=True, separators=(",", ":"),
                         ensure_ascii=True, allow_nan=False).encode()
        if data["artifacts"] != [dict(name=asset_name, digest="sha256:" + _hash(raw), size=len(raw))]:
            _fail("original package inventory differs")
    return report, root, inputs


def _subgraph(bundle, key):
    from zog.build_record.model import references
    records, pending = {}, [key]
    while pending:
        current = pending.pop()
        if current in records:
            continue
        row = bundle["records"][current]
        records[current] = row
        pending.extend(target for target, _ in references(row))
    return dict(schema_version=1, roots=[key], records=records)


def _lineage_graph(manifest, bundle, scope, directory, *, _local_receipts=None):
    """Validate historical evidence, never replay the prior adoption approval.

    v2 covers a first migration followed by local descendants. A second
    migration's adoption is deliberately a separate future authority review.
    """
    from zog.build_record import inspect, canonical
    report = inspect(bundle)
    binding = manifest["inputs"]["compiler_lineage"]
    base_keys = {"schema","adopted_generation","approval_id","adoption_receipt",
                 "provenance_root","manifest_sha256","local_roots"}
    if set(binding) != base_keys or binding["schema"] != 1:
        _fail("invalid descendant lineage binding")
    prefix = binding["local_roots"]
    if not isinstance(prefix,list) or len(set(prefix)) != len(prefix):
        _fail("invalid descendant predecessor roots")
    local = prefix + [manifest["build_record"]["record"]]
    original = binding["provenance_root"]
    roots = local + [original]
    if (len(set(roots)) != len(roots) or bundle["roots"] != roots
            or report["missing_records"] or set(report["records"]) != set(bundle["records"])):
        _fail("incomplete or extraneous mixed lineage closure")
    records = bundle["records"]
    def asset(a):
        return _json(_read(directory / a["digest"][7:], MAX_MANIFEST))
    def material(data, name):
        matches = [a for a in data["materials"] if a["name"] == name]
        if len(matches) != 1:
            _fail("missing or ambiguous lineage material: " + name)
        return asset(matches[0])
    current = manifest
    historical_receipt = None
    last_epoch = len(_local_receipts) if _local_receipts is not None else 0
    historical_binding = binding
    for i in range(len(local)-1,-1,-1):
        key = local[i]
        if current["build_record"]["record"] != key:
            _fail("lineage predecessor pointer differs")
        part = _subgraph(bundle,key)
        extension=current["inputs"].get("compiler_extension")
        if extension is not None:
            if _local_receipts is None:
                _fail("compiler extension is local-only; transfer format unchanged")
            from .compiler_extension import local_records, check_manifest
            historical=set(_local_receipts[0]["approval"]["subject"]["record_ids"])
            execution=local_records(records,[key],directory,set(local[:i])|{original})
            for row in execution.values():
                if row["kind"]=="attempt-start" and _json(row["data"]["attempt_id"])[:2]!=scope:
                    _fail("new compiler extension package has foreign producing attempt")
            _, root, inputs = _graph(current,part,scope,_historical_ids=historical)
        else:
            _, root, inputs = _graph(current,part,scope)
        _evidence(current,part,root,inputs,directory)
        evidence = material(inputs,"compiler-adoption.json")
        if _local_receipts is None:
            # Existing transfer format remains single approval-epoch only.
            expected = dict(binding,local_roots=local[:i])
            if historical_receipt is not None and evidence["receipt"] != historical_receipt:
                _fail("historical adoption receipt substitution")
        else:
            # Local retention can rely on the exact retained append-only
            # history. This is not a new transfer/adoption format.
            from .portable_adoption import _historical_binding
            expected = current["inputs"].get("compiler_lineage")
            epoch, producing_receipt = _historical_binding(_local_receipts,expected,local[:i])
            if epoch>last_epoch or evidence["receipt"]!=producing_receipt:
                _fail("historical adoption receipt substitution or epoch reversal")
            last_epoch=epoch
        if (current["inputs"].get("compiler_lineage") != expected
                or evidence["lineage"] != expected
                or identity(evidence["receipt"]) != expected["adoption_receipt"]):
            _fail("historical adoption material differs")
        historical_receipt = evidence["receipt"]
        historical_binding = expected
        prior = None
        installed_rows=root["packages"]
        if extension is not None:
            prior,installed_rows=check_manifest(current,inputs,directory,set(local[:i])|{original})
        for installed in installed_rows:
            output = records[installed["output"]]["data"]
            start = records[output["attempt"]]["data"]
            captured = records[start["inputs"]]["data"]
            if material(captured,"compiler-adoption.json") != evidence:
                _fail("historical package adoption material differs")
            predecessor = material(captured,"toolchain-manifest.json")
            if prior is not None and prior != predecessor:
                _fail("historical compiler manifest disagreement")
            prior = predecessor
        if prior is None or prior["generation"] != current["inputs"]["toolchain"]:
            _fail("historical compiler predecessor missing")
        prior_scope = scope if i else _scope(historical_receipt["approval"]["subject"]["source_scope"])
        current = _manifest(canonical(prior),prior_scope,manifest["inputs"]["architecture"])
    if (current["generation"] != binding["adopted_generation"]
            or current["build_record"]["record"] != original
            or "compiler_lineage" in current["inputs"]):
        _fail("unsupported or changed original lineage")
    receipt = historical_receipt
    subject = receipt["approval"]["subject"]
    if (receipt["kind"] != "portable-generation-adoption-receipt-v1"
            or receipt["approval_id"] != historical_binding["approval_id"]
            or identity(receipt["approval"]) != historical_binding["approval_id"]
            or subject["destination_scope"] != scope
            or subject["generation"] != binding["adopted_generation"]
            or subject["provenance_root"] != original
            or subject["manifest_sha256"] != binding["manifest_sha256"]):
        _fail("historical adoption subject differs")
    part = _subgraph(bundle,original)
    if (sorted(part["records"]) != subject["record_ids"]
            or _hash(canonical(part)) != subject["graph_sha256"]):
        _fail("historical adopted closure differs")
    _,root,inputs = _graph(current,part,_scope(subject["source_scope"]))
    _evidence(current,part,root,inputs,directory,
              historical_omissions=subject.get("historical_omissions",()))
    return report


def _catalog(bundle, include_archives):
    # Exemption is by exact reference role, not filename or digest alone.
    required, archive_only, sizes = verification_requirements(bundle, development=True)
    return [dict(digest=d, size=sizes.get(d),
                 role="required" if d in required else "archive-only",
                 transfer="included" if d in required or include_archives else "omitted-unavailable")
            for d in sorted(required | archive_only)]


def historical_omissions(bundle, catalog):
    missing = {a["digest"] for a in catalog if a["transfer"] == "omitted-historical"}
    return sorted([dict(record=key, occurrence=index, digest=asset["digest"],
                        descriptor=asset)
                   for key,index,asset,_ in artifact_occurrences(bundle, development=True)
                   if asset["digest"] in missing],
                  key=lambda row:(row["record"],row["occurrence"]))


def transfer_catalog(bundle, transfer):
    catalog = _catalog(bundle, transfer["include_archives"])
    if transfer["kind"] == TRUSTED_FORMAT:
        if "lineage_roots" in transfer or transfer["include_archives"] is not True:
            _fail("trusted historical transfer requires original single scope and all available evidence")
        declared = {a["digest"]:a for a in transfer["artifacts"]}
        for row in catalog:
            if declared.get(row["digest"],{}).get("transfer") == "omitted-historical":
                row["transfer"] = "omitted-historical"
        if transfer.get("historical_omissions") != historical_omissions(bundle,catalog):
            _fail("historical omission occurrence set differs")
    if catalog != transfer["artifacts"]:
        _fail("transfer artifact coverage differs from canonical roles")
    return catalog


def _copy_asset(source, target, descriptor):
    fd = os.open(source, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as stream, target.open("xb") as out:
        before = os.fstat(stream.fileno())
        if not stat.S_ISREG(before.st_mode):
            _fail("provenance artifact must be regular")
        h = hashlib.sha256()
        count = 0
        while chunk := stream.read(CHUNK):
            count += len(chunk)
            h.update(chunk)
            out.write(chunk)
        if (_stamp(before) != _stamp(os.fstat(stream.fileno()))
                or _stamp(before) != _stamp(source.lstat())
                or "sha256:" + h.hexdigest() != descriptor["digest"]
                or (descriptor["size"] is not None and count != descriptor["size"])):
            _fail("provenance artifact missing or changed")
        out.flush()
        os.fsync(out.fileno())


def _evidence(manifest, bundle, root, inputs, directory, *, historical_omissions=()):
    omitted = {row["digest"] for row in historical_omissions}
    absent = object()
    def asset(a):
        path = directory / a["digest"][7:]
        if a["digest"] in omitted:
            try:
                path.lstat()
            except FileNotFoundError:
                return absent
        return _json(_read(path, MAX_MANIFEST))
    recipe = asset(inputs["recipe"])
    value = from_inputs(manifest["inputs"])
    expected_format = FORMAT if value == FULL else "development-rootfs-inventory-v1"
    packages = manifest["packages"]
    if recipe is not absent:
        order = recipe["package_order"]
        if (recipe["format"] != expected_format or recipe["owner_inputs"] != manifest["inputs"]
                or len(order) != len(packages) or set(order) != set(packages)
                or recipe["packages"] != root["packages"]
                or recipe["packages"] != [packages[name]["provenance"] for name in order]):
            _fail("original assembly recipe binding differs")
    # Approved absent historical bytes are not reconstructed. _graph has
    # bound the canonical assembly, owner generation and package descriptors.
    if value == FULL:
        expected = dict(schema=1, format=FORMAT, entries=[dict(row, uid=0, gid=0)
                                                       for row in manifest["outputs"]])
        actual = asset(root["content_manifest"])
    else:
        expected = dict(schema=1, integrity=describe(value), entries=manifest["outputs"])
        actual = asset(root["inventory"])
    if actual is absent:
        # Approved historical omission permits missing bytes, not contradictory
        # original canonical evidence. Bind the deterministic producer JSON to
        # its retained descriptor without recreating the missing artifact.
        descriptor = root["content_manifest"] if value == FULL else root["inventory"]
        raw = json.dumps(expected, sort_keys=True, separators=(",", ":"),
                         ensure_ascii=True, allow_nan=False).encode()
        if (descriptor["digest"] != "sha256:" + _hash(raw)
                or descriptor["size"] != len(raw)):
            _fail("original canonical inventory descriptor differs")
    elif actual != expected:
        _fail("original canonical inventory differs")


def export(builder, generation, directory, root_stream, *, source_owner, include_archives=False,
           trusted_historical=False):
    """Create verified metadata and stream one root payload under the owner lock.

    The caller transports the returned transfer_id over an independent channel.
    A failed call may leave partial bytes in root_stream, never valid metadata.
    """
    generation = _hex(generation)
    if type(include_archives) is not bool or type(trusted_historical) is not bool:
        _fail("explicit archive inclusion policy required")
    if builder.provenance is None or not builder.provenance.generation_contract:
        _fail("portable generation requires canonical provenance")
    p = builder.provenance
    scope = _scope([p.host_id, p.project_id])
    directory = Path(directory).absolute()
    parent = _directory(directory.parent)
    if directory.exists() or directory.is_symlink() or directory.is_relative_to(p.state.parent):
        _fail("new export directory outside source Project required")
    with builder.locked():
        selected = builder.state / "image-build/generations" / generation
        _directory(selected)
        raw = _read(selected / "manifest.json", MAX_MANIFEST)
        architecture = _json(raw)["inputs"]["architecture"]
        m = _manifest(raw, scope, architecture)
        if m["inputs"].get("compiler_extension") is not None:
            _fail("compiler extension is local-only; transfer format unchanged")
        mixed = "compiler_lineage" in m["inputs"]
        if trusted_historical and mixed:
            _fail("trusted historical migration requires original single scope")
        if trusted_historical:
            from .compiler_extension import compiler_layout
            compiler_layout(m)
        # Original captured digests are checked inline in write_root, not by
        # a second filesystem content pass during this metadata selection.
        selection = read_selection(selected, integrity_policy=DEVELOPMENT)
        if selection.manifest != m:
            _fail("original manifest changed")
        if mixed:
            from .portable_adoption import selection_lineage
            lineage = selection_lineage(builder,selection)
            bundle = p.store.bundle(lineage["local_roots"] + [lineage["provenance_root"]])
            _lineage_graph(m,bundle,scope,p.root / "artifacts")
        else:
            bundle = p.store.bundle([m["build_record"]["record"]])
            report, root, inputs = _graph(m, bundle, scope)
            p.verify_scope(bundle)
        from zog.build_record import canonical
        raw_bundle = canonical(bundle)
        catalog = _catalog(bundle, include_archives)
        if trusted_historical:
            # Include and verify every available artifact, including archives.
            include_archives = True
            catalog = _catalog(bundle, True)
            for row in catalog:
                try:
                    (p.root / "artifacts" / row["digest"][7:]).lstat()
                except FileNotFoundError:
                    row["transfer"] = "omitted-historical"
        omissions = historical_omissions(bundle,catalog) if trusted_historical else []
        pending = Path(tempfile.mkdtemp(prefix=".generation-export-", dir=parent))
        try:
            artifacts = pending / "artifacts"
            artifacts.mkdir()
            for a in catalog:
                if a["transfer"] == "included":
                    name = a["digest"][7:]
                    _copy_asset(p.root / "artifacts" / name, artifacts / name, a)
                elif a["transfer"] == "omitted-historical":
                    # A file appearing during export is not an absent artifact.
                    try:
                        (p.root / "artifacts" / a["digest"][7:]).lstat()
                    except FileNotFoundError:
                        pass
                    else:
                        _fail("historical artifact appeared during export")
            if mixed:
                _lineage_graph(m,bundle,scope,artifacts)
            else:
                _evidence(m, bundle, root, inputs, artifacts, historical_omissions=omissions)
            sync_directory(artifacts)
            descriptor = write_root(selection.root, root_stream, m["outputs"], source_owner=source_owner)
            if _read(selected / "manifest.json", MAX_MANIFEST) != raw:
                _fail("original manifest changed during transfer")
            body = dict(schema=1, kind=FORMAT_VERSION, source_scope=scope,
                        architecture=architecture, generation=generation,
                        original_policy=from_inputs(m["inputs"]),
                        manifest_sha256=_hash(raw), manifest_identity=identity(m),
                        graph_sha256=_hash(raw_bundle), provenance_root=m["build_record"]["record"],
                        root=descriptor, include_archives=include_archives, artifacts=catalog)
            if mixed:
                body.update(schema=2,kind=LINEAGE_FORMAT,lineage_roots=bundle["roots"])
            if trusted_historical:
                body.update(kind=TRUSTED_FORMAT,historical_omissions=omissions)
            transfer = dict(body, transfer_id=identity(body))
            _write(pending / "manifest.json", raw)
            _write(pending / "records.json", raw_bundle)
            write_json(pending / "transfer.json", transfer)
            sync_directory(pending)
            if directory.exists() or directory.is_symlink():
                _fail("export destination appeared")
            os.rename(pending, directory)
            sync_directory(parent)
            return transfer
        finally:
            if pending.exists():
                discard_staging(pending)


def inspect(directory, *, expected_id, expected_source, architecture, trusted_historical=False):
    """Verify metadata and included evidence without reading/executing root TAR."""
    try:
        return _inspect(directory, expected_id=_hex(expected_id),
                        scope=_scope(expected_source), architecture=architecture, trusted_historical=trusted_historical)
    except (KeyError, TypeError, ValueError, OSError) as error:
        raise ImageBuildError("invalid portable generation envelope: " + str(error)) from error


def _inspect(directory, *, expected_id, scope, architecture, trusted_historical=False):
    directory = _directory(directory)
    if {p.name for p in directory.iterdir()} != {"manifest.json", "records.json", "transfer.json", "artifacts"}:
        _fail("unexpected transfer metadata files")
    transfer = _json(_read(directory / "transfer.json", MAX_ENVELOPE))
    body = {k: v for k, v in transfer.items() if k != "transfer_id"}
    mixed = body.get("kind") == LINEAGE_FORMAT
    trusted = body.get("kind") == TRUSTED_FORMAT
    if type(trusted_historical) is not bool or trusted != trusted_historical:
        _fail("explicit trusted historical transfer selection differs")
    if (set(body) != ({"schema", "kind", "source_scope", "architecture", "generation",
                      "original_policy", "manifest_sha256", "manifest_identity",
                      "graph_sha256", "provenance_root", "root", "include_archives", "artifacts"} | ({"lineage_roots"} if mixed else {"historical_omissions"} if trusted else set()))
            or transfer["transfer_id"] != expected_id or identity(body) != expected_id
            or type(body["schema"]) is not int or body["schema"] != (2 if mixed else 1) or body["kind"] != (LINEAGE_FORMAT if mixed else TRUSTED_FORMAT if trusted else FORMAT_VERSION)
            or body["source_scope"] != scope or body["architecture"] != architecture
            or type(body["include_archives"]) is not bool):
        _fail("unauthorized or incompatible transfer envelope")
    raw = _read(directory / "manifest.json", MAX_MANIFEST)
    m = _manifest(raw, scope, architecture)
    if trusted:
        from .compiler_extension import compiler_layout
        compiler_layout(m)
    if (_hash(raw) != body["manifest_sha256"] or identity(m) != body["manifest_identity"]
            or m["generation"] != body["generation"] or from_inputs(m["inputs"]) != body["original_policy"]
            or m["build_record"]["record"] != body["provenance_root"]
            or body["root"]["format"] != ROOT_FORMAT or body["root"]["inventory"] != identity(m["outputs"])):
        _fail("transfer generation binding differs")
    validate_descriptor(m['outputs'], body['root'], expected_id=identity(body['root']))
    from zog.build_record.model import MAX_BUNDLE_BYTES, loads, canonical
    from zog.build_record import verify_artifacts
    raw_bundle = _read(directory / "records.json", MAX_BUNDLE_BYTES)
    bundle = loads(raw_bundle, MAX_BUNDLE_BYTES)
    if _hash(raw_bundle) != body["graph_sha256"] or raw_bundle != canonical(bundle):
        _fail("canonical closure bytes differ")
    if mixed != ("compiler_lineage" in m["inputs"]):
        _fail("transfer lineage format differs")
    if mixed:
        if bundle["roots"] != body["lineage_roots"]:
            _fail("transfer lineage roots differ")
    else:
        report, root, inputs = _graph(m,bundle,scope)
    catalog = transfer_catalog(bundle,body)
    artifacts = _directory(directory / "artifacts")
    included = {a["digest"]: artifacts / a["digest"][7:]
                for a in catalog if a["transfer"] == "included"}
    if {p.name for p in artifacts.iterdir()} != {p.name for p in included.values()}:
        _fail("missing or unexpected provenance artifact files")
    for path in included.values():
        if not stat.S_ISREG(path.lstat().st_mode):
            _fail("provenance artifact is not regular")
    verified = verify_artifacts(bundle, included)
    statuses = {a["digest"]: a["status"] for a in verified["artifact_verification"]}
    if statuses != {a["digest"]: ("verified" if a["transfer"] == "included" else "not-provided")
                    for a in catalog}:
        _fail("required provenance artifact missing or changed")
    if mixed:
        _lineage_graph(m,bundle,scope,artifacts)
    else:
        _evidence(m,bundle,root,inputs,artifacts,historical_omissions=body.get("historical_omissions",()))
    return dict(transfer=transfer, manifest=m, original_manifest=raw, bundle=bundle,
                provenance_report=verified, root_verification="not-checked",
                adoption="not-adopted")


def receive(directory, root_stream, destination, *, expected_id, expected_source,
            architecture, destination_owner, trusted_historical=False):
    """Verify envelope and root into private unpublished staging only."""
    result = inspect(directory, expected_id=expected_id, expected_source=expected_source,
                     architecture=architecture, trusted_historical=trusted_historical)
    descriptor = result["transfer"]["root"]
    receive_root(root_stream, destination, result["manifest"]["outputs"], descriptor,
                 expected_id=identity(descriptor), destination_owner=destination_owner)
    result["root_verification"] = "transfer-verified"
    return result
