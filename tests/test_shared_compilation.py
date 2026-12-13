"""Producer shared-root contract fixture; NOT a protected controller implementation.

Real cc compilation links the preceding installed libraries. The disposable
adapter models one protected import and idempotent integration receipts.
"""
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import time
import pytest
from zog.image_build import ImageBuild, ImageBuildError
from zog.image_build.filesystem import merge, write_json
from zog.image_build.integrity import FULL, FINAL, DEVELOPMENT
from zog.image_build.metadata import identity
from zog.image_build.provenance import Provenance
from zog.image_build.runner import BoxControlRunner, BuildExecutionResult
from zog.image_build.shared_compilation import CONTRACT
from zog.image_build.dependency_composition import remove_inherited
from test_development_integrity import allocate, instrument

NAMES=('alpha','beta','gamma')
MIB=1024*1024

def allocated(root):
    seen=set();total=0
    for path in [root,*root.rglob('*')]:
        st=path.lstat()
        key=(st.st_dev,st.st_ino)
        if key not in seen:
            total+=st.st_blocks*512;seen.add(key)
    return total

def io():
    return {k:int(v) for k,v in (line.split(': ') for line in Path('/proc/self/io').read_text().splitlines())}

class FixtureController:
    shared_root_contract=CONTRACT
    def __init__(self,base,selection,value,mode):
        self.base=base
        self.selection=selection
        self.value=value
        self.mode=mode
        self.root=base/'protected/root'
        self.calls=[];self.receipts={};self.workspaces={};self.prefix=[]
        self.copies=0;self.copied_bytes=0;self.peak=0;self.preparation=0
        self.integrated=[];self.execution_roots=[];self.fail=None;self.cut=None
        self.uncertain=False
    def configuration(self):
        return {'fixture':'shared-root-contract-v1','mode':self.mode}
    def sample(self):
        self.peak=max(self.peak,allocated(self.base))
    def copy(self,source,dest):
        start=time.monotonic()
        def copy_file(a,b):
            self.copied_bytes+=Path(a).stat().st_size
            return shutil.copy2(a,b)
        shutil.copytree(source,dest,symlinks=True,copy_function=copy_file)
        self.copies+=1;self.preparation+=time.monotonic()-start;self.sample()
    def receipt(self,req,key,state):
        result=dict(root_id=req['root_id'],request_id=key,state=state)
        self.receipts[key]=result
        return result
    def shared_call(self,req,key):
        assert key==identity(req)
        if key in self.receipts:return self.receipts[key]
        op=req['operation'];name=req.get('package')
        if op=='open':
            assert not self.root.exists()
            assert req['compiler_root']==str(self.selection.root)
            assert req['compiler_manifest_identity']==identity(self.selection.manifest)
            self.copy(self.selection.root,self.root)
            return self.receipt(req,key,'ready')
        if op=='workspace-open':
            assert req['prefix']==self.prefix and self.root.exists()
            assert not any(v['state']=='ready' for v in self.workspaces.values())
            self.workspaces[name]=dict(req,state='ready',request_id=key)
            return self.receipt(req,key,'ready')
        if op=='workspace-release':
            if self.uncertain:raise ImageBuildError('fixture process cleanup unresolved')
            workspace=self.workspaces[name]
            assert workspace['request_id']==req['workspace_request']
            workspace['state']='released'
            return self.receipt(req,key,'released')
        if op=='integrate':
            assert req['prefix']==self.prefix
            assert self.workspaces[name]['state']=='released'
            assert not self.uncertain
            assert name not in self.integrated
            # Fixture's transaction model: on an injected partial copy, retain
            # an intent and revert only the newly created files on exact retry.
            # Real Root-control must implement its own durable delta journal.
            if self.cut=='partial' and name=='alpha':
                self.cut=None
                first=next(row['path'] for row in req['output_inventory'] if row['kind']=='file')
                target=self.root/first;assert not target.exists()
                target.parent.mkdir(parents=True,exist_ok=True)
                shutil.copy2(Path(req['output'])/first,target)
                self.partial=(key,target)
                raise OSError('fixture interrupted delta')
            if hasattr(self,'partial'):
                saved,target=self.partial
                assert saved==key
                target.unlink();del self.partial
            remove_inherited(self.root,self.selection,req['replacement'],integrity_policy=self.value)
            merge(req['output'],self.root,preserve_existing_directories=True,compose_info=True,
                  content_hashes=self.value==FULL)
            self.integrated.append(name);self.sample()
            receipt=self.receipt(req,key,'integrated')
            self.prefix.append(dict(package=name,result=req['result_identity'],integration=identity(receipt)))
            if self.cut=='reply' and name=='alpha':
                self.cut=None
                raise OSError('fixture lost integration reply')
            return receipt
        if op=='release':
            if self.uncertain:raise ImageBuildError('fixture process cleanup unresolved')
            assert not any(v['state']=='ready' for v in self.workspaces.values())
            if req['reason']=='complete':assert req['prefix']==self.prefix
            shutil.rmtree(self.root,ignore_errors=True)
            return self.receipt(req,key,'released')
        raise AssertionError(op)
    def execute_for_attempt(self,req,checkpoint):
        name=req.command[1];phase=req.command[0]
        assert req.read_only_root and not req.network_access
        if self.mode=='shared':
            assert req.root==self.selection.root
            assert self.workspaces[name]['state']=='ready'
            assert str(req.source)==self.workspaces[name]['source']
            assert str(req.output)==self.workspaces[name]['output']
            root=self.root
        else:
            root=self.base/'protected'/name
            if not root.exists():self.copy(req.root,root)
        self.execution_roots.append((str(root),root.stat().st_ino))
        self.calls.append((phase,name))
        if self.fail==name:
            return BuildExecutionResult('fixture','failure-'+name,7,True,'fixture-log')
        if phase=='compile':
            args=['cc','-I'+str(root/'usr/include'),str(req.source/'source.c'),
                  '-L'+str(root/'usr/lib'),'-Wl,-rpath-link,'+str(root/'usr/lib')]
            if name!='gamma':
                args+=['-fPIC','-shared','-Wl,-soname,lib'+name+'.so']
            if name!='alpha':args+=['-l'+NAMES[NAMES.index(name)-1]]
            command=subprocess.run(args+['-o',str(req.source/'program')],check=False)
            if command.returncode:
                return BuildExecutionResult('fixture','failure-'+name,command.returncode,True,'fixture-log')
        else:
            target=req.output/('usr/bin/gamma' if name=='gamma' else 'usr/lib/lib'+name+'.so')
            target.parent.mkdir(parents=True,exist_ok=True)
            shutil.copy2(req.source/'program',target)
            if name!='gamma':
                h=req.output/'usr/include'/(name+'.h');h.parent.mkdir(parents=True,exist_ok=True)
                h.write_text('int '+name+'(void);\n')
            data=req.output/'usr/share'/(name+'.data');data.parent.mkdir(parents=True,exist_ok=True);allocate(data,4)
        self.sample()
        return BuildExecutionResult('fixture','invocation-'+phase+'-'+name,0,True,'fixture-log')
    def release_resources(self,directory):
        if self.mode=='isolated':
            shutil.rmtree(self.base/'protected'/Path(directory).name,ignore_errors=True)


