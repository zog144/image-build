"""Reclaim disposable workspaces; never remove outputs, generations or job evidence.

Callers hold the image-build lock. Durable intent precedes removal, so interrupted
cleanup can be repeated. A package result remains the resume checkpoint.
"""
import argparse
import json
import os
import re
import stat
import tempfile
from contextlib import nullcontext
from pathlib import Path
from .errors import ImageBuildError
from .filesystem import inventory, discard_staging, write_json, sync_directory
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


def validate_cleanup_mounts(state):
    """The explicitly selected STATE directory is the trusted backing anchor.

    A mount at STATE (or its deployment-owned ancestors) is allowed; a mount
    beneath it in any cleanup/evidence namespace is not. mountinfo detects
    same-device bind mounts as well as different filesystems. No mount changes
    by privileged actors are permitted during the locked operation.
    """
    state = Path(state).absolute()
    _owned(state)
    namespaces = [state/name for name in (
        'image-build','build-job','build-resource','image-build.lock',
        'box-control.lock','mutation-incomplete.json','session-recovery-pending.json',
        'build-pruning.json')]
    for mount in _mounts():
        if any(mount == root or root in mount.parents for root in namespaces):
            raise ImageBuildError(f'unexpected mount below STATE anchor: {mount}')
    for name in ('image-build.lock','box-control.lock'):
        path = state/name
        if _present(path):
            _owned(path,directory=False)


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
    def error(exc):
        raise exc
    for current, dirs, files in os.walk(path, followlinks=False, onerror=error):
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
    for marker in (store.marker, builder.state/'session-recovery-pending.json',
                   builder.state/'build-pruning.json',
                   *builder.state.glob('mutation-incomplete.json.*.pending'),
                   *builder.state.glob('build-pruning.json.*.pending')):
        if _present(marker):
            raise ImageBuildError(f'controller recovery required: {marker}')
    resources, jobs = {}, []
    for directory, kind in ((store.resources, 'resource'), (store.directory, 'job')):
        if not _present(directory):
            continue
        _owned(directory)
        for pending in directory.glob('*.pending'):
            raise ImageBuildError(f'incomplete controller publication: {pending}')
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
    for job in jobs:
        rid = job.get('request',{}).get('build_root_id')
        if rid not in resources and not (job.get('state') == 'completed'
                and job.get('process_cleanup_complete') is True
                and job.get('resources_released') is True):
            raise ImageBuildError(f'controller job {job.get("job_id")} has no authoritative resource mapping: {rid}')
    return control, resources, jobs


def _controller_lineage(builder, record, rid):
    original = (record.get('policy') or {}).get('controller')
    execute = getattr(builder.runner,'execute',None)
    current = execute.configuration() if hasattr(execute,'configuration') else None
    if not isinstance(original,dict) or not isinstance(current,dict):
        raise ImageBuildError(f'{rid}: original controller lineage unavailable')
    for key in ('project_root','socket_path'):
        if (not isinstance(original.get(key),str) or not Path(original[key]).is_absolute()
                or original[key] != current.get(key)):
            raise ImageBuildError(f'{rid}: original controller {key} differs')
    if Path(original['project_root'])/'state' != builder.state.absolute():
        raise ImageBuildError(f'{rid}: original controller Project STATE differs')


def _retained_package(base, record, package):
    from .metadata import load_package
    snapshot = base/'pipelines'/record['pipeline_id']/'package'
    _owned(snapshot)
    if inventory(snapshot) != record['recipes']:
        raise ImageBuildError(f'retained recipe snapshot changed: {snapshot}')
    path = snapshot/package.name
    _owned(path)
    return load_package(path)


def _fixture_output(owner, package, base, record, rid):
    from .metadata import relative
    definition = _retained_package(base,record,package)
    spec = definition.integration['test_fixtures']
    keys = {'cache_command','cache_artifact','cache_destination'}
    supplied = keys.intersection(spec)
    if spec.get('schema')!=1 or (supplied and supplied!=keys):
        raise ImageBuildError(f'{rid}: invalid retained fixture specification: {owner}')
    original = _json(package/'prepared.json')
    policy = (record.get('policy') or {}).get('controller')
    if original['inputs']['package'] != definition.fingerprint or not isinstance(policy,dict):
        raise ImageBuildError(f'{rid}: fixture recipe or controller policy differs')
    expected = identity(dict(package=definition.fingerprint,spec=spec,prepared=original,policy=policy))
    cache = package/'test-fixture-cache'
    cache_record = _json(cache/'root.json')
    if cache_record.get('binding')!=expected or cache_record!=_json(cache/'prepared.json'):
        raise ImageBuildError(f'{rid}: fixture cache preparation binding differs')
    if owner==cache:
        return cache/'output' if supplied else package/'output'
    if not supplied:
        raise ImageBuildError(f'{rid}: unexpected runtime fixture for files-only specification')
    runtime = _json(owner/'root.json')
    bound = runtime.get('binding',{})
    destination = relative(spec['cache_destination'])
    matches = [row for row in runtime['root'] if row['path']==destination and row['kind']=='file']
    if (runtime!=_json(owner/'prepared.json') or bound.get('fixtures')!=expected
            or len(matches)!=1 or matches[0]['sha256']!=bound.get('cache')):
        raise ImageBuildError(f'{rid}: runtime fixture preparation binding differs')
    # The durable root inventory retains the cache digest even if reclamation
    # has already removed the cache output in an interrupted pass.
    return package/'output'


