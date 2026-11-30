#!/usr/bin/env python3
"""Read-only canonical Resident B stage bridge; never grants native authority.

The protected caller independently selects the generation/manifest digest, and
materializes the reviewed recipes. No arbitrary signed observation substitutes
for the actual Build Record closure. The pure reconciliation helper is used by
synthetic source tests, not a native authentication entry point.
"""
import json
from pathlib import Path

from zog.image_build.metadata import identity, load_packages, order
from zog.image_build.generation_provenance import verify as verify_generation
from plan_resident_b_native_admission import canonical, digest, _read_file, deny
from verify_resident_b_native_input_closure import ROOT_STAGES, closure

def _need(condition, reason):
    if not condition:
        deny("canonical stage bridge: " + reason)

def _rows(rows):
    _need(type(rows) is list and bool(rows), "empty output inventory")
    result = {}
    for row in rows:
        _need(type(row) is dict and type(row.get("path")) is str
              and row["path"] not in result, "duplicate or invalid output path")
        result[row["path"]] = row
    return result

def _canonical_receipt(raw):
    _need(type(raw) is bytes and 0 < len(raw) <= 64 * 1024 * 1024,
          "missing or oversized original receipt")
    try:
        value = json.loads(raw)
        _need(type(value) is dict and raw == canonical(value), "noncanonical receipt")
    except (ValueError, TypeError, UnicodeError, RecursionError) as exc:
        deny("canonical stage bridge: invalid original receipt: " + str(exc))
    return value

def _reconcile(manifest, recipes, graph, targets, records, stage_bytes):
    """Structural predicate over the *already verified* generation record set."""
    _need(set(recipes) == set(graph) == set(stage_bytes), "incomplete selected stage set")
    _need(set(order(recipes, targets)) == set(graph), "materialized recipe closure differs")
    runtime = set(order(recipes, targets, runtime_only=True))
    _need(type(manifest.get("packages")) is dict and set(manifest["packages"]) == runtime,
          "installed runtime package membership differs")
    _need(manifest["inputs"]["recipes"] == {n: p.fingerprint for n, p in recipes.items()},
          "generation recipe identities differ")
    _need(set(manifest["inputs"]["targets"]) == set(targets)
          and len(manifest["inputs"]["targets"]) == len(targets), "generation targets differ")
    root_map = _rows(manifest["outputs"])
    receipts = {n: _canonical_receipt(stage_bytes[n]) for n in graph}
    output_ids, result_ids = set(), set()
    for name, receipt in receipts.items():
        recipe = recipes[name]
        edges = graph[name]
        _need(set(edges["build"]) == set(recipe.build_dependencies)
              and set(edges["runtime"]) == set(recipe.runtime_dependencies)
              and not recipe.test_dependencies, "materialized recipe edges differ: " + name)
        _need(receipt["inputs"]["package"] == recipe.fingerprint
              and receipt["integration"] == recipe.integration
              and receipt["identity"] == identity({"inputs": receipt["inputs"],
                                                    "outputs": receipt["outputs"]}),
              "package recipe/integration/identity differs: " + name)
        output_map = _rows(receipt["outputs"])
        _need(set(recipe.outputs) <= set(output_map), "required stage output missing: " + name)
        binding = receipt["provenance"]
        _need(type(binding) is dict and set(binding) == {"output", "result"}
              and binding["output"] in records and binding["result"] in records
              and binding["output"] not in output_ids and binding["result"] not in result_ids,
              "foreign, legacy or duplicated canonical stage binding: " + name)
        output_ids.add(binding["output"])
        result_ids.add(binding["result"])
        if name in runtime:
            _need(receipt == manifest["packages"][name],
                  "stage receipt is not the installed generation receipt: " + name)
            for path, row in output_map.items():
                # The canonical assembly verifier checks the actual composed
                # Info index bytes; individual contributions differ by design.
                if path == "usr/share/info/dir":
                    _need(row.get("kind") == "file" and root_map.get(path, {}).get("kind") == "file",
                          "missing composed Info index")
                else:
                    _need(root_map.get(path) == row, "installed output differs: " + name + "/" + path)

    rows = {}
    for name, receipt in receipts.items():
        binding = receipt["provenance"]
        output = records[binding["output"]]
        result = records[binding["result"]]
        _need(output["kind"] == "package-output" and result["kind"] == "attempt-result",
              "wrong canonical stage record kind: " + name)
        data, final = output["data"], result["data"]
        _need(data["package"] == name and final["outcome"] == "succeeded"
              and final["attempt"] == data["attempt"] and final["outputs"] == [binding["output"]],
              "stage result is not successful canonical output: " + name)
        attempt = records[data["attempt"]]
        _need(attempt["kind"] == "attempt-start", "missing canonical attempt: " + name)
        captured = records[attempt["data"]["inputs"]]
        _need(captured["kind"] == "build-inputs", "missing canonical build inputs: " + name)
        inputs = captured["data"]
        deps = order(recipes, list(dict.fromkeys(recipes[name].build_dependencies
                    + recipes[name].runtime_dependencies + recipes[name].test_dependencies)),
                    runtime_only=True)
        identities = {d: receipts[d]["identity"] for d in deps}
        bindings = [receipts[d]["provenance"] for d in deps]
        _need(receipt["inputs"]["dependencies"] == identities
              and inputs["package"] == name and inputs["dependencies"] == bindings
              and inputs["options"]["recipe_identity"] == recipes[name].fingerprint
              and inputs["options"]["owner_inputs"] == identity(receipt["inputs"])
              and json.loads(inputs["options"]["dependency_identities"]) == identities,
              "canonical dependency/recipe binding differs: " + name)
        raw_inventory = canonical(receipt["outputs"])
        _need(data["artifacts"] == [{"name": "package-output-inventory.json",
                                     "digest": digest(raw_inventory), "size": len(raw_inventory)}],
              "canonical output inventory digest differs: " + name)
        rows[name] = {
            "membership": "installed-runtime" if name in runtime else "reachable-build-only",
            "canonical_receipt_sha256": digest(stage_bytes[name])[7:],
            "output_manifest_sha256": digest(raw_inventory)[7:],
            "recipe_fingerprint": recipes[name].fingerprint,
            "package_identity": receipt["identity"],
            "provenance": binding,
            "dependencies": {d: {"identity": identities[d],
                                 "provenance": receipts[d]["provenance"]} for d in deps},
        }
    return rows