def setup(tmp_path,mode,value,*,undeclared=False,diagnostics=None):
    recipes=tmp_path/'package';recipes.mkdir()
    monthly=dict(schema=1,date='2026-10-01',packages={})
    selected=dict(schema=1,date=monthly['date'],packages={})
    code=['int alpha(void){return 40;}',
          '#include "alpha.h"\nint beta(void){return alpha()+2;}',
          '#include "beta.h"\nint main(void){return beta()==42?0:1;}']
    for i,name in enumerate(NAMES):
        folder=recipes/name;folder.mkdir()
        raw=code[i].encode();source=folder/'source.c';source.write_bytes(raw)
        sources=[dict(url=source.as_uri(),sha256=hashlib.sha256(raw).hexdigest(),destination='source.c',archive=False)]
        deps=[NAMES[i-1]] if i and not (undeclared and name=='gamma') else []
        outputs=['usr/share/'+name+'.data']
        outputs+=['usr/bin/gamma'] if name=='gamma' else ['usr/lib/lib'+name+'.so','usr/include/'+name+'.h']
        for filename,obj in {
            'sources.py':sources,'dependencies.py':{'build':[],'runtime':deps},
            'build.py':{'build':[['compile',name]],'install':[['install',name]]},
            'produce-manifest.py':outputs,
            'license.py':dict(schema=1,package=name,version='fixture',status='unresolved',
                source=dict(url=sources[0]['url'],sha256=sources[0]['sha256']),expression=None,
                scope='fixture',evidence=[],components=[],patches=[],notes=['shared-root fixture'])
        }.items():(folder/filename).write_text(repr(obj))
        monthly['packages'][name]={'recipes':{'stage':sources}}
        selected['packages'][name]=dict(sources=sources,project=name,recipe='stage')
    selected['monthly_identity']=identity(monthly)
    (recipes/'commit-pin.py').write_text(repr(selected))
    pinfile=tmp_path/'original-pin.py';pinfile.write_text(repr(monthly))
    state=tmp_path/'project/state'
    root=tmp_path/'compiler';(root/'usr/share').mkdir(parents=True)
    allocate(root/'usr/share/compiler.data',32)
    old=ImageBuild(package_dir=recipes,state_dir=state)
    compiler=old._publish(root,dict(schema=2,kind='image',architecture=platform.machine(),fixture=True),'image',{})
    pin=Provenance.capture_pin(state,pinfile,repository='fixture:catalogue',revision='1'*40,repository_path='pins/2026-10-01/commit-pin.py')
    provenance=Provenance(state,host_id='fixture-host',project_id='fixture-project',pin=pin)
    control=FixtureController(tmp_path,compiler,value,mode)
    builder=ImageBuild(package_dir=recipes,state_dir=state,runner=BoxControlRunner(execute=control),
        provenance=provenance,integrity_policy=value,compilation_environment=mode,dependency_diagnostics=diagnostics)
    return builder,compiler,control

