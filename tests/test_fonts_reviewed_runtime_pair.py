"""Exact selected Fonts runtime pair; source-only, no native compilation."""
import importlib
import json
import os
from pathlib import Path
import subprocess
import sys

import pytest

from zog.image_build.configuration import configured_runner
from zog.image_build.runtime_requirements import (
    BOX_CONTROL, BUILD_RECORD, ROOT_CONTROL_PEER,
)

REPO = Path(__file__).resolve().parents[1]

def _checkout(name, descriptor, package):
    root = Path(os.environ["ZOG_FONTS_COMPANIONS"]) / name
    revision = subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip()
    assert revision == descriptor["validated_revision"]
    source = root / descriptor["source_subdir"]
    module = importlib.import_module(package)
    assert Path(module.__file__).resolve().is_relative_to(source.resolve())
    assert module.__version__ == descriptor["version"]
    return root

def test_exact_fonts_runtime_pair(tmp_path):
    if "ZOG_FONTS_COMPANIONS" not in os.environ:
        pytest.skip("dedicated exact-companion source lane")
    box = _checkout("box-control", BOX_CONTROL, "zog.box_control")
    record = _checkout("build-record", BUILD_RECORD, "zog.build_record")
    root = _checkout("root-control", ROOT_CONTROL_PEER, "zog.root_control")
    from zog.box_control.build_protocol import INHERITED_EXECUTION_CONTRACT
    from zog.box_control.runtime.root_control import RootControlSystemdTransport
    from zog.root_control.daemon import BUILD_RPC_CONTRACT
    assert INHERITED_EXECUTION_CONTRACT == BUILD_RPC_CONTRACT == ROOT_CONTROL_PEER["build_contract"]
    for name, expected in (
        ("zog.image_build.runtime_preflight", REPO / "src"),
        ("zog.box_control.project", box / "box-control/src"),
        ("zog.box_control.build_jobs", box / "box-control/src"),
        ("zog.root_control.build", root / "src"),
        ("zog.root_control.daemon", root / "src"),
    ):
        assert Path(importlib.import_module(name).__file__).resolve().is_relative_to(expected.resolve())

    # The producer's normal configured adapter selects the existing Project
    # and its state directory, with no operation, registration or fallback.
    project = tmp_path / "home" / "certbot-build-owner" / "certbot-seed"
    project.mkdir(parents=True)
    config = tmp_path / "controller.json"
    sock = tmp_path / "unused.sock"
    config.write_text(json.dumps(dict(
        project_root=str(project), socket_path=str(sock),
        startup_timeout_seconds=5, execution_timeout_seconds=30,
        termination_grace_seconds=2, wait_timeout_seconds=0,
        transport_timeout_seconds=10,
        resource_limits={"thread-count-maximum":2,"memory-maximum-bytes":256*1024*1024},
    )))
    runner = configured_runner(config, project / "state")
    control = runner.execute.control
    assert control.project.path == project
    assert control.project.state_dir == project / "state"
    assert isinstance(control.systemd_transport, RootControlSystemdTransport)
    assert control.systemd_transport.socket_path == sock
    for name in ("issue_build_request_id","register_build_root","inspect_build_root",
                 "submit_build_job","inspect_build_job","refresh_build_job",
                 "release_build_job","release_build_root"):
        assert callable(getattr(control, name))
    assert not (project / "state").exists() and not sock.exists()
    python = str(Path(sys.executable).resolve())
    command = [python,"-B","-m","zog.image_build.runtime_preflight",
               "--repository-root",str(REPO),"--python-executable",python,
               "--operation","pipeline.submit","--provenance","--controller",
               "--component-root","box-control="+str(box),
               "--component-root","build-record="+str(record)]
    result = subprocess.run(command, capture_output=True, text=True)
    report = json.loads(result.stdout)
    assert result.returncode == 0, report
    assert report["ready"] is True and report["mutation"] is False
    assert [r["validated_revision"] for r in report["checks"] if r["kind"]=="component"] == [
        BUILD_RECORD["validated_revision"], BOX_CONTROL["validated_revision"]]
    assert not (project / "state").exists() and not sock.exists()
