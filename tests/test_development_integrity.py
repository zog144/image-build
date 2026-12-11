"""Instrumented real cc fixture; not protected native Zog execution."""
import hashlib
import json
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import time
import pytest
from zog.image_build import ImageBuild, ImageBuildError, read_selection
from zog.image_build import engine, filesystem, host_export
from zog.image_build.configuration import input_manifest
from zog.image_build.metadata import identity
from zog.image_build.provenance import Provenance
from zog.image_build.runner import BoxControlRunner, BuildExecutionResult
from zog.image_build.generation_provenance import verify
from zog.image_build.integrity import FULL, FINAL, DEVELOPMENT

MIB=1024*1024
def allocate(path,count):
    with path.open('wb') as stream:
        for _ in range(count): stream.write(b'Z'*MIB)

def fixture(tmp_path,value,monkeypatch):
    from zog.box_control.build_protocol import canonical_registration
    recipes=tmp_path/'package';recipes.mkdir()
    monthly=dict(schema=1,date='2026-10-01',packages={})
    selected=dict(schema=1,date=monthly['date'],packages={})
    for name in ('library','consumer'):
        folder=recipes/name;folder.mkdir()
        raw=('int main(void) { return 0; } /* '+name+' */\n').encode()
        source=folder/'source.c';source.write_bytes(raw)
        sources=[dict(url=source.as_uri(),sha256=hashlib.sha256(raw).hexdigest(),destination='source.c',archive=False)]
        for filename,obj in {
            'sources.py':sources,'dependencies.py':{'build':[],'runtime':['library'] if name=='consumer' else []},
            'build.py':{'build':[['compile',name]],'install':[['install',name]]},
            'produce-manifest.py':['usr/bin/'+name,'usr/share/'+name+'.data'],
            'license.py':dict(schema=1,package=name,version='fixture',status='unresolved',
                source=dict(url=sources[0]['url'],sha256=sources[0]['sha256']),expression=None,
                scope='fixture',evidence=[],components=[],patches=[],notes=['development timing fixture'])
        }.items(): (folder/filename).write_text(repr(obj))
        monthly['packages'][name]={'recipes':{'stage':sources}}
        selected['packages'][name]=dict(sources=sources,project=name,recipe='stage')
    selected['monthly_identity']=identity(monthly)
    (recipes/'commit-pin.py').write_text(repr(selected))
    pinfile=tmp_path/'original-pin.py';pinfile.write_text(repr(monthly))
    state=tmp_path/'project/state'
    root=tmp_path/'compiler';(root/'usr/share').mkdir(parents=True)
    allocate(root/'usr/share/compiler.data',64)
    for n in range(128): (root/'usr/share'/f'header-{n:03}').write_text('compiler fixture')
    old=ImageBuild(package_dir=recipes,state_dir=state)
    compiler=old._publish(root,dict(schema=2,kind='image',architecture=platform.machine(),fixture=True),'image',{})
    pin=Provenance.capture_pin(state,pinfile,repository='fixture:catalogue',revision='1'*40,repository_path='pins/2026-10-01/commit-pin.py')
    p=Provenance(state,host_id='fixture-host',project_id='fixture-project',pin=pin)
    starts={};prep=[];calls=[];registrations=[]
    real_copy=shutil.copytree
    def copy(source,dest,*args,**kwargs):
        dest=Path(dest)
        if dest.name=='root' and dest.parent.parent.name=='packages': starts[dest]=time.monotonic()
        return real_copy(source,dest,*args,**kwargs)
    monkeypatch.setattr(shutil,'copytree',copy)
    def execute(req):
        assert req.read_only_root and not req.network_access
        manifest_id=input_manifest(req)
        registrations.append(canonical_registration(dict(prepared_root=str(req.root),source_directory=str(req.source),
            output_directory=str(req.output),input_manifest_id=manifest_id)))
        if req.root in starts: prep.append(time.monotonic()-starts.pop(req.root))
        phase,name=req.command;calls.append(req.command)
        if phase=='compile':
            subprocess.run(['cc',str(req.source/'source.c'),'-o',str(req.source/'program')],check=True)
        elif phase=='install':
            dest=req.output/'usr/bin'/name;dest.parent.mkdir(parents=True)
            shutil.copy2(req.source/'program',dest)
            data=req.output/'usr/share'/(name+'.data');data.parent.mkdir(parents=True)
            allocate(data,16)
        return BuildExecutionResult('fixture-runtime','invocation-'+phase+'-'+name,0,True,'fixture-journal')
    b=ImageBuild(package_dir=recipes,state_dir=state,runner=BoxControlRunner(execute=execute),provenance=p,integrity_policy=value)
    return b,compiler,prep,calls,registrations

