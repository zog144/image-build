"""Strict, source-only historical producer-join contract (never submits operations).

This deliberately supports the *reviewed* 2026 remote-operation-v1 producer.
An older or incomplete historical contract cannot be upgraded from today's
source and remains unresolved. The signed compiler capability is not a job.
"""
from __future__ import annotations

import hashlib
import json
import ast
from pathlib import Path
import re

REQUEST = "image-build-remote-operation-v1"
RESULT = "image-build-remote-result-v1"
EXECUTION = "image-build-remote-execution-evidence-v1"
SNAPSHOT = "image-build-recipe-snapshot-v1"
OID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}\Z")
HEX32 = re.compile(r"[a-f0-9]{32}\Z")
HEX64 = re.compile(r"[a-f0-9]{64}\Z")
REVISION = re.compile(r"[a-f0-9]{40,64}\Z")
SHA = re.compile(r"sha256:[a-f0-9]{64}\Z")
MAX = 10000

RESULT_KEYS = frozenset({
    "schema", "operation_id", "operation_type", "source_repository",
    "source_revision", "recipe_identity", "pipeline_id", "attempt_ids",
    "selected_generation", "package", "stage", "phase", "status",
    "terminal_outcome", "failure", "controller_jobs", "log_locators",
    "artifacts", "provenance", "uncertainty", "missing_evidence",
    "allowed_next_operations", "predecessor",
})


class Incomplete(Exception):
    """Valid historical source can be missing; never assert an original operation."""


class Contradiction(Exception):
    """A retained competing or false claim must not be disambiguated by ordering."""


def required(condition, explanation):
    if not condition:
        raise Contradiction(explanation)


def available(condition, explanation):
    if not condition:
        raise Incomplete(explanation)


def same(actual, expected, label):
    required(actual == expected, label + " differs from original frozen evidence")


def digest(value):
    from zog.image_build.metadata import identity
    return "sha256:" + identity(value)


