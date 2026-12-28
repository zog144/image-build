"""Explicit destination adoption receipt and isolated lineage verification.

This is a review candidate, not the ordinary compiler-selection path. No
controller grant, execution, activation or modification of ordinary provenance
scope is performed. The independently approved selection ID must be supplied
by the destination authority, not recovered from incoming transfer metadata.
"""
import hashlib
import json
import os
import re
import stat
import tempfile
from pathlib import Path

from .artifact_roles import artifact_occurrences, verification_requirements
from .errors import ImageBuildError
from .filesystem import sync_directory, write_json
from .integrity import DEVELOPMENT, FULL
from .metadata import identity
from .portable_generation import _hex, _json, _read, _graph, _manifest, MAX_MANIFEST
from .portable_import import (_existing, _check_candidate, _check_retained_evidence,
                              _read_json, _present, _inode)
from .portable_root import _owner

PURPOSE = "ordinary-compiler-input"


def _fail(message):
    raise ImageBuildError(message)


def _backing(path):
    """Read kernel mount ID and backing, including boot identity."""
    path = Path(path)
    if path.resolve() != path.absolute():
        _fail("adoption backing path redirected")
    fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        info = os.fstat(fd)
        fields = dict(line.split(":", 1) for line in
                      Path("/proc/self/fdinfo", str(fd)).read_text().splitlines() if ":" in line)
        mid = int(fields["mnt_id"])
        row = next((line.split() for line in Path("/proc/self/mountinfo").read_text().splitlines()
                    if line.split()[0] == str(mid)), None)
        if row is None:
            _fail("selected backing mount missing")
        sep = row.index("-")
        if _inode(path) != [info.st_dev, info.st_ino]:
            _fail("selected backing replaced")
        return dict(path=str(path), inode=[info.st_dev, info.st_ino], mount_id=mid,
                    major_minor=row[2], root=row[3], source=row[sep+2], fstype=row[sep+1],
                    boot_id=Path("/proc/sys/kernel/random/boot_id").read_text().strip())
    finally:
        os.close(fd)


def _mode_access(path, peer, mask):
    st = path.lstat()
    if stat.S_ISLNK(st.st_mode):
        _fail("adoption access path redirected")
    bits = (st.st_mode >> (6 if st.st_uid == peer[0] else 3 if st.st_gid == peer[1] else 0)) & 7
    if bits & mask != mask:
        _fail("selected controller peer lacks mode-bit access: " + str(path))


def _installation(value, scope):
    """Bind owner-supplied installed identity readback bytes, not a grant.

    The external installation verifier/authority must establish the truth of
    this readback. This module only checks its selected identity and exact bytes.
    """
    if (not isinstance(value, dict) or set(value) != {"identity", "evidence_path", "evidence_sha256"}
            or not isinstance(value["identity"], str) or not value["identity"]):
        _fail("explicit destination installation evidence required")
    path = Path(value["evidence_path"])
    if not path.is_absolute() or path.resolve() != path:
        _fail("installation evidence path must be canonical")
    raw = _read(path, 1024 * 1024)
    if hashlib.sha256(raw).hexdigest() != _hex(value["evidence_sha256"]):
        _fail("destination installation evidence changed")
    observed = _json(raw)
    if observed.get("host_id") != scope[0] or observed.get("installation_id") != value["identity"]:
        _fail("destination installation evidence identity differs")
    return value


def _omissions(bundle, transfer):
    from .portable_generation import TRUSTED_FORMAT, transfer_catalog
    if transfer["kind"] == TRUSTED_FORMAT:
        transfer_catalog(bundle,transfer)
        return [dict(record=r["record"],occurrence=r["occurrence"],digest=r["digest"])
                for r in transfer["historical_omissions"]]
    omitted = {a["digest"] for a in transfer["artifacts"]
               if a["transfer"] == "omitted-unavailable"}
    required, archives, _ = verification_requirements(bundle, development=True)
    if omitted & required or not omitted <= archives:
        _fail("adoption omission overlaps mandatory evidence")
    return sorted([dict(record=key, occurrence=index, digest=a["digest"])
                   for key, index, a, archive_only in artifact_occurrences(bundle, development=True)
                   if archive_only and a["digest"] in omitted],
                  key=lambda row: (row["record"], row["occurrence"]))