def instrument(monkeypatch,state):
    original=filesystem.inventory;real_digest=filesystem.digest
    real_tar=host_export._tar_records;real_payload=host_export._payload
    import zog.image_build.generation_provenance
    import zog.image_build.licensing
    import zog.image_build.artifacts
    import zog.image_build.cleanup
    import zog.image_build.dependency_composition
    import zog.image_build.rootfs_compatibility
    import zog.image_build.runtime_facilities
    import zog.build_record as lib
    from zog.build_record.model import artifact_references
    counts=dict(tree_hash_passes=0,tree_file_hashes=0,archive_member_passes=0,
                rootfs_archive_creations=0,rootfs_archive_verifications=0,rootfs_archive_hashes=0)
    paths=[];base=state/'image-build'
    def tree_path(path):
        p=Path(path)
        return p.is_relative_to(base) and p.relative_to(base).parts[0] in ('attempts','generations','publication')
    def inventory(root,*,content_hashes=True):
        if content_hashes and tree_path(root):
            counts['tree_hash_passes']+=1;paths.append(str(root))
        return original(root,content_hashes=content_hashes)
    def digest(path):
        if tree_path(path): counts['tree_file_hashes']+=1
        if Path(path).name=='rootfs.tar': counts['rootfs_archive_hashes']+=1
        return real_digest(path)
    for module in tuple(sys.modules.values()):
        if getattr(module,'__name__','').startswith('zog.image_build'):
            if getattr(module,'inventory',None) is original: monkeypatch.setattr(module,'inventory',inventory)
            if getattr(module,'digest',None) is real_digest: monkeypatch.setattr(module,'digest',digest)
    def tar(path):
        counts['archive_member_passes']+=1;return real_tar(path)
    def payload(*args,**kw):
        counts['rootfs_archive_creations']+=1;return real_payload(*args,**kw)
    monkeypatch.setattr(host_export,'_tar_records',tar)
    monkeypatch.setattr(host_export,'_payload',payload)
    real_verify=lib.verify_artifacts
    def verify_assets(bundle,paths):
        keys={a['digest'] for row in bundle['records'].values()
              for a in artifact_references(row) if a['name']=='rootfs.tar'}
        counts['rootfs_archive_verifications']+=len(keys & set(paths))
        return real_verify(bundle,paths)
    monkeypatch.setattr(lib,'verify_artifacts',verify_assets)
    return counts,paths

