"""Reclaim disposable workspaces; never remove outputs, generations or job evidence.

Callers hold the image-build lock. Durable intent precedes removal, so interrupted
cleanup can be repeated. A package result remains the resume checkpoint.
"""
import argparse
import json
import os
import re
import stat
from contextlib import nullcontext
from pathlib import Path
from .errors import ImageBuildError
from .filesystem import inventory, discard_staging, write_json
from .metadata import identity


def released(directory):
    registration = directory / 'controller-resources.json'
    receipt = directory / 'controller-released.json'
    if registration.exists():
        if not receipt.exists():
            raise ImageBuildError(f'controller resources still protected: {directory}')
        if json.loads(registration.read_text())['resource_id'] != json.loads(receipt.read_text())['resource_id']:
            raise ImageBuildError('release receipt identity mismatch')
    elif list(directory.glob('*.controller.json')):
        raise ImageBuildError('controller checkpoints without resource registration')


def checked_tree(path):
    if path.is_symlink():
        raise ImageBuildError(f'cleanup target is a symlink: {path}')
    if not path.exists():
        return
    # ismount alone misses bind mounts on the same filesystem.
    mountinfo = Path('/proc/self/mountinfo')
    if not mountinfo.exists():
        raise ImageBuildError('mount inventory unavailable; refusing cleanup')
    for line in mountinfo.read_text().splitlines():
        mount = Path(re.sub(r'\\([0-7]{3})', lambda m: chr(int(m[1], 8)), line.split()[4]))
        if mount == path or path in mount.parents:
            raise ImageBuildError(f'cleanup target contains a mount: {mount}')
    device = path.parent.stat().st_dev
    for root, directories, _ in os.walk(path, followlinks=False):
        candidate = Path(root)
        if candidate.stat().st_dev != device or os.path.ismount(candidate):
            raise ImageBuildError(f'cleanup target contains a mount: {candidate}')
        directories[:] = [name for name in directories if not (candidate / name).is_symlink()]


def discard_work(directory, names, binding, *, apply):
    directory = Path(directory)
    if directory.is_symlink() or directory.resolve() != directory.absolute():
        raise ImageBuildError('cleanup owner traverses a symlink')
    if any(name not in {'root', 'source', 'composed'} for name in names):
        raise ImageBuildError('unsupported cleanup target')
    released(directory)
    paths = [directory / name for name in names]
    for path in paths:
        checked_tree(path)
    receipt = directory / 'workspace-cleanup.json'
    intent = {'schema': 1, 'binding': binding, 'names': list(names)}
    if receipt.exists():
        saved = json.loads(receipt.read_text())
        if any(saved.get(key) != value for key, value in intent.items()):
            raise ImageBuildError('cleanup binding changed')
    existing = [str(path) for path in paths if path.exists()]
    if apply:
        write_json(receipt, dict(intent, phase='removing'))
        for path in paths:
            if path.exists():
                discard_staging(path)
        write_json(receipt, dict(intent, phase='complete'))
    return existing


def package_workspace(directory, *, apply=True):
    directory = Path(directory)
    result = json.loads((directory / 'result.json').read_text())
    if inventory(directory / 'output') != result['outputs']:
        raise ImageBuildError('package outputs changed; refusing cleanup')
    from .test_fixtures import cleanup as cleanup_test_fixtures
    removed=cleanup_test_fixtures(directory,apply=apply)
    return removed+discard_work(directory, ('root', 'source'), result, apply=apply)


