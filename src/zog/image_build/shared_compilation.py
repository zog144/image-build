"""Shared compilation producer port; controller owns the one imported root."""
import json
import os
from pathlib import Path
from .errors import ImageBuildError
from .filesystem import ensure_directory, sync_directory, write_json
from .metadata import identity

CONTRACT='zog-shared-compilation-v1'
def environment_policy(value):
    if value not in ('isolated','shared'):
        raise ImageBuildError('unsupported compilation environment policy: '+str(value))
    return value

def require_port(builder):
    execute=getattr(builder.runner,'execute',None)
    if (getattr(execute,'shared_root_contract',None)!=CONTRACT
            or not callable(getattr(execute,'shared_call',None))
            or not callable(getattr(execute,'execute_for_attempt',None))):
        raise ImageBuildError('shared compilation requires the reviewed controller shared-root contract; no isolated fallback')
    return execute

def recovery_port(builder):
    """Recovery is not permission to execute. Actual controller checks its
    local review gate and authenticated privileged grant on every RPC."""
    execute=getattr(builder.runner,'execute',None)
    if callable(getattr(execute,'shared_recovery_call',None)):
        return execute
    # The existing in-process fixture port has no separate recovery RPC.
    # It may only release while its explicit full capability is present.
    return require_port(builder)

def admit(builder,operation,packages,targets):
    if builder.compilation_environment!='shared':
        return
    require_port(builder)
    if operation!='image' or builder.dependency_replacements:
        raise ImageBuildError('shared compilation currently supports ordinary image pipelines only')
    from .metadata import order
    for name in order(packages,targets):
        if packages[name].integration.get('test_fixtures'):
            raise ImageBuildError('shared compilation requires scoped controller test-fixture support: '+name)

def opening_binding(selection, value, package_order, pipeline, attempt):
    """Pure opening metadata, not an authorization or execution capability."""
    return dict(contract=CONTRACT,pipeline_id=pipeline,attempt_id=attempt,
        root_id=identity({'pipeline':pipeline,'attempt':attempt,'contract':CONTRACT})[:32],
        compiler_generation=selection.generation,compiler_root=str(Path(selection.root).resolve()),
        compiler_manifest_identity=identity(selection.manifest),
        integrity_policy=value,package_order=list(package_order))

def adopted_open_plan(selection, value, package_order, lineage, nonce, *, extend_compiler=False):
    """Producer-only envelope; wire request remains exactly v1.

    Derive both wire identities from the frozen adoption lineage, so a
    protected grant to one wire cannot be substituted for another approval.
    """
    import re
    if not isinstance(nonce,str) or not re.fullmatch('[0-9a-f]{32}',nonce):
        raise ImageBuildError('invalid adopted opening nonce')
    seed=dict(nonce=nonce,lineage=lineage,compiler=selection.generation,
              manifest=identity(selection.manifest),policy=value,packages=list(package_order))
    if extend_compiler:
        seed['extend_compiler']=True
    pipeline=identity(dict(seed,purpose='pipeline'))[:32]
    attempt='image-'+identity(dict(seed,purpose='attempt'))[:32]
    opening=dict(operation='open',**opening_binding(selection,value,package_order,pipeline,attempt))
    return dict(schema=1,nonce=nonce,compiler_lineage=lineage,opening=opening,
                **({'extend_compiler':True} if extend_compiler else {}))


def validate_adopted_open_plan(builder,selection,packages,targets,plan,lineage):
    from .metadata import order
    if not isinstance(plan,dict) or set(plan)!=({'schema','nonce','compiler_lineage','opening'} | ({'extend_compiler'} if builder.extend_compiler else set())):
        raise ImageBuildError('adopted shared opening requires exact prospective plan')
    expected=adopted_open_plan(selection,builder.integrity_policy,order(packages,targets),
                               lineage,plan['nonce'],extend_compiler=builder.extend_compiler)
    if plan!=expected:
        raise ImageBuildError('adopted shared opening plan differs')
    return expected