def pipeline(b):
    return next((b.state/'image-build/pipelines').iterdir()).name

@pytest.mark.parametrize('mode,value',[('isolated',DEVELOPMENT),('shared',DEVELOPMENT),('shared',FINAL),('shared',FULL)])
def test_chain(tmp_path,monkeypatch,mode,value):
    b,compiler,c=setup(tmp_path,mode,value)
    before_manifest=(compiler.root.parent/'manifest.json').read_bytes()
    count,paths=instrument(monkeypatch,b.state)
    # Count caller full copies independently of the modeled protected import.
    original=shutil.copytree;copies=[];prep=[]
    def copy(source,dest,*args,**kwargs):
        if Path(source)==compiler.root and Path(dest).parent.parent.name=='packages':
            start=time.monotonic();result=original(source,dest,*args,**kwargs)
            copies.append(sum(p.stat().st_size for p in compiler.root.rglob('*') if p.is_file() and not p.is_symlink()))
            prep.append(time.monotonic()-start);c.sample();return result
        return original(source,dest,*args,**kwargs)
    monkeypatch.setattr(shutil,'copytree',copy)
    start=time.monotonic();initial=io()
    result=b.ensure(['gamma'],toolchain=compiler)
    end=io();elapsed=time.monotonic()-start;c.sample()
    assert (compiler.root.parent/'manifest.json').read_bytes()==before_manifest
    assert (compiler.root/'usr/share/compiler.data').stat().st_size==32*MIB
    assert not (result.root/'usr/share/compiler.data').exists()
    assert (result.root/'usr/bin/gamma').exists()
    subprocess.run([str(result.root/'usr/bin/gamma')],env=dict(os.environ,LD_LIBRARY_PATH=str(result.root/'usr/lib')),check=True)
    assert b.inspect_pipeline(pipeline(b))['status']=='complete'
    if mode=='shared':
        assert c.copies==1 and not copies
        assert len(set(c.execution_roots))==1
        assert c.integrated==list(NAMES)
        assert not c.root.exists()
        assert result.manifest['inputs']['compilation_environment']=='shared'
        for i,name in enumerate(NAMES):
            assert [x['package'] for x in result.manifest['packages'][name]['inputs']['shared_prefix']]==list(NAMES[:i])
        assert b.resume(pipeline(b)).generation==result.generation and c.copies==1
    else:
        assert c.copies==len(NAMES) and len(copies)==len(NAMES)
    if value!=FULL:
        assert count['tree_hash_passes']==(1 if value==FINAL else 0),paths
        assert count['rootfs_archive_creations']==0
    print('SHARED_MEASUREMENT',json.dumps(dict(mode=mode,integrity=value,
        full_root_copies=c.copies+len(copies),root_copy_logical_bytes=c.copied_bytes+sum(copies),
        sampled_peak_allocated_bytes=c.peak,root_copy_seconds=c.preparation+sum(prep),
        elapsed_seconds=elapsed,process_io={k:end[k]-initial[k] for k in end},**count),sort_keys=True))

