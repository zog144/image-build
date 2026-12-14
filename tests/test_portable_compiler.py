"""Actual ordinary pipeline using the imported compiler driver in hosted fixtures.

The driver is transferred and executed from the prepared compiler root. Host
cc1/assembler and host execution callback are intentional fixture dependencies;
this is not a native controller or self-hosting acceptance.
"""
import io
import json
import shutil
import subprocess
from pathlib import Path

import pytest

from zog.image_build import ImageBuild
from zog.image_build.errors import ImageBuildError
from zog.image_build.integrity import DEVELOPMENT, FULL
from zog.image_build.metadata import identity
from zog.image_build.portable_adoption import adopt, inspect_compiler_lineage
from zog.image_build.portable_generation import export
from zog.image_build.runner import BoxControlRunner, BuildExecutionResult
from test_portable_adoption import prepared, approve
from test_portable_import import paths, OWNER


def selected_fixture(tmp_path, policy=FULL):
    b, source, transfer, options = prepared(tmp_path, policy, compiler_fixture=True)
    approval, aid = approve(b, source, options)
    receipt = adopt(b, source.generation, approval=approval, expected_approval_id=aid)
    journal, target = paths(b, source.generation)
    calls = []
    cc1 = Path(subprocess.check_output(["cc", "-print-prog-name=cc1"], text=True).strip())
    assert cc1.is_absolute() and cc1.is_file()

    def execute(req):
        calls.append(req.command)
        compiler = req.root / "usr/bin/cc"
        assert compiler.is_file()
        assert compiler.read_bytes() == (target / "root/usr/bin/cc").read_bytes()
        if req.command[-1] == "build":
            src = req.source / "fixture.c"
            src.write_text("int imported_compiler_fixture(void) { return 42; }\n")
            subprocess.run([str(compiler), "-B" + str(cc1.parent) + "/", "-c", str(src),
                            "-o", str(req.source / "fixture.o")], check=True)
        elif req.command[-1] == "install":
            output = req.output / "usr/share/fixture"
            output.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(req.source / "fixture.o", output)
            dest = req.output / "usr/bin/cc"
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(compiler, dest)
        return BuildExecutionResult("fixture-runtime", "destination-"+req.command[-1], 0, True, "journal")

    config = dict(generation=source.generation, approval_id=aid)
    def reopen(**kwargs):
        return ImageBuild(package_dir=b.package_dir, state_dir=b.state,
                          provenance=b.provenance, integrity_policy=DEVELOPMENT,
                          runner=BoxControlRunner(execute=execute),
                          compiler_adoption=config, **kwargs)
    return reopen, b, source, target, receipt, calls