def validate_open_plan(builder, selection, packages, targets, plan):
    import re
    from .metadata import order
    if (not isinstance(plan,dict) or not isinstance(plan.get('pipeline_id'),str)
            or not re.fullmatch('[0-9a-f]{32}',plan['pipeline_id'])
            or not isinstance(plan.get('attempt_id'),str)
            or not re.fullmatch('image-[0-9a-f]{32}',plan['attempt_id'])):
        raise ImageBuildError('invalid shared opening plan identity')
    expected=dict(operation='open',**opening_binding(selection,builder.integrity_policy,
        order(packages,targets),plan['pipeline_id'],plan['attempt_id']))
    if plan!=expected:
        raise ImageBuildError('shared opening plan differs from selected compiler/graph')
    return expected

def _read(path):
    if path.is_symlink() or not path.is_file():
        raise ImageBuildError('missing or redirected shared compilation record: '+str(path))
    value=json.loads(path.read_text())
    if not isinstance(value,dict):
        raise ImageBuildError('invalid shared compilation record: '+str(path))
    return value

def _persist(path,value):
    if path.exists() or path.is_symlink():
        if _read(path)!=value:
            raise ImageBuildError('shared compilation intent changed: '+str(path))
    else:
        write_json(path,value)

class SharedCompilation:
    def __init__(self,builder,attempt,selection,package_order):
        self.builder=builder
        self.execute=require_port(builder)
        self.attempt=Path(attempt)
        self.directory=self.attempt/'shared-compilation'
        ensure_directory(self.directory)
        pipeline=builder._pipeline_record['pipeline_id']
        self.binding=opening_binding(selection,builder.integrity_policy,package_order,pipeline,self.attempt.name)
        plan=builder._pipeline_record.get('shared_open_plan')
        lineage=builder._pipeline_record.get('compiler_lineage')
        if lineage is not None:
            envelope=builder._pipeline_record.get('adopted_open_plan')
            expected=adopted_open_plan(selection,builder.integrity_policy,package_order,
                                       lineage,(envelope or {}).get('nonce'),extend_compiler=builder.extend_compiler)
            if envelope!=expected or plan!=expected['opening']:
                raise ImageBuildError('retained adopted opening plan differs')
        if plan is not None and plan!=dict(operation='open',**self.binding):
            raise ImageBuildError('retained shared opening plan differs')
        self.selection=selection
        _persist(self.directory/'binding.json',self.binding)
        self.prefix=[]
        self.closed=(self.directory/'release.json').exists()
        if not self.closed:
            self._call(self.directory/'open.json','open',self.binding,'ready')

    def _call(self,path,operation,arguments,state,*,recovery=False,opening=None):
        request=dict(operation=operation,**arguments)
        key=identity(request)
        intent=dict(schema=1,request=request,request_id=key)
        if path.exists() or path.is_symlink():
            saved=_read(path)
            if {k:saved.get(k) for k in intent}!=intent:
                raise ImageBuildError('shared compilation checkpoint differs: '+str(path))
            if 'receipt' in saved:
                self._receipt(saved['receipt'],key,state)
                # An earlier rename may have become visible before its parent
                # directory barrier. Re-establish only this small record's
                # durability before proceeding to another command/integration.
                with path.open('rb') as stream:
                    os.fsync(stream.fileno())
                sync_directory(path.parent)
                return saved['receipt']
        else:
            if recovery and operation=='integrate':
                raise ImageBuildError('recovery may not create an integration intent')
            write_json(path,intent)
        # An interrupted controller operation must reconcile the SAME identity.
        from .io_accounting import phase
        with phase('shared-controller-'+operation,root_id=self.binding['root_id'],request_id=key):
            if opening is not None:
                method=getattr(self.execute,'shared_abandon_open',None)
                if not callable(method):
                    raise ImageBuildError('exact opening abandonment recovery unavailable')
                receipt=method(opening,identity(opening))
            elif recovery and operation=='integrate':
                method=getattr(self.execute,'shared_reconcile_integration',None)
                if not callable(method):
                    raise ImageBuildError('exact retained integration recovery unavailable')
                receipt=method(request,key)
            elif recovery and callable(getattr(self.execute,'shared_recovery_call',None)):
                receipt=self.execute.shared_recovery_call(request,key)
            else:
                receipt=self.execute.shared_call(request,key)
        self._receipt(receipt,key,state)
        write_json(path,dict(intent,receipt=receipt))
        return receipt

    def _receipt(self,receipt,key,state):
        expected=dict(request_id=key,root_id=self.binding['root_id'],state=state)
        if not isinstance(receipt,dict) or any(receipt.get(k)!=v for k,v in expected.items()):
            raise ImageBuildError('shared controller did not return terminal '+state+' receipt')

    def input_fields(self,name):
        if self.binding['package_order'][len(self.prefix)]!=name:
            raise ImageBuildError('shared compilation integration order differs')
        return dict(compilation_environment='shared',shared_prefix=list(self.prefix))

    def prepared(self,package_dir,inputs):
        return dict(inputs=inputs,shared_root=dict(root_id=self.binding['root_id'],
            compiler_generation=self.binding['compiler_generation'],
            compiler_manifest_identity=self.binding['compiler_manifest_identity'],
            prefix=list(self.prefix)))

    def workspace(self,package_dir,prepared):
        if self.closed:
            raise ImageBuildError('released shared compilation root cannot execute a new package')
        self._call(package_dir/'shared-workspace.json','workspace-open',
            dict(root_id=self.binding['root_id'],package=package_dir.name,
                 source=str(package_dir/'source'),output=str(package_dir/'output'),
                 preparation_identity=identity(prepared),prefix=list(self.prefix)),'ready')

    def release_workspace(self,package_dir,*,abandon=False):
        opened=_read(package_dir/'shared-workspace.json')
        # On resume after workspace release, commands are already terminal.
        # The immutable receipt is replayed without attempting job operations
        # against a closed workspace.
        release_path=package_dir/'shared-workspace-release.json'
        if not release_path.exists() and hasattr(self.execute,'release_shared_workspace_jobs'):
            self.execute.release_shared_workspace_jobs(package_dir,abandon=abandon)
        return self._call(package_dir/'shared-workspace-release.json','workspace-release',
            dict(root_id=self.binding['root_id'],package=package_dir.name,
                 workspace_request=opened['request_id']),'released',recovery=abandon)

    def integrate(self,package_dir,result):
        name=package_dir.name
        index=len(self.prefix)
        if result['inputs'].get('shared_prefix')!=self.prefix:
            raise ImageBuildError('shared package result predecessor differs')
        released=self.release_workspace(package_dir)
        from .dependency_composition import replacement_plan
        arguments=dict(root_id=self.binding['root_id'],package=name,index=index,
            prefix=list(self.prefix),output=str(package_dir/'output'),
            result_identity=result['identity'],output_inventory=result['outputs'],
            replacement=replacement_plan(self.selection,[name]),workspace_release=identity(released))
        path=self.directory/f'integration-{index:06d}.json'
        if self.closed and (not path.exists() or 'receipt' not in _read(path)):
            raise ImageBuildError('released shared compilation root lacks integration checkpoint')
        receipt=self._call(path,'integrate',arguments,'integrated')
        self.prefix.append(dict(package=name,result=result['identity'],integration=identity(receipt)))

    def finish(self):
        if [row['package'] for row in self.prefix]!=self.binding['package_order']:
            raise ImageBuildError('shared compilation integration incomplete')
        self._call(self.directory/'release.json','release',
            dict(root_id=self.binding['root_id'],reason='complete',prefix=list(self.prefix)),'released')
        self.closed=True


