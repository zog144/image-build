"""Read-only conservative generation retention contract for reclamation owners.

Call under the Image-build Project lock and coordinate the controller/root
writer fence before deleting anything. This module never deletes a generation.
A retained verified import is pinned until a separately reviewed retirement
contract exists, including when no adopted descendant is active.
"""
import hashlib
import re
from pathlib import Path
from .errors import ImageBuildError
from .metadata import identity
from .portable_generation import _json, _read, MAX_MANIFEST, MAX_ENVELOPE

ID = re.compile("[0-9a-f]{64}")


def _fail(message):
    raise ImageBuildError("generation retention: " + message)


def _generation(value):
    if not isinstance(value, str) or not ID.fullmatch(value):
        _fail("invalid retained generation identity")
    return value


def _present(path):
    return path.exists() or path.is_symlink()


def _directory(path):
    if path.is_symlink() or not path.is_dir() or path.resolve() != path.absolute():
        _fail("missing or redirected store: " + str(path))
    return path


def _read_record(path, limit):
    try:
        return _json(_read(path, limit))
    except (OSError, ValueError, TypeError) as error:
        _fail("unreadable retained record: " + str(path) + ": " + str(error))


def _canonical_bundle(base, roots):
    from zog.build_record import Store
    try:
        records = _directory(base / "build-record" / "records")
        return Store(records).bundle(roots)
    except Exception as error:
        raise ImageBuildError("generation retention: canonical lineage unavailable: " + str(error)) from error


def _verify_descendant(base, manifest, roots, scope, receipts):
    from .portable_generation import _lineage_graph
    try:
        bundle = _canonical_bundle(base, roots)
        directory=_directory(base / "build-record" / "artifacts")
        if manifest["inputs"]["compiler_lineage"].get("schema")==2:
            from .compiler_baseline import verify_manifest_chain
            verify_manifest_chain(manifest,bundle,directory,receipts)
        else:
            _lineage_graph(manifest,bundle,scope,directory,_local_receipts=receipts)
    except Exception as error:
        raise ImageBuildError("generation retention: descendant canonical lineage differs: " + str(error)) from error