@pytest.mark.parametrize("policy", [FULL, DEVELOPMENT])
def test_imported_driver_ordinary_compile_and_descendant_lineage(tmp_path, monkeypatch, policy):
    reopen, b, source, target, receipt, calls = selected_fixture(tmp_path, policy)
    # Transfer hashing is already complete. Later development selection,
    # continuation and publication must not hash root filesystem inventories.
    import sys
    from zog.image_build import filesystem
    original_inventory = filesystem.inventory
    state = b.state / "image-build"
    def counted(root, *, content_hashes=True):
        path = Path(root)
        if path.is_relative_to(state) and any(p in ("generations", "publication") for p in path.parts):
            assert not content_hashes, "development generation root content rehash"
        return original_inventory(root, content_hashes=content_hashes)
    for module in tuple(sys.modules.values()):
        if getattr(module, "__name__", "").startswith("zog.image_build") and getattr(module, "inventory", None) is original_inventory:
            monkeypatch.setattr(module, "inventory", counted)
    builder = reopen()
    compiler = builder._select(target)
    assert compiler.generation == source.generation
    assert not (target.parent.parent / "active").exists()
    result = builder.ensure(["fixture"], toolchain=compiler)
    assert len(calls) == 2
    assert (result.root / "usr/share/fixture").read_bytes()[:4] == b"\x7fELF"
    assert result.generation != source.generation
    lineage = result.manifest["inputs"]["compiler_lineage"]
    assert lineage["adoption_receipt"] == identity(receipt)
    assert lineage["local_roots"] == []
    pointer = result.manifest["build_record"]
    assert [pointer["host_id"], pointer["project_id"]] == ["host-b","project-b"]
    assert (target.parent.parent / "active").resolve() == result.root.parent
    graph = b.provenance.store.bundle([pointer["record"], lineage["provenance_root"]])
    assembly_inputs = graph["records"][pointer["inputs"]]["data"]
    recipe = json.loads((b.provenance.root / "artifacts" / assembly_inputs["recipe"]["digest"][7:]).read_bytes())
    assert not any("security.selinux" in action for action in recipe["actions"])
    assert any(a["name"] == "compiler-adoption.json" for a in assembly_inputs["materials"])
    assert graph["records"][lineage["provenance_root"]]["data"]["generation_id"].startswith('["host-a","project-a",')
    for row in graph["records"].values():
        if row["kind"] == "attempt-start":
            owner = json.loads(row["data"]["attempt_id"])
            if owner[:2] == ["host-b","project-b"]:
                captured = graph["records"][row["data"]["inputs"]]["data"]
                assert any(a["name"] == "compiler-adoption.json" for a in captured["materials"])
    # Fresh builder and pipeline continuation re-open the exact approval.
    pid = next((b.state / "image-build/pipelines").iterdir()).name
    assert reopen().resume(pid).generation == result.generation
    assert len(calls) == 2
    descendant = reopen()._select(result.root.parent)
    second = reopen().ensure(["fixture"], toolchain=descendant)
    assert len(calls) == 4
    assert second.manifest["inputs"]["compiler_lineage"]["local_roots"] == [pointer["record"]]
    assert reopen()._select(second.root.parent).generation == second.generation
    report = inspect_compiler_lineage(reopen(), second.generation)
    assert report["lineage_roots"] == [pointer["record"], second.manifest["build_record"]["record"],
                                        lineage["provenance_root"]]
    with pytest.raises(ImageBuildError, match="explicit destination adoption"):
        b._select(second.root.parent)
    from zog.image_build.portable_generation import inspect, LINEAGE_FORMAT
    from zog.image_build.portable_import import import_generation, recover_import
    from zog.image_build.portable_adoption import inspect_adoption
    from zog.image_build.portable_retention import protected_generations
    from zog.image_build.provenance import Provenance
    # Transfer is an explicitly requested content-verification operation.
    monkeypatch.undo()
    stream = io.BytesIO()
    envelope = tmp_path/"out"
    transfer = export(reopen(), second.generation, envelope, stream, source_owner=OWNER)
    assert transfer["kind"] == LINEAGE_FORMAT
    assert transfer["lineage_roots"] == report["lineage_roots"]
    checked = inspect(envelope, expected_id=transfer["transfer_id"],
                      expected_source=["host-b","project-b"],
                      architecture=transfer["architecture"])
    assert checked["bundle"] == report["bundle"]
    assert checked["original_manifest"] == (second.root.parent/"manifest.json").read_bytes()
    state = tmp_path/"third"/"state"
    p = Provenance(state,host_id="host-c",project_id="project-c",pin=b.provenance.pin)
    third = ImageBuild(package_dir=b.package_dir,state_dir=state,provenance=p,
                       integrity_policy=DEVELOPMENT)
    stream.seek(0)
    opts = dict(expected_id=transfer["transfer_id"],destination_owner=OWNER)
    imported = import_generation(third,envelope,stream,expected_source=["host-b","project-b"],**opts)
    assert imported["lineage_roots"] == report["lineage_roots"]
    assert p.store.bundle(imported["lineage_roots"]) == report["bundle"]
    assert recover_import(third,second.generation,**opts) == imported
    with pytest.raises(ImageBuildError,match="custody-only"):
        inspect_adoption(third,second.generation,expected_transfer_id=transfer["transfer_id"],
                         destination_owner=OWNER,controller_peer=OWNER,installation={})
    assert protected_generations(third.state) == {second.generation}
    assert protected_generations(b.state) == {source.generation,second.generation}
    # Removing a historical root from an otherwise self-consistent transfer
    # descriptor must fail even if a new transfer identity is supplied.
    value = json.loads((envelope/"transfer.json").read_text())
    value["lineage_roots"].pop()
    value["transfer_id"] = identity({k:v for k,v in value.items() if k!="transfer_id"})
    (envelope/"transfer.json").write_text(json.dumps(value))
    with pytest.raises(ImageBuildError,match="lineage roots differ"):
        inspect(envelope,expected_id=value["transfer_id"],expected_source=["host-b","project-b"],
                architecture=transfer["architecture"])


