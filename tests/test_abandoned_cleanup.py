"""Abandoned workspace safety and admission regressions; no native Host."""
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


@pytest.mark.parametrize('fault',['symlink','mount','foreign','incomplete','checkpoint','unreleased-status'])
def test_abandoned_refusal_blocks_next_admission(prepared,monkeypatch,fault):
    from zog.image_build import cleanup
    b,runner,toolchain,r,a,p=failed(prepared)
    b.release_pipeline(r['pipeline_id'])
    if fault=='symlink':
        (p/'root').rename(p/'old-root');(p/'root').symlink_to(p/'old-root')
    elif fault=='mount':
        monkeypatch.setattr(cleanup,'_mounts',lambda:[p/'source'])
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
    else:
        write_json(a/'status.json',{'status':'pending'})
    count=len(runner.calls)
    report=abandoned_workspaces(b)
    assert report['blocked']
    with pytest.raises(ImageBuildError):
        b.ensure(['consumer'],toolchain=toolchain)
    assert len(runner.calls)==count
    assert (p/'source').exists()
    assert not (a/'abandoned-cleanup.json').exists()


@pytest.mark.parametrize('fault',['live-job','unknown-job','foreign-peer','ready-root','missing-receipt','foreign-registration','orphan-live-job','released','pruned'])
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
    transport=SimpleNamespace(build_registration_status=lambda **kw: {'resource_id':kw['resource_id'],'state':'absent'})
    control=SimpleNamespace(project=project,systemd_transport=transport,inspect_build_root=inspect)
    config=dict(project_root=str(state.parent),socket_path=str(state.parent/'test.sock'))
    b.runner.execute=SimpleNamespace(control=control,configuration=lambda:config)
    # Explicit synthetic historical policy binding, never native record edits.
    prior=b.inspect_pipeline(r['pipeline_id']);prior['policy']={'controller':config}
    write_json(b._pipeline_directory(r['pipeline_id'])/'pipeline.json',prior)
    if fault!='pruned':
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