def completed_workspaces(builder, *, apply=False):
    """Conservative sweep: only attempts owned by completed pipelines.

    Unfinished, failed, released and unowned attempts are retained. All package
    outputs stay in place for dependency reuse and integrity verification.
    """
    from .engine import read_selection
    report = {'apply': apply, 'paths': [], 'retained': []}
    with builder.locked():
        base = builder.state / 'image-build'
        for path in sorted((base / 'pipelines').glob('*/pipeline.json')):
            record = json.loads(path.read_text())
            if record['status'] != 'complete':
                report['retained'].append(str(path.parent))
                continue
            read_selection(base / 'generations' / record['generation'])
            for name in record['attempts'].values():
                if Path(name).name != name or name in {'.', '..'}:
                    raise ImageBuildError('invalid attempt name')
                attempt = base / 'attempts' / name
                if json.loads((attempt / 'status.json').read_text())['status'] != 'complete':
                    raise ImageBuildError('completed pipeline has an incomplete attempt')
                for package in sorted((attempt / 'packages').iterdir()):
                    if not (package / 'result.json').exists():
                        report['retained'].append(str(package))
                        continue
                    report['paths'] += package_workspace(package, apply=apply)
                # Composition is recoverable from retained outputs; only terminal
                # pipelines bypass composition verification on resume.
                report['paths'] += discard_work(attempt, ('composed',),
                    {'pipeline_id': record['pipeline_id'], 'generation': record['generation']}, apply=apply)
    return report



# Abandonment is an owner decision, not an inference from a failed command.
# No controller mutation is performed by this sweep.
def _present(path):
    return path.exists() or path.is_symlink()


def _owned(path, *, directory=True):
    if path.resolve() != path.absolute():
        raise ImageBuildError(f'cleanup path traverses a symlink: {path}')
    st = path.lstat()
    if (not (stat.S_ISDIR(st.st_mode) if directory else stat.S_ISREG(st.st_mode))
            or st.st_uid != os.geteuid()
            or (not directory and (st.st_nlink != 1 or st.st_mode & 0o022))):
        raise ImageBuildError(f'foreign or unsafe cleanup identity: {path}')
    return st


def _json(path):
    _owned(path, directory=False)
    value = json.loads(path.read_text())
    if not isinstance(value, dict):
        raise ImageBuildError(f'invalid cleanup evidence: {path}')
    return value


def _leaf(name):
    if not isinstance(name, str) or Path(name).name != name or name in ('', '.', '..'):
        raise ImageBuildError(f'invalid cleanup identity: {name!r}')
    return name


def _directories(path):
    if not _present(path):
        return []
    _owned(path)
    return [_child for _child in sorted(path.iterdir())
            if _child.is_dir() or _child.is_symlink()]


def _mounts():
    try:
        return [Path(re.sub(r'\\([0-7]{3})', lambda m: chr(int(m[1], 8)), line.split()[4]))
                for line in Path('/proc/self/mountinfo').read_text().splitlines()]
    except (OSError, IndexError) as error:
        raise ImageBuildError('mount inventory unavailable; refusing cleanup') from error


def _overlap(a, b):
    return a == b or a in b.parents or b in a.parents


def _measure(path, attempt, *, strict=True):
    """lstat walk; count allocated blocks, not apparent sizes; never follow links.
    Multiply linked files are excluded from estimated reclaimable bytes."""
    if not _present(path):
        return 0
    _owned(path)
    if any(_overlap(path, mount) and (mount == attempt or attempt in mount.parents)
           for mount in _mounts()):
        raise ImageBuildError(f'cleanup target or attempt contains a mount: {path}')
    checked_tree(path)
    device = path.lstat().st_dev
    total = 0
    for current, dirs, files in os.walk(path, followlinks=False):
        parent = Path(current)
        for item in [parent, *(parent / n for n in dirs + files)]:
            st = item.lstat()
            if strict and (st.st_uid != os.geteuid() or st.st_dev != device):
                raise ImageBuildError(f'foreign execution identity or filesystem: {item}')
            if not (stat.S_ISDIR(st.st_mode) or stat.S_ISREG(st.st_mode) or stat.S_ISLNK(st.st_mode)):
                raise ImageBuildError(f'unsupported cleanup file type: {item}')
            # Directories counted on visit; symlink-to-directory is a leaf.
            if item == parent or not stat.S_ISDIR(st.st_mode):
                if stat.S_ISDIR(st.st_mode) or st.st_nlink == 1:
                    total += st.st_blocks * 512
        dirs[:] = [n for n in dirs if not (parent/n).is_symlink()]
    return total


