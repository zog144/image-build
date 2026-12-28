"""Abandoned workspace safety and admission regressions; no native Host."""
import errno
import json
import os
from pathlib import Path
from types import SimpleNamespace
import pytest
from zog.image_build import ImageBuildError
from zog.image_build.cleanup import abandoned_workspaces
from zog.image_build.filesystem import write_json
from zog.image_build.metadata import identity as cleanup_identity
from test_source_build import prepared


def failed(prepared):
    b,runner,_,toolchain=prepared
    runner.fail='test'
    with pytest.raises(ImageBuildError):
        b.ensure(['consumer'],toolchain=toolchain)
    record=next(json.loads(p.read_text()) for p in
                (b.state/'image-build/pipelines').glob('*/pipeline.json')
                if json.loads(p.read_text())['status']=='pending')
    attempt=b.state/'image-build/attempts'/next(iter(record['attempts'].values()))
    package=attempt/'packages/library'
    return b,runner,toolchain,record,attempt,package


def test_pending_protected_then_repeated_release_and_fresh_submission(prepared):
    for _ in range(2):
        b,runner,toolchain,r,a,p=failed(prepared)
        (p/'output/partial').write_bytes(b'x'*4096)
        report=abandoned_workspaces(b)
        assert any(x['path']==str(a) and x['allocated_bytes']>0 for x in report['protected'])
        assert not report['reclaimable']
        assert (p/'root').is_dir()
        error=json.loads((a/'status.json').read_text())['error']
        b.release_pipeline(r['pipeline_id'])
        assert json.loads((a/'status.json').read_text())['error']==error
        report=abandoned_workspaces(b)
        assert not report['blocked'] and report['estimated_reclaimable_bytes']>0
        assert (p/'output/partial').exists()
        # Prepare a fresh operation, but stop before any compilation.
        # A new failure must never inherit the old disposable trees.
        runner.fail='compile'
        with pytest.raises(ImageBuildError):
            b.ensure(['consumer'],toolchain=toolchain)
        assert not any((p/n).exists() for n in ('root','source','output'))
        assert (p/'build-0.log').exists() and (p/'prepared.json').exists()
        assert (b.state/'image-build/pipelines'/r['pipeline_id']/'package').is_dir()
        assert toolchain.root.is_dir()
        assert json.loads((a/'abandoned-cleanup.json').read_text())['phase']=='complete'
        pending=next(json.loads(q.read_text()) for q in
                  (b.state/'image-build/pipelines').glob('*/pipeline.json')
                  if json.loads(q.read_text())['status']=='pending')
        b.release_pipeline(pending['pipeline_id'])


def test_preserve_verified_dependency_and_fixture_diagnostics(prepared):
    b,runner,_,toolchain=prepared
    original=runner.run
    def fail(root,source,output,args,env,log):
        if args==['compile','consumer']:
            raise ImageBuildError('later failure')
        return original(root,source,output,args,env,log)
    runner.run=fail
    with pytest.raises(ImageBuildError):
        b.ensure(['consumer'],toolchain=toolchain)
    r=next(json.loads(p.read_text()) for p in (b.state/'image-build/pipelines').glob('*/pipeline.json')
           if json.loads(p.read_text())['status']=='pending')
    a=b.state/'image-build/attempts'/next(iter(r['attempts'].values()))
    p=a/'packages/consumer'; f=p/'test-fixture-cache'
    for path in (f/'root',f/'output',a/'composed'):
        path.mkdir(parents=True);(path/'partial').write_text('partial')
    (f/'root.json').write_text('{}')
    b.release_pipeline(r['pipeline_id'])
    report=abandoned_workspaces(b,apply=True)
    assert not (f/'root').exists() and not (f/'output').exists()
    assert not (a/'composed').exists() and (f/'root.json').exists()
    assert (a/'packages/library/output/usr/share/library').read_text()=='library'
    assert (a/'packages/library/result.json').exists()


