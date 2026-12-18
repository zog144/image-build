import io
import os
import json
import pytest
from zog.image_build import filesystem_transfer as f
from zog.image_build.filesystem import inventory
from zog.image_build.metadata import identity
from zog.image_build.errors import ImageBuildError

def test_filesystem_only_without_store(tmp_path, monkeypatch):
    # No builder or provenance object is constructed. Exercise real codec,
    # with selection metadata supplied independently of any record store.
    state=tmp_path/"project/state"
    inputs={"kind":"package-image"}
    gen=identity(inputs)
    selected=state/"image-build/generations"/gen
    root=selected/"root"
    (root/"usr/bin").mkdir(parents=True)
    (root/"usr/bin/cc").write_bytes(b"compiler fixture")
    (root/"usr/bin/cc").chmod(0o755)
    (root/"bin").symlink_to("usr/bin")
    manifest=dict(generation=gen,inputs=inputs,outputs=inventory(root,content_hashes=False),
                  build_record={"record":"unavailable"},packages={"gcc-final":{}})
    raw=json.dumps(manifest).encode()
    (selected/"manifest.json").write_bytes(raw)
    from types import SimpleNamespace
    monkeypatch.setattr(f,"read_selection",lambda *a,**k: SimpleNamespace(root=root,manifest=manifest))
    owner=(os.geteuid(),os.getegid())
    payload=io.BytesIO()
    meta=tmp_path/"metadata"
    transfer=f.export(state,gen,meta,payload,source_owner=owner)
    assert set(p.name for p in meta.iterdir())=={"manifest.json","transfer.json"}
    dst=tmp_path/"staging"
    f.receive(meta,dst,io.BytesIO(payload.getvalue()),expected_id=transfer["transfer_id"],destination_owner=owner)
    assert (dst/"manifest.json").read_bytes()==raw
    assert inventory(dst/"root")==inventory(root)
    changed=bytearray(payload.getvalue())
    changed[-1]^=1
    with pytest.raises(ImageBuildError):
        f.receive(meta,tmp_path/"bad",io.BytesIO(changed),expected_id=transfer["transfer_id"],destination_owner=owner)
    assert not (tmp_path/"bad").exists()
    with pytest.raises(ImageBuildError):
        f.receive(meta,tmp_path/"wrong",io.BytesIO(payload.getvalue()),expected_id="0"*64,destination_owner=owner)
