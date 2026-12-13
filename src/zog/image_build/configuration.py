"""Explicit deployment configuration for box-control finite build jobs."""
import json
import math
from pathlib import Path
from .errors import ImageBuildError
from .filesystem import inventory
from .metadata import identity


def input_manifest(request):
    parent = request.root.parent
    prepared = parent / ('probe-prepared.json' if request.root.name == 'probe-root' else 'prepared.json')
    if not prepared.exists():
        raise ImageBuildError('engine preparation manifest is required')
    record = json.loads(prepared.read_text())
    from .integrity import from_inputs, matches
    value=from_inputs(record.get('inputs',record))
    if not matches(request.root,record['root'],value):
        raise ImageBuildError('prepared root differs from recorded inputs')
    return identity(record)



def shared_input_binding(request, checkpoint, state_dir):
    """Read explicit package checkpoint owner; never write to compiler root."""
    from .shared_compilation import CONTRACT, _read
    owner=Path(checkpoint).parent
    base=Path(state_dir).resolve()/'image-build'
    if (owner.resolve()!=owner.absolute() or owner.parent.name!='packages'
            or owner.parent.parent.parent!=base/'attempts'):
        raise ImageBuildError('foreign shared command checkpoint owner')
    attempt=owner.parent.parent
    opened=_read(owner/'shared-workspace.json')
    prepared=_read(owner/'prepared.json')
    binding=_read(attempt/'shared-compilation'/'binding.json')
    work=opened.get('request',{})
    root=prepared.get('shared_root',{})
    receipt=opened.get('receipt',{})
    compiler=base/'generations'/binding['compiler_generation']/'root'
    if (binding.get('contract')!=CONTRACT or binding.get('attempt_id')!=attempt.name
            or binding.get('root_id')!=identity(dict(pipeline=binding['pipeline_id'],
                attempt=attempt.name,contract=CONTRACT))[:32]
            or request.root!=compiler or binding.get('compiler_root')!=str(compiler)
            or request.source!=owner/'source' or request.output!=owner/'output'
            or request.read_only_root is not True or request.network_access is not False
            or root!=dict(root_id=binding['root_id'],compiler_generation=binding['compiler_generation'],
                         compiler_manifest_identity=binding['compiler_manifest_identity'],prefix=work.get('prefix'))
            or prepared.get('inputs',{}).get('compilation_environment')!='shared'
            or prepared['inputs'].get('shared_prefix')!=root['prefix']
            or work!=dict(operation='workspace-open',root_id=binding['root_id'],package=owner.name,
                          source=str(request.source),output=str(request.output),
                          preparation_identity=identity(prepared),prefix=root['prefix'])
            or opened.get('request_id')!=identity(work)
            or receipt.get('request_id')!=opened['request_id']
            or receipt.get('root_id')!=binding['root_id'] or receipt.get('state')!='ready'):
        raise ImageBuildError('shared command preparation or workspace binding differs')
    if identity(_read(compiler.parent/'manifest.json'))!=binding['compiler_manifest_identity']:
        raise ImageBuildError('shared compiler manifest identity differs')
    return dict(root_id=binding['root_id'],workspace_request=opened['request_id'],
                preparation_identity=identity(prepared),package=owner.name,prefix=root['prefix'])


def configured_runner(path, state_dir):
    from zog.box_control import BoxControl, Project
    from zog.box_control.runtime.root_control import RootControlSystemdTransport
    from .box_control_adapter import BoxControlExecutionAdapter
    from .runner import BoxControlRunner
    raw = json.loads(Path(path).read_text())
    required = {'project_root', 'socket_path',
                'startup_timeout_seconds', 'execution_timeout_seconds', 'termination_grace_seconds',
                'wait_timeout_seconds', 'transport_timeout_seconds', 'resource_limits'}
    if set(raw) - {'device_profile'} != required:
        raise ImageBuildError('controller configuration has missing or unsupported fields')
    for key in ('startup_timeout_seconds', 'execution_timeout_seconds', 'termination_grace_seconds',
                'wait_timeout_seconds', 'transport_timeout_seconds'):
        value = raw[key]
        minimum = 0 if key == 'wait_timeout_seconds' else 0.000001
        if type(value) not in (int, float) or not math.isfinite(value) or not minimum <= value <= 604800:
            raise ImageBuildError(f'invalid {key}')
    limits = raw['resource_limits']
    if not isinstance(limits, dict) or set(limits) - {'stack-maximum-bytes', 'cpu-weight'} != {'thread-count-maximum', 'memory-maximum-bytes'} or any(type(v) is not int or not 0 < v < 2**63 for v in limits.values()):
        raise ImageBuildError('explicit positive thread and memory limits required')
    if 'cpu-weight' in limits and not 1 <= limits['cpu-weight'] <= 10000:
        raise ImageBuildError('cpu-weight must be 1..10000')
    for key in ('project_root', 'socket_path'):
        if not isinstance(raw[key], str) or not Path(raw[key]).is_absolute():
            raise ImageBuildError(f'{key} must be absolute')
    project = Project(Path(raw['project_root']))
    if Path(state_dir).resolve() != project.state_dir:
        raise ImageBuildError('state-dir must be the controller project state directory (not state/image-build)')
    transport = RootControlSystemdTransport(Path(raw['socket_path']), timeout_seconds=raw['transport_timeout_seconds'])
    adapter = BoxControlExecutionAdapter(BoxControl(project, systemd_transport=transport),
        **{k: raw[k] for k in ('startup_timeout_seconds',
                              'termination_grace_seconds', 'wait_timeout_seconds', 'resource_limits')},
        input_manifest_id=input_manifest, **({'device_profile':raw['device_profile']} if 'device_profile' in raw else {}))
    return BoxControlRunner(execute=adapter, timeout=raw['execution_timeout_seconds'])
