"""Actual producer -> Box -> daemon -> PID1, disposable hosted runner only.

Test-only controller capability gates and independent test grant. Real GNU
assembler and relocatable linker commands compile an eight-package dependency
chain inside a single protected root. No simulated execution adapter.
"""
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import signal
import subprocess
import tempfile
import time
import pytest
from zog.image_build import ImageBuild, ImageBuildError
from zog.image_build.configuration import input_manifest
from zog.image_build.box_control_adapter import BoxControlExecutionAdapter
from zog.image_build.runner import BoxControlRunner
from zog.image_build.metadata import identity
from zog.image_build.filesystem import write_json
from zog.image_build.provenance import Provenance
from zog.image_build.integrity import DEVELOPMENT
from test_development_integrity import instrument

pytestmark=pytest.mark.skipif(os.environ.get('ZOG_INTEGRATED_PID1')!='1' or os.geteuid()!=0,
                             reason='explicit disposable hosted PID1 only')

def compiler_files(root):
    for name in ('as','ld'):
        source=Path(shutil.which(name))
        target=root/'usr/bin'/name
        target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(source,target)
        for line in subprocess.check_output(['ldd',str(source)],text=True).splitlines():
            fields=line.strip().split()
            if not fields:continue
            path=fields[2] if len(fields)>2 and fields[1]=='=>' else fields[0]
            if path.startswith('/'):
                target=root/path.lstrip('/')
                target.parent.mkdir(parents=True,exist_ok=True)
                shutil.copy2(path,target)
    return sum(p.stat().st_size for p in root.rglob('*') if p.is_file())

def recipes_at(base,count=8):
    recipes=base/'package';recipes.mkdir()
    monthly=dict(schema=1,date='2026-10-01',packages={})
    selected=dict(schema=1,date=monthly['date'],packages={})
    names=[f'pkg{i}' for i in range(count)]
    for i,name in enumerate(names):
        folder=recipes/name;folder.mkdir()
        raw=('.text\n.globl symbol%d\nsymbol%d:\n mov $%d, %%eax\n ret\n.section .note.GNU-stack,"",@progbits\n'%(i,i,i)).encode()
        source=folder/'source.s';source.write_bytes(raw)
        sources=[dict(url=source.as_uri(),sha256=hashlib.sha256(raw).hexdigest(),destination='source.s',archive=False)]
        deps=names[i-1:i] if i else []
        link=['/usr/bin/ld','-r']+([f'/{deps[0]}.o'] if deps else [])+['/image-build/source/part.o','-o',f'/image-build/output/{name}.o']
        for filename,obj in {'sources.py':sources,'dependencies.py':{'build':[],'runtime':deps},
            'build.py':{'build':[['/usr/bin/as','/image-build/source/source.s','-o','/image-build/source/part.o']], 'install':[link]},
            'produce-manifest.py':[name+'.o'],
            'license.py':dict(schema=1,package=name,version='fixture',status='unresolved',source=dict(url=sources[0]['url'],sha256=sources[0]['sha256']),
                expression=None,scope='fixture',evidence=[],components=[],patches=[],notes=['actual hosted assembler/linker fixture'])}.items():
            (folder/filename).write_text(repr(obj))
        monthly['packages'][name]={'recipes':{'stage':sources}}
        selected['packages'][name]=dict(sources=sources,project=name,recipe='stage')
    selected['monthly_identity']=identity(monthly);(recipes/'commit-pin.py').write_text(repr(selected))
    original=base/'original-pin.py';original.write_text(repr(monthly))
    return recipes,original,names


def select_grant(builder,compiler,targets,project,approvals,execution,storage):
    """TEST owner: approve the exact read-only plan before capability check."""
    plan=builder.plan_shared_open(targets,toolchain=compiler)
    grant=dict(schema='zog-shared-execution-selection-v1',project=str(project),peer=[0,0],
        selection=plan,project_backing=execution.backing_identity(project,(0,0)),
        state_backing=execution.backing_identity(project/'state',(0,0)),
        generation_inode=storage.inode(compiler.root.stat()))
    path=approvals/(hashlib.sha256(str(project).encode()).hexdigest()+'-'+plan['root_id']+'.json')
    assert not path.exists()
    write_json(path,grant);path.chmod(0o600)
    return plan

