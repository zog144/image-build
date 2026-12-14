"""Actual producer graph portability, no destination authority or activation."""
import io
import hashlib
import json
import os

import pytest
from zog.build_record import canonical
from zog.image_build import ImageBuild
from zog.image_build.errors import ImageBuildError
from zog.image_build.integrity import FULL, DEVELOPMENT, FINAL
from zog.image_build.metadata import identity
from zog.image_build.portable_generation import export, inspect, receive
from test_provenance import Scenario

OWNER = (os.geteuid(), os.getegid())
SCOPE = ("host-a", "project-a")


def make_transfer(tmp_path, policy=FULL, include_archives=False, ordinary=False, compiler_fixture=False):
    project = tmp_path / "source"
    project.mkdir()
    s = Scenario(project)
    if policy != FULL:
        s.builder = ImageBuild(package_dir=s.builder.package_dir, state_dir=s.builder.state,
                               runner=s.builder.runner, provenance=s.provenance, integrity_policy=policy)
    if compiler_fixture:
        import shutil
        from zog.image_build.runner import BoxControlRunner
        (s.builder.package_dir / "fixture/produce-manifest.py").write_text(
            repr(["usr/share/fixture", "usr/bin/cc"]))
        original = s.builder.runner.execute
        def execute(req):
            result = original(req)
            if req.command[-1] == "install":
                dest = req.output / "usr/bin/cc"
                dest.parent.mkdir(parents=True)
                shutil.copy2(shutil.which("cc"), dest, follow_symlinks=True)
            return result
        s.builder.runner = BoxControlRunner(execute=execute)
    if ordinary:
        from test_generation_provenance import promoted_fixture
        result = s.builder.ensure(["fixture"], toolchain=promoted_fixture(s))
    else:
        result = s.builder.verify_seed(["fixture"], host_bootstrap=s.seed)
    directory = tmp_path / "transfer"
    stream = io.BytesIO()
    descriptor = export(s.builder, result.generation, directory, stream,
                        source_owner=OWNER, include_archives=include_archives)
    return s, result, directory, stream.getvalue(), descriptor


def args(descriptor):
    return dict(expected_id=descriptor["transfer_id"], expected_source=SCOPE,
                architecture=descriptor["architecture"])


@pytest.mark.parametrize("policy", [FULL, DEVELOPMENT, FINAL])
def test_original_graph_and_manifest_preserved(tmp_path, policy):
    s, result, directory, payload, descriptor = make_transfer(tmp_path, policy)
    assert descriptor["original_policy"] == policy
    assert (directory / "manifest.json").read_bytes() == (result.root.parent / "manifest.json").read_bytes()
    original = s.provenance.store.bundle([result.manifest["build_record"]["record"]])
    assert (directory / "records.json").read_bytes() == canonical(original)
    checked = inspect(directory, **args(descriptor))
    assert checked["bundle"] == original
    assert checked["manifest"] == result.manifest
    assert checked["root_verification"] == "not-checked"
    assert checked["adoption"] == "not-adopted"
    assert checked["provenance_report"]["authenticity"] == "not-verified"
    omitted = [a for a in descriptor["artifacts"] if a["transfer"] == "omitted-unavailable"]
    assert omitted and all(a["role"] == "archive-only" for a in omitted)
    assert all(not (directory / "artifacts" / a["digest"][7:]).exists() for a in omitted)
    statuses = {a["digest"]: a["status"] for a in checked["provenance_report"]["artifact_verification"]}
    assert all(statuses[a["digest"]] == "not-provided" for a in omitted)
    destination = tmp_path / "different-project"
    destination.mkdir()
    staged = receive(directory, io.BytesIO(payload), destination / "root",
                     destination_owner=OWNER, **args(descriptor))
    assert staged["root_verification"] == "transfer-verified"
    assert staged["adoption"] == "not-adopted"
    assert staged["transfer"]["original_policy"] == policy
    assert (destination / "root/usr/share/fixture").read_bytes() == (result.root / "usr/share/fixture").read_bytes()
    assert not (destination / "active").exists()
    assert not (destination / "build-record").exists()


