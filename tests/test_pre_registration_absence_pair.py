"""Task #53: real producer/client/daemon, no actual build or PID1 call."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
import os
import socket
from threading import BoundedSemaphore, Event, Thread
from types import SimpleNamespace

import pytest

from zog.box_control.api import BoxControl
from zog.box_control.build_jobs import BuildJobs
from zog.box_control.durability import replace_json
from zog.box_control.errors import ProjectBusy, RecoveryRequired
from zog.box_control.locking import ProjectLock
from zog.box_control.project import Project
from zog.box_control.runtime.root_control import RootControlSystemdTransport
from zog.image_build.errors import ImageBuildError
from zog.root_control.build import BuildBackend
from zog.root_control.daemon import RootControlDaemon
from zog.root_control.protocol import decode
from zog.root_control.systemd import BusctlSystemdBackend

from test_boot_a_inherited_peer_v2 import _adapter, _request


@pytest.fixture
def pair(tmp_path):
    assert (os.geteuid(), os.getegid()) == (0, 0), "must exercise real kernel root peer"
    project = tmp_path / "certbot-seed"
    project.mkdir()
    backend = BuildBackend(BusctlSystemdBackend(), tmp_path / "privileged")
    path = tmp_path / "controller.sock"
    daemon = RootControlDaemon(path)
    daemon.build = backend
    calls, errors = [], []
    done = Event()
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as server:
        server.bind(str(path))
        server.listen(8)
        server.settimeout(0.2)
        with ThreadPoolExecutor(max_workers=1) as mutation, ThreadPoolExecutor(max_workers=2) as readers:
            workers = (mutation, readers)
            slots = (BoundedSemaphore(8), BoundedSemaphore(2))
            def serve():
                try:
                    while not done.is_set():
                        try:
                            conn, _ = server.accept()
                        except socket.timeout:
                            continue
                        peer = daemon._kernel_peer(conn)
                        assert peer == (0, 0)
                        request = decode(conn)
                        calls.append(request["operation"])
                        # Real daemon dispatch selects the serialized mutation lane.
                        assert request["operation"] == "build_registration_absence"
                        daemon._dispatch(conn, request, workers, slots, peer=peer)
                except BaseException as exc:
                    errors.append(exc)
            thread = Thread(target=serve, daemon=True)
            thread.start()
            try:
                control = BoxControl(Project(project),
                    systemd_transport=RootControlSystemdTransport(path, timeout_seconds=2),
                    mutation_lock_timeout_seconds=0)
                yield SimpleNamespace(control=control, backend=backend, calls=calls, path=path)
            finally:
                done.set()
                thread.join(timeout=5)
                assert not thread.is_alive() and not errors


def before_registration(pair):
    project = pair.control.project
    package = project.state_dir / "image-build/attempts/fresh/pkg"
    request = _request(package)
    adapter = _adapter(pair.control)
    checkpoint = package / "compile.controller.json"
    # Genuine admission failure before BuildJobs.register is reached. No
    # mock BoxControl, registration status, backend, credentials or response.
    with ProjectLock(project.lock_file):
        with pytest.raises(ProjectBusy):
            adapter.execute_for_attempt(request, checkpoint)
    resource_path = package / "controller-resources.json"
    original = resource_path.read_bytes()
    record = json.loads(original)
    rid = record["resource_id"]
    assert not BuildJobs(pair.control).path("resource:" + rid).exists()
    assert not list(package.glob("*.controller.json"))
    assert not (project.state_dir / "build-request-identity.json").exists()
    assert not pair.calls
    return package, request, adapter, rid, original


def test_real_client_daemon_two_layer_absence_and_no_replay(pair):
    package, request, adapter, rid, original = before_registration(pair)
    adapter.release_resources(package)
    assert json.loads((package / "controller-released.json").read_text()) == {
        "resource_id": rid, "execution_contract": "zog-build-inherited-peer-v2",
        "disposition": "never-registered"}
    assert (package / "controller-resources.json").read_bytes() == original
    assert not BuildJobs(pair.control).path("resource:" + rid).exists()
    assert not pair.backend.resource_path(pair.control.project.path, rid).exists()
    assert not list(package.glob("*.controller.json"))
    assert not (pair.control.project.state_dir / "build-request-identity.json").exists()
    assert pair.calls == ["build_registration_absence"]
    adapter.release_resources(package)
    with pytest.raises(ImageBuildError, match="refusing execution replay"):
        adapter.execute_for_attempt(request, package / "compile.controller.json")
    assert pair.calls == ["build_registration_absence"]


@pytest.mark.parametrize("evidence", ["orphan-root", "orphan-job", "empty-tree", "pending-privileged",
                                      "local-pending", "local-marker", "local-job", "offline"])
def test_unproven_absence_holds_without_cleanup(pair, evidence):
    package, request, adapter, rid, original = before_registration(pair)
    project = pair.control.project
    store = BuildJobs(pair.control)
    remote = pair.backend.resource_path(project.path, rid)
    if evidence.startswith("orphan") or evidence == "empty-tree":
        remote.mkdir(parents=True)
        if evidence == "orphan-root":
            (remote / "root").mkdir()
        elif evidence == "orphan-job":
            (remote / "jobs").mkdir()
            (remote / "jobs" / "orphan.json").write_text("{}")
    elif evidence == "pending-privileged":
        remote.parent.mkdir(parents=True)
        (remote.parent / (rid + ".forget.json.test.pending")).write_text("{}")
    elif evidence == "local-pending":
        store.resources.mkdir(parents=True)
        (store.resources / (rid + ".json.test.pending")).write_text("{}")
    elif evidence == "local-marker":
        replace_json(store.marker, {"schema": 3, "build_entity": "resource:" + rid, "preparing": True})
    elif evidence == "local-job":
        job_id = "f" * 32
        replace_json(store.path("job:" + job_id), {
            "schema": 1, "entity": "job:" + job_id,
            "request": {"build_root_id": rid}})
    else:
        pair.control.systemd_transport = RootControlSystemdTransport(
            pair.path.with_name("unavailable.sock"), timeout_seconds=1)
    with pytest.raises(RecoveryRequired, match="pre-job registration unresolved"):
        adapter.release_resources(package)
    assert not (package / "controller-released.json").exists()
    assert (package / "controller-resources.json").read_bytes() == original
    assert not store.path("resource:" + rid).exists()
    assert not list(package.glob("*.controller.json"))
    assert pair.calls == (["build_registration_absence"] if evidence in
        {"orphan-root", "orphan-job", "empty-tree", "pending-privileged"} else [])
    if evidence in {"orphan-root", "orphan-job", "empty-tree"}:
        assert remote.is_dir()
    if evidence == "local-marker":
        assert store.marker.is_file()



def test_marker_rename_then_parent_fsync_failure_requires_retry_barrier(
    pair, monkeypatch,
):
    """#53: visible never-registered marker is NOT itself durable release.

    Actual BoxControl absence and root-control SO_PEERCRED RPC are exercised
    once. Simulate a crash at exactly the window after os.replace() and
    before the parent-directory fsync, including one failed retry barrier.
    """
    from zog.box_control import durability
    from zog.box_control.errors import PersistenceError

    package, request, adapter, rid, original_resource = before_registration(pair)
    marker = package / "controller-released.json"
    sync = durability.synchronize_directory
    failures = [2]
    barriers = []

    def fail_after_rename(path):
        path = Path(path)
        if path == package and marker.is_file():
            barriers.append(path)
            if failures[0]:
                failures[0] -= 1
                raise PersistenceError("injected after-rename directory fsync failure")
        return sync(path)

    monkeypatch.setattr(durability, "synchronize_directory", fail_after_rename)

    with pytest.raises(PersistenceError, match="after-rename"):
        adapter.release_resources(package)
    assert json.loads(marker.read_text()) == {
        "resource_id": rid,
        "execution_contract": "zog-build-inherited-peer-v2",
        "disposition": "never-registered",
    }
    assert package.joinpath("controller-resources.json").read_bytes() == original_resource
    assert pair.calls == ["build_registration_absence"]
    assert failures == [1]

    # The matching marker is present but its directory barrier can STILL fail.
    # There is no second RPC, registration, job, privileged release or cleanup.
    with pytest.raises(PersistenceError, match="after-rename"):
        adapter.release_resources(package)
    assert pair.calls == ["build_registration_absence"]
    assert failures == [0]

    # Revisit the same exact marker and finally make the parent durable.
    adapter.release_resources(package)
    assert len(barriers) == 3
    assert pair.calls == ["build_registration_absence"]
    assert not list(package.glob("*.controller.json"))
    assert not BuildJobs(pair.control).path("resource:" + rid).exists()
    assert not pair.backend.resource_path(pair.control.project.path, rid).exists()
    assert package.joinpath("controller-resources.json").read_bytes() == original_resource
    with pytest.raises(ImageBuildError, match="refusing execution replay"):
        adapter.execute_for_attempt(request, package / "compile.controller.json")


def test_pipeline_retry_after_renamed_marker_waits_for_fsync_before_completion(
    pair, monkeypatch,
):
    """Real pipeline traversal cannot finish while the marker barrier fails."""
    from contextlib import nullcontext
    from zog.box_control import durability
    from zog.box_control.errors import PersistenceError
    from zog.image_build.filesystem import write_json
    from zog.image_build.pipeline import PipelineMixin

    package, request, adapter, rid, original_resource = before_registration(pair)
    state = pair.control.project.state_dir
    pipeline_id = "d" * 32
    pipeline_record = state / "image-build/pipelines" / pipeline_id / "pipeline.json"

    class OriginalPipeline(PipelineMixin):
        def __init__(self, state, adapter):
            self.state = state
            self.runner = SimpleNamespace(execute=adapter)

        def locked(self):
            return nullcontext()

        def _policy(self):
            return {"source-only": "real-socket-prejob-registration"}

    pipeline = OriginalPipeline(state, adapter)
    write_json(pipeline_record, {
        "schema": 1, "pipeline_id": pipeline_id,
        "policy": pipeline._policy(), "status": "pending",
        "attempts": {"image": "fresh"},
    })
    marker = package / "controller-released.json"
    sync = durability.synchronize_directory
    failures = [1]
    barriers = []

    def post_rename_barrier(path):
        path = Path(path)
        if path == package and marker.is_file():
            barriers.append(path)
            if failures[0]:
                failures[0] -= 1
                raise PersistenceError("simulated post-rename directory barrier")
        return sync(path)

    monkeypatch.setattr(durability, "synchronize_directory", post_rename_barrier)
    with pytest.raises(PersistenceError, match="post-rename"):
        pipeline.release_pipeline(pipeline_id)
    assert json.loads(pipeline_record.read_text())["status"] == "pending"
    assert marker.is_file()  # visible but fsync unproved
    assert not (state / "image-build/attempts/fresh/status.json").exists()
    assert pair.calls == ["build_registration_absence"]
    assert package.joinpath("controller-resources.json").read_bytes() == original_resource

    result = pipeline.release_pipeline(pipeline_id)
    assert result["status"] == "released"
    assert result["released"] is True
    assert len(barriers) == 2
    assert json.loads(pipeline_record.read_text())["status"] == "released"
    assert json.loads((state / "image-build/attempts/fresh/status.json").read_text())[
        "status"] == "released"
    assert (package / "retained-output.json").is_file()
    assert package.joinpath("controller-resources.json").read_bytes() == original_resource
    assert pair.calls == ["build_registration_absence"]
    assert pipeline.release_pipeline(pipeline_id)["status"] == "released"
    assert pair.calls == ["build_registration_absence"]
