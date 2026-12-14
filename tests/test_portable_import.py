"""Destination publication and fault recovery with actual producer records."""
import io
import os
from pathlib import Path

import pytest

from zog.image_build import ImageBuild
from zog.image_build.engine import read_selection
from zog.image_build.errors import ImageBuildError
from zog.image_build.integrity import DEVELOPMENT, FULL, FINAL
from zog.image_build.provenance import Provenance
from zog.image_build import portable_import as migration
from test_portable_generation import make_transfer, OWNER, SCOPE


def fixture(tmp_path, policy=FULL, maximum=10, ordinary=False, compiler_fixture=False):
    source, selection, envelope, data, transfer = make_transfer(tmp_path, policy, ordinary=ordinary, compiler_fixture=compiler_fixture)
    state = tmp_path / "destination" / "state"
    state.mkdir(parents=True)
    pin = Provenance.capture_pin(state, source.original, repository="fixture:catalogue",
                                revision="1"*40, repository_path="pins/2026-10-01/commit-pin.py")
    p = Provenance(state, host_id="host-b", project_id="project-b", pin=pin)
    builder = ImageBuild(package_dir=source.builder.package_dir, state_dir=state,
                         provenance=p, integrity_policy=DEVELOPMENT, maximum_generations=maximum)
    opts = dict(expected_id=transfer["transfer_id"], destination_owner=OWNER)
    return builder, selection, envelope, data, transfer, opts


def paths(builder, generation):
    base = builder.state / "image-build"
    return base / "imports" / generation, base / "generations" / generation


def invoke(builder, envelope, data, opts):
    return migration.import_generation(builder, envelope, io.BytesIO(data),
                                       expected_source=SCOPE, **opts)


@pytest.mark.parametrize("policy", [FULL, DEVELOPMENT, FINAL])
def test_destination_publication_preserves_original_graph_and_is_not_adopted(tmp_path, policy):
    b, source, envelope, data, transfer, opts = fixture(tmp_path, policy)
    receipt = invoke(b, envelope, data, opts)
    journal, target = paths(b, source.generation)
    assert receipt["source_scope"] == list(SCOPE)
    assert receipt["destination"]["scope"] == ["host-b", "project-b"]
    assert receipt["original_policy"] == policy
    assert receipt["adoption"] == "not-adopted"
    assert receipt["directory_inode"] == [target.stat().st_dev, target.stat().st_ino]
    assert (target / "manifest.json").read_bytes() == (source.root.parent / "manifest.json").read_bytes()
    assert (target / "root/usr/share/fixture").read_bytes() == (source.root / "usr/share/fixture").read_bytes()
    assert not (journal / source.generation).exists()
    bundle = b.provenance.store.bundle([receipt["provenance_root"]])
    assert bundle["records"][receipt["provenance_root"]]["data"]["generation_id"].startswith('["host-a","project-a",')
    assert all((b.provenance.root / "artifacts" / a["digest"][7:]).exists()
               for a in transfer["artifacts"] if a["transfer"] == "included")
    assert not (target.parent.parent / "active").exists()
    selected = read_selection(target, integrity_policy=DEVELOPMENT)
    with pytest.raises(ImageBuildError, match="explicit destination adoption"):
        b._select(target)
    with pytest.raises(ImageBuildError, match="explicit destination adoption"):
        b._activate(selected, "active")
    plain = ImageBuild(package_dir=b.package_dir, state_dir=b.state, integrity_policy=DEVELOPMENT)
    with pytest.raises(ImageBuildError, match="explicit destination adoption"):
        plain._select(target)
    # Exact duplicate does not consume any root bytes.
    assert invoke(b, envelope, b"", opts) == receipt
    assert migration.recover_import(b, source.generation, **opts) == receipt
    with pytest.raises(ImageBuildError, match="cannot be retired"):
        migration.retire_import(b, source.generation, **opts)


@pytest.mark.parametrize("cut", ["before-rename", "after-rename", "after-checkpoint"])
def test_recover_verified_import_without_retransfer(tmp_path, monkeypatch, cut):
    b, source, envelope, data, transfer, opts = fixture(tmp_path, DEVELOPMENT)
    real = migration._publish_generation_candidate
    real_write = migration.write_json
    def publish(candidate, target):
        if cut == "after-rename":
            real(candidate, target)
        raise OSError("controlled publication interruption")
    def write(path, value):
        real_write(path, value)
        if Path(path).name == "verified.json":
            raise OSError("controlled publication interruption")
    with monkeypatch.context() as m:
        if cut == "after-checkpoint":
            m.setattr(migration, "write_json", write)
        else:
            m.setattr(migration, "_publish_generation_candidate", publish)
        with pytest.raises(OSError, match="controlled publication"):
            invoke(b, envelope, data, opts)
    journal, target = paths(b, source.generation)
    assert (journal / "verified.json").is_file()
    assert target.exists() == (cut == "after-rename")
    def never(*args, **kwargs):
        pytest.fail("verified import recovery must not receive another root")
    monkeypatch.setattr(migration, "receive_root", never)
    receipt = migration.recover_import(b, source.generation, **opts)
    assert target.exists() and receipt["adoption"] == "not-adopted"