def test_resume_and_selection_refuse_approval_substitution(tmp_path):
    reopen, b, source, target, receipt, calls = selected_fixture(tmp_path)
    builder = reopen()
    selection = builder._select(target)
    pipeline = builder.prepare_pipeline("image", selection, targets=["fixture"])
    path = b.state / "image-build/pipelines" / pipeline["pipeline_id"] / "pipeline.json"
    record = json.loads(path.read_text())
    record["compiler_lineage"]["manifest_sha256"] = "0"*64
    path.write_text(json.dumps(record))
    with pytest.raises(ImageBuildError, match="pipeline compiler lineage changed"):
        reopen().resume(pipeline["pipeline_id"])
    assert not calls
    with pytest.raises(ImageBuildError, match="explicit destination adoption"):
        b._select(target)
    with pytest.raises(ImageBuildError, match="exact prospective plan"):
        shared = reopen(compilation_environment="shared")
        shared.prepare_pipeline("image", shared._select(target), targets=["fixture"])
    with pytest.raises(ImageBuildError, match="direct imported generation activation"):
        reopen()._activate(selection, "active")


def test_imported_attempt_is_not_local_retry(tmp_path):
    reopen, b, source, target, _, calls = selected_fixture(tmp_path)
    b.provenance.retry_of = {"fixture": source.manifest["packages"]["fixture"]["provenance"]["result"]}
    builder = reopen()
    with pytest.raises(ImageBuildError, match="scope differs"):
        builder.ensure(["fixture"], toolchain=builder._select(target))
    assert not calls


@pytest.mark.parametrize("cut", ["before", "after"])
def test_adopted_publication_resume(tmp_path, monkeypatch, cut):
    from zog.image_build import engine
    reopen, b, source, target, _, calls = selected_fixture(tmp_path)
    real = engine._publish_generation_candidate
    def interrupted(candidate, destination):
        if cut == "after":
            real(candidate, destination)
        raise OSError("publication interruption")
    with monkeypatch.context() as m:
        m.setattr(engine, "_publish_generation_candidate", interrupted)
        builder = reopen()
        with pytest.raises(OSError, match="publication interruption"):
            builder.ensure(["fixture"], toolchain=builder._select(target))
    pipeline = next((b.state / "image-build/pipelines").iterdir()).name
    before = len(calls)
    result = reopen().resume(pipeline)
    assert result.manifest["inputs"]["compiler_lineage"]["adopted_generation"] == source.generation
    assert len(calls) == before


def test_staging_cannot_be_used_as_compiler(tmp_path, monkeypatch):
    from zog.image_build import engine
    reopen, b, source, target, _, calls = selected_fixture(tmp_path)
    def interrupted(candidate, destination):
        raise OSError("publication interruption")
    with monkeypatch.context() as m:
        m.setattr(engine, "_publish_generation_candidate", interrupted)
        builder = reopen()
        with pytest.raises(OSError):
            builder.ensure(["fixture"], toolchain=builder._select(target))
    candidate = next((b.state / "image-build/publication").iterdir())
    with pytest.raises(ImageBuildError, match="selection path differs"):
        reopen()._select(candidate)
    with pytest.raises(ImageBuildError, match="active pipeline"):
        reopen()._select(candidate, _publication_candidate=True)