def _subject(builder, generation, *, expected_transfer_id, destination_owner,
             controller_peer, installation, recheck_evidence, verify_baseline_content=True):
    owner, peer = _owner(destination_owner), _owner(controller_peer)
    base, store, op, intent = _existing(builder, _hex(generation), expected_transfer_id, owner)
    target = store / generation
    if _present(op / generation) or _present(op / "retirement.json"):
        _fail("adoption requires completed publication")
    receipt = _read_json(op / "verified.json")
    from .portable_retention import retired_import
    retired = retired_import(target, receipt)
    if retired:
        # Only already-approved original custody may be retired. Its actual
        # inode anchor remains, but it is never a selectable compiler root.
        _receipt_chain(op)
        if any((target / "root").iterdir()):
            _fail("import root retirement incomplete; finish retirement")
    _check_candidate(target, intent, receipt, owner, retired=retired)
    if recheck_evidence and intent.get("mode")!="filesystem-only":
        _check_retained_evidence(builder, op, intent)
    transfer = _read_json(op / "transfer.json")
    baseline_mode = intent.get("mode") == "filesystem-only"
    if "lineage_roots" in transfer:
        _fail("mixed-lineage import is custody-only pending independent multi-origin adoption review")
    body = {k: v for k, v in transfer.items() if k != "transfer_id"}
    if transfer["transfer_id"] != expected_transfer_id or identity(body) != expected_transfer_id:
        _fail("adoption transfer identity differs")
    raw = _read(target / "manifest.json", MAX_MANIFEST)
    if baseline_mode:
        from .compiler_baseline import check_retained
        baseline, manifest = check_retained(builder,op,intent,content=recheck_evidence and verify_baseline_content and not retired)
    else:
        manifest = _manifest(raw, intent["source_scope"], intent["destination"]["architecture"])
    if (manifest["kind"] not in {"image", "toolchain"}
            or (manifest["kind"] == "toolchain"
                and (manifest.get("stage") != 2 or manifest.get("self_hosted") is not True))):
        _fail("adoption requires ordinary image or promoted stage-2 toolchain")
    if builder.integrity_policy != DEVELOPMENT:
        _fail("initial adoption requires explicit development consumption policy")
    p = builder.provenance
    if not baseline_mode:
        bundle = p.store.bundle([intent["provenance_root"]])
        from zog.build_record import canonical
        if hashlib.sha256(canonical(bundle)).hexdigest() != intent["graph_sha256"]:
            _fail("adoption canonical graph differs")
        _graph(manifest, bundle, intent["source_scope"])
    project, state = p.state.parent, p.state
    if state.name != "state":
        _fail("adoption requires canonical Project/state layout")
    backing = dict(project=_backing(project), state=_backing(state),
                   generation=_backing(target), root=_backing(target / "root"))
    if any(backing[k]["mount_id"] != backing["state"]["mount_id"] for k in ("generation", "root")):
        _fail("imported generation is outside selected STATE mount")
    # Mode bits only; do not infer ACL grants or change access automatically.
    for line in Path("/proc/self/mountinfo").read_text().splitlines():
        point = Path(re.sub(r"\\([0-7]{3})", lambda m: chr(int(m[1], 8)), line.split()[4]))
        if point == target or target in point.parents:
            _fail("mount within imported generation")
    for path in target.parents:
        _mode_access(path, peer, 1)
    _mode_access(target, peer, 5)
    _mode_access(target / "root", peer, 5)
    _mode_access(target / "manifest.json", peer, 4)
    for row in (() if retired else manifest["outputs"]):
        if row["kind"] != "symlink":
            _mode_access(target / "root" / row["path"], peer, 5 if row["kind"] == "directory" else 4)
    common = dict(schema=1, kind="portable-generation-adoption-subject-v1", purpose=PURPOSE,
                  consumption_policy=DEVELOPMENT, generation=generation,
                  import_receipt=identity(receipt), transfer_id=expected_transfer_id,
                  manifest_sha256=intent["manifest_sha256"], source_scope=intent["source_scope"],
                  destination_scope=intent["destination"]["scope"], destination_owner=list(owner),
                  controller_peer=list(peer), installation=_installation(installation, intent["destination"]["scope"]),
                  backing=backing)
    if baseline_mode:
        return dict(common, mode="filesystem-only", baseline_id=intent["baseline_id"], baseline=baseline)
    return dict(common, graph_sha256=intent["graph_sha256"],
                provenance_root=intent["provenance_root"], record_ids=sorted(bundle["records"]),
                omissions=_omissions(bundle, transfer), **({"trusted_historical":True,
                    "historical_omissions":transfer["historical_omissions"]}
                    if "historical_omissions" in transfer else {}))


def inspect_adoption(builder, generation, *, expected_transfer_id, destination_owner,
                     controller_peer, installation):
    """Propose exact observed selection; does not approve it."""
    with builder.locked():
        return _subject(builder, generation, expected_transfer_id=expected_transfer_id,
                        destination_owner=destination_owner, controller_peer=controller_peer,
                        installation=installation, recheck_evidence=True, verify_baseline_content=False)