@pytest.mark.parametrize('cut',['partial','reply'])
def test_integration_recovery(tmp_path,cut):
    b,compiler,c=setup(tmp_path,'shared',DEVELOPMENT);c.cut=cut
    with pytest.raises(OSError,match='fixture'):b.ensure(['gamma'],toolchain=compiler)
    pid=pipeline(b);assert b.inspect_pipeline(pid)['status']=='pending'
    before=list(c.calls)
    result=b.resume(pid)
    assert c.calls[:len(before)]==before
    assert c.calls.count(('compile','alpha'))==1
    assert c.integrated==list(NAMES) and c.copies==1
    assert result.root.is_dir() and not c.root.exists()

def test_failure_abandonment_and_isolated_verification(tmp_path,monkeypatch):
    b,compiler,c=setup(tmp_path,'shared',DEVELOPMENT);c.fail='beta'
    with pytest.raises(ImageBuildError,match='status 7'):b.ensure(['gamma'],toolchain=compiler)
    pid=pipeline(b);assert c.root.exists()
    c.uncertain=True
    with pytest.raises(ImageBuildError,match='cleanup unresolved'):b.release_pipeline(pid)
    assert c.root.exists()
    c.uncertain=False
    assert b.release_pipeline(pid)['status']=='released' and not c.root.exists()
    # Fixture receipts lack protected custody. Actual cleanup must refuse.
    from zog.image_build import cleanup
    assert cleanup.abandoned_workspaces(b)['blocked']
    # Only this simulated-runner test bypasses cleanup to exercise independent
    # artifact identities. Real PID1 test covers fresh admission.
    monkeypatch.setattr(cleanup,'abandoned_workspaces',lambda *a,**kw: {})
    # A fresh isolated verification cannot reuse the shared result or root.
    other=FixtureController(tmp_path,compiler,DEVELOPMENT,'isolated')
    isolated=ImageBuild(package_dir=b.package_dir,state_dir=b.state,runner=BoxControlRunner(execute=other),
        provenance=b.provenance,integrity_policy=DEVELOPMENT,compilation_environment='isolated',fresh_verification=True)
    result=isolated.ensure(['gamma'],toolchain=compiler)
    assert len(other.calls)==6
    assert result.manifest['inputs']['compilation_environment']=='isolated'
    assert all(r['inputs']['compilation_environment']=='isolated' for r in result.manifest['packages'].values())