def test_adopted_shared_plan_binds_unchanged_wire_and_imports_once(tmp_path):
    from dataclasses import replace
    from test_shared_compilation import FixtureController
    reopen, b, source, target, receipt, calls = selected_fixture(tmp_path)
    shared = reopen(compilation_environment="shared")
    selection = shared._select(target)
    callback = shared.runner.execute
    class Control(FixtureController):
        def execute_for_attempt(self, req, checkpoint):
            assert req.root == selection.root
            return callback(replace(req, root=self.root))
    control = Control(tmp_path, selection, DEVELOPMENT, "shared")
    shared.runner = BoxControlRunner(execute=control)
    plan = shared.plan_shared_open(["fixture"], toolchain=selection)
    assert plan["compiler_lineage"]["adoption_receipt"] == identity(receipt)
    wire = plan["opening"]
    assert set(wire) == {"operation","contract","pipeline_id","attempt_id","root_id",
                         "compiler_generation","compiler_root","compiler_manifest_identity",
                         "integrity_policy","package_order"}
    assert control.copies == 0
    with pytest.raises(ImageBuildError, match="exact prospective plan"):
        shared.ensure(["fixture"], toolchain=selection, shared_open_plan=wire)
    wrong = json.loads(json.dumps(plan))
    wrong["compiler_lineage"]["approval_id"] = "0"*64
    with pytest.raises(ImageBuildError, match="plan differs"):
        shared.ensure(["fixture"], toolchain=selection, shared_open_plan=wrong)
    assert control.copies == 0
    result = shared.ensure(["fixture"], toolchain=selection, shared_open_plan=plan)
    assert control.copies == 1 and control.integrated == ["fixture"] and len(calls) == 2
    assert result.manifest["inputs"]["compilation_environment"] == "shared"
    record = shared.inspect_pipeline(wire["pipeline_id"])
    assert record["shared_open_plan"] == wire and record["adopted_open_plan"] == plan
    assert shared.resume(wire["pipeline_id"]).generation == result.generation
    assert control.copies == 1
    path = shared._pipeline_directory(wire["pipeline_id"]) / "pipeline.json"
    record["adopted_open_plan"]["nonce"] = "0"*32
    path.write_text(json.dumps(record))
    with pytest.raises(ImageBuildError, match="plan differs"):
        shared.resume(wire["pipeline_id"])
    assert control.copies == 1


def test_completed_adopted_pipeline_cannot_return_another_valid_generation(tmp_path):
    reopen,b,source,target,_,calls=selected_fixture(tmp_path)
    builder=reopen()
    first=builder.ensure(["fixture"],toolchain=builder._select(target))
    pid=next((b.state/"image-build/pipelines").iterdir()).name
    second=reopen().ensure(["fixture"],toolchain=reopen()._select(first.root.parent))
    assert len(calls)==4
    path=builder._pipeline_directory(pid)/"pipeline.json"
    record=json.loads(path.read_text())
    assert reopen().resume(pid).generation==first.generation
    for wrong in (source.generation,second.generation):
        path.write_text(json.dumps(dict(record,generation=wrong)))
        with pytest.raises(ImageBuildError,match="adopted pipeline output binding differs"):
            reopen().resume(pid)
        assert len(calls)==4
    path.write_text(json.dumps(record))
    assert reopen().resume(pid).generation==first.generation
    # Same compiler and targets but a new pipeline must own its own assembly.
    third=reopen().ensure(["fixture"],toolchain=reopen()._select(target))
    assert third.generation!=first.generation and len(calls)==6