def test_interruption_resume_and_external_link(prepared,monkeypatch):
    from zog.image_build import cleanup
    b,_,_,r,a,p=failed(prepared)
    outside=b.state/'outside';outside.mkdir();(outside/'keep').write_text('keep')
    (p/'source/link').symlink_to(outside)
    b.release_pipeline(r['pipeline_id'])
    real=cleanup.discard_staging
    def fail(path):
        if path==p/'source':raise OSError('interruption')
        real(path)
    with monkeypatch.context() as m:
        m.setattr(cleanup,'discard_staging',fail)
        with pytest.raises(ImageBuildError,match='interruption'):
            abandoned_workspaces(b,apply=True)
    assert json.loads((a/'abandoned-cleanup.json').read_text())['phase']=='removing'
    assert not (p/'root').exists() and (p/'source').exists()
    abandoned_workspaces(b,apply=True)
    assert (outside/'keep').exists()
    assert json.loads((a/'abandoned-cleanup.json').read_text())['phase']=='complete'
    assert abandoned_workspaces(b,apply=True)['removed']==[]


@pytest.mark.parametrize('fault',['symlink','mount','ancestor-attempts','ancestor-image-build','foreign','incomplete','checkpoint','unique-resource-pending','unique-release-pending','unique-checkpoint-pending','unique-progress-pending','orphan-progress','orphan-observation','unreleased-status'])
def test_abandoned_refusal_blocks_next_admission(prepared,monkeypatch,fault):
    from zog.image_build import cleanup
    b,runner,toolchain,r,a,p=failed(prepared)
    b.release_pipeline(r['pipeline_id'])
    if fault=='symlink':
        (p/'root').rename(p/'old-root');(p/'root').symlink_to(p/'old-root')
    elif fault=='mount':
        monkeypatch.setattr(cleanup,'_mounts',lambda:[p/'source'])
    elif fault=='ancestor-attempts':
        monkeypatch.setattr(cleanup,'_mounts',lambda:[a.parent])
    elif fault=='ancestor-image-build':
        monkeypatch.setattr(cleanup,'_mounts',lambda:[a.parent.parent])
    elif fault=='foreign':
        original=Path.lstat
        def lstat(path,*args,**kw):
            value=original(path,*args,**kw)
            if path==p/'source/payload.txt':
                fields=list(value);fields[4]=os.geteuid()+1
                return os.stat_result(fields)
            return value
        monkeypatch.setattr(Path,'lstat',lstat)
    elif fault=='incomplete':
        write_json(p/'registration-pending.json',{'resource_id':'x'})
    elif fault=='checkpoint':
        write_json(p/'build-0.controller.json',{'resource_id':'x'})
    elif fault.startswith('unique-'):
        names={'unique-resource-pending':'controller-resources.json.abcd1234.pending',
               'unique-release-pending':'controller-released.json.abcd1234.pending',
               'unique-checkpoint-pending':'build-0.controller.json.abcd1234.pending',
               'unique-progress-pending':'registration-progress.json.abcd1234.pending'}
        (p/names[fault]).write_text('retained interrupted publication')
    elif fault=='orphan-progress':
        write_json(p/'registration-progress.json',{'resource_id':'x','state':'ready'})
    elif fault=='orphan-observation':
        write_json(p/'build-0.observation.json',{'job_id':'x'})
    else:
        write_json(a/'status.json',{'status':'pending'})
    count=len(runner.calls)
    before=set((b.state/'image-build/pipelines').iterdir())
    report=abandoned_workspaces(b)
    assert report['blocked']
    assert not report['reclaimable']
    with pytest.raises(ImageBuildError):
        b.ensure(['consumer'],toolchain=toolchain)
    assert len(runner.calls)==count
    assert set((b.state/'image-build/pipelines').iterdir())==before
    assert (p/'source').exists()
    assert not (a/'abandoned-cleanup.json').exists()