def _original_package(state, pipeline, manifest, snapshot_id, source, read, read_bytes, directory):
    from zog.image_build.filesystem import inventory
    from zog.image_build.metadata import load_packages, identity
    from zog.image_build.pins import validate as validate_pin
    from zog.image_build.recipe_snapshots import _manifest_identity, CONTRACT

    # These are the original BUILD RECORD owner inputs. A pipeline can be
    # perfectly self-consistent but belong to a foreign Host/Project or pin.
    provenance = manifest.get("inputs", {}).get("provenance")
    available(type(provenance) is dict, "canonical provenance configuration is absent")
    required(set(provenance) == {
        "schema", "host_id", "project_id", "pin", "retry_of",
        "generation_contract",
    } and provenance["schema"] == 2 and
        provenance["generation_contract"] == "rootfs-v1",
        "canonical rootfs provenance policy differs")
    policy = pipeline.get("policy")
    available(type(policy) is dict and "provenance" in policy,
              "historical pipeline provenance policy unavailable")
    same(policy["provenance"], provenance, "original pipeline provenance policy")
    same(provenance["host_id"], manifest["build_record"]["host_id"],
         "canonical pipeline Host")
    same(provenance["project_id"], manifest["build_record"]["project_id"],
         "canonical pipeline Project")
    pinref = provenance["pin"]
    available(type(pinref) is dict and set(pinref) == {
        "month", "repository", "revision", "path", "digest"
    }, "original source provenance pin reference unavailable")
    required(type(pinref["digest"]) is str and SHA.fullmatch(pinref["digest"]) and
             type(pinref["path"]) is str and bool(pinref["path"]),
             "canonical original monthly pin digest/path invalid")
    same(pinref["repository"], source["repository"], "pin capture repository")
    same(pinref["revision"], source["revision"], "pin capture deployed source revision")
    original_bytes = read_bytes(
        state, "image-build/build-record/artifacts/" + pinref["digest"][7:],
        limit=1024 * 1024)
    available(original_bytes is not None, "original monthly pin bytes absent")
    required("sha256:" + hashlib.sha256(original_bytes).hexdigest() ==
             pinref["digest"], "canonical original pin content digest mismatch")
    try:
        original = ast.literal_eval(original_bytes.decode("utf-8"))
    except (SyntaxError, UnicodeDecodeError, TypeError, ValueError) as exc:
        raise Contradiction("retained canonical monthly pin is invalid") from exc
    required(type(original) is dict and original.get("schema") == 1 and
             type(original.get("packages")) is dict,
             "retained monthly pin schema invalid")
    same(original.get("date"), pinref["month"], "canonical monthly pin date")

    available(type(snapshot_id) is str and SHA.fullmatch(snapshot_id),
              "original recipe_snapshot identity is absent")
    snap_rel = "image-build/recipe-snapshots/snapshots/" + snapshot_id[7:]
    snapdir = directory(state, snap_rel)
    available(snapdir is not None, "original frozen recipe snapshot absent")
    snapshot = read(state, snap_rel + "/manifest.json")
    available(snapshot is not None, "original frozen recipe manifest absent")
    required(type(snapshot) is dict and set(snapshot) == {
        "schema", "contract", "snapshot", "source", "pin_date",
        "monthly_identity", "entries", "packages", "inventory"
    } and snapshot["schema"] == 1 and snapshot["contract"] == CONTRACT,
        "frozen recipe snapshot contract is invalid")
    same(snapshot["snapshot"], snapshot_id, "frozen recipe snapshot identity")
    same(_manifest_identity(snapshot), snapshot_id, "frozen recipe snapshot digest")
    same(snapshot["source"], source, "original snapshot deployed source")
    package = directory(state, snap_rel + "/package")
    available(package is not None, "original snapshot package tree missing")
    pipeline_pkg = directory(state, "image-build/pipelines/" + pipeline["pipeline_id"] + "/package")
    available(pipeline_pkg is not None, "frozen pipeline recipe copy unavailable")
    # inventory() is read-only. The frozen native entrypoint requires a protected
    # read-only mount, rejecting all symlinked ancestors and changing evidence.
    recorded = snapshot["inventory"]
    # The original materializer copied source recipes with symlinks=False.
    # A later symlink could redirect metadata imports outside this frozen
    # repository while leaving a self-consistent but unsafe new inventory.
    required(type(recorded) is list and not any(
        type(item) is not dict or item.get("kind") == "symlink"
        for item in recorded), "original frozen recipe inventory is unsafe")
    same(inventory(package), recorded, "snapshot package file bytes/modes")
    same(inventory(pipeline_pkg), recorded, "pipeline copied recipe bytes/modes")
    same(pipeline["recipes"], recorded, "original pipeline recipe copy inventory")
    packages = load_packages(package)
    same({key: value.fingerprint for key, value in sorted(packages.items())},
         snapshot["packages"], "frozen recipe package fingerprints")
    available(bool(packages), "original recipe package closure absent")
    pin = validate_pin(package, packages)
    same("sha256:" + identity(pin), "sha256:" + pipeline["source_pins"],
         "pipeline monthly pin identity")
    same("sha256:" + pin["monthly_identity"], snapshot["monthly_identity"],
         "recipe snapshot original monthly pin")
    same(pin["date"], snapshot["pin_date"], "recipe snapshot monthly date")
    same(pin["date"], original["date"], "retained original pin date")
    same(pin["monthly_identity"], identity(original), "original monthly pin bytes identity")
    # Compare per-recipe upstream pin declarations to the bytes captured
    # by Provenance.capture_pin(), not only candidate snapshot metadata.
    for package_name, entry in pin["packages"].items():
        available(type(entry) is dict and
                  all(key in entry for key in ("project", "recipe", "sources")),
                  "selected source pin entry incomplete")
        project = original["packages"].get(entry["project"])
        available(type(project) is dict, "upstream project absent from original pin")
        policy = entry.get("pin_policy", "monthly-recipe")
        if policy == "monthly-recipe":
            available(type(project.get("recipes")) is dict and
                      entry["recipe"] in project["recipes"],
                      "original monthly recipe pin unavailable")
            same(entry["sources"], project["recipes"][entry["recipe"]],
                 "original monthly per-recipe source selection")
        elif policy == "catalogue-source":
            available(type(project.get("source")) is dict and
                      type(entry["sources"]) is list and len(entry["sources"]) == 1,
                      "original catalogue source pin unavailable")
            same({key: entry["sources"][0].get(key) for key in ("url", "sha256")},
                 project["source"], "original monthly catalogue source")
        else:
            raise Incomplete(
                "supplemental or unsupported original pin requires separate immutable proof")
    return packages