REAPPROVAL = "portable-generation-adoption-reapproval-v1"


def _approval(value, expected_id):
    keys = {"schema", "kind", "subject", "authority"}
    kind = value.get("kind") if isinstance(value,dict) else None
    if kind == REAPPROVAL:
        keys |= {"predecessor_approval_id","predecessor_receipt"}
    if (not isinstance(value, dict) or set(value) != keys
            or type(value["schema"]) is not int or value["schema"] != 1
            or kind not in ("portable-generation-adoption-approval-v1",REAPPROVAL)
            or not isinstance(value["authority"], str) or not value["authority"].strip()
            or not isinstance(value["subject"],dict)
            or identity(value) != _hex(expected_id)):
        _fail("independently authorized adoption approval differs")
    if kind == REAPPROVAL:
        _hex(value["predecessor_approval_id"])
        _hex(value["predecessor_receipt"])
    return value["subject"]


def _receipt_value(approval, aid):
    return dict(schema=1, kind="portable-generation-adoption-receipt-v1",
                approval=approval, approval_id=aid, purpose=PURPOSE,
                status="accepted-custody-for-compiler-review")


def _read_adoption(path):
    receipt = _read_json(path)
    if (not isinstance(receipt,dict) or set(receipt) != {"schema","kind","approval","approval_id","purpose","status"}
            or receipt != _receipt_value(receipt["approval"],receipt["approval_id"])):
        _fail("destination adoption receipt differs")
    _approval(receipt["approval"],receipt["approval_id"])
    return receipt


def _same_custody(previous, current):
    """Only installation evidence and boot/mount IDs may be freshly approved.

    Original transfer, physical inode/device, owner/peer, path, scope, graph,
    and omission occurrences may not change. No relocation or new custody.
    """
    def stable(subject):
        return dict({k:v for k,v in subject.items() if k not in ("installation","backing")},
                    backing={k:{a:b for a,b in v.items() if a not in ("boot_id","mount_id")}
                             for k,v in subject["backing"].items()})
    if previous == current:
        _fail("reapproval requires a changed current observation")
    if stable(previous) != stable(current):
        _fail("reapproval cannot change imported custody or selected owner/peer")


def _receipt_chain(op):
    """Read immutable predecessor-linked history; never select from incoming data."""
    op = Path(op)
    if op.resolve() != op.absolute() or op.is_symlink():
        _fail("adoption journal redirected")
    first = _read_adoption(op/"adoption.json")
    if first["approval"]["kind"] != "portable-generation-adoption-approval-v1":
        _fail("invalid initial adoption receipt")
    chain = [first]
    folder = op/"reapprovals"
    if not _present(folder):
        return chain
    if not folder.is_dir() or folder.is_symlink() or folder.resolve()!=folder.absolute():
        _fail("reapproval history redirected")
    entries = {p.name:p for p in folder.iterdir()}
    while entries:
        predecessor = chain[-1]
        name = predecessor["approval_id"]+".json"
        if name not in entries or len(chain)>=64:
            _fail("unresolved or forked reapproval history")
        receipt = _read_adoption(entries.pop(name))
        approval = receipt["approval"]
        if (approval["kind"]!=REAPPROVAL
                or approval["predecessor_approval_id"]!=predecessor["approval_id"]
                or approval["predecessor_receipt"]!=identity(predecessor)
                or receipt["approval_id"] in {r["approval_id"] for r in chain}):
            _fail("reapproval predecessor differs")
        _same_custody(predecessor["approval"]["subject"],approval["subject"])
        chain.append(receipt)
    return chain


def _reobserve(builder, generation, approval, expected_id, *, recheck_evidence):
    subject = _approval(approval, expected_id)
    observed = _subject(builder, generation, expected_transfer_id=subject["transfer_id"],
                        destination_owner=subject["destination_owner"],
                        controller_peer=subject["controller_peer"], installation=subject["installation"],
                        recheck_evidence=recheck_evidence)
    if subject != observed:
        _fail("approved destination adoption binding changed")
    return subject