def _recover_integrations(owner):
    """Reconcile only existing exact integration intents before release.

    Controller proves a retained exact request and privileged applying phase
    or terminal receipt. A never-accepted or merely staged operation fails
    closed; recovery never begins a new delta.
    """
    owner.prefix=[]
    for index,path in enumerate(sorted(owner.directory.glob('integration-*.json'))):
        if path.name!=f'integration-{index:06d}.json' or index>=len(owner.binding['package_order']):
            raise ImageBuildError('shared recovery integration sequence differs')
        saved=_read(path)
        name=owner.binding['package_order'][index]
        package=owner.attempt/'packages'/name
        result=_read(package/'result.json')
        released=_read(package/'shared-workspace-release.json')
        workspace=_read(package/'shared-workspace.json')
        owner._receipt(released['receipt'],released['request_id'],'released')
        expected_release=dict(operation='workspace-release',root_id=owner.binding['root_id'],
                              package=name,workspace_request=workspace['request_id'])
        req=saved['request']
        expected=dict(operation='integrate',root_id=owner.binding['root_id'],package=name,
                      index=index,prefix=list(owner.prefix),output=str(package/'output'),
                      result_identity=result['identity'],output_inventory=result['outputs'],
                      replacement=req.get('replacement'),workspace_release=identity(released['receipt']))
        if (req!=expected or saved.get('request_id')!=identity(req)
                or saved.get('schema')!=1 or released['request']!=expected_release
                or released['request_id']!=identity(expected_release)
                or result.get('inputs',{}).get('shared_prefix')!=owner.prefix
                or workspace.get('request_id')!=identity(workspace['request'])):
            raise ImageBuildError('retained shared integration recovery binding differs')
        receipt=owner._call(path,'integrate',{k:v for k,v in req.items() if k!='operation'},
                            'integrated',recovery=True)
        owner.prefix.append(dict(package=name,result=result['identity'],integration=identity(receipt)))

