"""Caller-owned pipeline intent and continuation; controller owns command execution."""
import json
import shutil
import uuid
from pathlib import Path

from .errors import ImageBuildError
from .filesystem import inventory, sync_tree, write_json, ensure_directory
from .metadata import identity, load_packages


class PipelineMixin:
    def bootstrap(self, host_bootstrap, stages):
        return self._new_pipeline('bootstrap', host_bootstrap, stages=stages)

    def ensure(self, targets, *, toolchain, shared_open_plan=None):
        return self._new_pipeline('image', toolchain, targets=list(targets),
                                  **({'shared_open_plan':shared_open_plan} if shared_open_plan is not None else {}))

    def plan_shared_open(self, targets, *, toolchain):
        """Return an exact prospective open request without allocating a
        pipeline, sending RPCs or granting authority. The independent
        privileged owner must select it before normal capability admission.
        """
        from .shared_compilation import opening_binding, adopted_open_plan
        from .metadata import order
        if self.compilation_environment!='shared':
            raise ImageBuildError('shared opening plan requires shared compilation')
        self._require_selection_policy(toolchain)
        with self.locked():
            selected=self._select(Path(toolchain.root).parent)
            packages=load_packages(self.package_dir)
            from .pins import validate
            validate(self.package_dir,packages)
            lineage=self._selection_lineage(selected)
            from .compiler_extension import selected_binding
            selected_binding(self,selected,packages,targets,lineage=lineage)
            if lineage is not None:
                return adopted_open_plan(selected,self.integrity_policy,order(packages,targets),
                                         lineage,uuid.uuid4().hex,extend_compiler=self.extend_compiler)
            return dict(operation='open',**opening_binding(selected,self.integrity_policy,
                order(packages,targets),uuid.uuid4().hex,'image-'+uuid.uuid4().hex))

    def verify_seed(self, targets, *, host_bootstrap):
        """Integration check only; never promotes a seed to a self-hosted toolchain."""
        return self._new_pipeline('seed-check', host_bootstrap, targets=list(targets))

    def verify_native(self, targets, *, toolchain):
        """Validation only; a temporary native compiler is not a promoted toolchain."""
        return self._new_pipeline('native-check', toolchain, targets=list(targets))

    def _policy(self):
        execute = getattr(self.runner, 'execute', None)
        policy = {"controller": execute.configuration(), "execution_timeout_seconds": self.runner.timeout} if hasattr(execute, "configuration") else None
        if self.dependency_replacements:
            policy = dict(policy or {}, dependency_replacements=self.dependency_replacements)
        if self.provenance is not None:
            policy=dict(policy or {},provenance=self.provenance.configuration())
        if self.source_mirror is not None:
            policy=dict(policy or {},source_mirror=self.source_mirror.configuration())
        if self.integrity_policy!='full':
            policy=dict(policy or {},integrity_policy=self.integrity_policy)
        if self.compilation_environment=='shared':
            policy=dict(policy or {},compilation_environment='shared',shared_root_contract='zog-shared-compilation-v1')
        if self.fresh_verification:
            policy=dict(policy or {},compilation_environment='isolated',fresh_verification=True)
        default_diagnostics=self.integrity_policy=='full' and self.compilation_environment=='shared'
        if self.dependency_diagnostics!=default_diagnostics:
            policy=dict(policy or {},dependency_diagnostics=self.dependency_diagnostics)
        if self.compiler_adoption is not None:
            policy=dict(policy or {},compiler_adoption=self.compiler_adoption)
        if self.extend_compiler:
            policy=dict(policy or {},extend_compiler=True)
        return policy

    def prepare_pipeline(self, operation, selection, *, owner=None, **arguments):
        """Durably allocate and bind a pipeline without executing its first command.

        Remote/disconnected callers use this to persist the returned pipeline_id
        before any controller submission. Existing synchronous entry points still
        prepare and continue while holding the same image-build lock.
        """
        from .cleanup import validate_cleanup_mounts
        validate_cleanup_mounts(self.state)
        with self.locked():
            return self._prepare_pipeline(operation, selection, owner=owner, **arguments)

    def _prepare_pipeline(self, operation, selection, *, owner=None, shared_open_plan=None, **arguments):
        from .cleanup import validate_cleanup_mounts
        validate_cleanup_mounts(self.state)
        lineage = self._require_selection_policy(selection)
        adopted_plan=None
        if lineage is not None:
            if operation!='image':
                raise ImageBuildError('adopted compiler requires ordinary image pipeline')
            if lineage.get('schema')==2 and not self.extend_compiler:
                raise ImageBuildError('filesystem baseline construction requires explicit additive compiler extension')
            if self.compilation_environment=='shared':
                from .shared_compilation import validate_adopted_open_plan
                adopted_plan=validate_adopted_open_plan(self,selection,load_packages(self.package_dir),
                                                        arguments['targets'],shared_open_plan,lineage)
                shared_open_plan=adopted_plan['opening']
            elif shared_open_plan is not None:
                raise ImageBuildError('isolated adopted compiler cannot use shared opening plan')
        if self.extend_compiler:
            from .compiler_extension import selected_binding
            if operation!='image':
                raise ImageBuildError('compiler extension requires ordinary image pipeline')
            selected_binding(self,selection,load_packages(self.package_dir),arguments['targets'],lineage=lineage)
        if operation not in {'bootstrap', 'image', 'seed-check', 'native-check'}:
            raise ImageBuildError('unknown pipeline operation')
        if owner is not None:
            try:
                owner = json.loads(json.dumps(owner, allow_nan=False))
            except (TypeError, ValueError) as error:
                raise ImageBuildError('pipeline owner metadata must be JSON data') from error
            if not isinstance(owner, dict):
                raise ImageBuildError('pipeline owner metadata must be an object')
        if self.fresh_verification and operation!='image':
            raise ImageBuildError('fresh isolated verification currently supports ordinary image pipelines')
        from .shared_compilation import admit
        admit(self,operation,load_packages(self.package_dir),arguments.get('targets',[]))
        from .pins import validate
        pins = validate(self.package_dir, load_packages(self.package_dir))
        pipelines = self.state / 'image-build' / 'pipelines'
        ensure_directory(pipelines)
        for path in pipelines.glob('*/pipeline.json'):
            if json.loads(path.read_text())['status'] in ('prepared', 'running', 'pending'):
                raise ImageBuildError(f'unfinished pipeline {path.parent.name}; use resume')
        for path in (self.state / 'image-build' / 'attempts').glob('*/status.json'):
            if json.loads(path.read_text())['status'] in ('running', 'pending'):
                raise ImageBuildError(f'unfinished attempt {path.parent}; use its pipeline resume identity')
        if lineage is not None:
            # Adopted pipelines own distinct output identities. No previous
            # generation can be reused by a newly allocated pipeline.
            from .portable_import import _capacity
            _capacity(self,self.state/"image-build/generations")
        from .cleanup import abandoned_workspaces
        abandoned_workspaces(self, apply=True, locked=True)
        if shared_open_plan is not None:
            if self.compilation_environment!='shared' or operation!='image':
                raise ImageBuildError('shared opening plan requires an ordinary shared image')
            from .shared_compilation import validate_open_plan
            shared_open_plan=validate_open_plan(self,selection,load_packages(self.package_dir),
                                                arguments['targets'],shared_open_plan)
            pipeline_id=shared_open_plan['pipeline_id']
            attempt=self.state/'image-build/attempts'/shared_open_plan['attempt_id']
            if attempt.exists() or attempt.is_symlink():
                raise ImageBuildError('planned shared attempt already exists')
        else:
            pipeline_id = uuid.uuid4().hex
        directory = pipelines / pipeline_id
        if directory.exists() or directory.is_symlink():
            raise ImageBuildError('pipeline identity already exists')
        ensure_directory(directory)
        # Snapshot definitions, including optional integration metadata. Sources
        # remain checksum-verified by the source cache, not implicitly copied.
        shutil.copytree(self.package_dir, directory / 'package', symlinks=False)
        if validate(directory / 'package', load_packages(directory / 'package')) != pins:
            raise ImageBuildError('source pins changed while snapshotting')
        sync_tree(directory)
        record = dict(schema=1, pipeline_id=pipeline_id, operation=operation,
                      selection=str(Path(selection.root).resolve().parent),
                      arguments=arguments, recipes=inventory(directory / 'package'),
                      policy=self._policy(), source_pins=identity(pins), attempts={}, status='prepared')
        if lineage is not None:
            record['compiler_lineage']=lineage
        if adopted_plan is not None:
            record['adopted_open_plan']=adopted_plan
        if shared_open_plan is not None:
            record['shared_open_plan']=shared_open_plan
        if owner is not None:
            record['owner'] = owner
        write_json(directory / 'pipeline.json', record)
        return json.loads(json.dumps(record))

    def _new_pipeline(self, operation, selection, **arguments):
        from .cleanup import validate_cleanup_mounts
        validate_cleanup_mounts(self.state)
        with self.locked():
            record = self._prepare_pipeline(operation, selection, **arguments)
            return self._continue_pipeline(self._pipeline_directory(record['pipeline_id']), record)

    def _pipeline_directory(self, pipeline_id):
        if not isinstance(pipeline_id, str) or len(pipeline_id) != 32 or any(c not in '0123456789abcdef' for c in pipeline_id):
            raise ImageBuildError('invalid pipeline identity')
        return self.state / 'image-build' / 'pipelines' / pipeline_id

    def inspect_pipeline(self, pipeline_id):
        return json.loads((self._pipeline_directory(pipeline_id) / 'pipeline.json').read_text())

    def resume(self, pipeline_id, *, _validated_selection=None):
        """Continue a durable pipeline, validating its root in this process.

        The one-shot private selection argument is only for a newly prepared
        pipeline whose input was fully checked by the same submission call.
        An independently resumed or recovered pipeline always reads the
        retained generation from disk, including its full file inventory.
        """
        with self.locked():
            directory = self._pipeline_directory(pipeline_id)
            record = self.inspect_pipeline(pipeline_id)
            if record.get('released'):
                raise ImageBuildError('pipeline resources explicitly released; cannot resume')
            if _validated_selection is not None:
                from .engine import ImageSelection
                if (record.get('status') != 'prepared'
                        or not isinstance(_validated_selection, ImageSelection)
                        or _validated_selection.reused is not True
                        or record.get('selection') != str(Path(_validated_selection.root).resolve().parent)
                        or _validated_selection.generation != Path(record['selection']).name):
                    raise ImageBuildError('validated selection differs from newly prepared pipeline')
            return self._continue_pipeline(
                directory, record, _validated_selection=_validated_selection
            )

    def _verify_adopted_pipeline_output(self, record, result, *, terminal):
        """Bind a verified local output to this actual adopted pipeline.
        
        No cross-pipeline result reuse; lost publication replies may reopen
        only the exact durable direct-publication intent of this attempt.
        """
        from .portable_generation import _read, _json, MAX_ENVELOPE
        from .metadata import order
        import re
        lineage = record.get('compiler_lineage')
        if lineage is None:
            return
        attempt = record['attempts'].get('image')
        m = result.manifest
        inputs = m['inputs']
        pointer = m.get('build_record', {})
        if (record['operation'] != 'image' or m['kind'] != 'image'
                or not isinstance(attempt,str) or not re.fullmatch('image-[0-9a-f]{32}',attempt)
                or result.generation == lineage['adopted_generation']
                or inputs.get('compiler_lineage') != lineage
                or inputs.get('adopted_pipeline') != record['pipeline_id']
                or inputs.get('toolchain') != Path(record['selection']).name
                or inputs.get('targets') != record['arguments']['targets']
                or identity(inputs) != result.generation
                or pointer.get('build_id') != 'attempt:'+attempt
                or pointer.get('generation') != result.generation
                or [pointer.get('host_id'),pointer.get('project_id')] !=
                    [self.provenance.host_id,self.provenance.project_id]):
            raise ImageBuildError('adopted pipeline output binding differs')
        packages = load_packages(self._pipeline_directory(record['pipeline_id'])/'package')
        if inputs.get('recipes') != {n:packages[n].fingerprint for n in order(packages,record['arguments']['targets'])}:
            raise ImageBuildError('adopted pipeline output recipes differ')
        if bool(inputs.get('compiler_extension'))!=bool(record['policy'].get('extend_compiler')):
            raise ImageBuildError('adopted pipeline compiler extension policy differs')
        if record['policy'].get('extend_compiler'):
            from .compiler_extension import binding
            from .portable_generation import MAX_MANIFEST
            prior=self.state/'image-build/generations'/inputs['toolchain']
            if Path(record['selection'])!=prior.resolve():
                raise ImageBuildError('compiler extension pipeline predecessor path differs')
            previous=_json(_read(prior/'manifest.json',MAX_MANIFEST))
            if inputs['compiler_extension']!=binding(previous,order(packages,record['arguments']['targets'],runtime_only=True),baseline_packages=inputs['compiler_extension'].get('baseline_packages')):
                raise ImageBuildError('compiler extension pipeline membership differs')
        folder = self.state/'image-build/attempts'/attempt
        if terminal and not folder.exists() and not folder.is_symlink():
            # Terminal pipeline metadata + canonical assembly retain the
            # production binding; the physical work tree is disposable.
            return
        try:
            intent = _json(_read(folder/'direct-publication.json',MAX_ENVELOPE))
            status = _json(_read(folder/'status.json',MAX_ENVELOPE))
        except (OSError, ValueError, TypeError) as error:
            raise ImageBuildError('adopted pipeline output evidence unavailable') from error
        if intent != dict(schema=1,attempt=attempt,pipeline=record['pipeline_id'],
                          generation=result.generation,inputs=inputs):
            raise ImageBuildError('adopted pipeline output intent differs')
        if terminal and status != dict(status='complete',generation=result.generation):
            raise ImageBuildError('adopted pipeline terminal attempt differs')

    def _continue_pipeline(self, directory, record, *, _validated_selection=None):
        from .engine import read_selection
        if record['schema'] != 1 or record['pipeline_id'] != directory.name:
            raise ImageBuildError('invalid pipeline record')
        if record['recipes'] != inventory(directory / 'package'):
            raise ImageBuildError('pipeline recipe snapshot changed')
        if 'source_pins' in record:
            from .pins import validate
            if identity(validate(directory/'package', load_packages(directory/'package'))) != record['source_pins']:
                raise ImageBuildError('pipeline monthly pin identity changed')
        if record['policy'] != self._policy():
            raise ImageBuildError('pipeline execution policy changed')
        from .portable_retention import root_retired
        if (record['status'] == 'complete' and root_retired(Path(record['selection']))):
            result = self._select(self.state / 'image-build' / 'generations' / record['generation'])
            self._verify_adopted_pipeline_output(record,result,terminal=True)
            return self._verify_generation(result)
        if record.get('compiler_lineage') is not None or self.compiler_adoption is not None:
            # Do not let the one-shot remote selection or completed-pipeline
            # shortcut bypass the retained compiler admission boundary.
            selected = self._select(record['selection'])
            if self._selection_lineage(selected) != record.get('compiler_lineage'):
                raise ImageBuildError('pipeline compiler lineage changed')
            if record.get('compiler_lineage') is not None and self.compilation_environment=='shared':
                from .shared_compilation import validate_adopted_open_plan
                plan=validate_adopted_open_plan(self,selected,load_packages(directory/'package'),
                        record['arguments']['targets'],record.get('adopted_open_plan'),record['compiler_lineage'])
                if (record.get('shared_open_plan')!=plan['opening']
                        or record['pipeline_id']!=plan['opening']['pipeline_id']
                        or record['attempts'].get('image',plan['opening']['attempt_id'])!=plan['opening']['attempt_id']):
                    raise ImageBuildError('retained adopted shared opening differs')
            _validated_selection = selected
        if record['status'] == 'complete':
            result = self._select(self.state / 'image-build' / 'generations' / record['generation'])
            self._verify_adopted_pipeline_output(record,result,terminal=True)
            return self._verify_generation(result)
        old_packages = self.package_dir
        self.package_dir = directory / 'package'
        self._pipeline_path, self._pipeline_record = directory, record
        self._compiler_lineage = record.get('compiler_lineage')
        try:
            record['status'] = 'running'
            write_json(directory / 'pipeline.json', record)
            # Exactly one full generation inventory per in-process submit:
            # the remote adapter already read this immutable generation before
            # prepare_pipeline. Fresh-process resume always reads it here.
            selection = (_validated_selection if _validated_selection is not None
                         else self._select(record['selection']))
            if record['operation'] == 'bootstrap':
                result = self._bootstrap(selection, record['arguments']['stages'])
            elif record['operation'] in ('image', 'seed-check', 'native-check'):
                result = self._ensure(record['arguments']['targets'], toolchain=selection,
                                      seed_check=record['operation'] == 'seed-check',
                                      native_check=record['operation'] == 'native-check',
                                      _validated_toolchain=True)
            else:
                raise ImageBuildError('unknown pipeline operation')
            self._verify_adopted_pipeline_output(record,result,terminal=False)
            snapshot = self._publish_observation_snapshot(result)
            for name in record['attempts'].values():
                status_path = self.state / 'image-build' / 'attempts' / name / 'status.json'
                status = json.loads(status_path.read_text())
                if status['status'] != 'complete':
                    write_json(status_path, {'status': 'complete', 'generation': result.generation})
            record.update(status='complete', generation=result.generation)
            if snapshot is not None:
                record['observation_snapshot'] = snapshot['snapshot']
            record.pop('error', None)
            write_json(directory / 'pipeline.json', record)
            return result
        except BaseException as error:
            # Never turn an uncertain execution/storage failure into permission
            # for a fresh pipeline. Explicit resume preserves all command IDs.
            record.update(status='pending', error=str(error))
            try:
                write_json(directory / 'pipeline.json', record)
            except OSError:
                pass
            if hasattr(error, 'add_note'):
                error.add_note(f'image-build pipeline {directory.name}; resume this identity')
            raise
        finally:
            self.package_dir = old_packages
            self._pipeline_path = self._pipeline_record = None
            self._compiler_lineage = None

    def _pipeline_candidate(self, kind):
        record = self._pipeline_record
        if kind not in record['attempts']:
            plan=record.get('shared_open_plan')
            if plan is not None and kind!='image':
                raise ImageBuildError('shared opening plan attempt kind differs')
            record['attempts'][kind] = plan['attempt_id'] if plan is not None else kind + '-' + uuid.uuid4().hex
            write_json(self._pipeline_path / 'pipeline.json', record)
        directory = self.state / 'image-build' / 'attempts' / record['attempts'][kind]
        ensure_directory(directory)
        if not (directory / 'status.json').exists():
            write_json(directory / 'status.json', dict(status='running', kind=kind,
                       pipeline_id=record['pipeline_id']))
        return directory

    def _release_resources(self, directory):
        execute = getattr(self.runner, 'execute', None)
        if hasattr(execute, 'release_resources'):
            execute.release_resources(directory)

    def release_pipeline(self, pipeline_id):
        """Explicitly abandon continuation, retaining caller files and diagnostics.

        Controller release refuses any command without proven process cleanup.
        Interrupted release resumes through the same resource identities.
        """
        with self.locked():
            directory = self._pipeline_directory(pipeline_id)
            record = self.inspect_pipeline(pipeline_id)
            if record['policy'] != self._policy():
                raise ImageBuildError('pipeline execution policy changed')
            if record.get('released') and record.get('status') == 'released':
                return record
            record['released'] = True
            write_json(directory / 'pipeline.json', record)
            for name in record['attempts'].values():
                attempt = self.state / 'image-build' / 'attempts' / name
                if self.compilation_environment=='shared':
                    from .shared_compilation import abandon
                    abandon(self,attempt)
                # Shared packages have fixed checkpoint owners and no isolated
                # registrations. Avoid recursively walking every output/source.
                registrations=() if self.compilation_environment=='shared' else attempt.rglob('controller-resources.json')
                for registration in registrations:
                    owner = registration.parent
                    resource = json.loads(registration.read_text())
                    output = Path(resource['registration']['output_directory'])
                    self._release_resources(owner)
                    rows=self._tree(output)
                    if self.integrity_policy=='full':sync_tree(output)
                    else:
                        from .filesystem import sync_inventory
                        sync_inventory(output,rows)
                    write_json(owner / 'retained-output.json', {'outputs': rows})
                status_path=attempt/'status.json'
                status=json.loads(status_path.read_text()) if status_path.exists() else {}
                write_json(status_path,dict(status,status='released',pipeline_id=pipeline_id))
            record['status'] = 'released'
            write_json(directory / 'pipeline.json', record)
            return record