def test_actual_integrated_pipeline(monkeypatch):
    from zog.root_control import shared_execution as e
    from zog.root_control import shared_compilation as s
    from zog.root_control.build import BuildBackend
    from zog.root_control.daemon import RootControlDaemon
    from zog.root_control.systemd import BusctlSystemdBackend
    from zog.box_control import shared_builds
    from zog.box_control.api import BoxControl
    from zog.box_control.project import Project
    from zog.box_control.runtime.root_control import RootControlSystemdTransport
    from zog.image_build.cleanup import abandoned_workspaces
    with tempfile.TemporaryDirectory(dir='/var/lib',prefix='zog-integrated-test-') as d:
        base=Path(d);project=base/('project-'+hashlib.sha256(base.name.encode()).hexdigest()[:8]);state=project/'state'
        recipes,pinfile,names=recipes_at(base)
        root=base/'compiler';size=compiler_files(root)
        old=ImageBuild(package_dir=recipes,state_dir=state)
        compiler=old._publish(root,dict(schema=2,kind='image',architecture=platform.machine(),fixture=True),'image',{})
        original_inode=compiler.root.stat().st_ino
        pin=Provenance.capture_pin(state,pinfile,repository='fixture:catalogue',revision='1'*40,repository_path='pins/2026-10-01/commit-pin.py')
        p=Provenance(state,host_id='fixture-host',project_id='fixture-project',pin=pin)
        store=base/'protected';store.mkdir(mode=0o700)
        approvals=base/'approvals';approvals.mkdir(mode=0o700)
        sock=base/'control.sock'
        pid=os.fork()
        if pid==0:
            try:
                assert e.CAPABILITY_COMPLETE is False
                e.CAPABILITY_COMPLETE=True
                systemd=BusctlSystemdBackend()
                ordinary=BuildBackend(systemd,directory=base/'ordinary')
                shared=e.SharedExecution(systemd,store,approvals,ordinary)
                RootControlDaemon(sock,systemd_backend=systemd,shared_execution=shared).serve()
            except BaseException:
                import traceback;traceback.print_exc()
                os._exit(71)
        try:
            deadline=time.monotonic()+10
            while not sock.exists():
                assert time.monotonic()<deadline
                time.sleep(.05)
            control=BoxControl(Project(project),systemd_transport=RootControlSystemdTransport(sock,timeout_seconds=60))
            adapter=BoxControlExecutionAdapter(control,startup_timeout_seconds=15,termination_grace_seconds=3,
                wait_timeout_seconds=60,resource_limits={'thread-count-maximum':64,'memory-maximum-bytes':512*1024*1024},
                input_manifest_id=input_manifest)
            assert adapter.shared_root_contract is None
            monkeypatch.setattr(shared_builds,'CLIENT_COMPLETE',True)
            assert adapter.shared_root_contract is None  # no selected grant yet
            b=ImageBuild(package_dir=recipes,state_dir=state,runner=BoxControlRunner(execute=adapter,timeout=30),
                provenance=p,integrity_policy=DEVELOPMENT,compilation_environment='shared')
            plan=select_grant(b,compiler,[names[-1]],project,approvals,e,s)
            assert adapter.shared_root_contract=='zog-shared-compilation-v1'
            counts,paths=instrument(monkeypatch,state)
            copy=shutil.copytree
            def checked_copy(source,dest,*a,**kw):
                assert Path(source)!=compiler.root
                assert not Path(dest).is_relative_to(state/'image-build/publication')
                return copy(source,dest,*a,**kw)
            monkeypatch.setattr(shutil,'copytree',checked_copy)
            real_call=adapter.shared_call;roots=[];cut=[True];expected_order=list(names)
            def grant_and_call(req,key):
                if req['operation']=='open':
                    # TEST administrator: independently cross-check the selected
                    # compiler, graph and pipeline before issuing one grant.
                    assert req['compiler_root']==str(compiler.root)
                    assert req['compiler_manifest_identity']==identity(compiler.manifest)
                    assert req['package_order']==expected_order
                    record=b.inspect_pipeline(req['pipeline_id'])
                    assert req['attempt_id'] in record['attempts'].values()
                    path=approvals/(hashlib.sha256(str(project).encode()).hexdigest()+'-'+req['root_id']+'.json')
                    assert json.loads(path.read_text())['selection']==req
                    if req['root_id'] not in roots:roots.append(req['root_id'])
                value=real_call(req,key)
                if req['operation']=='integrate' and cut[0]:
                    cut[0]=False
                    raise OSError('producer lost integration reply')
                return value
            monkeypatch.setattr(adapter,'shared_call',grant_and_call)
            with pytest.raises(OSError,match='lost integration reply'):
                b.ensure([names[-1]],toolchain=compiler,shared_open_plan=plan)
            pid1=next((state/'image-build/pipelines').iterdir()).name
            result=b.resume(pid1)
            assert len(roots)==1
            status=control.shared_reclamation_status(roots[0])
            assert status['cleanup_verified'] and status['footprint_absent'] and status['pending'] is None
            assert status['import_io']['completed_full_imports']==1
            assert status['import_io']['bytes_read']==size==status['import_io']['bytes_written']
            assert status['import_io']['hash_bytes']==0
            assert len(status['integrations'])==8 and len(status['jobs'])==16
            assert all(j['process_cleanup_complete'] and j['resources_released'] for j in status['jobs'])
            assert compiler.root.stat().st_ino==original_inode
            assert not (result.root/'usr/bin/as').exists()
            symbols=subprocess.check_output(['nm',str(result.root/(names[-1]+'.o'))],text=True)
            assert all(f'symbol{i}' in symbols for i in range(8))
            assert counts['tree_hash_passes']==counts['rootfs_archive_creations']==counts['rootfs_archive_verifications']==0,paths
            assert b.resume(pid1).generation==result.generation
            print('INTEGRATED_IO',json.dumps(dict(import_io=status['import_io'],integrations=status['integrations'],
                jobs=status['jobs'],producer=counts),sort_keys=True))
            # A different target chain produces a distinct pending generation.
            # Interrupt after composition, abandon, and prove fresh admission
            # reclaims only disposable workspace and unpublished staging bytes.
            expected_order[:]=names[:1]
            plan=select_grant(b,compiler,[names[0]],project,approvals,e,s)
            original_compose=b._compose
            with monkeypatch.context() as m:
                def interrupted(*args,**kwargs):
                    original_compose(*args,**kwargs)
                    raise OSError('cut before publication')
                m.setattr(b,'_compose',interrupted)
                with pytest.raises(OSError,match='cut before publication'):
                    b.ensure([names[0]],toolchain=compiler,shared_open_plan=plan)
            records=[json.loads(f.read_text()) for f in (state/'image-build/pipelines').glob('*/pipeline.json')]
            abandoned=next(x for x in records if x['status']=='pending')
            attempt=state/'image-build/attempts'/next(iter(abandoned['attempts'].values()))
            b.release_pipeline(abandoned['pipeline_id'])
            report=abandoned_workspaces(b)
            assert not report['blocked'] and report['estimated_reclaimable_bytes']>0
            # Inject failure after actual removal of the shared source tree.
            from zog.image_build import cleanup
            real_discard=cleanup.discard_staging
            with monkeypatch.context() as m:
                def cut_cleanup(path):
                    real_discard(path)
                    if path==attempt/'packages'/names[0]/'source':
                        raise OSError('cut after shared source removal')
                m.setattr(cleanup,'discard_staging',cut_cleanup)
                with pytest.raises(ImageBuildError,match='cut after shared source removal'):
                    abandoned_workspaces(b,apply=True)
            # Admission resumes durable reclamation, not a new compiler import.
            new=b.prepare_pipeline('image',compiler,targets=[names[1]])
            assert new['status']=='prepared'
            assert not (attempt/'packages'/names[0]/'source').exists()
            assert not (attempt/'abandoned-publication/root').exists()
            assert (attempt/'abandoned-publication/owner.json').is_file()
            assert (attempt/'packages'/names[0]/'result.json').is_file()
            assert (attempt/'packages'/names[0]/'output'/ (names[0]+'.o')).is_file()
            assert result.root.is_dir() and compiler.root.is_dir()
            from zog.image_build.generation_provenance import verify
            verified=verify(b.provenance,b._select(result.root.parent))
            assert verified['roots']==[result.manifest['build_record']['record']]
            kept=json.loads((attempt/'packages'/names[0]/'result.json').read_text())
            binding=json.loads((attempt/'packages'/names[0]/'provenance.json').read_text())
            b.provenance.verify_output({'output':binding['output'],'result':binding['result']},names[0],kept)
            assert counts['tree_hash_passes']==counts['rootfs_archive_creations']==counts['rootfs_archive_verifications']==0
        finally:
            os.kill(pid,signal.SIGTERM)
            os.waitpid(pid,0)


