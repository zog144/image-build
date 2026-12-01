#!/usr/bin/env python3
"""Materialize the real selected 29-stage source closure, never native authority."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from zog.image_build.metadata import load_packages, order, identity
from zog.image_build.recipe_snapshots import _materialize_one
from zog.image_build.errors import ImageBuildError
from verify_resident_b_native_input_closure import ROOT_STAGES, closure, verify

def entry(stage):
    if stage.endswith("-final"):
        project, leaf = stage[:-6], "final"
    elif stage.endswith("-build"):
        project, leaf = "build-environment", stage[:-6]
    elif stage.endswith("-environment"):
        project, leaf = "build-environment", stage[:-12]
    else:
        raise ValueError("unsupported stage " + stage)
    return {"id": stage, "project": project, "recipe": project + "/stages/" + leaf}

def materialize_selected(destination, catalogue=ROOT/"project/package"):
    verify()
    graph = closure()
    assert len(graph) == 29
    destination = Path(destination)
    destination.mkdir(parents=True, exist_ok=True)
    errors = []
    for stage in graph:
        try:
            _materialize_one(Path(catalogue).resolve(), destination, entry(stage))
            from zog.image_build.metadata import load_package
            load_package(destination/stage)
        except (ImageBuildError, OSError, ValueError, TypeError) as exc:
            errors.append(stage + ": " + str(exc))
    if errors:
        raise ValueError("canonical recipe admission failed:\n" + "\n".join(errors))
    packages = load_packages(destination)
    assert set(packages) == set(graph)
    assert set(order(packages, ROOT_STAGES)) == set(graph)
    runtime = set(order(packages, ROOT_STAGES, runtime_only=True))
    stages = {}
    for name, package in sorted(packages.items()):
        assert sorted(package.build_dependencies) == graph[name]["build"]
        assert sorted(package.runtime_dependencies) == graph[name]["runtime"]
        assert not package.test_dependencies
        assert package.licensing is not None
        stages[name] = {
            "recipe_fingerprint": package.fingerprint,
            "membership": "installed-runtime" if name in runtime else "reachable-build-only",
            "license_status": package.licensing["status"],
        }
    # Repeat materialization against the same destination to test recovery.
    for stage in graph:
        _materialize_one(Path(catalogue).resolve(), destination, entry(stage))
    assert {n:p.fingerprint for n,p in load_packages(destination).items()} == {
        n:r["recipe_fingerprint"] for n,r in stages.items()}
    return {"schema": "zog-resident-b-canonical-source-fingerprints-v1",
            "stage_count": len(stages), "graph_sha256": identity(graph),
            "stages": stages, "native_build_permitted": False,
            "installation_accepted": False, "redistribution_authorized": False}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as directory:
        result = materialize_selected(Path(directory)/"recipes")
    result["producer_revision"] = subprocess.check_output(["git","-C",str(ROOT),"rev-parse","HEAD"],text=True).strip()
    args.output.write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
    print("CANONICAL_RECIPE_FINGERPRINTS",json.dumps(result,sort_keys=True))

if __name__ == "__main__":
    main()