def observe(*, selection, provenance, recipes_directory, canonical_package_receipts,
            expected_generation, expected_manifest_sha256):
    """Verify actual retained canonical generation/records; source bridge only.

    expected_manifest_sha256 is a protected independently selected sha256:
    digest, not obtained from the submitted stage observations. The caller
    must separately authenticate compiler/operation and Boot A predecessor.
    """
    manifest_path = Path(selection.root).parent / "manifest.json"
    raw = _read_file(manifest_path, limit=64 * 1024 * 1024)
    manifest = json.loads(raw)
    _need(manifest == selection.manifest and selection.generation == expected_generation
          and identity(manifest["inputs"]) == expected_generation
          and digest(raw) == expected_manifest_sha256 and manifest["kind"] == "image",
          "generation manifest/pin differs")
    graph = closure()
    _need(len(graph) == 29, "reviewed stage count differs")
    recipes = load_packages(Path(recipes_directory))
    bundle = verify_generation(provenance, selection)
    rows = _reconcile(manifest, recipes, graph, ROOT_STAGES, bundle["records"],
                      canonical_package_receipts)
    _need(_read_file(manifest_path, limit=64 * 1024 * 1024) == raw,
          "generation manifest changed during readback")
    return {
        "schema": "zog-resident-b-canonical-stage-reconciliation-v1",
        "generation_id": expected_generation,
        "rootfs_manifest_sha256": expected_manifest_sha256[7:],
        "generation_record": manifest["build_record"]["record"],
        "generation_project_id": provenance.project_id,
        "generation_host_id": provenance.host_id,
        "stage_count": len(rows), "stages": rows,
        "generation_accepted": False, "installation_accepted": False,
        "native_build_permitted": False, "service_activation_permitted": False,
    }