def _controller_pending(owner):
    prefixes = ('controller-resources.json','controller-released.json',
                'registration-pending.json','registration-progress.json')
    for path in owner.iterdir():
        name = path.name
        if name.endswith('.pending') and (
                any(name.startswith(prefix+'.') for prefix in prefixes)
                or re.search(r'\.(controller|execution|observation)\.json(?:\..*)?\.pending
    path = owner/'controller-resources.json'
    receipt = owner/'controller-released.json'
    checkpoints = sorted(owner.glob('*.controller.json'))
    _controller_pending(owner)
    if _present(owner/'registration-pending.json'):
        raise ImageBuildError(f'incomplete controller registration/release: {owner}')
    if not _present(path):
        # The synchronous port can have execution evidence without controller
        # registration only in unsupported/custom execution. It is not proof.
        if (checkpoints or _present(receipt) or list(owner.glob('*.execution.json'))
                or list(owner.glob('*.observation.json')) or _present(owner/'registration-progress.json')):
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
    _controller_lineage(builder,record,rid)
    progress = owner/'registration-progress.json'
    if _present(progress):
        observed = _json(progress)
        if observed.get('resource_id')!=rid or observed.get('state')!='ready':
            raise ImageBuildError(f'{rid}: incomplete registration progress: {progress}')
    from zog.box_control.build_protocol import INHERITED_EXECUTION_CONTRACT, canonical_registration
    from zog.box_control.build_jobs import BuildJobs
    intent = canonical_registration(resource.get('registration'))
    root = owner/('probe-root' if owner == attempt else 'root')
    package = owner.parent if owner.name in ('test-fixture-cache','test-fixture-runtime') else owner
    source = (attempt/'probe-source' if owner == attempt else package/'source')
    output = (attempt/'probe-output' if owner == attempt else
              _fixture_output(owner,package,base,record,rid) if owner != package else package/'output')
    for key, expected in (('prepared_root',root),('source_directory',source),('output_directory',output)):
        if intent[key] != str(expected) or expected.resolve() != expected:
            raise ImageBuildError(f'{rid}: controller registration path differs: {key} {owner}')
    prepared = owner/('probe-prepared.json' if owner == attempt else 'prepared.json')
    if not _present(prepared) or identity(_json(prepared)) != intent['input_manifest_id']:
        raise ImageBuildError(f'{rid}: preparation manifest identity differs: {prepared}')
    local = resources.get(rid)
    if local is not None:
        if (local.get('state') != 'released' or local.get('intent') != intent
                or local.get('execution_contract') != INHERITED_EXECUTION_CONTRACT):
            raise ImageBuildError(f'{rid}: controller resource is not authoritatively released: {owner}')
        remote = control.inspect_build_root(rid)
        if remote.get('resource_id') != rid or remote.get('state') not in ('released','absent'):
            raise ImageBuildError(f'{rid}: protected controller root still retained: {owner}')
        if remote.get('state') == 'released' and remote.get('execution_identity') != {'uid':os.geteuid(),'gid':os.getegid()}:
            raise ImageBuildError(f'{rid}: foreign authenticated execution identity: {owner}')
    else:
        # Local pruning removes the row only after protected forget. Verify
        # absence via the exact originally bound read-only transport as well.
        remote = control.systemd_transport.build_registration_status(
            project_root=Path((record['policy']['controller'])['project_root']),resource_id=rid)
        if remote != {'resource_id':rid,'state':'absent'}:
            raise ImageBuildError(f'{rid}: pruned local record but protected root not absent: {owner}')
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


def _partial_output(package, base, record):
    # Missing required provenance is never evidence of a failed output.
    if any(_present(package/n) for n in ('result.json','result.json.pending',
                                        'artifact-reuse.json','finalization.json',
                                        'provenance.json.pending','provenance-finalizing.json.pending',
                                        'provenance-preparing.json.pending')):
        return False
    markers = [package/n for n in ('provenance.json','provenance-preparing.json',
                                   'provenance-finalizing.json')]
    policy = (record.get('policy') or {}).get('provenance')
    if not any(_present(p) for p in markers):
        return policy is None
    if not isinstance(policy,dict):
        return False
    try:
        from zog.build_record import Store, record_id, verify_artifacts
        from zog.build_record.model import artifact_references
        from .filesystem import digest
        fields = {'schema','host_id','project_id','pin','retry_of'}
        if not ((set(policy)==fields and policy['schema']==1)
                or (set(policy)==fields|{'generation_contract'} and policy['schema']==2
                    and policy['generation_contract']=='rootfs-v1')):
            return False
        binding, start, final = map(_json,markers)
        owner = [policy['host_id'],policy['project_id'],package.parent.parent.name,package.name]
        prepared_path = package/'prepared.json'
        prepared = _json(prepared_path)
        inputs = prepared['inputs']
        definition = _retained_package(base,record,package)
        if (binding.get('schema')!=1
                or [binding.get('host_id'),binding.get('project_id')]!=owner[:2]
                or binding.get('package') != package.name
                or binding.get('build_id') != 'attempt:'+package.parent.parent.name
                or binding.get('output') is not None
                or binding.get('owner_inputs')!=identity(inputs)
                or inputs['package']!=definition.fingerprint
                or inputs['toolchain']!=Path(record['selection']).name
                or binding.get('prepared') != record_id(start)
                or binding.get('result') != record_id(final)
                or start.get('kind') != 'attempt-start'
                or start['data']['attempt_id'] != binding.get('attempt_id')
                or json.loads(binding['attempt_id']) != owner
                or start['data']['inputs']!=binding.get('inputs')
                or start['data'].get('retry_of')!=policy['retry_of'].get(package.name)
                or final.get('kind') != 'attempt-result'
                or final['data']['attempt'] != binding['prepared']
                or final['data']['outcome'] not in ('failed','cancelled')
                or final['data']['outputs'] != []):
            return False
        records = base/'build-record/records'
        artifacts = base/'build-record/artifacts'
        _owned(records); _owned(artifacts)
        store = Store(records)
        bundle = store.bundle([binding['result']])
        graph = bundle['records']
        if graph[binding['result']]!=final or graph[binding['prepared']]!=start:
            return False
        for key,row in graph.items():
            _owned(records/(key[7:]+'.json'),directory=False)
            if row['kind']=='attempt-start':
                scope = json.loads(row['data']['attempt_id'])
                if not isinstance(scope,list) or len(scope)!=4 or scope[:2]!=owner[:2]:
                    return False
        captured = graph[binding['inputs']]
        data = captured['data']
        options = data['options']
        if (captured['kind']!='build-inputs' or data['package']!=package.name
                or data['purpose']!='package'
                or data['step']!=definition.integration.get('stage_id','package-build')
                or data['target']!=inputs['architecture']
                or options.get('owner_inputs')!=identity(inputs)
                or options.get('recipe_identity')!=inputs['package']
                or options.get('toolchain_generation')!=inputs['toolchain']
                or options.get('dependency_identities')!=json.dumps(inputs['dependencies'],sort_keys=True,separators=(',',':'))):
            return False
        # The producer captures the exact prepared manifest and original pin.
        expected = {'name':'prepared-root.json','digest':'sha256:'+digest(prepared_path),
                    'size':prepared_path.stat().st_size}
        if [m for m in data['materials'] if m['name']=='prepared-root.json']!=[expected]:
            return False
        if any(graph[key]['kind']!='source-selection' or graph[key]['data']['pin']!=policy['pin']
               for key in data['sources']):
            return False
        pin = artifacts/policy['pin']['digest'][7:]
        _owned(pin,directory=False)
        if 'sha256:'+digest(pin)!=policy['pin']['digest']:
            return False
        paths = {a['digest']:artifacts/a['digest'][7:] for row in graph.values()
                 for a in artifact_references(row)}
        for path in paths.values():
            _owned(path,directory=False)
        report = verify_artifacts(bundle,paths)
        if any(row['status']!='verified' for row in report['artifact_verification']):
            return False
        # Cross-check captured recipe policy and frozen recipe bytes, not the
        # currently installed implementation (which may be a successor).
        recipe = _json(artifacts/data['recipe']['digest'][7:])
        execution = dict(record.get('policy') or {})
        execution.pop('provenance',None)
        if recipe['resolved']['policy']!=execution:
            return False
        snapshot = base/'pipelines'/record['pipeline_id']/'package'
        for asset in recipe['files']:
            if asset['name'].startswith('package/'):
                path = snapshot/package.name/asset['name'].removeprefix('package/')
            elif asset['name']=='materialized-commit-pin.py':
                path = snapshot/'commit-pin.py'
            else:
                continue
            if (not path.is_relative_to(snapshot) or '..' in path.parts):
                return False
            _owned(path,directory=False)
            if 'sha256:'+digest(path)!=asset['digest'] or path.stat().st_size!=asset['size']:
                return False
        for trace in package.glob('*.trace.json'):
            trace_data = _json(trace).get('provenance',{})
            if 'build_record' in trace_data:
                expected_binding = dict(prepared=binding['prepared'],inputs=binding['inputs'],
                    owner_binding=str(markers[0].relative_to(base)))
                if trace_data['build_record']!=expected_binding or trace_data.get('inputs')!=inputs:
                    return False
        return True
    except Exception:
        # Missing, foreign or inconsistent evidence protects output. Do not
        # construct another provenance owner or write any canonical records.
        return False


def _protected(path, reason, report):
    # Inventory only. Never traverse symlink/mount targets or count another
    # device; inaccessible data is explicitly unmeasured, not zero.
    row = {'path':str(path),'reason':reason,'allocated_bytes':None}
    if not report['apply']:
        try:
            if path.is_symlink():
                raise ImageBuildError('symlink not traversed')
            if path.is_dir():
                mounts = _mounts()
                if any(m == path or path in m.parents for m in mounts):
                    raise ImageBuildError('mounted subtree not traversed')
                device = path.lstat().st_dev
                seen = set()
                total = 0
                def error(exc):
                    raise exc
                for current, dirs, files in os.walk(path,followlinks=False,onerror=error):
                    parent = Path(current)
                    for item in [parent, *(parent/n for n in dirs+files)]:
                        st = item.lstat()
                        if st.st_dev != device:
                            raise ImageBuildError(f'foreign filesystem: {item}')
                        key = (st.st_dev,st.st_ino)
                        if key not in seen:
                            total += st.st_blocks*512
                            seen.add(key)
                    dirs[:] = [n for n in dirs if not (parent/n).is_symlink()]
                row['allocated_bytes'] = total
        except (OSError,ImageBuildError) as error:
            row['measurement_reason'] = str(error)
    report['protected'].append(row)


def _receipt_write(path, value):
    # Unique exclusive temporary file, never follow a predictable .pending
    # symlink. Replacing only this known metadata leaf is safe under both locks.
    if _present(path):
        _owned(path,directory=False)
    fd,temp = tempfile.mkstemp(prefix=path.name+'.',suffix='.pending',dir=path.parent)
    try:
        with os.fdopen(fd,'w') as stream:
            json.dump(value,stream,sort_keys=True,indent=2)
            stream.write('\n')
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp,path)
        sync_directory(path.parent)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)