@pytest.mark.parametrize('value',[FULL,DEVELOPMENT,FINAL])
def test_policy_complete_compilation_and_consumption(tmp_path,monkeypatch,value):
    b,compiler,prep,calls,registrations=fixture(tmp_path,value,monkeypatch)
    count,paths=instrument(monkeypatch,b.state)
    times={};original_compose=b._compose;original_publish=b._publish
    def compose(*args,**kwargs):
        result=original_compose(*args,**kwargs);times['compose_end']=time.monotonic();return result
    def publish(*args,**kwargs):
        result=original_publish(*args,**kwargs)
        times['publication_seconds']=time.monotonic()-times['compose_end'];return result
    monkeypatch.setattr(b,'_compose',compose);monkeypatch.setattr(b,'_publish',publish)
    begin=time.monotonic();result=b.ensure(['consumer'],toolchain=compiler)
    print('INTEGRITY_MEASUREMENT',json.dumps(dict(policy=value,compiler_fixture_bytes=64*MIB,
        generated_data_bytes=32*MIB,preparation_seconds=sum(prep),publication_seconds=times['publication_seconds'],
        total_seconds=time.monotonic()-begin,**count),sort_keys=True))
    assert len(prep)==2 and len(registrations)==4
    assert (result.root/'usr/bin/consumer').read_bytes()[:4]==b'\x7fELF'
    assert (result.root/'usr/bin/library').exists()
    assert (b.state/'image-build/active').resolve()==result.root.parent
    pid=next(p.name for p in (b.state/'image-build/pipelines').iterdir())
    assert b.inspect_pipeline(pid)['status']=='complete'
    if value==FULL:
        assert count['tree_hash_passes']>1 and count['rootfs_archive_creations']==1
        assert b.provenance.store.get(result.manifest['build_record']['record'])['kind']=='generation'
        (result.root/'usr/share/consumer.data').write_bytes(b'changed')
        with pytest.raises(ImageBuildError,match='outputs changed'): read_selection(result.root.parent)
        return
    assert b.inspect_pipeline(pid)['policy']['integrity_policy']==value
    assert result.manifest['inputs']['integrity_policy']==value
    assert result.manifest['filesystem_integrity']['subsequent_content_verification'] is False
    assert count['tree_hash_passes']==(1 if value==FINAL else 0),paths
    assert all(v==0 for k,v in count.items() if k.startswith('rootfs_archive') or k=='archive_member_passes')
    assert all(('sha256' in e)==(value==FINAL) for e in result.manifest['outputs'] if e['kind']=='file')
    for p in result.manifest['packages'].values(): assert all('sha256' not in row for row in p['outputs'])
    record=b.provenance.store.get(result.manifest['build_record']['record'])
    assert record['kind']=='development-generation' and record['data']['integrity_policy']==value
    before=count.copy()
    from zog.box_control.images import published_selection
    for _ in range(2):
        assert b.inspect_pipeline(pid)['generation']==result.generation
        assert b.resume(pid).generation==result.generation
        assert read_selection(result.root.parent).generation==result.generation
        assert published_selection(b.state.parent,result.generation).generation==result.generation
        verify(b.provenance,result)
    assert count==before,paths
    with pytest.raises(ImageBuildError,match='not a full-integrity input'):
        read_selection(result.root.parent,integrity_policy=FULL)
    next_result=b.ensure(['consumer'],toolchain=result)
    assert next_result.generation!=result.generation
    assert count['tree_hash_passes']-before['tree_hash_passes']==(1 if value==FINAL else 0),paths
    assert count['rootfs_archive_creations']==0
    (next_result.root/'usr/share/consumer.data').write_bytes(b'changed')
    assert read_selection(next_result.root.parent).generation==next_result.generation
    (next_result.root/'usr/bin/consumer').chmod(0o600)
    with pytest.raises(ImageBuildError,match='outputs changed'): read_selection(next_result.root.parent)

def test_final_capture_is_not_repeated_on_publication_recovery(tmp_path,monkeypatch):
    b,compiler,prep,calls,registrations=fixture(tmp_path,FINAL,monkeypatch)
    count,paths=instrument(monkeypatch,b.state)
    with monkeypatch.context() as m:
        def interrupted(*args): raise OSError('lost publication response')
        m.setattr(engine,'_publish_generation_candidate',interrupted)
        with pytest.raises(OSError,match='lost publication'): b.ensure(['consumer'],toolchain=compiler)
    assert count['tree_hash_passes']==1,paths
    pid=next(p.name for p in (b.state/'image-build/pipelines').iterdir())
    before=len(calls);result=b.resume(pid)
    assert len(calls)==before and count['tree_hash_passes']==1,paths
    assert result.manifest['filesystem_integrity']['policy']==FINAL
    assert (b.state/'image-build/active').resolve()==result.root.parent

def test_pipeline_refuses_policy_change(tmp_path,monkeypatch):
    b,compiler,_,calls,_=fixture(tmp_path,DEVELOPMENT,monkeypatch)
    pid=b.prepare_pipeline('image',compiler,targets=['consumer'])['pipeline_id']
    other=ImageBuild(package_dir=b.package_dir,state_dir=b.state,runner=b.runner,provenance=b.provenance,integrity_policy=FINAL)
    with pytest.raises(ImageBuildError,match='execution policy changed'): other.resume(pid)
    assert not calls


def test_provenance_policy_reset_and_required_companion(tmp_path,monkeypatch):
    b,compiler,_,_,_=fixture(tmp_path,DEVELOPMENT,monkeypatch)
    assert b.provenance.integrity_policy==DEVELOPMENT
    full=ImageBuild(package_dir=b.package_dir,state_dir=b.state,runner=b.runner,provenance=b.provenance,integrity_policy=FULL)
    assert full.provenance.integrity_policy==FULL
    assert b.provenance.integrity_policy==DEVELOPMENT
    monkeypatch.delattr(b.provenance.library,'DEVELOPMENT_GENERATION_CONTRACT')
    with pytest.raises(ImageBuildError,match='development generation Build Record companion required'):
        ImageBuild(package_dir=b.package_dir,state_dir=b.state,runner=b.runner,provenance=b.provenance,integrity_policy=DEVELOPMENT)
