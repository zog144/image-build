"""Synthetic structural tests; no real canonical native generation or signer."""
import copy
import json
import sys
from pathlib import Path
from types import SimpleNamespace
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import reconcile_resident_b_stage_evidence as bridge
from zog.image_build.metadata import identity

def fixture():
    graph = {"tool": {"build": [], "runtime": []},
             "app": {"build": ["tool"], "runtime": []}}
    recipes = {}
    receipts = {}
    records = {}
    for name, edges in graph.items():
        recipe = SimpleNamespace(fingerprint=identity(name), integration={"stage": name},
            outputs=("usr/bin/" + name,), build_dependencies=tuple(edges["build"]),
            runtime_dependencies=(), test_dependencies=())
        recipes[name] = recipe
        dependencies = {d: receipts[d]["identity"] for d in edges["build"]}
        inputs = {"package": recipe.fingerprint, "dependencies": dependencies}
        outputs = [{"path": recipe.outputs[0], "kind": "file", "mode": 493,
                    "sha256": identity(name + "file")}]
        binding = {"output": name + "-output", "result": name + "-result"}
        receipts[name] = {"inputs": inputs, "outputs": outputs, "integration": recipe.integration,
                          "identity": identity({"inputs": inputs, "outputs": outputs}),
                          "provenance": binding}
        raw = bridge.canonical(outputs)
        records[binding["output"]] = {"kind": "package-output", "data": {"package": name,
            "attempt": name + "-attempt", "artifacts": [{"name": "package-output-inventory.json",
            "digest": bridge.digest(raw), "size": len(raw)}]}}
        records[binding["result"]] = {"kind": "attempt-result", "data": {
            "outcome": "succeeded", "attempt": name + "-attempt", "outputs": [binding["output"]]}}
        records[name + "-attempt"] = {"kind": "attempt-start", "data": {"inputs": name + "-inputs"}}
        records[name + "-inputs"] = {"kind": "build-inputs", "data": {"package": name,
            "dependencies": [receipts[d]["provenance"] for d in edges["build"]],
            "options": {"recipe_identity": recipe.fingerprint, "owner_inputs": identity(inputs),
                        "dependency_identities": json.dumps(dependencies)}}}
    manifest = {"inputs": {"recipes": {n: p.fingerprint for n, p in recipes.items()},
                           "targets": ["app"]},
                "packages": {"app": copy.deepcopy(receipts["app"])},
                "outputs": copy.deepcopy(receipts["app"]["outputs"])}
    return manifest, recipes, graph, ["app"], records, {
        n: bridge.canonical(r) for n, r in receipts.items()}

def test_runtime_and_reachable_build_only_are_distinct():
    rows = bridge._reconcile(*fixture())
    assert rows["tool"]["membership"] == "reachable-build-only"
    assert rows["app"]["membership"] == "installed-runtime"
    assert rows["app"]["dependencies"]["tool"]["provenance"]["output"] == "tool-output"

@pytest.mark.parametrize("change", ["foreign-stage", "unreachable", "foreign-recipe",
    "foreign-output", "foreign-dependency", "missing-output", "wrong-integration",
    "opaque-receipt", "extra-installed", "wrong-target", "unbound-inventory"])
def test_refuses_inconsistent_canonical_stage_claims(change):
    manifest, recipes, graph, targets, records, stage_bytes = fixture()
    if change == "foreign-stage":
        stage_bytes["app"] = stage_bytes["tool"]
    elif change == "unreachable":
        del records["tool-output"]
    elif change == "foreign-recipe":
        manifest["inputs"]["recipes"]["app"] = "foreign"
    elif change == "foreign-output":
        manifest["outputs"][0]["sha256"] = "foreign"
    elif change == "foreign-dependency":
        records["app-inputs"]["data"]["dependencies"] = []
    elif change == "missing-output":
        manifest["outputs"] = []
    elif change == "wrong-integration":
        recipes["app"].integration = {}
    elif change == "opaque-receipt":
        stage_bytes["tool"] = b"synthetic original receipt"
    elif change == "extra-installed":
        manifest["packages"]["tool"] = json.loads(stage_bytes["tool"])
    elif change == "wrong-target":
        manifest["inputs"]["targets"] = ["tool"]
    elif change == "unbound-inventory":
        records["tool-output"]["data"]["artifacts"][0]["digest"] = "foreign"
    with pytest.raises(ValueError, match="canonical stage bridge"):
        bridge._reconcile(manifest, recipes, graph, targets, records, stage_bytes)