def _pipeline_records(base):
    owners = {}
    for folder in _directories(base/'pipelines'):
        _owned(folder)
        if _present(folder/'pipeline.json.pending'):
            raise ImageBuildError(f'incomplete pipeline publication: {folder}')
        if not _present(folder/'pipeline.json'):
            # Snapshot creation interrupted before durable pipeline record.
            continue
        record = _json(folder/'pipeline.json')
        if record.get('schema') != 1 or record.get('pipeline_id') != folder.name:
            raise ImageBuildError(f'invalid pipeline cleanup binding: {folder}')
        for name in record['attempts'].values():
            name = _leaf(name)
            if name in owners:
                raise ImageBuildError(f'ambiguous pipeline ownership of attempt: {name}')
            owners[name] = record
    return owners


def _abandoned_plans(builder, report, control, resources, jobs):
    base = builder.state.resolve()/'image-build'
    if not _present(base):
        return []
    _owned(base)
    attempts = base/'attempts'
    owners = _pipeline_records(base)
    plans = []
    for name in ('generations','sources','package-artifacts','build-record','publication','pipelines'):
        if _present(base/name):
            _protected(base/name,'shared immutable store or retained publication/evidence',report)
    for name, record in owners.items():
        if record.get('status') == 'released' and record.get('released') is True and not _present(attempts/name):
            raise ImageBuildError(f'missing released attempt: {attempts/name}')
    for attempt in _directories(attempts):
        record = owners.get(attempt.name)
        if not record or record.get('status') != 'released' or record.get('released') is not True:
            _protected(attempt,'not explicitly abandoned',report)
            continue
        _owned(attempt)
        if (record.get('policy') or {}).get('controller') and control is None:
            raise ImageBuildError(f'{attempt}: original controller policy requires configured Project cleanup')
        if _present(attempt/'status.json.pending'):
            raise ImageBuildError(f'{attempt}: incomplete terminal status publication')
        status = _json(attempt/'status.json')
        if status.get('status') != 'released' or status.get('pipeline_id',record['pipeline_id']) != record['pipeline_id']:
            raise ImageBuildError(f'{attempt}: abandoned attempt is not terminal released')
        # Only these fixed metadata owners are known to the current producer.
        packages = _directories(attempt/'packages')
        scopes = [(attempt, ('composed','probe-root','probe-source','probe-output'))]
        for package in packages:
            _owned(package)
            names = ['root','source']
            if _partial_output(package,base,record):
                names.append('output')
            elif _present(package/'output'):
                _protected(package/'output','retained package result or provenance recovery evidence',report)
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
            resource = _registration(owner,attempt,control,resources,jobs,builder,record,base)
            if resource:
                rid = resource['resource_id']
                if rid in known:
                    raise ImageBuildError(f'duplicate controller resource: {rid}')
                known[rid] = resource
        for rid, resource in resources.items():
            for key in ('prepared_root','source_directory','output_directory'):
                raw = resource.get('intent',{}).get(key)
                if (not isinstance(raw,str) or not Path(raw).is_absolute()
                        or Path(raw).resolve() != Path(raw)):
                    raise ImageBuildError(f'{rid}: unclassifiable controller registration')
                if _overlap(attempt,Path(raw)) and (resource.get('state')!='released' or rid not in known):
                    raise ImageBuildError(f'{rid}: foreign or unreleased controller registration overlaps {attempt}')
        # Keep all non-whitelisted content (including retired stages and artifact
        # restoration evidence) untouched. No recursive metadata discovery.
        binding = {'pipeline_id':record['pipeline_id'],'attempt_id':attempt.name,
                   'pipeline_identity':identity(record),'resources':known}
        # Use one immutable intent per attempt, not existing successful-package
        # cleanup receipts. The target list includes absent trees for retry.
        targets = [owner/name for owner,names in scopes for name in names]
        plan = {'schema':1,'binding':binding,
                'targets':[p.relative_to(attempt).as_posix() for p in targets]}
        receipt = attempt/'abandoned-cleanup.json'
        current_ids = {}
        for path in targets:
            if _present(path):
                size = _measure(path,attempt)
                st = path.lstat()
                current_ids[path.relative_to(attempt).as_posix()] = [st.st_dev,st.st_ino]
                report['reclaimable'].append({'path':str(path),'allocated_bytes':size})
        if _present(receipt):
            saved = _json(receipt)
            prior_ids = saved.get('target_identities')
            if (not isinstance(prior_ids,dict) or not set(prior_ids)<=set(plan['targets'])
                    or saved != dict(plan,phase=saved.get('phase'),target_identities=prior_ids)
                    or saved.get('phase') not in ('removing','complete')):
                raise ImageBuildError(f'abandoned cleanup intent changed: {receipt}')
            if any(prior_ids.get(key)!=value for key,value in current_ids.items()):
                raise ImageBuildError(f'abandoned cleanup target replaced or reappeared: {attempt}')
            if saved['phase']=='complete' and current_ids:
                raise ImageBuildError(f'completed abandoned cleanup target reappeared: {attempt}')
            plan['target_identities'] = prior_ids
        else:
            plan['target_identities'] = current_ids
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
            validate_cleanup_mounts(builder.state)
            base = builder.state.absolute()/'image-build'
            if not _present(base):
                return report
            _owned(base)
            owners = _pipeline_records(base)
            has_abandoned = any(r.get('status') == 'released' and r.get('released') is True for r in owners.values())
            control = getattr(getattr(builder.runner,'execute',None),'control',None) if has_abandoned else None
            if has_abandoned and control is None and any(
                    _present(builder.state/name) and any((builder.state/name).iterdir())
                    for name in ('build-job','build-resource')):
                raise ImageBuildError('configured controller required to classify retained Project resources')
            if control is not None:
                from zog.box_control.locking import ProjectLock
                guard = ProjectLock(control.project.lock_file,timeout_seconds=0)
            else:
                guard = nullcontext()
            with guard:
                validate_cleanup_mounts(builder.state)
                control,resources,jobs = _controller_snapshot(builder) if has_abandoned else (None,{},[])
                for rid, resource in resources.items():
                    if resource.get('state') != 'released':
                        report['protected'].append({'resource_id':rid,'allocated_bytes':None,
                            'reason':'controller-owned resource '+str(resource.get('state'))+'; protected store not traversed'})
                plans = _abandoned_plans(builder,report,control,resources,jobs)
                report['estimated_reclaimable_bytes'] = sum(r['allocated_bytes'] for r in report['reclaimable'])
                if apply:
                    for attempt,receipt,plan,targets in plans:
                        validate_cleanup_mounts(builder.state)
                        if _present(receipt) and _json(receipt)['phase']=='complete':
                            # A visible completion may have lost its parent barrier.
                            with receipt.open('rb') as stream:
                                os.fsync(stream.fileno())
                            sync_directory(receipt.parent)
                            continue
                        # The prior save may have renamed before its barrier;
                        # repeat the durable intent before any destructive step.
                        # Re-establish receipt durability even after an earlier
                        # lost release-publication barrier. No new controller calls.
                        for resource in plan['binding']['resources'].values():
                            released_path = Path(resource['registration']['prepared_root']).parent/'controller-released.json'
                            _owned(released_path,directory=False)
                            with released_path.open('rb') as stream:
                                os.fsync(stream.fileno())
                            sync_directory(released_path.parent)
                        _receipt_write(receipt,dict(plan,phase='removing'))
                        for path in targets:
                            validate_cleanup_mounts(builder.state)
                            if _present(path):
                                _measure(path,attempt)
                                st=path.lstat()
                                if plan['target_identities'].get(path.relative_to(attempt).as_posix()) != [st.st_dev,st.st_ino]:
                                    raise ImageBuildError(f'abandoned cleanup target identity changed: {path}')
                                discard_staging(path)
                                report['removed'].append(str(path))
                        validate_cleanup_mounts(builder.state)
                        for parent in sorted({p.parent for p in targets},key=str):
                            sync_directory(parent)
                        _receipt_write(receipt,dict(plan,phase='complete'))
        except Exception as error:
            report['blocked'].append({'reason':str(error)})
            # An incomplete inventory must never advertise partially classified
            # candidates as safe to delete.
            if not apply:
                for row in report['reclaimable']:
                    report['protected'].append(dict(row,reason='incomplete cleanup proof'))
                report['reclaimable'] = []
                report['estimated_reclaimable_bytes'] = 0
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
,name)):
            raise ImageBuildError(f'incomplete controller publication: {path}')