@pytest.mark.parametrize('fault',['live-job','unknown-job','foreign-peer','ready-root','missing-receipt','foreign-registration','orphan-live-job','wrong-lineage','pruned-root-present','released','pruned'])
def test_controller_release_gate(prepared,fault):
    from zog.box_control.build_protocol import INHERITED_EXECUTION_CONTRACT
    b,_,_,r,a,p=failed(prepared)
    b.release_pipeline(r['pipeline_id'])
    rid='a'*32
    intent=dict(prepared_root=str(p/'root'),source_directory=str(p/'source'),
                output_directory=str(p/'output'),input_manifest_id=cleanup_identity(json.loads((p/'prepared.json').read_text())))
    write_json(p/'controller-resources.json',dict(resource_id=rid,registration=intent))
    if fault!='missing-receipt':
        write_json(p/'controller-released.json',{'resource_id':rid})
    state=b.state
    project=SimpleNamespace(state_dir=state,lock_file=state/'box-control.lock',
        require_state_allowed=lambda:None,validate_external_state=lambda:None)
    def inspect(resource_id):
        assert resource_id==rid
        return dict(resource_id=rid,state='ready' if fault=='ready-root' else 'released',
                    execution_identity={'uid':os.geteuid()+(fault=='foreign-peer'),'gid':os.getegid()})
    transport=SimpleNamespace(build_registration_status=lambda **kw: {'resource_id':kw['resource_id'],'state':'ready' if fault=='pruned-root-present' else 'absent'})
    control=SimpleNamespace(project=project,systemd_transport=transport,inspect_build_root=inspect)
    config=dict(project_root=str(state.parent),socket_path=str(state.parent/'test.sock'))
    b.runner.execute=SimpleNamespace(control=control,configuration=lambda:config)
    # Explicit synthetic historical policy binding, never native record edits.
    prior=b.inspect_pipeline(r['pipeline_id']);prior['policy']={'controller':config}
    write_json(b._pipeline_directory(r['pipeline_id'])/'pipeline.json',prior)
    if fault=='wrong-lineage':
        b.runner.execute.configuration=lambda:dict(config,socket_path=str(state.parent/'foreign.sock'))
    if fault not in ('pruned','pruned-root-present'):
        write_json(state/'build-resource'/f'{rid}.json',dict(schema=1,entity='resource:'+rid,
            resource_id=rid,execution_contract=INHERITED_EXECUTION_CONTRACT,intent=intent,state='released'))
    if fault in ('live-job','unknown-job','released','orphan-live-job'):
        jid='b'*32
        write_json(state/'build-job'/f'{jid}.json',dict(schema=1,entity='job:'+jid,job_id=jid,
            execution_contract=INHERITED_EXECUTION_CONTRACT,request={'build_root_id':'d'*32 if fault=='orphan-live-job' else rid},
            state='running' if fault in ('live-job','orphan-live-job') else 'completed',
            outcome='unknown' if fault=='unknown-job' else 'nonzero-exit',
            process_cleanup_complete=fault not in ('live-job','orphan-live-job'),resources_released=fault not in ('live-job','orphan-live-job')))
    if fault=='foreign-registration':
        other='c'*32
        write_json(state/'build-resource'/f'{other}.json',dict(schema=1,entity='resource:'+other,
            resource_id=other,execution_contract=INHERITED_EXECUTION_CONTRACT,intent=intent,state='ready'))
    if fault in ('released','pruned'):
        assert not abandoned_workspaces(b,apply=True)['blocked']
        assert not (p/'source').exists()
        assert (p/'controller-released.json').exists()
    else:
        with pytest.raises(ImageBuildError,match='no authoritative resource mapping' if fault=='orphan-live-job' else rid if fault!='foreign-registration' else 'overlaps'):
            abandoned_workspaces(b,apply=True)
        assert (p/'source').exists()
        if fault == 'ready-root':
            # Whole-attempt deletion must not trust the stale local
            # released row when the protected resource still exists.
            from zog.image_build.cleanup import delete_attempts
            with pytest.raises(ImageBuildError,match='protected build resource not released'):
                delete_attempts(b,apply=True)
            assert a.exists() and (p/'source').exists()