def _request_and_pipeline(state, rec, manifest, binding, request, frozen, result,
                          snapshot_packages, read):
    from zog.image_build.metadata import names, order
    available(type(request) is dict and type(frozen) is dict and type(result) is dict,
              "original submitted request/binding/result missing")
    required(set(request) in ({
        "schema", "operation_id", "operation", "source", "arguments"
    }, {
        "schema", "operation_id", "operation", "source", "arguments", "predecessor"
    }), "unrecognized original remote request fields")
    required(request.get("schema") == REQUEST and
             request.get("operation") == "pipeline.submit",
             "original operation is not a supported submitted pipeline")
    source = request.get("source")
    required(type(source) is dict and set(source) == {"repository", "revision"} and
             type(source["repository"]) is str and bool(source["repository"]) and
             type(source["revision"]) is str and REVISION.fullmatch(source["revision"]),
             "remote request lacks exact deployed source identity")
    oid = request.get("operation_id")
    required(type(oid) is str and OID.fullmatch(oid),
             "remote original operation ID does not match producer contract")
    expected_owner = {
        "contract": REQUEST, "operation_id": oid,
        "source_repository": source["repository"],
        "source_revision": source["revision"],
    }
    args = request.get("arguments")
    required(type(args) is dict and args.get("mode") == "image",
             "original operation did not select image producer")
    expected_args = {"mode", "selection", "targets", "recipe_snapshot"}
    optional = {"graphical_predecessor"} if "graphical_predecessor" in args else set()
    required(set(args) == expected_args | optional,
             "original image submission has unknown or missing frozen arguments")
    selection = args["selection"]
    snapshot_id = args["recipe_snapshot"]
    required(type(selection) is str and HEX64.fullmatch(selection),
             "original selected generation is invalid")
    required(type(snapshot_id) is str and SHA.fullmatch(snapshot_id),
             "original recipe snapshot identity is invalid")
    targets = list(names(args["targets"]))
    required(bool(targets), "original target selection was empty")
    if optional:
        # Original graphical composition cannot silently be inherited from
        # a modern readback; preserve it as an explicit independent gate.
        raise Incomplete("graphical predecessor needs independent historical source proof")
    expected_owner["recipe_snapshot"] = snapshot_id
    if "predecessor" in request:
        pred = request["predecessor"]
        required(type(pred) is str and OID.fullmatch(pred) and pred != oid,
                 "original snapshot predecessor is invalid")
        expected_owner["predecessor"] = pred
        predecessor = read(state, "image-build/remote-operations/" + pred + "/request.json")
        prior = read(state, "image-build/remote-operations/" + pred + "/result.json")
        available(type(predecessor) is dict and type(prior) is dict,
                  "original predecessor request/result absent")
        required(predecessor.get("operation_id") == pred and
                 predecessor.get("schema") == REQUEST and
                 predecessor.get("operation") == "recipes.snapshot" and
                 predecessor.get("source") == source and
                 prior.get("schema") == RESULT and
                 prior.get("operation_id") == pred and
                 prior.get("operation_type") == "recipes.snapshot" and
                 prior.get("source_repository") == source["repository"] and
                 prior.get("source_revision") == source["revision"] and
                 prior.get("status") == "completed" and
                 prior.get("terminal_outcome") == "success" and
                 prior.get("uncertainty") is False and
                 prior.get("missing_evidence") == [] and
                 prior.get("failure") is None and
                 prior.get("recipe_identity") == snapshot_id,
                 "original snapshot predecessor is not an accepted same-source result")
    same(rec.get("owner"), expected_owner, "original pipeline owner projection")
    same(rec.get("operation"), "image", "original pipeline producer mode")
    same(rec.get("schema"), 1, "original pipeline record schema")
    same(rec.get("status"), "complete", "original pipeline completion status")
    same(rec.get("generation"), manifest["build_record"]["generation"],
         "original pipeline output generation")
    same(rec.get("arguments"), {"targets": targets}, "pipeline frozen image targets")
    selected = rec.get("selection")
    required(type(selected) is str and Path(selected).is_absolute() and
             Path(selected).name == selection and
             Path(selected).parent.name == "generations" and
             Path(selected).parent.parent.name == "image-build",
             "original pipeline selected a different parent generation")
    same(frozen, {"pipeline_id": rec["pipeline_id"], "recipe_snapshot": snapshot_id},
         "original submitted pipeline binding")
    same(rec.get("attempts"), {"image": manifest["build_record"]["build_id"][8:]},
         "image-producing assembly attempt role")
    packages = snapshot_packages(snapshot_id, source)
    available(type(manifest.get("inputs")) is dict and
              all(key in manifest["inputs"] for key in
                  ("kind", "toolchain", "targets", "recipes")),
              "original generation does not retain the selected producer inputs")
    same(manifest["inputs"]["kind"], "image", "original generation kind")
    same(manifest["inputs"]["toolchain"], selection, "original image toolchain")
    same(manifest["inputs"]["targets"], targets, "original image target selection")
    ordered = order(packages, targets)
    required(bool(ordered), "no original selected package order")
    same(manifest["inputs"]["recipes"],
         {name: packages[name].fingerprint for name in ordered},
         "original generation frozen recipe graph")
    required(set(targets) <= set(packages),
             "selected targets outside frozen package graph")
    # Matching a published generation is not enough: a later independent
    # request can return the *already present* image. The selected image
    # assembly attempt must be a role-bound attempt in the original pipeline.
    same(result.get("schema"), RESULT, "original terminal result schema")
    available(RESULT_KEYS <= set(result), "complete producer result fields unavailable")
    same(result["operation_id"], oid, "result original operation")
    same(result["operation_type"], "pipeline.submit", "result operation type")
    same(result["source_repository"], source["repository"], "result deployed repository")
    same(result["source_revision"], source["revision"], "result deployed revision")
    same(result["pipeline_id"], rec["pipeline_id"], "result pipeline")
    same(result["recipe_identity"], snapshot_id, "result recipe snapshot")
    same(result["predecessor"], request.get("predecessor"), "result predecessor")
    same(result["attempt_ids"], sorted(rec["attempts"].values()),
         "result image assembly attempts")
    same(result["selected_generation"], rec["generation"], "result published generation")
    available(type(result["missing_evidence"]) is list and not result["missing_evidence"],
              "terminal success reported missing or absent evidence")
    required(result.get("status") == "completed" and
             result.get("terminal_outcome") == "success" and
             result.get("uncertainty") is False and
             result.get("failure") is None,
             "terminal producer success is uncertain or contradictory")
    provenance = result["provenance"]
    available(type(provenance) is dict and "build_record" in provenance,
              "original result omitted the canonical Build Record")
    same(provenance["build_record"], manifest["build_record"],
         "original terminal result canonical Build Record")
    for key in ("verification_execution",):
        if key in manifest:
            same(provenance.get(key), manifest[key], "result verification evidence")
    artifacts = result.get("artifacts")
    available(type(artifacts) is dict and
              "execution_evidence" in artifacts and
              "generation_inventory_digest" in artifacts and
              "generation_manifest" in artifacts,
              "original result missing execution/publication evidence")
    same(artifacts.get("recipe_snapshot"), snapshot_id,
         "terminal result recipe source snapshot")
    same(artifacts["generation_inventory_digest"],
         digest(manifest["outputs"]), "published generation output inventory")
    path = artifacts["generation_manifest"]
    required(type(path) is str and path ==
             "image-build/generations/" + rec["generation"] + "/manifest.json",
             "terminal result points at foreign published manifest")
    execution = artifacts["execution_evidence"]
    available(type(execution) is dict, "original execution evidence missing")
    same(execution.get("contract"), EXECUTION, "execution evidence contract")
    required(execution.get("pipeline_record_sha256") is None or
             (type(execution["pipeline_record_sha256"]) is str and
              SHA.fullmatch(execution["pipeline_record_sha256"])),
             "nonlocal pipeline record digest invalid")
    same(execution.get("pipeline_id"), rec["pipeline_id"], "execution pipeline")
    same(execution.get("pipeline_operation"), rec["operation"], "execution mode")
    same(execution.get("pipeline_status"), rec["status"], "execution status")
    same(execution.get("pipeline_owner"), rec["owner"], "execution owner")
    same(execution.get("recipe_snapshot"), snapshot_id, "execution recipe snapshot")
    same(execution.get("source_pins"), rec["source_pins"], "execution source pin")
    same(execution.get("selection_generation"), selection, "execution parent image")
    same(execution.get("policy_identity"), digest(rec["policy"]), "execution policy")
    same(execution.get("attempt_ids"), sorted(rec["attempts"].values()),
         "execution image attempt")
    same(execution.get("output_generation"), rec["generation"], "execution generation")
    same(execution.get("observation_snapshot"), rec.get("observation_snapshot"),
         "execution observation snapshot")
    # Never treat an absent local pipeline_record_sha256 as failure; the
    # original producer emits null unless it is reading an external state.
    if execution["pipeline_record_sha256"] is not None:
        raise Incomplete("external pipeline record digest requires an independently pinned byte readback")
    available(type(result["controller_jobs"]) is list and
              type(execution.get("controller_jobs")) is list,
              "original controller job evidence missing")
    original_jobs = result["controller_jobs"]
    available(len(original_jobs) <= 24 and
              len(execution["controller_jobs"]) <= 24,
              "original producer controller job summary over original limit")
    required(all(type(job) is dict and
                 type(job.get("job_id")) is str and job["job_id"]
                 and "request_id" in job
                 for job in original_jobs),
             "original producer job identifiers incomplete")
    projection = ("job_id", "request_id", "attempt_id", "package", "stage",
                  "phase", "command_index", "state", "outcome", "exit_code",
                  "signal", "journal_reference", "process_cleanup_complete")
    compact = [{key: job[key] for key in projection if key in job}
               for job in original_jobs]
    same(execution["controller_jobs"], compact, "controller job evidence")
    if manifest.get("publication_recovery") is not None:
        raise Incomplete("publication recovery requires an independently established original producer")
    return oid