def _registration(owner, attempt, control, resources, jobs, builder, record, base):
    path = owner/'controller-resources.json'
    receipt = owner/'controller-released.json'
    checkpoints = sorted(owner.glob('*.controller.json'))
    if any(_present(owner/name) for name in ('registration-pending.json',
                                          'controller-resources.json.pending',
                                          'controller-released.json.pending')):
        raise ImageBuildError(f'incomplete controller registration/release: {owner}')
    if not _present(path):
        # The synchronous port can have execution evidence without controller
        # registration only in unsupported/custom execution. It is not proof.
        if checkpoints or _present(receipt) or list(owner.glob('*.execution.json')):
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
    prepared = owner/('probe-prepared.json' if owner == attempt else 'prepared.json')
    if not _present(prepared) or identity(_json(prepared)) != intent['input_manifest_id']:
        raise ImageBuildError(f'{rid}: preparation manifest identity differs: {prepared}')
    local = resources.get(rid)
    if local is not None:
        if (local.get('state') != 'released' or local.get('intent') != intent
                or local.get('execution_contract') != INHERITED_EXECUTION_CONTRACT):
            raise ImageBuildError(f'{rid}: controller resource is not authoritatively released: {owner}')
        remote = control.inspect_build_root(rid)
        if remote.get('resource_id') != rid or remote.get('state') not in ('released','absent'):
            raise ImageBuildError(f'{rid}: protected controller root still retained: {owner}')
        if remote.get('state') == 'released' and remote.get('execution_identity') != {'uid':os.geteuid(),'gid':os.getegid()}:
            raise ImageBuildError(f'{rid}: foreign authenticated execution identity: {owner}')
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