def test_interrupted_target_replacement_refused(prepared,monkeypatch):
    from zog.image_build import cleanup
    b,_,_,r,a,p=failed(prepared)
    b.release_pipeline(r['pipeline_id'])
    real=cleanup.discard_staging
    def interrupt(path):
        if path==p/'source':
            raise OSError('interrupt')
        real(path)
    with monkeypatch.context() as m:
        m.setattr(cleanup,'discard_staging',interrupt)
        with pytest.raises(ImageBuildError,match='interrupt'):
            abandoned_workspaces(b,apply=True)
    (p/'source').rename(p/'retained-original-source')
    (p/'source').mkdir()
    (p/'source/new').write_text('foreign replacement')
    with pytest.raises(ImageBuildError,match='replaced or reappeared'):
        abandoned_workspaces(b,apply=True)
    assert (p/'source/new').read_text()=='foreign replacement'


def test_unregistered_execution_evidence_is_not_release(prepared):
    b,_,_,r,a,p=failed(prepared)
    b.release_pipeline(r['pipeline_id'])
    write_json(p/'build-0.execution.json',{'cleanup_complete':True})
    with pytest.raises(ImageBuildError,match='without registration'):
        abandoned_workspaces(b,apply=True)
    assert (p/'root').exists()


def test_separately_mounted_state_anchor_is_allowed(prepared,monkeypatch):
    from zog.image_build import cleanup
    b,_,toolchain,r,a,p=failed(prepared)
    b.release_pipeline(r['pipeline_id'])
    monkeypatch.setattr(cleanup,'_mounts',lambda:[b.state])
    assert abandoned_workspaces(b)['estimated_reclaimable_bytes']>0
    b.prepare_pipeline('image',toolchain,targets=['consumer'])
    assert not (p/'root').exists()


@pytest.mark.parametrize('boundary',['partial-rmtree','intent-rename','target-unlink','completion-rename'])
def test_cleanup_durability_boundaries(prepared,monkeypatch,boundary):
    from zog.image_build import cleanup,filesystem
    b,runner,toolchain,r,a,p=failed(prepared)
    b.release_pipeline(r['pipeline_id'])
    receipt=a/'abandoned-cleanup.json'
    before=set((b.state/'image-build/pipelines').iterdir())
    evidence={q:q.read_bytes() for q in (p/'prepared.json',p/'build-0.log',a/'status.json')}
    root_inode=(p/'root').stat().st_ino
    with monkeypatch.context() as m:
        if boundary=='partial-rmtree':
            real=filesystem.shutil.rmtree
            unlink=filesystem.os.unlink
            # Interrupt the real rmtree during its descriptor-relative file
            # removal, after at least one successful unlink. The root inode
            # remains intact and is resumed, not renamed or replaced.
            (p/'root/extra').write_text('extra disposable file')
            deleted=[]
            def remove(path,*args,**kwargs):
                if path!=p/'root':
                    return real(path,*args,**kwargs)
                def interrupt(name,*aa,**kk):
                    if deleted:
                        raise OSError(errno.EIO, 'injected partial rmtree')
                    result=unlink(name,*aa,**kk)
                    deleted.append(name)
                    return result
                with monkeypatch.context() as inner:
                    inner.setattr(filesystem.os,'unlink',interrupt)
                    return real(path,*args,**kwargs)
            m.setattr(filesystem.shutil,'rmtree',remove)
        elif boundary=='target-unlink':
            real=filesystem.sync_directory
            def sync(path):
                if path==p and not (p/'root').exists():
                    raise OSError('injected unlink before sync')
                return real(path)
            m.setattr(filesystem,'sync_directory',sync)
        else:
            real=cleanup.sync_directory
            def sync(path):
                if path==a and receipt.exists():
                    phase=json.loads(receipt.read_text())['phase']
                    if phase==('removing' if boundary=='intent-rename' else 'complete'):
                        raise OSError('injected receipt rename before sync')
                return real(path)
            m.setattr(cleanup,'sync_directory',sync)
        with pytest.raises(ImageBuildError,match='injected'):
            b.prepare_pipeline('image',toolchain,targets=['consumer'])
    assert set((b.state/'image-build/pipelines').iterdir())==before
    if boundary in ('partial-rmtree','intent-rename'):
        assert (p/'root').stat().st_ino==root_inode
    if boundary=='partial-rmtree':
        assert len(deleted)==1
    if boundary=='intent-rename':
        assert (p/'root/usr/share/compiler-second').exists()
        assert (p/'source').exists()
    if boundary=='completion-rename':
        assert json.loads(receipt.read_text())['phase']=='complete'
    b.prepare_pipeline('image',toolchain,targets=['consumer'])
    assert not any((p/n).exists() for n in ('root','source','output'))
    assert json.loads(receipt.read_text())['phase']=='complete'
    assert all(q.read_bytes()==raw for q,raw in evidence.items())
    assert toolchain.root.is_dir()