def test_optional_archive_inclusion(tmp_path):
    _, _, directory, _, descriptor = make_transfer(tmp_path, include_archives=True)
    assert all(a["transfer"] == "included" for a in descriptor["artifacts"])
    report = inspect(directory, **args(descriptor))["provenance_report"]
    assert all(a["status"] == "verified" for a in report["artifact_verification"])


@pytest.mark.parametrize("damage", ["artifact", "missing", "extra", "graph", "manifest", "scope", "architecture", "identity", "symlink", "omission"])
def test_refusal_before_root_creation(tmp_path, damage):
    _, _, directory, payload, descriptor = make_transfer(tmp_path)
    options = args(descriptor)
    asset = next(a for a in descriptor["artifacts"] if a["role"] == "required")
    path = directory / "artifacts" / asset["digest"][7:]
    if damage == "artifact":
        path.write_bytes(b"tampered")
    elif damage == "missing":
        path.unlink()
    elif damage == "extra":
        (directory / "controller-jobs.json").write_text("{}")
    elif damage == "graph":
        (directory / "records.json").write_bytes(b"{}")
    elif damage == "manifest":
        (directory / "manifest.json").write_bytes(b"{}")
    elif damage == "scope":
        options["expected_source"] = ["host-b", "project-b"]
    elif damage == "architecture":
        options["architecture"] = "aarch64" if descriptor["architecture"] != "aarch64" else "x86_64"
    elif damage == "identity":
        options["expected_id"] = "0" * 64
    elif damage == "symlink":
        path.unlink()
        path.symlink_to(directory / "manifest.json")
    else:
        # Even an independently authorized new envelope cannot omit evidence
        # used by a required edge of the original graph.
        asset["transfer"] = "omitted-unavailable"
        path.unlink()
        descriptor.pop("transfer_id")
        descriptor["transfer_id"] = identity(descriptor)
        (directory / "transfer.json").write_text(json.dumps(descriptor))
        options = args(descriptor)
    with pytest.raises(ImageBuildError):
        receive(directory, io.BytesIO(payload), tmp_path / "unpublished",
                destination_owner=OWNER, **options)
    assert not (tmp_path / "unpublished").exists()


def test_corrupt_root_after_valid_envelope(tmp_path):
    _, _, directory, payload, descriptor = make_transfer(tmp_path, DEVELOPMENT)
    with pytest.raises(ImageBuildError):
        receive(directory, io.BytesIO(payload[:-100]), tmp_path / "unpublished",
                destination_owner=OWNER, **args(descriptor))
    # Caller-owned incomplete staging may remain, but never a publication or receipt.
    assert not (tmp_path / "active").exists()


def reauthorize(directory, descriptor):
    body = {k: v for k, v in descriptor.items() if k != "transfer_id"}
    descriptor["transfer_id"] = identity(body)
    (directory / "transfer.json").write_text(json.dumps(descriptor))
    return args(descriptor)


@pytest.mark.parametrize("damage", ["missing-record", "foreign-claim", "root-descriptor"])
def test_consistent_transfer_identity_does_not_waive_original_contract(tmp_path, damage):
    _, _, directory, _, descriptor = make_transfer(tmp_path)
    if damage == "missing-record":
        bundle = json.loads((directory / "records.json").read_bytes())
        bundle["records"].pop(descriptor["provenance_root"])
        raw = canonical(bundle)
        (directory / "records.json").write_bytes(raw)
        descriptor["graph_sha256"] = hashlib.sha256(raw).hexdigest()
    elif damage == "foreign-claim":
        manifest = json.loads((directory / "manifest.json").read_bytes())
        manifest["build_record"]["host_id"] = "different-origin"
        raw = json.dumps(manifest).encode()
        (directory / "manifest.json").write_bytes(raw)
        descriptor.update(source_scope=["different-origin", SCOPE[1]],
                          manifest_sha256=hashlib.sha256(raw).hexdigest(),
                          manifest_identity=identity(manifest))
    else:
        descriptor["root"]["bytes"] = -1
    options = reauthorize(directory, descriptor)
    options["expected_source"] = descriptor["source_scope"]
    with pytest.raises(ImageBuildError):
        inspect(directory, **options)
