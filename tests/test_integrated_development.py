"""Source regressions for the integrated development boundaries."""
import pytest
from zog.image_build.artifact_roles import verification_requirements
from zog.image_build.metadata import identity
from zog.image_build.cleanup import abandoned_workspaces
from zog.image_build import ImageBuildError
from test_shared_compilation import setup,pipeline
from zog.image_build.integrity import DEVELOPMENT

def test_artifact_role_precedence():
    d='sha256:'+'a'*64
    archive=dict(name='source.tar',digest=d,size=4)
    row=dict(kind='source-selection',data=dict(archives=[archive],pin={'digest':d}))
    bundle={'records':{'source':row}}
    required,available,sizes=verification_requirements(bundle,development=True)
    assert required=={d} and available==set() and sizes[d]==4
    row['data']['pin']['digest']='sha256:'+'b'*64
    assert verification_requirements(bundle,development=True)[1]=={d}
    bundle['records']['output']=dict(kind='package-output',data=dict(artifacts=[archive]))
    assert d in verification_requirements(bundle,development=True)[0]
    assert d not in verification_requirements(bundle,development=True)[1]

def test_historical_assembly_archive_role():
    archive=dict(name='rootfs.tar',digest='sha256:'+'a'*64,size=10)
    content=dict(name='rootfs-content.json',digest='sha256:'+'b'*64,size=5)
    bundle={'records':{
        'generation':dict(kind='generation',data=dict(assembly_result='result',artifact=archive,content_manifest=content,verification=[])),
        'result':dict(kind='attempt-result',data=dict(attempt='start',outputs=['output'],outcome='succeeded')),
        'start':dict(kind='attempt-start',data=dict(inputs='inputs')),
        'inputs':dict(kind='build-inputs',data=dict(package='@rootfs-assembly',purpose='assembly',recipe=content,patches=[],materials=[])),
        'output':dict(kind='package-output',data=dict(package='@rootfs-assembly',attempt='start',artifacts=[archive,content]))}}
    assert verification_requirements(bundle,development=True)[1]=={archive['digest']}
    bundle['records']['inputs']['data']['materials']=[archive]
    assert not verification_requirements(bundle,development=True)[1]

def test_direct_staging_retirement_retry(tmp_path,monkeypatch):
    from zog.image_build import cleanup
    from zog.image_build.filesystem import write_json
    b,compiler,c=setup(tmp_path,'shared',DEVELOPMENT)
    attempt=b.state/'image-build/attempts/image-test';attempt.mkdir(parents=True)
    record={'pipeline_id':'a'*32}
    inputs={'kind':'image','fixture':True};gid=identity(inputs)
    binding=dict(schema=1,attempt=attempt.name,pipeline=record['pipeline_id'],generation=gid,inputs=inputs)
    pending=b.state/'image-build/publication'/gid
    (pending/'root').mkdir(parents=True)
    (pending/'root/file').write_text('partial')
    write_json(pending/'owner.json',binding)
    write_json(pending/'root.composition.json',{'outputs':[]})
    write_json(attempt/'direct-publication.json',binding)
    report={'reclaimable':[],'removed':[]}
    plan=cleanup._direct_staging_plan(b.state/'image-build',attempt,record,report)
    with monkeypatch.context() as m:
        def stop(path):raise OSError('cut after staging rename')
        m.setattr(cleanup,'discard_staging',stop)
        with pytest.raises(OSError,match='cut'):
            cleanup._reclaim_direct_staging(b.state,plan,report)
    assert not pending.exists()
    retired=attempt/'abandoned-publication'
    assert (retired/'root/file').is_file()
    plan=cleanup._direct_staging_plan(b.state/'image-build',attempt,record,report)
    cleanup._reclaim_direct_staging(b.state,plan,report)
    assert not (retired/'root').exists()
    assert (retired/'owner.json').is_file() and (retired/'root.composition.json').is_file()

def test_fixture_shared_release_cannot_authorize_reclamation(tmp_path):
    b,compiler,c=setup(tmp_path,'shared',DEVELOPMENT)
    c.fail='beta'
    with pytest.raises(ImageBuildError):b.ensure(['gamma'],toolchain=compiler)
    b.release_pipeline(pipeline(b))
    report=abandoned_workspaces(b)
    assert report['blocked'] and not report['reclaimable']
