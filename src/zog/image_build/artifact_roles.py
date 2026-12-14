"""Role-aware artifact availability and verification for development graphs."""
from pathlib import Path
import stat
from .errors import ImageBuildError


def artifact_occurrences(bundle, *, development):
    """A digest is availability-only iff EVERY reference has an exempt role.

    A canonical full generation's archive occurs twice: in the generation
    and the corresponding assembly package-output. Exempt that output edge
    only when it is linked through the successful assembly result/start/input.
    Names or digest equality alone cannot exempt a package artifact.
    """
    from zog.build_record.model import artifact_references
    records=bundle['records']
    assembly_archives={}
    if development:
        for row in records.values():
            if row['kind']!='generation':
                continue
            data=row['data']
            result=records.get(data['assembly_result'],{})
            start=records.get(result.get('data',{}).get('attempt'),{})
            inputs=records.get(start.get('data',{}).get('inputs'),{})
            if (result.get('kind')!='attempt-result' or result['data'].get('outcome')!='succeeded'
                    or start.get('kind')!='attempt-start' or inputs.get('kind')!='build-inputs'
                    or inputs['data'].get('purpose')!='assembly'):
                continue
            for key in result['data'].get('outputs',[]):
                output=records.get(key,{})
                if (output.get('kind')=='package-output'
                        and output['data'].get('attempt')==result['data']['attempt']
                        and output['data'].get('package')==inputs['data'].get('package')
                        and data['artifact'] in output['data']['artifacts']):
                    assembly_archives.setdefault(key,[]).append(data['artifact'])
    occurrences=[]
    for key,row in records.items():
        data=row['data'];kind=row['kind']
        refs=list(artifact_references(row))
        # Remove ONLY exact role occurrences, never all matching digests.
        exempt=[]
        if development:
            if kind=='source-selection':
                exempt=list(data['archives'])
            elif kind=='source-archive':
                exempt=list(refs)
            elif kind=='generation':
                exempt=[data['artifact']]
            elif key in assembly_archives:
                # A distinct duplicate occurrence remains a required edge.
                exempt=[assembly_archives[key][0]]
        remaining=list(exempt)
        for index,a in enumerate(refs):
            archive_only=a in remaining
            if archive_only:
                remaining.remove(a)
            occurrences.append((key,index,a,archive_only))
        if remaining:
            raise ImageBuildError('archive role is absent from artifact references')
    return occurrences


def verification_requirements(bundle, *, development):
    """Collapse exact occurrences; any mandatory occurrence wins."""
    required=set()
    available=set()
    sizes={}
    for _,_,a,archive_only in artifact_occurrences(bundle,development=development):
        (available if archive_only else required).add(a['digest'])
        size=a['size'];digest=a['digest']
        if size is not None:
            if digest in sizes and sizes[digest]!=size:
                raise ImageBuildError('conflicting retained artifact sizes: '+digest)
            sizes[digest]=size
    return required,available-required,sizes


def verify_retained_artifacts(library,bundle,paths,*,development):
    required,available,sizes=verification_requirements(bundle,development=development)
    if set(paths)!=required|available:
        raise ImageBuildError('retained artifact path set differs from graph')
    for key,path in paths.items():
        try:
            info=Path(path).lstat()
        except OSError as error:
            raise ImageBuildError('required provenance artifact unavailable or changed: '+key) from error
        if not stat.S_ISREG(info.st_mode):
            raise ImageBuildError('retained provenance artifact is not a regular file: '+key)
        if key in available and key in sizes and info.st_size!=sizes[key]:
            raise ImageBuildError('retained provenance archive availability size differs: '+key)
    report=library.verify_artifacts(bundle,{key:paths[key] for key in required})
    statuses={a['digest']:a['status'] for a in report['artifact_verification']}
    if statuses!={**{key:'verified' for key in required},**{key:'not-provided' for key in available}}:
        raise ImageBuildError('required provenance artifact unavailable or changed')
    # Keep the canonical library report intact: not-provided means NOT
    # cryptographically verified. Availability is a distinct local observation.
    return dict(report,archive_availability=[dict(digest=key,status='available-not-content-verified')
                                            for key in sorted(available)])
