"""Destination generation import, publication and recovery (no adoption).

All mutating entry points hold the existing Image-build Project lock. The
operation journal and candidate live apart from ordinary build publication.
Only exact immutable provenance objects are copied to the destination store.
"""
import hashlib
import os
import platform
import stat
import uuid
from pathlib import Path

from .engine import _publish_generation_candidate, read_selection
from .errors import ImageBuildError
from .filesystem import discard_staging, ensure_directory, sync_directory, write_json
from .integrity import DEVELOPMENT
from .metadata import identity
from .portable_generation import (MAX_MANIFEST, MAX_ENVELOPE, _directory, _hex,
                                  _json, _read, _scope, _write, inspect)
from .portable_root import receive_root, _owner
from .provenance import _publish_artifact, reconcile_artifact_alias

RECEIPT = "import-receipt.json"


def _fail(message):
    raise ImageBuildError(message)


def _present(path):
    return path.exists() or path.is_symlink()


def _inode(path):
    st = path.lstat()
    if not stat.S_ISDIR(st.st_mode) or path.resolve() != path.absolute():
        _fail("import directory redirected or invalid: " + str(path))
    return [st.st_dev, st.st_ino]


def _owned(path, owner):
    value = _inode(path)
    st = path.lstat()
    if (st.st_uid, st.st_gid) != owner:
        _fail("import directory owner differs: " + str(path))
    return value


def _read_json(path):
    return _json(_read(path, MAX_ENVELOPE))


def _layout(builder, generation, owner):
    p = builder.provenance
    if p is None or not p.generation_contract:
        _fail("destination canonical provenance required")
    owner = _owner(owner)
    if owner != (os.geteuid(), os.getegid()):
        _fail("destination execution identity differs from selected Project owner")
    state = _directory(builder.state)
    if state != p.state:
        _fail("destination provenance STATE differs")
    state_inode = _owned(state, owner)
    base = state / "image-build"
    imports = base / "imports"
    store = base / "generations"
    for directory in (base, imports, store, p.root, p.root / "artifacts", p.store.directory):
        ensure_directory(directory)
        _owned(directory, owner)
    destination = dict(scope=_scope([p.host_id, p.project_id]), state=str(state),
                       state_inode=state_inode, owner=list(owner),
                       architecture=platform.machine())
    return base, imports, store, imports / _hex(generation), destination


def _preparation_name(intent):
    return ".preparing-" + identity(intent)


def _reconcile_preparation(op, intent, transfer, owner):
    """Under the Project lock, abandon only identifiable metadata scratch.

    A new scratch name binds the exact intent even before its first write.
    Legacy random names require a matching durable intent (or an empty
    recognized scratch directory). No root, provenance or unknown entries
    may be removed. A conflicting or unrelated durable preparation stays
    on HOLD.
    """
    import re
    from .cleanup import validate_cleanup_mounts
    scratch = list(op.parent.glob(".preparing-*"))
    if not scratch:
        return
    validate_cleanup_mounts(op.parent.parent.parent)
    expected = {"intent.json":intent,"transfer.json":transfer}
    for candidate in scratch:
        suffix=candidate.name.removeprefix(".preparing-")
        if not re.fullmatch("[0-9a-f]{32}|[0-9a-f]{64}",suffix):
            _fail("unknown import intent preparation")
        inode=_owned(candidate,owner)
        info=candidate.lstat()
        if stat.S_IMODE(info.st_mode)!=0o700 or info.st_dev!=op.parent.lstat().st_dev:
            _fail("import preparation custody differs")
        entries=list(candidate.iterdir())
        exact=candidate.name==_preparation_name(intent)
        legacy=len(suffix)==32
        if not exact:
            if not legacy:
                continue
            if entries and (not _present(candidate/"intent.json")
                            or _read_json(candidate/"intent.json")!=intent):
                continue
        # Only the publisher's two JSON files or their partial write names.
        stamps={}
        for leaf in entries:
            name=leaf.name.removesuffix(".pending")
            st=leaf.lstat()
            if (name not in expected or not stat.S_ISREG(st.st_mode)
                    or st.st_nlink!=1 or (st.st_uid,st.st_gid)!=owner
                    or st.st_dev!=info.st_dev or st.st_mode&0o022
                    or st.st_size>MAX_ENVELOPE):
                _fail("unexpected import preparation evidence")
            if leaf.name==name:
                if _read_json(leaf)!=expected[name]:
                    _fail("conflicting import preparation evidence")
            else:
                # A pending file can be truncated, but a complete conflicting
                # document is evidence, not disposable publisher scratch.
                try:
                    saved=_read_json(leaf)
                except (ValueError,UnicodeError):
                    saved=None
                if saved is not None and saved!=expected[name]:
                    _fail("conflicting pending import preparation")
            stamps[leaf]=(st.st_dev,st.st_ino,st.st_mode,st.st_size,st.st_mtime_ns,st.st_ctime_ns)
        if _owned(candidate,owner)!=inode or set(candidate.iterdir())!=set(entries):
            _fail("import preparation changed")
        for leaf,stamp in stamps.items():
            st=leaf.lstat()
            if (st.st_dev,st.st_ino,st.st_mode,st.st_size,st.st_mtime_ns,st.st_ctime_ns)!=stamp:
                _fail("import preparation changed")
        for leaf in entries:
            leaf.unlink()
        candidate.rmdir()
        sync_directory(op.parent)


