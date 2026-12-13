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
        self.binding=dict(contract=CONTRACT,pipeline_id=pipeline,attempt_id=self.attempt.name,
            root_id=identity({'pipeline':pipeline,'attempt':self.attempt.name,'contract':CONTRACT})[:32],
            compiler_generation=selection.generation,compiler_root=str(Path(selection.root).resolve()),
            compiler_manifest_identity=identity(selection.manifest),
            integrity_policy=builder.integrity_policy,package_order=list(package_order))
        self.selection=selection
        _persist(self.directory/'binding.json',self.binding)
        self.prefix=[]
        self.closed=(self.directory/'release.json').exists()
        if not self.closed:
            self._call(self.directory/'open.json','open',self.binding,'ready')

    def _call(self,path,operation,arguments,state):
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
            write_json(path,intent)
        # An interrupted controller operation must reconcile the SAME identity.
        from .io_accounting import phase
        with phase('shared-controller-'+operation,root_id=self.binding['root_id'],request_id=key):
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
                 workspace_request=opened['request_id']),'released')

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

def abandon(builder,attempt):
    """Controller release proof is required; never delete uncertain workspaces."""
    directory=Path(attempt)/'shared-compilation'
    if not directory.exists():
        return
    binding=_read(directory/'binding.json')
    owner=SharedCompilation.__new__(SharedCompilation)
    owner.builder=builder
    owner.execute=require_port(builder)
    owner.binding=binding
    owner.directory=directory
    owner.attempt=Path(attempt)
    if binding['attempt_id']!=owner.attempt.name or binding['contract']!=CONTRACT:
        raise ImageBuildError('shared abandonment owner differs')
    release=directory/'release.json'
    if release.exists():
        saved=_read(release)
        request=dict(saved['request'])
        if request.pop('operation')!='release':
            raise ImageBuildError('invalid shared root release intent')
        owner._call(release,'release',request,'released')
        return
    for package in sorted((owner.attempt/'packages').glob('*')):
        if (package/'shared-workspace.json').exists():
            owner.release_workspace(package,abandon=True)
    owner._call(release,'release',dict(root_id=binding['root_id'],reason='abandoned'),'released')
