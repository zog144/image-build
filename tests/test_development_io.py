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


def test_opt_in_phase_accounting(tmp_path,monkeypatch,caplog):
    import logging
    b,compiler,c=setup(tmp_path,'shared',DEVELOPMENT)
    monkeypatch.setenv('ZOG_DEVELOPMENT_IO_METRICS','1')
    with caplog.at_level(logging.INFO,logger='zog.image_build.io_accounting'):
        result=b.ensure(['gamma'],toolchain=compiler)
    events=[json.loads(record.getMessage().split('DEVELOPMENT_IO ',1)[1])
            for record in caplog.records if record.getMessage().startswith('DEVELOPMENT_IO ')]
    phases={row['phase'] for row in events}
    assert {'package-preparation','command-wait','generation-composition','generation-publication',
            'shared-controller-open','shared-controller-integrate','package-output-sync',
            'filesystem-inventory','package-provenance-prepare','package-provenance-finish'}<=phases
    assert len([row for row in events if row['phase']=='package-preparation'])==3
    assert len([row for row in events if row['phase']=='shared-controller-open'])==1
    composition=next(row for row in events if row['phase']=='generation-composition')
    assert composition['logical_copy_bytes']==sum(p.stat().st_size for p in result.root.rglob('*')
                                                  if p.is_file() and not p.is_symlink())
    assert all(row['elapsed_ns']>=0 and row['outcome']=='success' for row in events)
    assert 'rchar' in composition['process_io_delta']
    assert not any(row['phase']=='dependency-diagnostics' for row in events)


@pytest.mark.parametrize('target',['alpha','beta','gamma'])
def test_full_root_import_constant_with_package_count(tmp_path,target):
    b,compiler,c=setup(tmp_path,'shared',DEVELOPMENT)
    b.ensure([target],toolchain=compiler)
    assert c.copies==1 and c.copied_bytes==32*1024*1024


def test_development_retained_source_reuse_avoids_copy(tmp_path,monkeypatch):
    import hashlib
    b,_,_=setup(tmp_path,'shared',DEVELOPMENT)
    p=b.provenance
    raw=b'fixture source archive'
    source=tmp_path/'archive';source.write_bytes(raw)
    expected='sha256:'+hashlib.sha256(raw).hexdigest()
    captured=p._source_artifact('archive',source,expected)
    target=p.root/'artifacts'/expected[7:]
    assert target.read_bytes()==raw
    def reject(*args,**kwargs):
        raise AssertionError('retained artifact must not be copied again')
    monkeypatch.setattr(p,'_file',reject)
    assert p._source_artifact('archive',source,expected)==captured
    target.write_bytes(b'short')
    with pytest.raises(ImageBuildError,match='size differs'):
        p._source_artifact('archive',source,expected)


def test_retained_source_directory_barrier_recovery(tmp_path,monkeypatch):
    import hashlib
    import os
    from zog.image_build import provenance
    b,_,_=setup(tmp_path,'shared',DEVELOPMENT)
    p=b.provenance
    source=tmp_path/'archive';raw=b'pinned bytes';source.write_bytes(raw)
    expected='sha256:'+hashlib.sha256(raw).hexdigest()
    target=p.root/'artifacts'/expected[7:]
    real=provenance.sync_directory
    with b.locked():
        with monkeypatch.context() as m:
            def cut(path):
                if path==target.parent and target.exists():raise OSError('cut after link')
                return real(path)
            m.setattr(provenance,'sync_directory',cut)
            with pytest.raises(OSError,match='cut after link'):
                p._source_artifact('archive',source,expected)
        inode=target.stat().st_ino
        barriers=[]
        with monkeypatch.context() as m:
            def barrier(path):
                barriers.append(path);return real(path)
            m.setattr(provenance,'sync_directory',barrier)
            m.setattr(p,'_file',lambda *a,**kw:pytest.fail('retained bytes recaptured'))
            assert p._source_artifact('archive',source,expected)['size']==len(raw)
        assert barriers==[target.parent] and target.stat().st_ino==inode
        with monkeypatch.context() as m:
            def replace(path):
                new=target.with_name('replacement')
                new.write_bytes(raw);os.replace(new,target);return real(path)
            m.setattr(provenance,'sync_directory',replace)
            with pytest.raises(ImageBuildError,match='custody changed'):
                p._source_artifact('archive',source,expected)


def test_retained_source_linked_object_refused(tmp_path,monkeypatch):
    import hashlib
    import os
    b,_,_=setup(tmp_path,'shared',DEVELOPMENT)
    source=tmp_path/'archive';raw=b'pinned bytes';source.write_bytes(raw)
    expected='sha256:'+hashlib.sha256(raw).hexdigest()
    p=b.provenance
    with b.locked():
        p._source_artifact('archive',source,expected)
        target=p.root/'artifacts'/expected[7:]
        alias=tmp_path/'retained-alias';os.link(target,alias)
        monkeypatch.setattr(p,'_file',lambda *a,**kw:pytest.fail('retained history must not be repaired'))
        with pytest.raises(ImageBuildError,match='unresolved linked alias'):
            p._source_artifact('archive',source,expected)
        assert target.stat().st_ino==alias.stat().st_ino