def test_undeclared_elf_dependency_advisory(tmp_path):
    b,compiler,c=setup(tmp_path,'shared',DEVELOPMENT,undeclared=True,diagnostics=True)
    result=b.ensure(list(NAMES),toolchain=compiler)
    findings=result.manifest['packages']['gamma']['dependency_diagnostics']['findings']
    assert any(f['reference']=='libbeta.so' and f['candidate_providers']==['beta'] for f in findings)
    assert not result.manifest['packages']['gamma']['inputs']['dependencies']

def test_no_legacy_controller_fallback(tmp_path):
    b,compiler,c=setup(tmp_path,'shared',DEVELOPMENT)
    b.runner=BoxControlRunner(execute=lambda request:None)
    with pytest.raises(ImageBuildError,match='shared-root contract'):
        b.ensure(['gamma'],toolchain=compiler)
    assert not (b.state/'image-build/pipelines').exists()


def test_next_pipeline_replaces_inherited_packages(tmp_path):
    b,compiler,c=setup(tmp_path,'shared',DEVELOPMENT)
    first=b.ensure(['gamma'],toolchain=compiler)
    next_control=FixtureController(tmp_path,first,DEVELOPMENT,'shared')
    next_builder=ImageBuild(package_dir=b.package_dir,state_dir=b.state,
        runner=BoxControlRunner(execute=next_control),provenance=b.provenance,
        integrity_policy=DEVELOPMENT,compilation_environment='shared')
    second=next_builder.ensure(['gamma'],toolchain=first)
    assert first.generation!=second.generation
    assert next_control.integrated==list(NAMES) and next_control.copies==1
    assert (first.root/'usr/lib/libalpha.so').exists()
    subprocess.run([str(second.root/'usr/bin/gamma')],
        env=dict(os.environ,LD_LIBRARY_PATH=str(second.root/'usr/lib')),check=True)

def test_undeclared_dependency_fails_fresh_isolated_compilation(tmp_path):
    b,compiler,c=setup(tmp_path,'shared',DEVELOPMENT,undeclared=True)
    b.ensure(list(NAMES),toolchain=compiler)
    other=FixtureController(tmp_path,compiler,DEVELOPMENT,'isolated')
    isolated=ImageBuild(package_dir=b.package_dir,state_dir=b.state,runner=BoxControlRunner(execute=other),
        provenance=b.provenance,integrity_policy=DEVELOPMENT,compilation_environment='isolated',fresh_verification=True)
    with pytest.raises(ImageBuildError,match='status 1'):
        isolated.ensure(list(NAMES),toolchain=compiler)
    assert ('compile','gamma') in other.calls and ('install','gamma') not in other.calls

def test_shared_policy_change_refused(tmp_path):
    b,compiler,c=setup(tmp_path,'shared',DEVELOPMENT)
    pid=b.prepare_pipeline('image',compiler,targets=['gamma'])['pipeline_id']
    other=ImageBuild(package_dir=b.package_dir,state_dir=b.state,runner=b.runner,
        provenance=b.provenance,integrity_policy=DEVELOPMENT,compilation_environment='isolated')
    with pytest.raises(ImageBuildError,match='execution policy changed'):
        other.resume(pid)
    assert not c.calls and c.copies==0

def test_conflicting_package_output_blocks_integration(tmp_path):
    b,compiler,c=setup(tmp_path,'shared',DEVELOPMENT)
    original=c.shared_call
    def shared_call(req,key):
        if req['operation']=='integrate' and req['package']=='beta':
            # A preexisting non-directory is a collision, never an overwrite.
            target=c.root/'usr/lib/libbeta.so'
            target.write_text('preexisting file')
        return original(req,key)
    c.shared_call=shared_call
    with pytest.raises(ImageBuildError,match='output ownership conflict'):
        b.ensure(['gamma'],toolchain=compiler)
    assert ('compile','gamma') not in c.calls
    assert (c.root/'usr/lib/libbeta.so').read_text()=='preexisting file'
    assert b.inspect_pipeline(pipeline(b))['status']=='pending'