def _partial_output(package, base):
    # No accepted output or unresolved success-finalization is disposable.
    if any(_present(package/n) for n in ('result.json','result.json.pending',
                                        'artifact-reuse.json','finalization.json',
                                        'provenance.json.pending','provenance-finalizing.json.pending',
                                        'provenance-preparing.json.pending')):
        return False
    markers = [package/n for n in ('provenance.json','provenance-preparing.json',
                                   'provenance-finalizing.json')]
    if not any(_present(p) for p in markers):
        return True
    # The preparation intent is normally retained, even on success/failure.
    # Only a complete, canonical failed/cancelled result with no outputs
    # establishes that partial bytes are not a retained successful output.
    try:
        from zog.build_record import Store, record_id
        binding, start, final = map(_json,markers)
        if (binding.get('package') != package.name
                or binding.get('build_id') != 'attempt:'+package.parent.parent.name
                or binding.get('output') is not None
                or binding.get('prepared') != record_id(start)
                or binding.get('result') != record_id(final)
                or start.get('kind') != 'attempt-start'
                or start['data']['attempt_id'] != binding.get('attempt_id')
                or json.loads(binding['attempt_id']) != [binding['host_id'],binding['project_id'],
                                                          package.parent.parent.name,package.name]
                or final.get('kind') != 'attempt-result'
                or final['data']['attempt'] != binding['prepared']
                or final['data']['outcome'] not in ('failed','cancelled')
                or final['data']['outputs'] != []):
            return False
        records = base/'build-record/records'
        _owned(records)
        store = Store(records)
        bundle = store.bundle([binding['result']])
        return (bundle['records'][binding['result']] == final
                and bundle['records'][binding['prepared']] == start)
    except Exception:
        # Missing library, invalid/missing record or incomplete pointer:
        # retain partial output, not a guessed terminal disposition.
        return False