def _controller_snapshot(builder):
    """Caller holds Image-build and the existing Box-control Project lock.
    The local registry is controller-owned, not a new mutation/repair API."""
    control = getattr(getattr(builder.runner, 'execute', None), 'control', None)
    if control is None:
        return None, {}, []
    from zog.box_control.build_protocol import INHERITED_EXECUTION_CONTRACT, canonical_registration
    from zog.box_control.build_jobs import BuildJobs
    if Path(control.project.state_dir).resolve() != builder.state.resolve():
        raise ImageBuildError('cleanup controller Project differs from image-build state')
    control.project.require_state_allowed()
    store = BuildJobs(control)
    if _present(store.marker):
        raise ImageBuildError(f'controller recovery required: {store.marker}')
    resources, jobs = {}, []
    for directory, kind in ((store.resources, 'resource'), (store.directory, 'job')):
        if not _present(directory):
            continue
        _owned(directory)
        for path in sorted(directory.glob('*.json')):
            _owned(path, directory=False)
            record = store.load(kind+':'+path.stem)
            if kind == 'resource':
                if record.get('resource_id') != path.stem:
                    raise ImageBuildError(f'controller resource identity differs: {path}')
                # Historical formats cannot authorize deletion. Their paths
                # still protect overlapping workspaces.
                if record.get('execution_contract') == INHERITED_EXECUTION_CONTRACT:
                    canonical_registration(record['intent'])
                resources[path.stem] = record
            else:
                if record.get('job_id') != path.stem:
                    raise ImageBuildError(f'controller job identity differs: {path}')
                jobs.append(record)
    return control, resources, jobs


def _registration(owner, attempt, control, resources, jobs):
    path = owner/'controller-resources.json'
    receipt = owner/'controller-released.json'
    checkpoints = sorted(owner.glob('*.controller.json'))
    if any(_present(owner/name) for name in ('registration-pending.json',
                                          'controller-resources.json.pending',
                                          'controller-released.json.pending')):
        raise ImageBuildError(f'incomplete controller registration/release: {owner}')
    if not _present(path):
        if checkpoints or _present(receipt):
            raise ImageBuildError(f'controller evidence without registration: {owner}')
        return None
    resource = _json(path)
    rid = resource.get('resource_id')
    if not isinstance(rid, str) or not re.fullmatch('[0-9a-f]{32}', rid):
        raise ImageBuildError(f'invalid controller resource identity: {path}')
    if control is None:
        raise ImageBuildError(f'{rid}: configured controller required for cleanup: {owner}')
    if not _present(receipt) or _json(receipt) != {'resource_id':rid}:
        raise ImageBuildError(f'{rid}: authoritative release receipt missing or differs: {owner}')
    from zog.box_control.build_protocol import INHERITED_EXECUTION_CONTRACT, canonical_registration
    from zog.box_control.build_jobs import BuildJobs
    intent = canonical_registration(resource.get('registration'))
    root = owner/('probe-root' if owner == attempt else 'root')
    package = owner.parent if owner.name in ('test-fixture-cache','test-fixture-runtime') else owner
    source = (attempt/'probe-source' if owner == attempt else package/'source')
    output = (attempt/'probe-output' if owner == attempt else
              owner/'output' if owner.name == 'test-fixture-cache' else package/'output')
    for key, expected in (('prepared_root',root),('source_directory',source),('output_directory',output)):
        if intent[key] != str(expected) or expected.resolve() != expected:
            raise ImageBuildError(f'{rid}: controller registration path differs: {key} {owner}')
    local = resources.get(rid)
    if local is not None:
        if (local.get('state') != 'released' or local.get('intent') != intent
                or local.get('execution_contract') != INHERITED_EXECUTION_CONTRACT):
            raise ImageBuildError(f'{rid}: controller resource is not authoritatively released: {owner}')
        remote = control.inspect_build_root(rid)
        if remote.get('resource_id') != rid or remote.get('state') not in ('released','absent'):
            raise ImageBuildError(f'{rid}: protected controller root still retained: {owner}')
    # A pruned controller row is not evidence of release on its own. The
    # existing caller receipt is emitted only after successful public release.
    for checkpoint in checkpoints:
        saved = _json(checkpoint)
        job_id = BuildJobs.job_id(saved['request_id'])
        if saved.get('resource_id') != rid or saved.get('job_id') != job_id:
            raise ImageBuildError(f'{rid}: command checkpoint identity differs: {checkpoint}')
        matching = [j for j in jobs if j.get('job_id') == job_id]
        if matching and (matching[0].get('request_id') != saved['request_id']
                         or matching[0].get('request',{}).get('build_root_id') != rid):
            raise ImageBuildError(f'{rid}: command belongs to another resource: {checkpoint}')
    for job in jobs:
        if job.get('request',{}).get('build_root_id') == rid:
            if (job.get('execution_contract') != INHERITED_EXECUTION_CONTRACT
                    or job.get('process_cleanup_complete') is not True
                    or job.get('resources_released') is not True
                    or job.get('state') != 'completed' or job.get('outcome') in (None,'unknown')):
                raise ImageBuildError(f'{rid}: job {job.get("job_id")} not terminal and released')
    return resource