def test_interrupted_unverified_import_retire_and_retry(tmp_path, monkeypatch):
    b, source, envelope, data, transfer, opts = fixture(tmp_path, DEVELOPMENT)
    with pytest.raises(ImageBuildError):
        invoke(b, envelope, data[:-100], opts)
    journal, target = paths(b, source.generation)
    assert (journal / source.generation).exists()
    assert not target.exists()
    with pytest.raises(ImageBuildError, match="no durable verified"):
        migration.recover_import(b, source.generation, **opts)
    with pytest.raises(ImageBuildError, match="retire staging"):
        invoke(b, envelope, data, opts)
    real = migration.os.rename
    def lost_reply(a, z):
        real(a, z)
        if Path(z).name.startswith("retired-"):
            raise OSError("lost retirement reply")
    with monkeypatch.context() as m:
        m.setattr(migration.os, "rename", lost_reply)
        with pytest.raises(OSError, match="lost retirement"):
            migration.retire_import(b, source.generation, **opts)
    assert (journal / "retirement.json").exists()
    result = migration.retire_import(b, source.generation, **opts)
    assert result["status"] == "retired"
    assert list(journal.glob("retirement-*.json"))
    assert not (journal / source.generation).exists()
    assert invoke(b, envelope, data, opts)["generation"] == source.generation


def test_capacity_and_existing_target_refusal(tmp_path):
    b, source, envelope, data, transfer, opts = fixture(tmp_path, maximum=1)
    journal, target = paths(b, source.generation)
    target.parent.mkdir(parents=True, exist_ok=True)
    other = target.parent / ("0"*64)
    other.mkdir()
    with pytest.raises(ImageBuildError, match="capacity reached"):
        invoke(b, envelope, data, opts)
    assert not journal.exists() and not target.exists()
    other.rmdir()
    target.mkdir()
    with pytest.raises(ImageBuildError, match="already exists"):
        invoke(b, envelope, data, opts)
    assert not journal.exists()


def test_ordinary_publication_candidate_refusal(tmp_path):
    b, source, envelope, data, transfer, opts = fixture(tmp_path)
    journal, target = paths(b, source.generation)
    candidate = target.parent.parent / "publication" / source.generation
    candidate.mkdir(parents=True)
    with pytest.raises(ImageBuildError, match="ordinary generation publication"):
        invoke(b, envelope, data, opts)
    assert candidate.exists() and not journal.exists()


@pytest.mark.parametrize("damage", ["receipt", "manifest", "inode", "evidence", "destination-scope"])
def test_verified_import_recovery_refuses_changed_custody(tmp_path, damage):
    b, source, envelope, data, transfer, opts = fixture(tmp_path)
    receipt = invoke(b, envelope, data, opts)
    journal, target = paths(b, source.generation)
    if damage == "receipt":
        (target / migration.RECEIPT).write_text("{}")
    elif damage == "manifest":
        (target / "manifest.json").write_text("{}")
    elif damage == "inode":
        (target / "root").rename(target / "old-root")
        (target / "root").mkdir()
    elif damage == "evidence":
        asset = next(a for a in transfer["artifacts"] if a["role"] == "required")
        (b.provenance.root / "artifacts" / asset["digest"][7:]).write_bytes(b"changed")
    else:
        b.provenance.host_id = "wrong-host"
    with pytest.raises(ImageBuildError):
        migration.recover_import(b, source.generation, **opts)
    assert target.exists()
    assert not (target.parent.parent / "active").exists()


def test_wrong_transfer_cannot_recover_or_retire(tmp_path):
    b, source, envelope, data, transfer, opts = fixture(tmp_path)
    with pytest.raises(ImageBuildError):
        invoke(b, envelope, data[:-100], opts)
    opts["expected_id"] = "0"*64
    with pytest.raises(ImageBuildError, match="recovery identity"):
        migration.recover_import(b, source.generation, **opts)
    with pytest.raises(ImageBuildError, match="recovery identity"):
        migration.retire_import(b, source.generation, **opts)