def adopt(builder, generation, *, approval, expected_approval_id):
    """Persist distinct independently approved adoption evidence, never activate.

    Ordinary selection remains fenced pending lineage/pipeline integration.
    Approval identity is trusted caller input, not authority minted by this API.
    """
    with builder.locked():
        subject = _approval(approval,expected_approval_id)
        if builder.adoption_authority is not None:
            builder.adoption_authority.recheck(phase="pending",approval=approval,approval_id=expected_approval_id)
        if approval["kind"] != "portable-generation-adoption-approval-v1":
            _fail("use explicit reapproval operation")
        if _present(builder.state / "image-build/generations" / _hex(generation) / "root-retired.json"):
            _fail("retired original root cannot be adopted again")
        subject = _reobserve(builder, generation, approval, expected_approval_id, recheck_evidence=True)
        path = builder.state / "image-build/imports" / generation / "adoption.json"
        receipt = _receipt_value(approval,expected_approval_id)
        if _present(path):
            if _receipt_chain(path.parent)[-1] != receipt:
                _fail("conflicting destination adoption receipt")
        else:
            write_json(path, receipt)
        sync_directory(path.parent)
        return receipt


def _reapproval_idle(builder,generation):
    """Permit only settled local work; controller/runtime fence is external.

    Successful generations and their exact completed producing attempts are
    historical evidence, not unresolved execution. Verify them without
    treating the old approval as current permission.
    """
    base = builder.state/"image-build"
    from .cleanup import validate_cleanup_mounts
    from .portable_retention import protected_generations
    from .engine import read_selection
    validate_cleanup_mounts(builder.state)
    protected_generations(builder.state)
    completed = set()
    for name in ("pipelines","attempts","generations","publication"):
        area = base/name
        if not _present(area):
            continue
        if area.is_symlink() or not area.is_dir() or area.resolve()!=area.absolute():
            _fail("reapproval state redirected")
        for folder in area.iterdir():
            if folder.is_symlink() or not folder.is_dir() or folder.resolve()!=folder.absolute():
                _fail("reapproval state unresolved")
            if name=="publication":
                _fail("reapproval requires no pending publication")
            if name=="generations":
                # protected_generations already validates historical ancestry.
                continue
            if name=="pipelines":
                record = _read_json(folder/"pipeline.json")
                if record.get("pipeline_id")!=folder.name:
                    _fail("reapproval pipeline identity differs")
                if record.get("status")=="released" and record.get("released") is True:
                    continue
                lineage = record.get("compiler_lineage") or {}
                if (record.get("status")!="complete" or record.get("released")
                        or lineage.get("adopted_generation")!=generation):
                    _fail("reapproval requires terminal released pipelines or exact completed adopted pipelines")
                target = base/"generations"/_hex(record["generation"])
                from .portable_retention import root_retired
                from .engine import ImageSelection
                output = (ImageSelection(target.name,target/"root",_json(_read(target/"manifest.json",MAX_MANIFEST)),True)
                          if root_retired(target) else read_selection(target,integrity_policy=DEVELOPMENT))
                builder._verify_adopted_pipeline_output(record,output,terminal=True)
                if set(record["attempts"])!={"image"}:
                    _fail("reapproval completed pipeline attempt differs")
                attempt=record["attempts"]["image"]
                if attempt in completed:
                    _fail("reapproval completed attempt is ambiguous")
                if record.get("shared_open_plan") is not None and _present(base/"attempts"/attempt):
                    release=_read_json(base/"attempts"/attempt/"shared-compilation/release.json")
                    request=release.get("request",{})
                    response=release.get("receipt",{})
                    if (request.get("operation")!="release" or request.get("reason")!="complete"
                            or request.get("root_id")!=record["shared_open_plan"]["root_id"]
                            or release.get("request_id")!=identity(request)
                            or response.get("root_id")!=request["root_id"]
                            or response.get("request_id")!=release["request_id"]
                            or response.get("state")!="released"):
                        _fail("reapproval completed shared release differs")
                completed.add(attempt)
            else:
                status = _read_json(folder/"status.json")
                if status.get("status")=="released":
                    continue
                if status.get("status")!="complete" or folder.name not in completed:
                    _fail("reapproval requires terminal released attempts or exact completed adopted attempts")