def _partial_output(package):
    # An output with any verified/result or unfinished success-finalization
    # evidence is retained. Unknown provenance is never converted to failure.
    if any(_present(package/n) for n in ('result.json','result.json.pending',
                                        'artifact-reuse.json','finalization.json')):
        return False
    for name in ('provenance.json','provenance-finalizing.json'):
        path = package/name
        if _present(path):
            value = _json(path)
            if name == 'provenance.json':
                if not value.get('result') or value.get('output'):
                    return False
            elif value.get('data',{}).get('outcome') not in ('failed','cancelled'):
                return False
    return not any(_present(package/n) for n in ('provenance-preparing.json',
              'provenance.json.pending','provenance-finalizing.json.pending'))


def _abandoned_plans(builder, report, control, resources, jobs):
    base = builder.state.resolve()/'image-build'
    if not _present(base):
        return []
    _owned(base)
    attempts = base/'attempts'
    owners = {}
    plans = []
    for folder in _directories(base/'pipelines'):
        _owned(folder)
        record = _json(folder/'pipeline.json')
        if record.get('schema') != 1 or record.get('pipeline_id') != folder.name:
            raise ImageBuildError(f'invalid pipeline cleanup binding: {folder}')
        for name in record['attempts'].values():
            name = _leaf(name)
            if name in owners:
                raise ImageBuildError(f'ambiguous pipeline ownership of attempt: {name}')
            owners[name] = record
    for attempt in _directories(attempts):
        _owned(attempt)
        record = owners.get(attempt.name)
        if not record or record.get('status') != 'released' or record.get('released') is not True:
            report['protected'].append({'path':str(attempt),'reason':'not explicitly abandoned',
                                        'allocated_bytes':None})
            continue
        status = _json(attempt/'status.json')
        if status.get('status') != 'released' or status.get('pipeline_id',record['pipeline_id']) != record['pipeline_id']:
            raise ImageBuildError(f'{attempt}: abandoned attempt is not terminal released')
        # Only these fixed metadata owners are known to the current producer.
        packages = _directories(attempt/'packages')
        scopes = [(attempt, ('composed','probe-root','probe-source','probe-output'))]
        for package in packages:
            _owned(package)
            names = ['root','source']
            if _partial_output(package):
                names.append('output')
            elif _present(package/'output'):
                report['protected'].append({'path':str(package/'output'),
                    'reason':'retained package result or provenance recovery evidence',
                    'allocated_bytes':_measure(package/'output',attempt,strict=False)})
            scopes.append((package,tuple(names)))
            for name in ('test-fixture-cache','test-fixture-runtime'):
                fixture = package/name
                if _present(fixture):
                    _owned(fixture)
                    scopes.append((fixture,('root','output') if name=='test-fixture-cache' else ('root',)))
        # Validate every registration before deleting even the first shared
        # source/output tree. Test fixture jobs can share the package workspace.
        known = {}
        for owner, names in scopes:
            _owned(owner)
            resource = _registration(owner,attempt,control,resources,jobs)
            if resource:
                rid = resource['resource_id']
                if rid in known:
                    raise ImageBuildError(f'duplicate controller resource: {rid}')
                known[rid] = resource
        for rid, resource in resources.items():
            for key in ('prepared_root','source_directory','output_directory'):
                raw = resource.get('intent',{}).get(key)
                if not isinstance(raw,str) or not Path(raw).is_absolute():
                    raise ImageBuildError(f'{rid}: unclassifiable controller registration')
                if _overlap(attempt,Path(raw)) and (resource.get('state')!='released' or rid not in known):
                    raise ImageBuildError(f'{rid}: foreign or unreleased controller registration overlaps {attempt}')
        binding = {'pipeline_id':record['pipeline_id'],'attempt_id':attempt.name,
                   'pipeline_identity':identity(record),'resources':known}
        # Use one immutable intent per attempt, not existing successful-package
        # cleanup receipts. The target list includes absent trees for retry.
        targets = [owner/name for owner,names in scopes for name in names]
        plan = {'schema':1,'binding':binding,
                'targets':[p.relative_to(attempt).as_posix() for p in targets]}
        receipt = attempt/'abandoned-cleanup.json'
        if _present(receipt):
            saved = _json(receipt)
            if saved != dict(plan,phase=saved.get('phase')) or saved.get('phase') not in ('removing','complete'):
                raise ImageBuildError(f'abandoned cleanup intent changed: {receipt}')
            if saved['phase']=='complete' and any(_present(p) for p in targets):
                raise ImageBuildError(f'completed abandoned cleanup target reappeared: {attempt}')
        for path in targets:
            if _present(path):
                size = _measure(path,attempt)
                report['reclaimable'].append({'path':str(path),'allocated_bytes':size})
        plans.append((attempt,receipt,plan,targets))
    return plans