def protected_generations(state):
    """Return a conservative set; malformed or unresolved custody fails closed.

    The source compiler root must be retained for the lifetime of its local
    receipt. Local predecessor graphs are immutable canonical evidence, not
    additional physical root copies. Also retain active and unfinished
    pipeline selections. Reclamation owners must union their own live runtime
    and grant/reference protections; absence here is NOT deletion permission.
    """
    base = Path(state).absolute() / "image-build"
    if not _present(base):
        return set()
    _directory(base)
    store = base / "generations"
    if _present(store):
        _directory(store)
    protected = set()
    verified_imports = set()
    approvals = {}
    imports = base / "imports"
    if _present(imports):
        for op in _directory(imports).iterdir():
            if op.name.startswith(".preparing-"):
                # Initial metadata scratch only: no accepted intent may
                # coexist here, but refuse reclamation while unresolved.
                _fail("unresolved import intent preparation")
            gen = _generation(op.name)
            _directory(op)
            intent = _read_record(op / "intent.json", MAX_ENVELOPE)
            if intent.get("generation") != gen or intent.get("kind") != "portable-generation-import-intent-v1":
                _fail("import intent identity differs")
            transfer = _read_record(op / "transfer.json", MAX_ENVELOPE)
            if (transfer.get("generation") != gen
                    or transfer.get("transfer_id") != intent.get("transfer_id")
                    or identity({k:v for k,v in transfer.items() if k!="transfer_id"}) != intent.get("transfer_id")):
                _fail("retained transfer identity differs")
            destination = intent.get("destination", {})
            state_info = base.parent.lstat()
            if (destination.get("state") != str(base.parent)
                    or destination.get("state_inode") != [state_info.st_dev,state_info.st_ino]):
                _fail("import STATE backing differs")
            if _present(op / "retirement.json"):
                _fail("unresolved import retirement")
            verified = op / "verified.json"
            if _present(verified):
                receipt = _read_record(verified, MAX_ENVELOPE)
                if (receipt.get("generation") != gen or receipt.get("intent") != identity(intent)
                        or receipt.get("transfer_id") != intent.get("transfer_id")):
                    _fail("verified import receipt differs")
                candidate, published = op / gen, store / gen
                if _present(candidate) == _present(published):
                    _fail("verified import custody unresolved")
                custody = _directory(published if _present(published) else candidate)
                if _read_record(custody / "import-receipt.json", MAX_ENVELOPE) != receipt:
                    _fail("import custody receipt differs")
                st = custody.lstat()
                root = _directory(custody / "root").lstat()
                if (receipt.get("directory_inode") != [st.st_dev, st.st_ino]
                        or receipt.get("root_inode") != [root.st_dev, root.st_ino]):
                    _fail("import custody inode differs")
                from .portable_import import _receipt
                if receipt != _receipt(intent,custody):
                    _fail("import custody receipt binding differs")
                raw = _read(custody / "manifest.json", MAX_MANIFEST)
                if hashlib.sha256(raw).hexdigest() != intent.get("manifest_sha256"):
                    _fail("import original manifest differs")
                if intent.get("mode")=="filesystem-only":
                    from .compiler_baseline import validate, descriptor_ref, raw_descriptor, NAME
                    _,baseline=validate(transfer,raw,expected_id=intent["transfer_id"],
                                        source_scope=intent["source_scope"],architecture=destination["architecture"])
                    if (_read(op/NAME,MAX_ENVELOPE)!=raw_descriptor(baseline)
                            or descriptor_ref(baseline)["digest"][7:]!=intent["baseline_id"]):
                        _fail("baseline descriptor differs")
                else:
                    from zog.build_record import canonical
                    roots = intent.get("lineage_roots",[intent["provenance_root"]])
                    if intent.get("lineage_roots") != transfer.get("lineage_roots"):
                        _fail("import lineage root set differs")
                    bundle = _canonical_bundle(base, roots)
                    if hashlib.sha256(canonical(bundle)).hexdigest() != intent["graph_sha256"]:
                        _fail("import canonical graph differs")
                protected.add(gen)
                verified_imports.add(gen)
                adoption_path = op / "adoption.json"
                if _present(adoption_path):
                    from .portable_adoption import _receipt_chain
                    try:
                        chain = _receipt_chain(op)
                        adoption = chain[-1]
                    except (ImageBuildError,OSError,ValueError,KeyError,TypeError) as error:
                        raise ImageBuildError('generation retention: adoption receipt binding differs') from error
                    approval = adoption.get("approval", {})
                    subject = approval.get("subject", {})
                    if (adoption.get("kind") != "portable-generation-adoption-receipt-v1"
                            or adoption.get("approval_id") != identity(approval)
                            or adoption.get("status") != "accepted-custody-for-compiler-review"
                            or subject.get("generation") != gen
                            or subject.get("import_receipt") != identity(receipt)
                            or subject.get("transfer_id") != intent["transfer_id"]
                            or subject.get("destination_scope") != destination.get("scope")
                            or subject.get("mode") != intent.get("mode")
                            or subject.get("baseline_id") != intent.get("baseline_id")
                            or subject.get("provenance_root") != intent.get("provenance_root")
                            or subject.get("manifest_sha256") != intent.get("manifest_sha256")
                            or subject.get("backing",{}).get("generation",{}).get("inode") != receipt["directory_inode"]
                            or subject.get("backing",{}).get("root",{}).get("inode") != receipt["root_inode"]):
                        _fail("adoption receipt binding differs")
                    approvals[gen] = chain
            elif _present(store / gen):
                _fail("published import lacks verified checkpoint")
            else:
                # An unverified retained intent has no published generation;
                # without a separate final retirement contract it is not
                # authority to classify the Project as safe for reclamation.
                _fail("unresolved import custody: no verified checkpoint")
    for name in ("active", "toolchain-active"):
        path = base / name
        if _present(path):
            if not path.is_symlink():
                _fail("active pointer is not a symlink")
            target = path.readlink()
            if len(target.parts) != 2 or target.parts[0] != "generations":
                _fail("invalid active generation pointer")
            gen = _generation(target.name)
            _directory(store / gen)
            protected.add(gen)
    pipelines = base / "pipelines"
    if _present(pipelines):
        for folder in _directory(pipelines).iterdir():
            _directory(folder)
            record = _read_record(folder / "pipeline.json", MAX_ENVELOPE)
            if record.get("pipeline_id") != folder.name:
                _fail("pipeline identity differs")
            status = record.get("status")
            if status not in ("prepared","running","pending","complete","released"):
                _fail("unknown pipeline status")
            if status == "released" and record.get("released") is not True:
                _fail("pipeline release lacks terminal marker")
            # release_pipeline marks released=True BEFORE controller cleanup.
            # Until status becomes released, keep the input pinned.
            if status in ("prepared", "running", "pending"):
                selection = Path(record["selection"])
                gen = _generation(selection.name)
                if selection != store / gen:
                    _fail("unfinished pipeline selection outside store")
                _directory(selection)
                protected.add(gen)
    if _present(store):
        for folder in _directory(store).iterdir():
            gen = _generation(folder.name)
            _directory(folder)
            m = _read_record(folder / "manifest.json", MAX_MANIFEST)
            if m.get("generation") != gen or identity(m.get("inputs")) != gen:
                _fail("published generation identity differs")
            if _present(folder / "import-receipt.json") and gen not in verified_imports:
                _fail("import receipt lacks retention journal")
            if "compiler_lineage" in m.get("inputs", {}):
                # A v2 custody-only import's original historical root is on
                # another Host; do not infer a local physical dependency.
                if _present(folder / "import-receipt.json"):
                    if gen not in protected:
                        _fail("import receipt lacks retention journal")
                    continue
                lineage = m["inputs"]["compiler_lineage"]
                origin = _generation(lineage["adopted_generation"])
                if origin not in verified_imports:
                    _fail("descendant has no retained imported ancestor")
                _directory(store / origin)
                chain = approvals.get(origin)
                roots = lineage.get("local_roots")
                if (chain is None or not isinstance(roots,list)
                        or any(not isinstance(k,str) or not re.fullmatch("sha256:[0-9a-f]{64}",k) for k in roots)
                        or len(roots)!=len(set(roots))):
                    _fail("descendant adoption lineage differs")
                from .portable_adoption import _historical_binding
                try:
                    _historical_binding(chain,lineage,roots)
                except ImageBuildError as error:
                    raise ImageBuildError("generation retention: descendant adoption lineage differs") from error
                pointer = m["build_record"]
                retained_roots=roots+[pointer["record"]]
                if lineage["schema"]==1:
                    retained_roots.append(lineage["provenance_root"])
                _verify_descendant(base,m,retained_roots,
                                   [pointer["host_id"],pointer["project_id"]],chain)
    return protected