def reapprove(builder, generation, *, approval, expected_approval_id):
    """Append explicit fresh permission for unchanged custody and settled work.

    Caller is independently authorized and must provide current installation
    evidence, a reconciled controller/runtime fence and protected expected ID.
    No grant, selector publication, or external authority is created here.
    """
    with builder.locked():
        subject = _approval(approval,expected_approval_id)
        if builder.adoption_authority is not None:
            builder.adoption_authority.recheck(phase="pending",approval=approval,approval_id=expected_approval_id)
        if approval["kind"]!=REAPPROVAL:
            _fail("explicit reapproval document required")
        op = builder.state/"image-build/imports"/_hex(generation)
        chain = _receipt_chain(op)
        receipt = _receipt_value(approval,expected_approval_id)
        if chain[-1]==receipt:
            _reobserve(builder,generation,approval,expected_approval_id,recheck_evidence=True)
            sync_directory(op/"reapprovals")
            sync_directory(op)
            return receipt
        if len(chain)>=64:
            _fail("reapproval history limit reached")
        predecessor = chain[-1]
        if (approval["predecessor_approval_id"]!=predecessor["approval_id"]
                or approval["predecessor_receipt"]!=identity(predecessor)):
            _fail("reapproval predecessor is not current")
        _reapproval_idle(builder,generation)
        observed = _reobserve(builder,generation,approval,expected_approval_id,recheck_evidence=True)
        _same_custody(predecessor["approval"]["subject"],observed)
        folder = op/"reapprovals"
        if not _present(folder):
            folder.mkdir(mode=0o700)
            sync_directory(op)
        path = folder/(predecessor["approval_id"]+".json")
        if _present(path):
            _fail("conflicting reapproval history")
        # Stage outside the authoritative chain. A crash before the link
        # leaves only a non-authoritative scratch file; after the link the
        # exact retry reconciles directory durability. Never overwrite.
        fd,temporary=tempfile.mkstemp(prefix=".reapproval-prepared-",dir=op)
        try:
            with os.fdopen(fd,"w") as stream:
                json.dump(receipt,stream,sort_keys=True,indent=2)
                stream.write("\n")
                stream.flush()
                os.fsync(stream.fileno())
            os.link(temporary,path)
            sync_directory(folder)
        finally:
            os.unlink(temporary)
            sync_directory(op)
        return receipt


def _accepted(builder, generation, expected_approval_id, *, chain=None):
    op = builder.state / "image-build/imports" / _hex(generation)
    receipt = (chain if chain is not None else _receipt_chain(op))[-1]
    if receipt["approval_id"] != expected_approval_id:
        _fail("destination adoption receipt differs or approval superseded")
    # The Project lock and independent controller/runtime writer fence
    # preserve the immutable original root and graph for this operation.
    # Never retain this observation across lock release or accept a changed
    # tip, boot, backing, installation summary or protected selector.
    cache=getattr(builder,"_operation_adoption",None)
    key=(generation,expected_approval_id)
    observed=cache.get(key) if cache is not None else None
    if observed is not None:
        previous,subject=observed
        if (previous!=receipt
                or any(_backing(Path(row["path"]))!=row for row in subject["backing"].values())
                or _installation(subject["installation"],subject["destination_scope"])!=subject["installation"]):
            _fail("destination adoption binding changed within operation")
    else:
        subject = _reobserve(builder, generation, receipt["approval"], expected_approval_id,
                             recheck_evidence=False)
    if builder.adoption_authority is not None:
        builder.adoption_authority.check_admission(receipt,subject)
    if cache is not None:
        cache[key]=(receipt,subject)
    return receipt, subject


def verify_lineage(builder, local_roots, *, adopted_generation, expected_approval_id):
    """Review-only combined graph verifier; ordinary verification stays strict.

    Local roots must be actual local attempt/generation records. Explicitly
    admitted original root is separately traversed. Conservatively require
    availability of every archive occurrence reached by a new local root,
    even where its digest/record is also in historical ancestry.
    """
    with builder.locked():
        return _verify_lineage_locked(builder, local_roots, adopted_generation=adopted_generation,
                                      expected_approval_id=expected_approval_id)