def _protected(path, reason, report):
    # Inventory only. Never traverse symlink/mount targets or count another
    # device; inaccessible data is explicitly unmeasured, not zero.
    row = {'path':str(path),'reason':reason,'allocated_bytes':None}
    if not report['apply']:
        try:
            if path.is_symlink():
                raise ImageBuildError('symlink not traversed')
            if path.is_dir():
                mounts = _mounts()
                if any(m == path or path in m.parents for m in mounts):
                    raise ImageBuildError('mounted subtree not traversed')
                device = path.lstat().st_dev
                seen = set()
                total = 0
                def error(exc):
                    raise exc
                for current, dirs, files in os.walk(path,followlinks=False,onerror=error):
                    parent = Path(current)
                    for item in [parent, *(parent/n for n in dirs+files)]:
                        st = item.lstat()
                        if st.st_dev != device:
                            raise ImageBuildError(f'foreign filesystem: {item}')
                        key = (st.st_dev,st.st_ino)
                        if key not in seen:
                            total += st.st_blocks*512
                            seen.add(key)
                    dirs[:] = [n for n in dirs if not (parent/n).is_symlink()]
                row['allocated_bytes'] = total
        except (OSError,ImageBuildError) as error:
            row['measurement_reason'] = str(error)
    report['protected'].append(row)


