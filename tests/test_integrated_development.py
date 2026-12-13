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


def test_canonical_historical_generation_archive_not_rehashed(tmp_path,monkeypatch):
    """Real prior canonical full archive, not a synthetic role graph."""
    from test_generation_provenance import pair,run
    from test_development_integrity import instrument
    from zog.image_build import ImageBuild
    from zog.image_build.generation_provenance import verify
    import zog.build_record as lib
    s=pair(tmp_path);published=run(s)
    pointer=published.manifest['build_record']
    canonical=s.provenance.store.get(pointer['record'])
    assert canonical['kind']=='generation'
    archive=canonical['data']['artifact']['digest']
    b=ImageBuild(package_dir=s.builder.package_dir,state_dir=s.builder.state,
        runner=s.builder.runner,provenance=s.provenance,integrity_policy=DEVELOPMENT)
    counts,paths=instrument(monkeypatch,b.state)
    checked=[]
    real=lib.verify_artifacts
    def checked_assets(bundle,paths):
        assert archive not in paths
        checked.extend(paths)
        return real(bundle,paths)
    monkeypatch.setattr(lib,'verify_artifacts',checked_assets)
    with b.locked():
        selection=b._select(published.root.parent)
        bundle=verify(b.provenance,selection)
        assert pointer['record'] in bundle['records']
        assert canonical['data']['content_manifest']['digest'] in checked
    assert counts['tree_hash_passes']==counts['rootfs_archive_verifications']==0,paths
    # Availability is NOT content verification: same-size archive-only
    # corruption does not fail development readback, but full mode rejects.
    from zog.image_build.artifact_roles import verify_retained_artifacts
    from zog.build_record.model import artifact_references
    archive_path=b.provenance.root/'artifacts'/archive[7:]
    with archive_path.open('r+b') as stream:
        original=stream.read(1);stream.seek(0);stream.write(bytes([original[0]^1]))
    with b.locked():
        assert pointer['record'] in verify(b.provenance,b._select(published.root.parent))['records']
    monkeypatch.setattr(lib,'verify_artifacts',real)
    with pytest.raises(ImageBuildError,match='required provenance artifact'):
        b.provenance._verify([pointer['record']],integrity_policy='full')
    with archive_path.open('r+b') as stream:stream.write(original)
    # The same archive digest in a required role must be verified.
    # Create a canonical required artifact record, with actual graph closure.
    from zog.build_record import make_record
    extra=make_record('package-output',dict(package='additional-evidence',attempt=None,
        artifacts=[canonical['data']['artifact']]),gaps=['Independent retained artifact'])
    key=b.provenance.store.put(extra)
    overlap=b.provenance.store.bundle([pointer['record'],key])
    paths_by_digest={a['digest']:b.provenance.root/'artifacts'/a['digest'][7:]
                     for row in overlap['records'].values() for a in artifact_references(row)}
    monkeypatch.setattr(lib,'verify_artifacts',real)
    report=verify_retained_artifacts(lib,overlap,paths_by_digest,development=True)
    assert next(a for a in report['artifact_verification'] if a['digest']==archive)['status']=='verified'
    path=paths_by_digest[archive]
    with path.open('r+b') as stream:
        original=stream.read(1);stream.seek(0);stream.write(bytes([original[0]^1]))
    with pytest.raises(ImageBuildError,match='required provenance artifact'):
        verify_retained_artifacts(lib,overlap,paths_by_digest,development=True)


def test_opening_plan_is_not_authority_and_binds_exact_attempt(tmp_path):
    from zog.image_build.runner import BoxControlRunner
    b,compiler,c=setup(tmp_path,'shared',DEVELOPMENT)
    plan=b.plan_shared_open(['gamma'],toolchain=compiler)
    assert not (b.state/'image-build/pipelines').exists()
    assert c.copies==0 and not c.calls
    runner=b.runner;b.runner=BoxControlRunner(execute=lambda request:None)
    with pytest.raises(ImageBuildError,match='shared-root contract'):
        b.ensure(['gamma'],toolchain=compiler,shared_open_plan=plan)
    assert not (b.state/'image-build/pipelines').exists()
    b.runner=runner
    with pytest.raises(ImageBuildError,match='opening plan differs'):
        b.ensure(['beta'],toolchain=compiler,shared_open_plan=plan)
    assert c.copies==0
    result=b.ensure(['gamma'],toolchain=compiler,shared_open_plan=plan)
    record=b.inspect_pipeline(plan['pipeline_id'])
    assert record['attempts']['image']==plan['attempt_id'] and record['shared_open_plan']==plan
    assert result.generation==record['generation'] and c.copies==1