def evaluate(state, manifest, binding, read, read_bytes, directory):
    """Return conservative decision and candidate hashes; no writes, no jobs."""
    pointer = manifest["build_record"]
    attempt = pointer["build_id"][8:]
    expected = {
        "schema", "host_id", "project_id", "generation", "build_id",
        "prepared", "inputs", "record", "result", "output",
    }
    required(set(pointer) == expected and pointer["schema"] == 1,
             "canonical assembly pointer shape differs")
    # Read the full immutable assembly owner pointer, not a three-field
    # excerpt; an absent pointer cannot create authority.
    source_pointer = read(state, "image-build/attempts/" + attempt +
                          "/assembly/generation.json")
    available(source_pointer is not None, "retained original assembly generation pointer missing")
    same(source_pointer, pointer, "complete original assembly pointer")
    attempt_status = read(state, "image-build/attempts/" + attempt + "/status.json")
    available(attempt_status is not None, "original assembly attempt status absent")
    required(type(attempt_status) is dict and
             attempt_status.get("status") == "complete" and
             attempt_status.get("generation") == pointer["generation"] and
             (attempt_status.get("kind") in (None, "image")) and
             (attempt_status.get("pipeline_id") in (None,) or
              type(attempt_status["pipeline_id"]) is str),
             "original assembly attempt status contradicts generation")
    root = directory(state, "image-build/pipelines")
    available(root is not None, "original pipeline directory absent")
    paths = list(root.iterdir())
    required(len(paths) <= MAX, "unbounded retained pipeline candidates")
    contenders = []
    claims = []
    for path in sorted(paths):
        required(path.is_dir() and not path.is_symlink() and
                 HEX32.fullmatch(path.name), "unsafe original pipeline candidate directory")
        rec = read(state, "image-build/pipelines/" + path.name + "/pipeline.json")
        available(type(rec) is dict, "original pipeline candidate record missing")
        required(rec.get("pipeline_id") == path.name,
                 "persisted pipeline path disagrees with record identity")
        values = rec.get("attempts", {})
        required(type(values) is dict, "persisted pipeline attempts is not a mapping")
        owner = rec.get("owner")
        same_generation = rec.get("generation") == pointer["generation"]
        same_attempt = attempt in values.values()
        if same_generation or same_attempt:
            claims.append(rec)
            if same_generation and values.get("image") == attempt:
                contenders.append(rec)
        if owner is not None:
            required(type(owner) is dict, "invalid pipeline owner")
    available(bool(contenders), "no matching original image-producing pipeline")
    # Conflicting claim to the selected generation or assembly attempt remains
    # a conflict even if one candidate is otherwise a plausible success.
    required(len(contenders) == 1 and len(claims) == 1,
             "competing pipeline generation or assembly claims")
    rec = contenders[0]
    if attempt_status.get("pipeline_id") is not None:
        same(attempt_status["pipeline_id"], rec["pipeline_id"],
             "original attempt pipeline back-link")
    owner = rec.get("owner")
    available(type(owner) is dict and type(owner.get("operation_id")) is str,
              "original pipeline owner unavailable")
    oid = owner["operation_id"]
    required(OID.fullmatch(oid), "original owner operation identity invalid")
    operation_root = directory(state, "image-build/remote-operations")
    available(operation_root is not None, "original operation records unavailable")
    operations = list(operation_root.iterdir())
    required(len(operations) <= MAX, "unbounded original remote operation candidates")
    # Scan all durable operation identities: another request bound to this
    # pipeline or the same operation claiming a different pipeline blocks.
    for entry in sorted(operations):
        required(entry.is_dir() and not entry.is_symlink() and OID.fullmatch(entry.name),
                 "invalid original remote operation directory")
        bound = read(state, "image-build/remote-operations/" + entry.name + "/binding.json")
        if bound is not None and bound.get("pipeline_id") == rec["pipeline_id"]:
            required(entry.name == oid, "competing submit bindings for original pipeline")
    for other in paths:
        if other.name == rec["pipeline_id"]:
            continue
        other_rec = read(state, "image-build/pipelines/" + other.name + "/pipeline.json")
        if other_rec.get("owner", {}).get("operation_id") == oid:
            raise Contradiction("same original operation owns competing pipeline")
    request = read(state, "image-build/remote-operations/" + oid + "/request.json")
    frozen = read(state, "image-build/remote-operations/" + oid + "/binding.json")
    result = read(state, "image-build/remote-operations/" + oid + "/result.json")
    available(all(x is not None for x in (request, frozen, result)),
              "original submitted request/binding/terminal result incomplete")

    def snapshot_verifier(snapshot_id, source):
        return _original_package(state, rec, manifest, snapshot_id,
                                 source, read, read_bytes, directory)

    op = _request_and_pipeline(state, rec, manifest, binding, request, frozen,
                               result, snapshot_verifier, read)
    return {
        "operation_id": op,
        "pipeline_id": rec["pipeline_id"],
        "candidate_pipeline_ids": [x["pipeline_id"] for x in claims],
        "source_repository": request["source"]["repository"],
        "source_revision": request["source"]["revision"],
        "recipe_snapshot": request["arguments"]["recipe_snapshot"],
        "original_request_mode": request["arguments"]["mode"],
        "original_success_evidence_complete": True,
    }
