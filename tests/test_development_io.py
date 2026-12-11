"""Verify direct staging and no repeated publication sync in the development path."""
import json
from pathlib import Path
import shutil
import pytest
from zog.image_build import engine, ImageBuildError
from zog.image_build.integrity import DEVELOPMENT, FINAL
from test_shared_compilation import setup, pipeline
from test_development_integrity import instrument

@pytest.mark.parametrize('value',[DEVELOPMENT,FINAL])
def test_direct_publication_no_output_copy_or_recursive_sync(tmp_path,monkeypatch,value):
    b,compiler,c=setup(tmp_path,'shared',value)
    counts,paths=instrument(monkeypatch,b.state)
    copy=shutil.copytree
    copies=[]
    def checked(source,dest,*args,**kwargs):
        copies.append((str(source),str(dest)))
        assert not Path(dest).is_relative_to(b.state/'image-build/publication')
        return copy(source,dest,*args,**kwargs)
    monkeypatch.setattr(shutil,'copytree',checked)
    sync=engine.sync_tree
    syncs=[]
    def checked_sync(path):
        syncs.append(str(path))
        assert not Path(path).is_relative_to(b.state/'image-build/publication')
        return sync(path)
    monkeypatch.setattr(engine,'sync_tree',checked_sync)
    result=b.ensure(['gamma'],toolchain=compiler)
    assert c.copies==1
    assert not any(Path(p).name=='composed' for p in (b.state/'image-build/attempts').rglob('*'))
    assert (result.root.parent/'root.composition.json').is_file()
    assert not (b.state/'image-build/publication'/result.generation).exists()
    assert counts['tree_hash_passes']==(1 if value==FINAL else 0),paths
    assert all('dependency_diagnostics' not in p for p in result.manifest['packages'].values())
    assert len(syncs)==3 and all(Path(p).name=='source' for p in syncs)

def test_publication_capture_survives_interrupted_provenance(tmp_path,monkeypatch):
    b,compiler,c=setup(tmp_path,'shared',FINAL)
    counts,paths=instrument(monkeypatch,b.state)
    import zog.image_build.generation_provenance as gp
    with monkeypatch.context() as m:
        def interrupt(*args,**kwargs):
            raise OSError('interrupted after final inventory')
        m.setattr(gp,'finish_development',interrupt)
        with pytest.raises(OSError,match='interrupted after final inventory'):
            b.ensure(['gamma'],toolchain=compiler)
    pid=pipeline(b)
    pending=next((b.state/'image-build/publication').iterdir())
    root_inode=(pending/'root').stat().st_ino
    assert (pending/'publication-inventory.json').exists()
    assert counts['tree_hash_passes']==1
    before=list(c.calls)
    result=b.resume(pid)
    assert result.root.stat().st_ino==root_inode
    assert c.calls==before and c.copies==1
    assert counts['tree_hash_passes']==1,paths

def test_partial_direct_composition_rebuilt_without_compiler_import(tmp_path,monkeypatch):
    b,compiler,c=setup(tmp_path,'shared',DEVELOPMENT)
    real=engine.merge
    with monkeypatch.context() as m:
        def interrupted(source,destination,**kw):
            if Path(destination).is_relative_to(b.state/'image-build/publication'):
                real(source,destination,**kw)
                raise OSError('partial direct composition')
            return real(source,destination,**kw)
        m.setattr(engine,'merge',interrupted)
        with pytest.raises(OSError,match='partial direct composition'):
            b.ensure(['gamma'],toolchain=compiler)
    pid=pipeline(b)
    before=list(c.calls)
    result=b.resume(pid)
    assert c.calls==before and c.copies==1
    assert (result.root/'usr/bin/gamma').is_file()

def test_unowned_publication_refused(tmp_path,monkeypatch):
    b,compiler,c=setup(tmp_path,'shared',DEVELOPMENT)
    real=b._direct_composition_root
    from zog.image_build.metadata import identity
    def conflict(attempt,inputs):
        pending=b.state/'image-build/publication'/identity(inputs)
        pending.mkdir(parents=True)
        (pending/'foreign').write_text('retain')
        return real(attempt,inputs)
    monkeypatch.setattr(b,'_direct_composition_root',conflict)
    with pytest.raises(ImageBuildError,match='unowned publication'):
        b.ensure(['gamma'],toolchain=compiler)
    assert next((b.state/'image-build/publication').glob('*/foreign')).read_text()=='retain'