@pytest.mark.parametrize('cut',['binding-only','before-open','lost-open-reply','checkpoint-only','applying'])
def test_actual_producer_recovery_only(cut,monkeypatch):
    """Actual daemon restart: new work refused; exact retirement, no replay."""
    from zog.root_control import shared_execution as e
    from zog.root_control import shared_compilation as s
    from zog.root_control.build import BuildBackend
    from zog.root_control.daemon import RootControlDaemon
    from zog.root_control.systemd import BusctlSystemdBackend
    from zog.box_control import shared_builds
    from zog.box_control.api import BoxControl
    from zog.box_control.project import Project
    from zog.box_control.runtime.root_control import RootControlSystemdTransport
    from zog.image_build.shared_compilation import SharedCompilation
    from zog.image_build.cleanup import abandoned_workspaces
    monkeypatch.setattr(shared_builds,'CLIENT_COMPLETE',True)
    with tempfile.TemporaryDirectory(dir='/var/lib',prefix='zog-producer-recovery-') as d:
        base=Path(d);project=base/('project-'+hashlib.sha256(base.name.encode()).hexdigest()[:8]);state=project/'state'
        recipes,pinfile,names=recipes_at(base,count=2)
        root=base/'compiler';size=compiler_files(root)
        old=ImageBuild(package_dir=recipes,state_dir=state)
        compiler=old._publish(root,dict(schema=2,kind='image',architecture=platform.machine(),fixture=True),'image',{})
        pin=Provenance.capture_pin(state,pinfile,repository='fixture:catalogue',revision='1'*40,repository_path='pins/2026-10-01/commit-pin.py')
        p=Provenance(state,host_id='fixture-host',project_id='fixture-project',pin=pin)
        store=base/'protected';store.mkdir(mode=0o700)
        approvals=base/'approvals';approvals.mkdir(mode=0o700)
        sock=base/'control.sock'
        def daemon(recovery=False):
            sock.unlink(missing_ok=True)
            child=os.fork()
            if child==0:
                try:
                    e.CAPABILITY_COMPLETE=True
                    if cut=='applying' and not recovery:
                        real_replace=os.replace
                        def replace(src,dst,*args,**kwargs):
                            value=real_replace(src,dst,*args,**kwargs)
                            target=Path(dst)
                            if target.name=='pkg0.o' and target.parent.name=='root' and target.is_relative_to(store):
                                os._exit(73)
                            return value
                        os.replace=replace
                    systemd=BusctlSystemdBackend()
                    ordinary=BuildBackend(systemd,directory=base/'ordinary')
                    shared=e.SharedExecution(systemd,store,approvals,ordinary,
                        **({'mode':'recovery'} if recovery else {}))
                    RootControlDaemon(sock,systemd_backend=systemd,shared_execution=shared).serve()
                except BaseException:
                    import traceback;traceback.print_exc()
                    os._exit(71)
            deadline=time.monotonic()+10
            while not sock.exists():
                assert time.monotonic()<deadline
                time.sleep(.05)
            return child
        child=daemon()
        def stop():
            os.kill(child,signal.SIGTERM)
            os.waitpid(child,0)
        try:
            transport=RootControlSystemdTransport(sock,timeout_seconds=60)
            control=BoxControl(Project(project),systemd_transport=transport)
            adapter=BoxControlExecutionAdapter(control,startup_timeout_seconds=15,termination_grace_seconds=3,
                wait_timeout_seconds=30,resource_limits={'thread-count-maximum':64,'memory-maximum-bytes':512*1024*1024},
                input_manifest_id=input_manifest)
            b=ImageBuild(package_dir=recipes,state_dir=state,runner=BoxControlRunner(execute=adapter,timeout=30),
                provenance=p,integrity_policy=DEVELOPMENT,compilation_environment='shared')
            plan=select_grant(b,compiler,[names[-1]],project,approvals,e,s)
            roots=[]
            original=SharedCompilation._call
            def cut_call(owner,path,operation,arguments,status,**kwargs):
                if operation=='open':
                    req=dict(operation='open',**arguments)
                    rid=req['root_id'];roots.append(rid)
                    assert req==plan
                    if cut=='binding-only':raise OSError('recovery cut')
                return original(owner,path,operation,arguments,status,**kwargs)
            real_call=adapter.shared_call
            def cut_rpc(req,key):
                if req['operation']=='open' and cut=='before-open':raise OSError('recovery cut')
                value=real_call(req,key)
                if req['operation']=='open' and cut=='lost-open-reply':raise OSError('recovery cut')
                return value
            def no_submit(*args,**kwargs):raise OSError('recovery cut')
            with monkeypatch.context() as m:
                m.setattr(SharedCompilation,'_call',cut_call)
                m.setattr(adapter,'shared_call',cut_rpc)
                if cut=='checkpoint-only':
                    m.setattr(control,'submit_shared_build_job',no_submit)
                if cut=='applying':
                    from zog.box_control.errors import RecoveryRequired
                    with pytest.raises(RecoveryRequired):
                        b.ensure([names[-1]],toolchain=compiler,shared_open_plan=plan)
                else:
                    with pytest.raises(OSError,match='recovery cut'):
                        b.ensure([names[-1]],toolchain=compiler,shared_open_plan=plan)
            assert len(roots)==1
            rid=roots[0]
            record=next(json.loads(f.read_text()) for f in (state/'image-build/pipelines').glob('*/pipeline.json'))
            attempt=state/'image-build/attempts'/next(iter(record['attempts'].values()))
            open_path=attempt/'shared-compilation/open.json'
            if cut=='binding-only':assert not open_path.exists()
            elif cut not in ('checkpoint-only','applying'):assert 'receipt' not in json.loads(open_path.read_text())
            if cut=='applying':
                assert os.waitstatus_to_exitcode(os.waitpid(child,0)[1])==73
                child=daemon(recovery=True)
                old_status=control.shared_root_status(rid)
                pending=old_status['pending']
                assert pending is not None
                integration=attempt/'shared-compilation/integration-000000.json'
                intent=json.loads(integration.read_text())
                assert 'receipt' not in intent
            else:
                old_status=control.shared_root_status(rid)
                stop();child=daemon(recovery=True)
            if cut in ('binding-only','before-open'):assert old_status['import_io'] is None
            else:assert old_status['import_io']['completed_full_imports']==1
            assert adapter.shared_root_contract is None
            operations=[]
            orig_rpc=transport.shared_compilation
            orig_job=transport.shared_build_call
            def recovery_rpc(operation,**kw):
                if operation=='call':
                    action=kw['request']['operation'];operations.append(action)
                    if cut=='applying' and action=='integrate':
                        # Compact payload may carry inventory_ref; exact RPC ID remains the same.
                        assert kw['request_id']==intent['request_id']
                    else:assert action in ('release','workspace-release')
                return orig_rpc(operation,**kw)
            def recovery_job(operation,**kw):
                operations.append(operation)
                assert operation in ('observe','cancel','cleanup')
                return orig_job(operation,**kw)
            with monkeypatch.context() as m:
                m.setattr(transport,'shared_compilation',recovery_rpc)
                m.setattr(transport,'shared_build_call',recovery_job)
                # No execution admission even though cleanup works.
                from zog.image_build.shared_compilation import require_port
                with pytest.raises(ImageBuildError,match='shared-root contract'):require_port(b)
                assert b.release_pipeline(record['pipeline_id'])['status']=='released'
                assert b.release_pipeline(record['pipeline_id'])['status']=='released'
                receipt=json.loads((attempt/'shared-compilation/release.json').read_text())
                assert receipt['receipt']['state']=='released'
                assert receipt['receipt']==control.shared_status(receipt['request'],receipt['request_id'])
                assert ('receipt' in json.loads(open_path.read_text()))==(cut in ('checkpoint-only','applying'))
                proof=control.shared_reclamation_status(rid)
                assert proof['state']=='released' and proof['cleanup_verified'] and proof['footprint_absent']
                assert proof['import_io']==old_status['import_io']
                if cut=='checkpoint-only':
                    assert len(proof['jobs'])==1 and proof['jobs'][0]['resources_released']
                elif cut=='applying':
                    assert len(proof['jobs'])==2 and all(j['resources_released'] for j in proof['jobs'])
                    assert len(proof['integrations'])==1 and proof['pending'] is None
                    assert json.loads(integration.read_text())['receipt']['state']=='integrated'
                else:assert not proof['jobs']
                assert not abandoned_workspaces(b)['blocked']
                assert not abandoned_workspaces(b,apply=True)['blocked']
                assert not abandoned_workspaces(b,apply=True)['removed']
            assert 'release' in operations
            assert adapter.shared_root_contract is None
            # Restart normal fixture daemon; fresh admission is possible only
            # after verified cleanup, no new command or import in this test.
            stop();child=daemon()
            assert b.prepare_pipeline('image',compiler,targets=[names[0]])['status']=='prepared'
            print('RECOVERY_ONLY',json.dumps(dict(cut=cut,import_io=proof['import_io'],
                jobs=proof['jobs'],operations=operations,release=receipt['receipt']),sort_keys=True))
        finally:
            stop()