def abandoned_workspaces(builder, *, apply=False, locked=False):
    """Inventory or reclaim only explicitly released pipelines.

    Image-build lock precedes Box-control Project lock; no controller mutation
    API is entered while that lock is held. Caller may already hold the first.
    """
    report = {'apply':apply,'reclaimable':[],'protected':[],'blocked':[],
              'removed':[],'estimated_reclaimable_bytes':0}
    with (nullcontext() if locked else builder.locked()):
        try:
            control = getattr(getattr(builder.runner,'execute',None),'control',None)
            if control is not None:
                from zog.box_control.locking import ProjectLock
                guard = ProjectLock(control.project.lock_file,timeout_seconds=0)
            else:
                guard = nullcontext()
            with guard:
                control,resources,jobs = _controller_snapshot(builder)
                plans = _abandoned_plans(builder,report,control,resources,jobs)
                report['estimated_reclaimable_bytes'] = sum(r['allocated_bytes'] for r in report['reclaimable'])
                if apply:
                    for attempt,receipt,plan,targets in plans:
                        if _present(receipt) and _json(receipt)['phase']=='complete':
                            continue
                        # The prior save may have renamed before its barrier;
                        # repeat the durable intent before any destructive step.
                        write_json(receipt,dict(plan,phase='removing'))
                        for path in targets:
                            if _present(path):
                                _measure(path,attempt)
                                discard_staging(path)
                                report['removed'].append(str(path))
                        from .filesystem import sync_directory
                        for parent in sorted({p.parent for p in targets},key=str):
                            sync_directory(parent)
                        write_json(receipt,dict(plan,phase='complete'))
        except (ImageBuildError,OSError,ValueError,KeyError,TypeError,RuntimeError) as error:
            report['blocked'].append({'reason':str(error)})
            if apply:
                raise ImageBuildError(f'abandoned workspace reclamation blocked: {error}') from error
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--state-dir', type=Path, required=True)
    parser.add_argument('--apply', action='store_true', help='default is read-only inventory')
    parser.add_argument('--abandoned', action='store_true', help='inventory/reclaim explicitly released pipelines')
    parser.add_argument('--controller-config', type=Path)
    args = parser.parse_args()
    from .engine import ImageBuild
    from .configuration import configured_runner
    runner = configured_runner(args.controller_config,args.state_dir) if args.controller_config else None
    builder = ImageBuild(package_dir=Path('.'), state_dir=args.state_dir,runner=runner)
    operation = abandoned_workspaces if args.abandoned else completed_workspaces
    print(json.dumps(operation(builder, apply=args.apply), indent=2))


if __name__ == '__main__':
    main()
