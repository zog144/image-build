"""Public entry-point integration; no protected controller or Host access."""
import hashlib
import json
import sys

import pytest

from zog.image_build.__main__ import main
from zog.image_build.errors import ImageBuildError
from zog.image_build.metadata import identity
from zog.image_build.provenance import Provenance
from zog.image_build.portable_retention import protected_generations
from test_portable_generation import make_transfer, OWNER


def test_public_portability_commands(tmp_path, monkeypatch, capsys):
    source, selection, _, _, _ = make_transfer(tmp_path, ordinary=True)
    owner = ":".join(str(n) for n in OWNER)
    source_cfg = tmp_path/"source-provenance.json"
    source_cfg.write_text(json.dumps(source.provenance.configuration()))
    state = tmp_path/"destination"/"state"
    destination = Provenance(state,host_id="host-b",project_id="project-b",pin=source.provenance.pin)
    dest_cfg = tmp_path/"dest-provenance.json"
    dest_cfg.write_text(json.dumps(destination.configuration()))
    def run(*args, src=False, adoption=None):
        argv = ["image-build","--package-dir",str(source.builder.package_dir),
                "--state-dir",str(source.builder.state if src else state),
                "--provenance-config",str(source_cfg if src else dest_cfg),
                "--integrity-policy","development"]
        if adoption is not None:
            argv += ["--compiler-adoption",str(adoption)]
        monkeypatch.setattr(sys,"argv",argv+list(map(str,args)))
        main()
        output = capsys.readouterr()
        assert not output.err
        return json.loads(output.out)
    envelope, payload = tmp_path/"cli-transfer", tmp_path/"cli-root.tar"
    transfer = run("generation-export",selection.generation,envelope,payload,
                   "--source-owner",owner,src=True)
    scope = ["--expected-transfer-id",transfer["transfer_id"],
             "--source-host","host-a","--source-project","project-a"]
    checked = run("generation-inspect",envelope,*scope,"--architecture",transfer["architecture"])
    assert checked["root_verification"] == "not-checked"
    assert checked["transfer"] == transfer
    receipt = run("generation-import",envelope,payload,*scope,"--destination-owner",owner)
    assert receipt["adoption"] == "not-adopted"
    imported = state/"image-build/generations"/selection.generation
    assert not (state/"image-build/active").exists()
    opts = ["--expected-transfer-id",transfer["transfer_id"],"--destination-owner",owner]
    assert run("generation-recover",selection.generation,*opts) == receipt
    with pytest.raises(ImageBuildError,match="explicit destination adoption"):
        run("generation-select",selection.generation)
    installed = tmp_path/"installed.json"
    installed.write_text(json.dumps(dict(host_id="host-b",installation_id="installation-b")))
    evidence = tmp_path/"evidence.json"
    evidence.write_text(json.dumps(dict(identity="installation-b",evidence_path=str(installed),
                              evidence_sha256=hashlib.sha256(installed.read_bytes()).hexdigest())))
    subject = run("generation-adoption-inspect",selection.generation,*opts,
                  "--controller-peer",owner,"--installation-evidence",evidence)
    approval = dict(schema=1,kind="portable-generation-adoption-approval-v1",
                    subject=subject,authority="independent fixture owner")
    approval_file = tmp_path/"approval.json"
    approval_file.write_text(json.dumps(approval))
    with pytest.raises(ImageBuildError,match="approval differs"):
        run("generation-adopt",selection.generation,"--approval",approval_file,
            "--expected-approval-id","0"*64)
    accepted = run("generation-adopt",selection.generation,"--approval",approval_file,
                   "--expected-approval-id",identity(approval))
    config = tmp_path/"selected-adoption.json"
    config.write_text(json.dumps(dict(generation=selection.generation,approval_id=identity(approval))))
    selected = run("generation-select",selection.generation,adoption=config)
    assert selected["root"] == str(imported/"root")
    assert selected["compiler_lineage"]["adoption_receipt"] == identity(accepted)
    assert selected["activated"] is False
    report = run("generation-lineage",selection.generation,adoption=config)
    assert report["lineage_roots"] == [transfer["provenance_root"]]
    assert run("generation-retention") == {"protected_generations":[selection.generation]}
    assert not (state/"image-build/active").exists()
    # A removed journal cannot silently convert a verified import to a
    # reclaimable local root, even in a project without an active pointer.
    journal = state/"image-build/imports"/selection.generation
    (journal/"verified.json").unlink()
    with pytest.raises(ImageBuildError,match="lacks verified checkpoint"):
        protected_generations(state)