def _operation(op, intent, transfer, owner):
    if _present(op):
        _owned(op, owner)
        if (_read_json(op / "intent.json") != intent
                or _read_json(op / "transfer.json") != transfer):
            _fail("conflicting retained generation import intent")
        sync_directory(op)
        sync_directory(op.parent)
    else:
        # Intent becomes durable before any root or provenance bytes are received.
        # The exact independently selected intent identifies empty scratch.
        temp = op.parent / _preparation_name(intent)
        temp.mkdir(mode=0o700)
        try:
            write_json(temp / "intent.json", intent)
            write_json(temp / "transfer.json", transfer)
            if _present(op):
                _fail("generation import intent appeared")
            os.rename(temp, op)
            sync_directory(op.parent)
        finally:
            if temp.exists():
                discard_staging(temp)


def _capacity(builder, store):
    from .portable_retention import physical_count
    if physical_count(store) >= builder.maximum_generations:
        _fail("generation capacity reached; prune inactive physical generation roots with generation-retention --keep N --apply")


def _no_build_candidate(base, generation):
    if _present(base / "publication" / generation):
        _fail("conflicting ordinary generation publication candidate")


def _receipt(intent, candidate):
    if intent.get("mode") == "filesystem-only":
        return dict(schema=1, kind="portable-generation-import-receipt-v1",
                    mode=intent["mode"], intent=identity(intent), generation=intent["generation"],
                    transfer_id=intent["transfer_id"], source_scope=intent["source_scope"],
                    destination=intent["destination"], original_policy=intent["original_policy"],
                    manifest_sha256=intent["manifest_sha256"], baseline_id=intent["baseline_id"],
                    directory_inode=_inode(candidate), root_inode=_inode(candidate/"root"),
                    root_verification="transfer-verified", adoption="not-adopted")
    return dict(**({"lineage_roots":intent["lineage_roots"]} if "lineage_roots" in intent else {}), schema=1, kind="portable-generation-import-receipt-v1",
                intent=identity(intent), generation=intent["generation"],
                transfer_id=intent["transfer_id"], source_scope=intent["source_scope"],
                destination=intent["destination"], original_policy=intent["original_policy"],
                manifest_sha256=intent["manifest_sha256"],
                provenance_root=intent["provenance_root"], graph_sha256=intent["graph_sha256"],
                artifact_catalog=intent["artifact_catalog"],
                directory_inode=_inode(candidate), root_inode=_inode(candidate / "root"),
                root_verification="transfer-verified", adoption="not-adopted")


def _check_candidate(path, intent, receipt, owner, *, retired=False):
    _owned(path, owner)
    _owned(path / "root", owner)
    if _read_json(path / RECEIPT) != receipt or _receipt(intent, path) != receipt:
        _fail("import receipt or generation inode differs")
    raw = _read(path / "manifest.json", MAX_MANIFEST)
    if hashlib.sha256(raw).hexdigest() != intent["manifest_sha256"]:
        _fail("import original manifest bytes differ")
    # No repeated filesystem hashing after a completed, durable transfer.
    # Metadata selection is not adoption, and assumes trusted Project custody.
    if not retired:
        selected = read_selection(path, integrity_policy=DEVELOPMENT)
        if selected.generation != intent["generation"]:
            _fail("import candidate generation differs")
    expected = {"root", "manifest.json", RECEIPT} | ({"root-retired.json"} if retired else set())
    if {p.name for p in path.iterdir()} != expected:
        _fail("unexpected imported generation files")


def _publish(builder, base, store, op, intent, owner, *, recovery=False):
    generation = intent["generation"]
    candidate, target = op / generation, store / generation
    verified = op / "verified.json"
    if not _present(verified):
        _fail("import has no durable verified checkpoint; retire incomplete staging")
    receipt = _read_json(verified)
    # Re-establish the checkpoint directory barrier before any rename.
    sync_directory(op)
    if recovery:
        _check_retained_evidence(builder, op, intent)
    if _present(op / "retirement.json"):
        _fail("import retirement is incomplete")
    if _present(target):
        if _present(candidate):
            _fail("generation collision with retained import staging")
        _check_candidate(target, intent, receipt, owner)
        sync_directory(target)
        sync_directory(store)
        sync_directory(op)
        return receipt
    _no_build_candidate(base, generation)
    _capacity(builder, store)
    _check_candidate(candidate, intent, receipt, owner)
    _publish_generation_candidate(candidate, target)
    return receipt