def _verify_lineage_locked(builder, local_roots, *, adopted_generation, expected_approval_id, _observation=None, _current_assembly=None):
    """Internal entry: caller owns Project lock (or read-only inspection)."""
    receipt, subject = (_accepted(builder, adopted_generation, expected_approval_id)
                        if _observation is None else _observation)
    p = builder.provenance
    if subject.get("mode") == "filesystem-only":
        from .compiler_baseline import material_from_subject
        material_from_subject(subject)
        if not isinstance(local_roots,list) or len(set(local_roots)) != len(local_roots):
            _fail("explicit local lineage roots required")
        if local_roots:
            bundle = p._verify(local_roots,integrity_policy=DEVELOPMENT)
            p.verify_scope(bundle)
            for key in local_roots:
                row = bundle["records"][key]
                if row["kind"] == "attempt-start":
                    owner = _json(row["data"]["attempt_id"])
                    length = 4
                elif row["kind"] == "development-generation":
                    owner = _json(row["data"]["generation_id"])
                    length = 3
                else:
                    _fail("local lineage root must be local attempt or development generation")
                if len(owner) != length or owner[:2] != [p.host_id,p.project_id]:
                    _fail("local lineage root scope differs")
        else:
            bundle = {"schema_version":1,"roots":[],"records":{}}
        return dict(bundle=bundle, report=None, archive_availability=[],
                    baseline=subject["baseline"],local_verification="verified" if local_roots else "not-applicable",
                    adoption_receipt=identity(receipt),lineage_roots=local_roots)
    original_root = subject["provenance_root"]
    original = p.store.bundle([original_root])
    if sorted(original["records"]) != subject["record_ids"]:
        _fail("adopted historical record set differs")
    if not isinstance(local_roots, list) or len(set(local_roots)) != len(local_roots):
        _fail("explicit local lineage roots required")
    local = p.store.bundle(local_roots) if local_roots else {"records": {}}
    # No foreign retry or ordinary graph exception: the initial lineage
    # design supports the imported compiler as a separate historical root.
    roots = local_roots + [original_root]
    combined = p.store.bundle(roots)
    local_ids=set(local["records"])
    if local_roots:
        # Only an explicit compiler-extension assembly may reference exact
        # predecessor package bindings. All independently reachable new
        # package edges keep the ordinary local scope/archive requirements.
        from .compiler_extension import local_records
        execution=local_records(combined["records"],local_roots,p.root/"artifacts",set(local_roots)|{original_root},current_assembly=_current_assembly)
        local_ids=set(execution)
        p.verify_scope({"records":execution})
        for key in local_roots:
            row = local["records"][key]
            if row["kind"] == "attempt-start":
                owner = _json(row["data"]["attempt_id"])
            elif row["kind"] in {"generation", "development-generation"}:
                owner = _json(row["data"]["generation_id"])
            else:
                _fail("local lineage root must be local attempt or generation")
            length = 4 if row["kind"] == "attempt-start" else 3
            if (not isinstance(owner,list) or len(owner)!=length or owner[:2] != [p.host_id, p.project_id]):
                _fail("local lineage root scope differs")
    if set(combined["records"]) != set(local["records"]) | set(subject["record_ids"]):
        _fail("lineage contains unadmitted records")
    required, archives, sizes = verification_requirements(combined, development=True)
    allowed = {(r["record"], r["occurrence"], r["digest"]) for r in subject["omissions"]}
    trusted = subject.get("trusted_historical") is True
    historically_omitted = {r["digest"] for r in subject.get("historical_omissions",())}
    missing_allowed = set(required | archives) if trusted else set(archives)
    for key, index, asset, archive_only in artifact_occurrences(combined, development=True):
        if ((not archive_only and not trusted) or key in local_ids
                or (key, index, asset["digest"]) not in allowed):
            missing_allowed.discard(asset["digest"])
    paths = {}
    availability = []
    for digest in sorted(required | archives):
        path = p.root / "artifacts" / digest[7:]
        if not _present(path):
            if digest not in missing_allowed:
                _fail("required or locally referenced lineage artifact unavailable: " + digest)
            availability.append(dict(digest=digest, status="omitted-unavailable"))
            continue
        st = path.lstat()
        if st.st_nlink != 1 and getattr(builder,"_project_lock_held",False):
            from .provenance import reconcile_artifact_alias
            st = reconcile_artifact_alias(path)
        if (not stat.S_ISREG(st.st_mode) or st.st_nlink != 1
                or st.st_uid != os.geteuid() or st.st_mode & 0o022
                or (digest in sizes and st.st_size != sizes[digest])):
            _fail("lineage artifact custody differs: " + digest)
        if digest in required or digest in historically_omitted:
            paths[digest] = path
        else:
            availability.append(dict(digest=digest, status="available-not-content-verified"))
    report = p.library.verify_artifacts(combined, paths)
    statuses = {a["digest"]: a["status"] for a in report["artifact_verification"]}
    if statuses != {d: ("verified" if d in paths else "not-provided") for d in required | archives}:
        _fail("lineage mandatory artifact content differs")
    return dict(bundle=combined, report=report, archive_availability=availability,
                adoption_receipt=identity(receipt), lineage_roots=roots)


def configured(value):
    if (not isinstance(value, dict) or set(value) != {"generation", "approval_id"}):
        _fail("explicit imported compiler approval configuration required")
    return dict(generation=_hex(value["generation"]), approval_id=_hex(value["approval_id"]))


def _base_lineage(receipt, subject):
    common = dict(adopted_generation=subject["generation"], approval_id=receipt["approval_id"],
                  adoption_receipt=identity(receipt), manifest_sha256=subject["manifest_sha256"])
    if subject.get("mode") == "filesystem-only":
        return dict(common,schema=2,baseline_id=subject["baseline_id"])
    return dict(common,schema=1,provenance_root=subject["provenance_root"])