def _receipt_write(path, value):
    # Unique exclusive temporary file, never follow a predictable .pending
    # symlink. Replacing only this known metadata leaf is safe under both locks.
    if _present(path):
        _owned(path,directory=False)
    fd,temp = tempfile.mkstemp(prefix=path.name+'.',suffix='.pending',dir=path.parent)
    try:
        with os.fdopen(fd,'w') as stream:
            json.dump(value,stream,sort_keys=True,indent=2)
            stream.write('\n')
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp,path)
        sync_directory(path.parent)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)


def _pipeline_records(base):
    owners = {}
    for folder in _directories(base/'pipelines'):
        _owned(folder)
        if not _present(folder/'pipeline.json'):
            # Snapshot creation interrupted before durable pipeline record.
            continue
        record = _json(folder/'pipeline.json')
        if record.get('schema') != 1 or record.get('pipeline_id') != folder.name:
            raise ImageBuildError(f'invalid pipeline cleanup binding: {folder}')
        for name in record['attempts'].values():
            name = _leaf(name)
            if name in owners:
                raise ImageBuildError(f'ambiguous pipeline ownership of attempt: {name}')
            owners[name] = record
    return owners


def _abandoned_plans(builder, report, control, resources, jobs):
    base = builder.state.resolve()/'image-build'
    if not _present(base):
        return []
    _owned(base)
    attempts = base/'attempts'
    owners = _pipeline_records(base)
    plans = []
    for name in ('generations','sources','package-artifacts','build-record','publication','pipelines'):
        if _present(base/name):
            _protected(base/name,'shared immutable store or retained publication/evidence',report)
    for name, record in owners.items():
        if record.get('status') == 'released' and record.get('released') is True and not _present(attempts/name):
            raise ImageBuildError(f'missing released attempt: {attempts/name}')
    for attempt in _directories(attempts):
        record = owners.get(attempt.name)
        if not record or record.get('status') != 'released' or record.get('released') is not True:
            _protected(attempt,'not explicitly abandoned',report)
            continue
        _owned(attempt)
        if (record.get('policy') or {}).get('controller') and control is None:
            raise ImageBuildError(f'{attempt}: original controller policy requires configured Project cleanup')
        if _present(attempt/'status.json.pending'):
            raise ImageBuildError(f'{attempt}: incomplete terminal status publication')
        status = _json(attempt/'status.json')
        if status.get('status') != 'released' or status.get('pipeline_id',record['pipeline_id']) != record['pipeline_id']:
            raise ImageBuildError(f'{attempt}: abandoned attempt is not terminal released')
        # Only these fixed metadata owners are known to the current producer.
        packages = _directories(attempt/'packages')
        scopes = [(attempt, ('composed','probe-root','probe-source','probe-output'))]
        for package in packages:
            _owned(package)
            names = ['root','source']
            if _partial_output(package,base):
                names.append('output')
            elif _present(package/'output'):
                _protected(package/'output','retained package result or provenance recovery evidence',report)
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
                if (not isinstance(raw,str) or not Path(raw).is_absolute()
                        or Path(raw).resolve() != Path(raw)):
                    raise ImageBuildError(f'{rid}: unclassifiable controller registration')
                if _overlap(attempt,Path(raw)) and (resource.get('state')!='released' or rid not in known):
                    raise ImageBuildError(f'{rid}: foreign or unreleased controller registration overlaps {attempt}')
        # Keep all non-whitelisted content (including retired stages and artifact
        # restoration evidence) untouched. No recursive metadata discovery.
        binding = {'pipeline_id':record['pipeline_id'],'attempt_id':attempt.name,
                   'pipeline_identity':identity(record),'resources':known}
        # Use one immutable intent per attempt, not existing successful-package
        # cleanup receipts. The target list includes absent trees for retry.
        targets = [owner/name for owner,names in scopes for name in names]
        plan = {'schema':1,'binding':binding,
                'targets':[p.relative_to(attempt).as_posix() for p in targets]}
        receipt = attempt/'abandoned-cleanup.json'
        current_ids = {}
        for path in targets:
            if _present(path):
                size = _measure(path,attempt)
                st = path.lstat()
                current_ids[path.relative_to(attempt).as_posix()] = [st.st_dev,st.st_ino]
                report['reclaimable'].append({'path':str(path),'allocated_bytes':size})
        if _present(receipt):
            saved = _json(receipt)
            prior_ids = saved.get('target_identities')
            if (not isinstance(prior_ids,dict) or not set(prior_ids)<=set(plan['targets'])
                    or saved != dict(plan,phase=saved.get('phase'),target_identities=prior_ids)
                    or saved.get('phase') not in ('removing','complete')):
                raise ImageBuildError(f'abandoned cleanup intent changed: {receipt}')
            if any(prior_ids.get(key)!=value for key,value in current_ids.items()):
                raise ImageBuildError(f'abandoned cleanup target replaced or reappeared: {attempt}')
            if saved['phase']=='complete' and current_ids:
                raise ImageBuildError(f'completed abandoned cleanup target reappeared: {attempt}')
            plan['target_identities'] = prior_ids
        else:
            plan['target_identities'] = current_ids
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
            _owned(builder.state.absolute())
            base = builder.state.absolute()/'image-build'
            if not _present(base):
                return report
            _owned(base)
            owners = _pipeline_records(base)
            has_abandoned = any(r.get('status') == 'released' and r.get('released') is True for r in owners.values())
            control = getattr(getattr(builder.runner,'execute',None),'control',None) if has_abandoned else None
            if has_abandoned and control is None and any(
                    _present(builder.state/name) and any((builder.state/name).iterdir())
                    for name in ('build-job','build-resource')):
                raise ImageBuildError('configured controller required to classify retained Project resources')
            if control is not None:
                from zog.box_control.locking import ProjectLock
                guard = ProjectLock(control.project.lock_file,timeout_seconds=0)
            else:
                guard = nullcontext()
            with guard:
                control,resources,jobs = _controller_snapshot(builder) if has_abandoned else (None,{},[])
                for rid, resource in resources.items():
                    if resource.get('state') != 'released':
                        report['protected'].append({'resource_id':rid,'allocated_bytes':None,
                            'reason':'controller-owned resource '+str(resource.get('state'))+'; protected store not traversed'})
                plans = _abandoned_plans(builder,report,control,resources,jobs)
                report['estimated_reclaimable_bytes'] = sum(r['allocated_bytes'] for r in report['reclaimable'])
                if apply:
                    for attempt,receipt,plan,targets in plans:
                        if _present(receipt) and _json(receipt)['phase']=='complete':
                            # A visible completion may have lost its parent barrier.
                            with receipt.open('rb') as stream:
                                os.fsync(stream.fileno())
                            sync_directory(receipt.parent)
                            continue
                        # The prior save may have renamed before its barrier;
                        # repeat the durable intent before any destructive step.
                        _receipt_write(receipt,dict(plan,phase='removing'))
                        for path in targets:
                            if _present(path):
                                _measure(path,attempt)
                                st=path.lstat()
                                if plan['target_identities'].get(path.relative_to(attempt).as_posix()) != [st.st_dev,st.st_ino]:
                                    raise ImageBuildError(f'abandoned cleanup target identity changed: {path}')
                                discard_staging(path)
                                report['removed'].append(str(path))
                        for parent in sorted({p.parent for p in targets},key=str):
                            sync_directory(parent)
                        _receipt_write(receipt,dict(plan,phase='complete'))
        except Exception as error:
            report['blocked'].append({'reason':str(error)})
            # An incomplete inventory must never advertise partially classified
            # candidates as safe to delete.
            if not apply:
                for row in report['reclaimable']:
                    report['protected'].append(dict(row,reason='incomplete cleanup proof'))
                report['reclaimable'] = []
                report['estimated_reclaimable_bytes'] = 0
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