def _intent(transfer, destination):
    if transfer["source_scope"] == destination["scope"]:
        _fail("portable import requires a different destination Host/Project scope")
    return dict(**({"lineage_roots":transfer["lineage_roots"]} if "lineage_roots" in transfer else {}), schema=1, kind="portable-generation-import-intent-v1",
                generation=transfer["generation"], transfer_id=transfer["transfer_id"],
                source_scope=transfer["source_scope"], destination=destination,
                original_policy=transfer["original_policy"],
                manifest_sha256=transfer["manifest_sha256"],
                graph_sha256=transfer["graph_sha256"],
                provenance_root=transfer["provenance_root"],
                artifact_catalog=identity(transfer["artifacts"]))


def _check_retained_evidence(builder, op, intent):
    """Reopen retained canonical closure and included evidence on explicit recovery."""
    if intent.get("mode") == "filesystem-only":
        from .compiler_baseline import check_retained
        candidate = op/intent["generation"]
        if not _present(candidate):
            candidate = builder.state/"image-build/generations"/intent["generation"]
        check_retained(builder,op,intent,candidate=candidate)
        return
    from zog.build_record import canonical, verify_artifacts
    from .portable_generation import transfer_catalog
    transfer = _read_json(op / "transfer.json")
    body = {k: v for k, v in transfer.items() if k != "transfer_id"}
    if (transfer["transfer_id"] != intent["transfer_id"] or identity(body) != intent["transfer_id"]
            or identity(transfer["artifacts"]) != intent["artifact_catalog"]):
        _fail("retained transfer envelope differs")
    p = builder.provenance
    if intent.get("lineage_roots") != transfer.get("lineage_roots"):
        _fail("retained lineage roots differ")
    bundle = p.store.bundle(intent.get("lineage_roots",[intent["provenance_root"]]))
    if hashlib.sha256(canonical(bundle)).hexdigest() != intent["graph_sha256"]:
        _fail("retained canonical graph differs")
    catalog = transfer_catalog(bundle,transfer)
    paths = {a["digest"]: p.root / "artifacts" / a["digest"][7:]
             for a in catalog if a["transfer"] == "included"}
    for asset in catalog:
        if asset["transfer"] == "omitted-historical":
            path = p.root / "artifacts" / asset["digest"][7:]
            if _present(path):
                paths[asset["digest"]] = path
    for path in paths.values():
        st = path.lstat()
        if st.st_nlink != 1:
            st = reconcile_artifact_alias(path)
        if (not stat.S_ISREG(st.st_mode) or st.st_nlink != 1
                or st.st_uid != os.geteuid() or st.st_mode & 0o022):
            _fail("retained import artifact custody differs")
    report = verify_artifacts(bundle, paths)
    if {a["digest"]: a["status"] for a in report["artifact_verification"]} != {
            a["digest"]: ("verified" if a["digest"] in paths else "not-provided")
            for a in catalog}:
        _fail("retained import evidence missing or changed")


def _retain_evidence(builder, directory, result):
    p = builder.provenance
    artifacts = _directory(Path(directory) / "artifacts")
    for asset in result["transfer"]["artifacts"]:
        if asset["transfer"] != "included":
            continue
        name = asset["digest"][7:]
        target = p.root / "artifacts" / name
        # Existing immutable objects may be reused only if the existing
        # publication primitive verifies bytes. Reject aliases/special files.
        if _present(target):
            info = target.lstat()
            if info.st_nlink != 1:
                info = reconcile_artifact_alias(target)
            if (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1
                    or info.st_uid != os.geteuid() or info.st_mode & 0o022):
                _fail("existing retained import artifact custody differs")
        captured = _publish_artifact(p.root, source=artifacts / name,
                                     expected=asset["digest"])
        if asset["size"] is not None and captured["size"] != asset["size"]:
            _fail("import evidence size differs")
    for key, record in result["bundle"]["records"].items():
        if p.store.put(record) != key:
            _fail("import canonical record identity differs")
    reopened = p.store.bundle(result["bundle"]["roots"])
    if reopened != result["bundle"]:
        _fail("retained import canonical closure differs")