@pytest.mark.parametrize('with_cache',[False,True])
@pytest.mark.parametrize('wrong_output',[False,True])
def test_retained_fixture_recipe_and_shared_output(prepared,with_cache,wrong_output):
    from test_provenance import ReleaseFixture
    from zog.image_build.runner import BoxControlRunner,BuildExecutionResult
    b,runner,_,toolchain=prepared
    spec=dict(schema=1,execution_user_id=21001,execution_group_id=21001,
              thread_count_maximum=2048,device_profile='private-null-permission-test',
              files={'etc/passwd':'fixture'})
    if with_cache:
        spec.update(cache_command=['ldconfig'],cache_artifact='cache',cache_destination='etc/ld.so.cache')
    (b.package_dir/'library/integration.py').write_text(repr({'test_fixtures':spec}))
    def run(request):
        if request.command[0]=='ldconfig':
            (request.output/'cache').write_bytes(b'generated')
        if request.command==('install','library'):
            target=request.output/'usr/share/library'
            target.parent.mkdir(parents=True);target.write_text('library')
        return BuildExecutionResult('runtime','invocation',7 if request.command==('compile','consumer') else 0,True,'fixture-journal')
    adapter=ReleaseFixture(b.state,run)
    config=dict(adapter.configuration(),execution_user_id=21001,execution_group_id=21001,
                device_profile='private-null-permission-test',resource_limits={'thread-count-maximum':2048})
    adapter.configuration=lambda:config
    b.runner=BoxControlRunner(execute=adapter)
    with pytest.raises(ImageBuildError,match='status 7'):
        b.ensure(['consumer'],toolchain=toolchain)
    record=next(json.loads(q.read_text()) for q in (b.state/'image-build/pipelines').glob('*/pipeline.json')
                if json.loads(q.read_text())['status']=='pending')
    a=b.state/'image-build/attempts'/next(iter(record['attempts'].values()))
    p=a/'packages/library';f=p/'test-fixture-cache'
    assert (p/'output/usr/share/library').read_text()=='library'
    b.release_pipeline(record['pipeline_id'])
    row=json.loads((f/'controller-resources.json').read_text())
    assert row['registration']['output_directory']==str(f/'output' if with_cache else p/'output')
    if wrong_output:
        row['registration']['output_directory']=str(p/'output' if with_cache else f/'output')
        write_json(f/'controller-resources.json',row)
        # A self-consistent wrong local registration still violates the retained recipe.
        local=b.state/'build-resource'/f"{row['resource_id']}.json"
        value=json.loads(local.read_text());value['intent']=row['registration'];write_json(local,value)
        with pytest.raises(ImageBuildError,match='registration path differs'):
            abandoned_workspaces(b,apply=True)
        assert (a/'packages/consumer/root').exists()
    else:
        abandoned_workspaces(b,apply=True)
        assert not (f/'output').exists()
        assert not (a/'packages/consumer/root').exists()
    assert (p/'output/usr/share/library').read_text()=='library'
    assert (f/'root.json').exists()