def abandon(builder,attempt):
    """Retire exact prior intent, never import a root in order to release it."""
    directory=Path(attempt)/'shared-compilation'
    if not directory.exists() and not directory.is_symlink():
        return
    if directory.is_symlink() or directory.resolve()!=directory.absolute():
        raise ImageBuildError('shared abandonment directory redirected')
    binding=_read(directory/'binding.json')
    owner=SharedCompilation.__new__(SharedCompilation)
    owner.builder=builder
    owner.execute=recovery_port(builder)
    owner.binding=binding
    owner.directory=directory
    owner.attempt=Path(attempt)
    rid=identity(dict(pipeline=binding['pipeline_id'],attempt=owner.attempt.name,contract=CONTRACT))[:32]
    if (binding['attempt_id']!=owner.attempt.name or binding['contract']!=CONTRACT
            or binding['root_id']!=rid):
        raise ImageBuildError('shared abandonment owner differs')
    opening=dict(operation='open',**binding)
    open_path=directory/'open.json'
    open_intent=dict(schema=1,request=opening,request_id=identity(opening))
    if open_path.exists() or open_path.is_symlink():
        saved=_read(open_path)
        if {k:saved.get(k) for k in open_intent}!=open_intent:
            raise ImageBuildError('shared opening intent differs')
        accepted='receipt' in saved
        if accepted:
            owner._receipt(saved['receipt'],open_intent['request_id'],'ready')
    else:
        accepted=False
    packages=sorted((owner.attempt/'packages').glob('*'))
    release=directory/'release.json'
    if not accepted:
        # Never infer absence from a missing producer receipt. The privileged
        # controller retires this exact opening even if its reply was lost.
        if any((p/n).exists() or (p/n).is_symlink() for p in packages
               for n in ('shared-workspace.json','shared-workspace-release.json')) or any(
                   list(p.glob('*.controller.json')) for p in packages) or any(directory.glob('integration-*.json')):
            raise ImageBuildError('unaccepted opening has package/job/integration evidence')
        _persist(open_path,open_intent)
        owner._call(release,'release',dict(root_id=rid,reason='abandoned'),'released',
                    recovery=True,opening=opening)
        return
    if release.exists() or release.is_symlink():
        saved=_read(release)
        request=dict(saved['request'])
        if request.pop('operation')!='release' or request.get('root_id')!=rid:
            raise ImageBuildError('invalid shared root release intent')
        owner._call(release,'release',request,'released',recovery=True)
        return
    _recover_integrations(owner)
    for package in packages:
        if (package/'shared-workspace.json').exists() or (package/'shared-workspace.json').is_symlink():
            owner.release_workspace(package,abandon=True)
    owner._call(release,'release',dict(root_id=rid,reason='abandoned'),'released',recovery=True)
