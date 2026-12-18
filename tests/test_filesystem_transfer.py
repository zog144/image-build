import io
import os
import shutil
import pytest
from zog.image_build import filesystem_transfer as f
from zog.image_build.filesystem import inventory
from zog.image_build.errors import ImageBuildError
from zog.image_build.integrity import DEVELOPMENT
from zog.image_build import ImageBuild
from test_provenance import Scenario
from test_generation_provenance import OWNER
from test_generation_provenance import make_transfer

def test_filesystem_only_without_store(tmp_path):
    # Real producer and real selection, then remove ALL historical store bytes.
    source, selection, old_metadata, _, _ = make_transfer(
        tmp_path, DEVELOPMENT, ordinary=True, compiler_fixture=True)
    state=source.builder.state
    shutil.rmtree(source.provenance.root)
    shutil.rmtree(old_metadata)
    assert not source.provenance.root.exists()
    raw=(selection.root.parent/"manifest.json").read_bytes()
    payload=io.BytesIO()
    meta=tmp_path/"metadata"
    transfer=f.export(state,selection.generation,meta,payload,source_owner=OWNER)
    assert set(p.name for p in meta.iterdir())=={"manifest.json","transfer.json"}
    destination=tmp_path/"destination"
    destination.mkdir()
    dst=destination/"staging"
    f.receive(meta,dst,io.BytesIO(payload.getvalue()),expected_id=transfer["transfer_id"],destination_owner=OWNER)
    assert (dst/"manifest.json").read_bytes()==raw
    assert inventory(dst/"root")==inventory(selection.root)
    assert set(p.name for p in destination.iterdir())=={"staging"}
    assert not source.provenance.root.exists()
    changed=bytearray(payload.getvalue())
    changed[-1]^=1
    with pytest.raises(ImageBuildError):
        f.receive(meta,destination/"bad",io.BytesIO(changed),expected_id=transfer["transfer_id"],destination_owner=OWNER)
    assert not (destination/"bad").exists()
    with pytest.raises(ImageBuildError):
        f.receive(meta,destination/"wrong",io.BytesIO(payload.getvalue()),expected_id="0"*64,destination_owner=OWNER)
    generations=destination/"image-build/generations"
    generations.mkdir(parents=True)
    with pytest.raises(ImageBuildError,match="published compiler"):
        f.receive(meta,generations/selection.generation,io.BytesIO(payload.getvalue()),expected_id=transfer["transfer_id"],destination_owner=OWNER)
    assert not list(generations.iterdir())
    assert not (destination/"image-build/active").exists()
    print("FILESYSTEM_ONLY: real selection; historical store absent; verified staging; corrupt stream and publication refused")