def _material(p, receipt, binding):
    raw = json.dumps(dict(receipt=receipt, lineage=binding), sort_keys=True,
                     separators=(",", ":"), ensure_ascii=True, allow_nan=False).encode()
    return dict(name="compiler-adoption.json", digest="sha256:" + hashlib.sha256(raw).hexdigest(),
                size=len(raw))


def capture_material(p, receipt, binding):
    """Capture the same receipt and explicit lineage in every producing input."""
    return p._bytes("compiler-adoption.json", dict(receipt=receipt, lineage=binding))


def _historical_binding(chain, binding, prefix):
    """Find immutable producing receipt, never grant current admission."""
    if not isinstance(binding,dict):
        _fail("descendant compiler lineage missing")
    for index, receipt in enumerate(chain):
        base = _base_lineage(receipt,receipt["approval"]["subject"])
        if binding == dict(base,local_roots=prefix):
            return index, receipt
    _fail("descendant compiler lineage differs from retained approval history")


def _check_local_root(p, key, chain, prefix):
    """Require a local assembly with exact immutable adoption material."""
    root = p.store.get(key)
    if root["kind"] != "development-generation" or root["data"]["integrity_policy"] != DEVELOPMENT:
        _fail("adopted descendant must be a local development generation")
    data = root["data"]
    owner = _json(data["generation_id"])
    if (not isinstance(owner, list) or len(owner) != 3
            or owner[:2] != [p.host_id, p.project_id]):
        _fail("adopted descendant scope differs")
    result = p.store.get(data["assembly_result"])["data"]
    start = p.store.get(result["attempt"])["data"]
    inputs = p.store.get(start["inputs"])["data"]
    recipe = _json(_read(p.root / "artifacts" / inputs["recipe"]["digest"][7:], MAX_MANIFEST))
    owner_inputs = recipe["owner_inputs"]
    binding = owner_inputs.get("compiler_lineage")
    epoch, receipt = _historical_binding(chain,binding,prefix)
    if (identity(owner_inputs) != owner[2]
            or inputs["options"].get("owner_generation") != owner[2]
            or _material(p, receipt, binding) not in inputs["materials"]):
        _fail("descendant assembly adoption material or lineage differs")
    # Each installed output belongs to a local producing input frozen to
    # this very same compiler lineage (legacy/replayed foreign outputs refuse).
    subject=receipt["approval"]["subject"]
    if binding["schema"] == 2:
        from .compiler_baseline import check_material
        check_material(inputs,subject)
    installed_rows=data["packages"]
    if owner_inputs.get("compiler_extension") is not None:
        from .compiler_extension import assembly_parts
        allowed=set(prefix)|({binding["provenance_root"]} if binding["schema"]==1 else set())
        records=p.store.bundle(prefix+[key])["records"] if binding["schema"]==2 else None
        parts=assembly_parts(inputs,p.root/"artifacts",allowed,records)
        if parts is None or installed_rows!=inputs["dependencies"]:
            _fail("compiler extension canonical package membership differs")
        installed_rows=parts[2]
    for installed in installed_rows:
        output = p.store.get(installed["output"])["data"]
        if not output["attempt"] or not installed["result"]:
            _fail("adopted descendant package lacks local producing attempt")
        prepared = p.store.get(output["attempt"])["data"]
        captured = p.store.get(prepared["inputs"])["data"]
        if binding["schema"] == 2:
            check_material(captured,subject)
        if _material(p, receipt, binding) not in captured["materials"]:
            _fail("descendant package adoption material differs")
    return owner_inputs, epoch