def import_generation(builder, directory, root_stream, *, expected_id,
                      expected_source, destination_owner, trusted_historical=False):
    """Receive and publish an inactive generation; never select or grant it.

    If a verified checkpoint already exists, reconcile it without consuming
    root_stream. An incomplete root must be explicitly retired before retry.
    """
    owner = _owner(destination_owner)
    with builder.locked():
        result = inspect(directory, expected_id=expected_id, expected_source=expected_source,
                         architecture=platform.machine(), trusted_historical=trusted_historical)
        transfer = result["transfer"]
        generation = transfer["generation"]
        base, imports, store, op, destination = _layout(builder, generation, owner)
        intent = _intent(transfer, destination)
        _reconcile_preparation(op,intent,transfer,owner)
        target = store / generation
        if _present(target) and not _present(op):
            _fail("generation already exists without this import intent")
        if _present(op):
            _owned(op, owner)
            if (_read_json(op / "intent.json") != intent
                    or _read_json(op / "transfer.json") != transfer):
                _fail("conflicting retained generation import intent")
            if _present(op / "verified.json"):
                return _publish(builder, base, store, op, intent, owner, recovery=True)
        if _present(target):
            _fail("generation already exists without verified import checkpoint")
        _no_build_candidate(base, generation)
        _capacity(builder, store)
        _operation(op, intent, transfer, owner)
        candidate = op / generation
        if _present(candidate) or _present(op / "retirement.json"):
            _fail("incomplete generation import; retire staging before retry")
        candidate.mkdir(mode=0o700)
        sync_directory(op)
        descriptor = transfer["root"]
        receive_root(root_stream, candidate / "root", result["manifest"]["outputs"], descriptor,
                     expected_id=identity(descriptor), destination_owner=owner)
        _write(candidate / "manifest.json", result["original_manifest"])
        _retain_evidence(builder, directory, result)
        receipt = _receipt(intent, candidate)
        write_json(candidate / RECEIPT, receipt)
        _check_candidate(candidate, intent, receipt, owner)
        sync_directory(candidate)
        sync_directory(op)
        # Checkpoint is written only after root, manifest and provenance are durable.
        write_json(op / "verified.json", receipt)
        return _publish(builder, base, store, op, intent, owner)


def _existing(builder, generation, expected_id, owner):
    base, imports, store, op, destination = _layout(builder, generation, owner)
    _owned(op, owner)
    intent = _read_json(op / "intent.json")
    if (intent.get("kind") != "portable-generation-import-intent-v1"
            or intent.get("schema") != 1 or intent.get("generation") != generation
            or intent.get("transfer_id") != _hex(expected_id)
            or intent.get("destination") != destination):
        _fail("import recovery identity or destination backing differs")
    return base, store, op, intent


def recover_import(builder, generation, *, expected_id, destination_owner):
    """Replay publication/barriers only for the exact verified import."""
    owner = _owner(destination_owner)
    with builder.locked():
        base, store, op, intent = _existing(builder, generation, expected_id, owner)
        if intent.get("mode")=="filesystem-only" and not _present(op/"verified.json"):
            from .compiler_baseline import complete_candidate
            return complete_candidate(builder,base,store,op,intent,owner)
        return _publish(builder, base, store, op, intent, owner, recovery=True)


def retire_import(builder, generation, *, expected_id, destination_owner):
    """Retire only the exact unverified private staging tree; retain journal.

    Interrupted retirement can be retried. Immutable orphan provenance
    objects are deliberately not deleted: they may be shared with other graphs.
    """
    owner = _owner(destination_owner)
    with builder.locked():
        base, store, op, intent = _existing(builder, generation, expected_id, owner)
        if intent.get("mode")=="filesystem-only":
            _fail("filesystem baseline custody must be recovered, not retired")
        if _present(store / generation) or _present(op / "verified.json"):
            _fail("published or verified import cannot be retired as incomplete")
        candidate = op / generation
        marker = op / "retirement.json"
        if _present(marker):
            plan = _read_json(marker)
            if (set(plan) != {"intent", "inode", "retirement"}
                    or plan["intent"] != identity(intent)
                    or not isinstance(plan["retirement"], str)
                    or len(plan["retirement"]) != 32
                    or any(c not in "0123456789abcdef" for c in plan["retirement"])):
                _fail("import retirement intent differs")
        elif not _present(candidate):
            return {"status": "no-incomplete-staging", "generation": generation}
        else:
            plan = dict(intent=identity(intent), inode=_owned(candidate, owner),
                        retirement=uuid.uuid4().hex)
            write_json(marker, plan)
        retired = op / ("retired-" + plan["retirement"])
        if _present(candidate):
            if _present(retired) or _owned(candidate, owner) != plan["inode"]:
                _fail("import retirement staging identity differs")
            os.rename(candidate, retired)
        sync_directory(op)
        if _present(retired):
            if _owned(retired, owner) != plan["inode"]:
                _fail("retired import staging identity differs")
            discard_staging(retired)
        history = op / ("retirement-" + plan["retirement"] + ".json")
        if _present(history) and _read_json(history) != plan:
            _fail("import retirement history differs")
        write_json(history, plan)
        marker.unlink()
        sync_directory(op)
        return {"status": "retired", "generation": generation, "retirement": plan["retirement"]}
