"""Compiler retention inventory and hard boundary at actual staging deletions.

All filesystem mutation is confined to pytest disposable fixtures. The
staging guard remains distinct from explicit physical-root retirement.
"""
import io
import json
from pathlib import Path

import pytest

from zog.image_build.cleanup import discard_work, package_workspace
from zog.image_build.errors import ImageBuildError
from zog.image_build.filesystem import discard_staging, write_json
from zog.image_build.portable_retention import protected_generations
from zog.image_build.portable_import import retire_import
from test_portable_import import fixture, invoke, paths
from test_portable_adoption import prepared, approve
from zog.image_build.portable_adoption import adopt


def assert_no_staging_deletion(builder, target):
    original = (target / "manifest.json").read_bytes()
    root = target / "root"
    inode = root.stat().st_ino
    with builder.locked():
        for path in (target, root, target.parent, target.parent.parent):
            with pytest.raises(ImageBuildError, match="published compiler generation"):
                discard_staging(path)
        with pytest.raises(ImageBuildError, match="published compiler generation"):
            discard_work(target, ("root",), {}, apply=True)
        with pytest.raises(ImageBuildError, match="published compiler generation"):
            package_workspace(target, apply=True)
    assert (target / "manifest.json").read_bytes() == original
    assert root.stat().st_ino == inode


def test_inactive_verified_import_cannot_be_retired_or_staged_away(tmp_path):
    b, source, envelope, data, transfer, opts = fixture(tmp_path)
    receipt = invoke(b, envelope, data, opts)
    journal, target = paths(b, source.generation)
    assert not (target.parent.parent / "active").exists()
    assert protected_generations(b.state) == {source.generation}
    with pytest.raises(ImageBuildError, match="cannot be retired"):
        retire_import(b, source.generation, **opts)
    assert_no_staging_deletion(b,target)
    alias = tmp_path / "alias"
    alias.symlink_to(target)
    with pytest.raises(ImageBuildError, match="published compiler generation"):
        discard_staging(alias)
    assert alias.is_symlink()
    assert json.loads((journal / "verified.json").read_text()) == receipt


@pytest.mark.parametrize("fault",["receipt","root-inode","transfer","manifest","missing-record","unverified"])
def test_inventory_refuses_unresolved_or_changed_custody(tmp_path, fault):
    b, source, envelope, data, transfer, opts = fixture(tmp_path)
    journal, target = paths(b, source.generation)
    if fault == "unverified":
        with pytest.raises(ImageBuildError):
            invoke(b,envelope,data[:-100],opts)
        with pytest.raises(ImageBuildError,match="unresolved import custody"):
            protected_generations(b.state)
        assert (journal / source.generation).exists()
        return
    receipt = invoke(b,envelope,data,opts)
    if fault == "receipt":
        write_json(target / "import-receipt.json",{})
    elif fault == "root-inode":
        (target/"root").rename(target/"old-root")
        (target/"root").mkdir()
    elif fault == "transfer":
        value=json.loads((journal/"transfer.json").read_text())
        value["generation"]="0"*64
        write_json(journal/"transfer.json",value)
    elif fault == "manifest":
        (target/"manifest.json").write_bytes(b"{}")
    else:
        (b.provenance.store.directory/(receipt["provenance_root"][7:]+".json")).unlink()
    with pytest.raises(ImageBuildError,match="generation retention"):
        protected_generations(b.state)
    assert_no_staging_deletion(b,target)


def test_active_and_unfinished_local_generation_is_not_staging(tmp_path):
    from test_portable_generation import make_transfer
    source, selection, _, _, _ = make_transfer(tmp_path,ordinary=True)
    b=source.builder
    target=selection.root.parent
    assert selection.generation in protected_generations(b.state)
    assert_no_staging_deletion(b,target)
    record=b.prepare_pipeline("image",selection,targets=["fixture"])
    # A release request is not controller/runtime release completion.
    path=b._pipeline_directory(record["pipeline_id"])/"pipeline.json"
    record["released"]=True
    write_json(path,record)
    active=b.state/"image-build/active"
    assert active.is_symlink()
    active.unlink()
    assert selection.generation in protected_generations(b.state)
    assert_no_staging_deletion(b,target)
    record["status"]="released"
    write_json(path,record)
    assert selection.generation not in protected_generations(b.state)
    # Even an unpinned generation is not disposable *staging*.
    assert_no_staging_deletion(b,target)


def test_adopted_backing_retained_with_descendant_and_receipt_tamper(tmp_path):
    from test_portable_compiler import selected_fixture
    reopen, b, source, target, receipt, _ = selected_fixture(tmp_path)
    builder=reopen()
    result=builder.ensure(["fixture"],toolchain=builder._select(target))
    assert protected_generations(b.state)=={source.generation,result.generation}
    assert_no_staging_deletion(b,target)
    assert_no_staging_deletion(b,result.root.parent)
    journal,_=paths(b,source.generation)
    value=json.loads((journal/"adoption.json").read_text())
    value["approval"]["authority"]="substitution"
    write_json(journal/"adoption.json",value)
    with pytest.raises(ImageBuildError,match="adoption receipt binding differs"):
        protected_generations(b.state)
    assert target.exists() and result.root.exists()


def test_only_disposable_staging_can_be_retired(tmp_path):
    b, source, envelope, data, transfer, opts = fixture(tmp_path)
    with pytest.raises(ImageBuildError):
        invoke(b,envelope,data[:-100],opts)
    journal,target=paths(b,source.generation)
    assert not target.exists()
    result=retire_import(b,source.generation,**opts)
    assert result["status"]=="retired"
    assert not (journal/source.generation).exists()
    assert (journal/"intent.json").is_file()
    assert list(journal.glob("retirement-*.json"))
    # No verified-import retirement or generation deletion is authorized.
    invoke(b,envelope,data,opts)
    with pytest.raises(ImageBuildError,match="cannot be retired"):
        retire_import(b,source.generation,**opts)


def test_published_root_retirement_cli_preserves_metadata_and_active():
    # The focused CLI invocation is exercised via the actual entry point.
    from test_source_build import recipe, RecordingRunner
    from zog.image_build import ImageBuild
    from zog.image_build.__main__ import main
    from zog.image_build.portable_retention import physical_count
    from unittest.mock import patch
    import tempfile
    with tempfile.TemporaryDirectory() as directory:
        base=Path(directory)
        packages=base/'package'
        for name in ('first','second','one','two','three'):
            recipe(packages,name)
        source=base/'host';source.mkdir();(source/'seed').write_text('seed')
        b=ImageBuild(package_dir=packages,state_dir=base/'state',runner=RecordingRunner())
        seed=b.import_bootstrap(source,{'id':'fixture'})
        tc=b.bootstrap(seed,[['first'],['second']])
        one=b.ensure(['one'],toolchain=tc)
        two=b.ensure(['two'],toolchain=tc)
        three=b.ensure(['three'],toolchain=tc)
        argv=['image-build','--package-dir',str(packages),'--state-dir',str(b.state)]
        with patch('sys.argv',argv+['generation-retire',one.generation,'--published','--apply']):
            main()
        assert not one.root.exists()
        assert (one.root.parent/'manifest.json').is_file()
        with patch('sys.argv',argv+['generation-retention','--keep','2','--apply']):
            main()
        assert physical_count(three.root.parent.parent)==3  # toolchain-active is extra protected.
        assert three.root.exists() and two.root.exists() and tc.root.exists()
        with patch('sys.argv',argv+['generation-retire',three.generation,'--published','--apply']):
            with pytest.raises(ImageBuildError,match='selected'):
                main()