def selection_lineage(builder, selection, *, publication_candidate=False):
    """Read-only exact admission; never derive approval from a journal.

    Return the ancestry binding to freeze in the next package/assembly inputs.
    Caller serializes mutations using the existing Project lock.
    """
    cfg = builder.compiler_adoption
    if cfg is None or builder.provenance is None:
        _fail("imported generation requires explicit destination adoption")
    if builder.integrity_policy != DEVELOPMENT:
        _fail("adopted compiler integration currently requires development execution")
    generation, aid = cfg["generation"], cfg["approval_id"]
    chain = _receipt_chain(builder.state / "image-build/imports" / generation)
    receipt, subject = _accepted(builder, generation, aid, chain=chain)
    base = _base_lineage(receipt, subject)
    area = "generations"
    if publication_candidate and selection.generation != generation:
        if (not getattr(builder, "_pipeline_record", None)
                or selection.manifest["inputs"].get("compiler_lineage") != getattr(builder, "_compiler_lineage", None)):
            _fail("descendant publication candidate is not bound to active pipeline")
        area = "publication"
    expected_path = builder.state.resolve() / "image-build" / area / selection.generation / "root"
    if Path(selection.root).absolute() != expected_path or Path(selection.root).resolve() != expected_path:
        _fail("adopted compiler selection path differs")
    if area == "publication":
        pipeline = builder._pipeline_record
        attempt = pipeline["attempts"].get("image")
        if not isinstance(attempt, str) or not re.fullmatch("image-[0-9a-f]{32}", attempt):
            _fail("descendant publication attempt identity differs")
        expected_owner = dict(schema=1, attempt=attempt, pipeline=pipeline["pipeline_id"],
                              generation=selection.generation, inputs=selection.manifest["inputs"])
        if (_read_json(expected_path.parent / "owner.json") != expected_owner
                or _read_json(builder.state / "image-build/attempts" / attempt / "direct-publication.json") != expected_owner):
            _fail("descendant publication owner differs")
        if selection.manifest["build_record"]["build_id"] != "attempt:" + attempt:
            _fail("descendant publication assembly owner differs")
    raw = _read(expected_path.parent / "manifest.json", MAX_MANIFEST)
    if _json(raw) != selection.manifest:
        _fail("adopted compiler selected manifest differs")
    if selection.generation == generation:
        if hashlib.sha256(raw).hexdigest() != subject["manifest_sha256"]:
            _fail("adopted compiler original manifest differs")
        _verify_lineage_locked(builder, [], adopted_generation=generation, expected_approval_id=aid,
                               _observation=(receipt,subject))
        return dict(base, local_roots=[])
    binding = selection.manifest["inputs"].get("compiler_lineage")
    if not isinstance(binding, dict) or set(binding) != set(base) | {"local_roots"}:
        _fail("descendant compiler lineage missing")
    prefix = binding["local_roots"]
    if not isinstance(prefix, list) or len(set(prefix)) != len(prefix):
        _fail("descendant compiler lineage differs")
    _historical_binding(chain,binding,prefix)
    # Descendant selection is still an ordinary destination-owned generation:
    # validate the complete local pointer, package bindings and root inventory.
    from .generation_provenance import verify_development
    verify_development(builder.provenance, selection, builder=builder)
    key = selection.manifest["build_record"]["record"]
    roots = prefix + [key]
    if len(set(roots)) != len(roots):
        _fail("descendant compiler lineage cycle")
    combined=_verify_lineage_locked(builder, roots, adopted_generation=generation, expected_approval_id=aid,
                           _observation=(receipt,subject))
    previous = generation
    has_extension=False
    previous_epoch = -1
    for index, root in enumerate(roots):
        inputs, epoch = _check_local_root(builder.provenance, root, chain, roots[:index])
        has_extension=has_extension or inputs.get("compiler_extension") is not None
        if inputs.get("toolchain") != previous or epoch < previous_epoch:
            _fail("descendant compiler predecessor or approval epoch differs")
        previous = identity(inputs)
        previous_epoch = epoch
    if previous != selection.generation:
        _fail("descendant compiler root identity differs")
    if base["schema"] == 2:
        from .compiler_baseline import verify_manifest_chain
        verify_manifest_chain(selection.manifest,combined["bundle"],builder.provenance.root/"artifacts",chain)
    elif has_extension:
        from .portable_generation import _lineage_graph
        p=builder.provenance
        _lineage_graph(selection.manifest,combined["bundle"],[p.host_id,p.project_id],p.root/"artifacts",_local_receipts=chain)
    return dict(base, local_roots=roots)


def receipt_for_binding(builder, binding):
    cfg = builder.compiler_adoption
    receipt, subject = _accepted(builder, cfg["generation"], cfg["approval_id"])
    if binding != dict(_base_lineage(receipt, subject), local_roots=binding["local_roots"]):
        _fail("compiler adoption binding changed")
    return receipt


def inspect_compiler_lineage(builder, generation):
    """Return the exact admitted multi-root report for a published compiler.

    Unlike a local-only canonical Store.bundle call, this explicitly includes
    the historical compiler root and all retained destination predecessors.
    Requires the same independently configured adoption as selection.
    """
    with builder.locked():
        selected = builder._select(builder.state / "image-build/generations" / _hex(generation))
        binding = selection_lineage(builder, selected)
        cfg = builder.compiler_adoption
        result = _verify_lineage_locked(builder, binding["local_roots"],
                                        adopted_generation=cfg["generation"],
                                        expected_approval_id=cfg["approval_id"])
        return dict(result, compiler_generation=generation, compiler_lineage=binding)
