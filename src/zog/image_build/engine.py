import logging
"""Source builds and staged toolchain promotion. No RPM imports or host installation."""

import fcntl
import json
import os
import platform
import shutil
import uuid
import traceback
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from .errors import ImageBuildError
from .filesystem import inventory, merge, sync_directory, sync_tree, write_json, ensure_directory, discard_staging, sync_inventory
from .metadata import identity, load_packages, order
from .runner import BoxControlRunner
from .sources import stage
from .pipeline import PipelineMixin
from .artifacts import restore as restore_artifact
from .info_index import POLICY as INFO_INDEX_POLICY
from .integrity import FULL, FINAL, policy, from_inputs, metadata_rows, validate_rows, describe, tree
from .io_accounting import phase as io_phase, copy_meter

SCHEMA = 2

def _physical_count(store):
    from .portable_retention import physical_count
    return physical_count(store)



@dataclass(frozen=True)
class ImageSelection:
    generation: str
    root: Path
    manifest: dict
    reused: bool = False


def read_selection(directory, *, integrity_policy=None):
    directory = Path(directory)
    try:
        from .portable_retention import root_retired
        if root_retired(directory):
            raise ImageBuildError(f"generation physical root retired: {directory}")
        manifest = json.loads((directory / "manifest.json").read_text())
        if manifest["schema"] != SCHEMA or manifest["generation"] != directory.name:
            raise ImageBuildError("unsupported or mismatched generation manifest")
        if manifest["kind"] != manifest["inputs"]["kind"]:
            raise ImageBuildError("generation kind mismatch")
        if manifest["kind"] == "toolchain" and (
            manifest.get("stage") != manifest["inputs"]["stage"]
            or manifest.get("self_hosted") != (manifest["inputs"]["stage"] == 2)
        ):
            raise ImageBuildError("toolchain stage mismatch")
        if identity(manifest["inputs"]) != manifest["generation"]:
            raise ImageBuildError("generation input identity mismatch")
        from .rootfs_compatibility import validate_manifest
        validate_manifest(manifest['inputs'], manifest)
        from .runtime_facilities import validate_manifest as validate_runtime_facilities
        validate_runtime_facilities(manifest['inputs'], manifest)
        from .application_data_targets import (
            validate_manifest as validate_application_data_targets,
        )
        validate_application_data_targets(manifest['inputs'], manifest)
        recorded = from_inputs(manifest["inputs"])
        if recorded != FULL and manifest.get("filesystem_integrity") != describe(recorded):
            raise ImageBuildError("generation integrity policy metadata differs")
        if recorded == FULL and "filesystem_integrity" in manifest and manifest["filesystem_integrity"] != describe(FULL):
            raise ImageBuildError("generation integrity policy metadata differs")
        requested = recorded if integrity_policy is None else policy(integrity_policy)
        if requested == FULL and recorded != FULL:
            raise ImageBuildError("development generation is not a full-integrity input")
        validate_rows(manifest["outputs"],hashes=recorded in (FULL,FINAL))
        expected = manifest["outputs"] if requested==FULL else metadata_rows(manifest["outputs"])
        actual = inventory(directory/"root") if requested==FULL else tree(directory/"root",requested)
        if actual != expected:
            raise ImageBuildError(f"generation outputs changed: {directory}")
        return ImageSelection(directory.name, directory / "root", manifest, True)
    except (OSError, KeyError, ValueError, TypeError) as error:
        raise ImageBuildError(f"invalid generation {directory}: {error}") from error


def _publish_generation_candidate(candidate, target):
    """Atomically publish one fully synced immutable generation candidate."""
    # Keep rename as the established generation-publication syscall/fault
    # injection boundary. Candidate and target are inside the same state store.
    os.rename(candidate, target)
    sync_directory(target.parent)
    sync_directory(candidate.parent)


class ImageBuild(PipelineMixin):
    def __init__(self, *, package_dir, state_dir, runner=None, maximum_generations=10, dependency_replacements=None, provenance=None, source_mirror=None, integrity_policy=FULL, compilation_environment='isolated', fresh_verification=False, dependency_diagnostics=None, compiler_adoption=None, adoption_authority=None, extend_compiler=False):
        self.package_dir, self.state = Path(package_dir), Path(state_dir)
        self.runner = runner or BoxControlRunner()
        self.integrity_policy = policy(integrity_policy)
        from .shared_compilation import environment_policy
        self.compilation_environment=environment_policy(compilation_environment)
        if type(fresh_verification)!=bool or (fresh_verification and self.compilation_environment!='isolated'):
            raise ImageBuildError('fresh verification requires isolated compilation')
        self.fresh_verification=fresh_verification
        self.dependency_diagnostics=(self.integrity_policy==FULL and self.compilation_environment=='shared' if dependency_diagnostics is None else dependency_diagnostics)
        if type(self.dependency_diagnostics)!=bool:
            raise ImageBuildError('dependency diagnostics must be boolean')
        if (provenance is not None and self.integrity_policy != FULL
                and getattr(provenance.library,'DEVELOPMENT_GENERATION_CONTRACT',None) != 'development-generation-v1'):
            raise ImageBuildError('development generation Build Record companion required')
        if provenance is not None and getattr(provenance,'integrity_policy',FULL) != self.integrity_policy:
            from copy import copy
            provenance = copy(provenance)
            provenance.integrity_policy = self.integrity_policy
        self.provenance = provenance
        if type(extend_compiler) is not bool:
            raise ImageBuildError('extend compiler must be boolean')
        self.extend_compiler = extend_compiler
        self.compiler_adoption = None
        self.adoption_authority = adoption_authority
        if adoption_authority is not None and compiler_adoption != adoption_authority.snapshot['selection']:
            raise ImageBuildError('compiler adoption configuration differs from protected selection')
        if compiler_adoption is not None:
            from .portable_adoption import configured
            self.compiler_adoption = configured(compiler_adoption)
            if (provenance is None or not provenance.generation_contract or self.integrity_policy!='development'
                    or self.dependency_diagnostics):
                raise ImageBuildError('adopted compiler integration requires development with canonical provenance')
        if self.extend_compiler and self.compiler_adoption is None:
            raise ImageBuildError('compiler extension requires explicit adopted compiler')
        if source_mirror is None:
            from .archive_mirror import source_mirror_from_environment
            source_mirror = source_mirror_from_environment()
        self.source_mirror = source_mirror
        self.maximum_generations = maximum_generations
        self.dependency_replacements = json.loads(json.dumps(dependency_replacements or {}))
        from .metadata import names
        names(list(self.dependency_replacements))
        for record in self.dependency_replacements.values():
            if (record['identity'] != identity({'inputs': record['inputs'], 'outputs': record['outputs']})
                    or not record['outputs'] or any(r['path'] != 'sysroot' and not r['path'].startswith('sysroot/')
                                                   for r in record['outputs'])):
                raise ImageBuildError('invalid bootstrap dependency replacement ownership')
        ensure_directory(self.state)

    def _tree(self, root):
        with io_phase('filesystem-inventory',root=str(root),integrity=self.integrity_policy):
            return inventory(root) if self.integrity_policy==FULL else tree(root,self.integrity_policy)

    def _select(self, directory, *, _publication_candidate=False):
        with io_phase('generation-selection',directory=str(directory),integrity=self.integrity_policy):
            selection = (read_selection(directory) if self.integrity_policy==FULL
                         else read_selection(directory,integrity_policy=self.integrity_policy))
        self._require_selection_policy(selection, _publication_candidate=_publication_candidate)
        return selection

    def _selection_lineage(self, selection, *, _publication_candidate=False):
        receipt = Path(selection.root).parent / "import-receipt.json"
        journal = self.state / "image-build/imports" / selection.generation
        pointer = selection.manifest.get('build_record')
        foreign = (self.provenance is not None and isinstance(pointer,dict)
                   and (pointer.get('host_id'),pointer.get('project_id')) !=
                       (self.provenance.host_id,self.provenance.project_id))
        if (receipt.exists() or receipt.is_symlink() or journal.exists() or journal.is_symlink()
                or foreign or 'compiler_lineage' in selection.manifest['inputs']):
            from .portable_adoption import selection_lineage
            return selection_lineage(self, selection, publication_candidate=_publication_candidate)
        return None

    def _require_selection_policy(self, selection, *, _publication_candidate=False):
        if self.integrity_policy==FULL and from_inputs(selection.manifest['inputs'])!=FULL:
            raise ImageBuildError('development generation is not a full-integrity input')
        return self._selection_lineage(selection, _publication_candidate=_publication_candidate)

    def _bind_integrity(self, inputs):
        if self.integrity_policy!=FULL:
            return dict(inputs,integrity_policy=self.integrity_policy)
        return inputs

    @contextmanager
    def locked(self):
        with (self.state / "image-build.lock").open("a+") as stream:
            fcntl.flock(stream, fcntl.LOCK_EX)
            self._project_lock_held = True
            self._operation_adoption = {}
            try:
                yield
            finally:
                self._operation_adoption = None
                self._project_lock_held = False
                fcntl.flock(stream, fcntl.LOCK_UN)

    def _candidate(self, kind):
        if getattr(self, "_pipeline_path", None) is not None:
            return self._pipeline_candidate(kind)
        # A lost caller must not silently create another command attempt. The
        # adapter resumes the recorded command; whole-pipeline continuation is explicit.
        for status_path in (self.state / "image-build" / "attempts").glob("*/status.json"):
            prior = json.loads(status_path.read_text())
            if prior.get("status") in {"running", "pending"}:
                raise ImageBuildError(f"unfinished attempt {status_path.parent}; resume its recorded controller checkpoint before starting another")
        path = self.state / "image-build" / "attempts" / (kind + "-" + uuid.uuid4().hex)
        path.mkdir(parents=True)
        write_json(path / "status.json", {"status": "running", "kind": kind})
        return path

    def _verify_generation(self, selection, *, repair_indexes=True):
        lineage = self._require_selection_policy(selection, _publication_candidate=not repair_indexes)
        if lineage is not None and selection.generation == lineage['adopted_generation']:
            # Historical root was verified in its explicit adoption context;
            # never index it as an ordinary destination-owned generation.
            return selection
        if self.provenance and self.provenance.generation_contract:
            from .generation_provenance import verify, index
            bundle = verify(self.provenance, selection, **({'builder':self} if selection.manifest['inputs'].get('compiler_extension') is not None else {}))
            if repair_indexes:
                # Replay the namespace durability barriers after a lost rename response.
                sync_directory(selection.root.parent)
                sync_directory(selection.root.parent.parent)
                publication = self.state / 'image-build/publication'
                if publication.exists():
                    sync_directory(publication)
                index(self.provenance, selection, bundle)
        return selection

    def _publish_observation_snapshot(self, selection, *, refresh=False, readelf="readelf"):
        if from_inputs(selection.manifest['inputs'])!=FULL or self.integrity_policy!=FULL:
            return None  # Full observation contract requires verified artifact bytes.
        if not (self.provenance and self.provenance.generation_contract):
            return None
        from .observation_snapshots import publish
        return publish(
            self.provenance, selection, refresh=refresh, readelf=readelf
        )

    def publish_observation_snapshot(self, selection, *, readelf="readelf"):
        """Explicitly publish/select the current retained observation set."""
        if not (self.provenance and self.provenance.generation_contract):
            raise ImageBuildError(
                "observation snapshots require canonical generation provenance"
            )
        with self.locked():
            if not isinstance(selection, ImageSelection):
                selection = self._select(selection)
            if from_inputs(selection.manifest['inputs'])!=FULL or self.integrity_policy!=FULL:
                raise ImageBuildError('full observation snapshot deferred under development integrity policy')
            self._verify_generation(selection)
            return self._publish_observation_snapshot(
                selection, refresh=True, readelf=readelf
            )

    def selected_observation_snapshot(self, generation):
        """Return the exact owner-selected canonical snapshot for a generation."""
        if not (self.provenance and self.provenance.generation_contract):
            raise ImageBuildError(
                "observation snapshots require canonical generation provenance"
            )
        from .observation_snapshots import selected
        with self.locked():
            return selected(self.provenance, generation)

    def observation_snapshots(self, generation=None, *, limit=100):
        """List owner-published snapshots without scanning the canonical store."""
        if not (self.provenance and self.provenance.generation_contract):
            raise ImageBuildError(
                "observation snapshots require canonical generation provenance"
            )
        from .observation_snapshots import publications
        with self.locked():
            return publications(self.provenance, generation, limit=limit)

    def _publish(self, root, inputs, kind, details, *, development_assembly=None):
        inputs = self._bind_integrity(inputs)
        if self.integrity_policy != FULL:
            return self._publish_development(root, inputs, kind, details, development_assembly)

        from .rootfs_compatibility import validate_manifest, derive, FIELD
        validate_manifest(inputs, details)
        from .runtime_facilities import validate_manifest as validate_runtime_facilities
        validate_runtime_facilities(inputs, details)
        if FIELD in inputs:
            actual = derive({'candidate': {'root': str(root), 'outputs': inventory(root)}},
                            inputs[FIELD]['architecture'])
            if actual != inputs[FIELD]:
                raise ImageBuildError('rootfs compatibility differs from candidate contents')
        # Reject a producer contract mismatch before publishing unreadable state.
        if inputs.get('kind') != kind:
            raise ImageBuildError('generation publication kind mismatch')
        if kind == 'toolchain' and (
            type(inputs.get('stage')) is not int
            or details.get('stage') != inputs['stage']
            or details.get('self_hosted') != (inputs['stage'] == 2)
        ):
            raise ImageBuildError('generation publication stage mismatch')
        fingerprint = identity(inputs)
        store = self.state / "image-build" / "generations"
        ensure_directory(store)
        target = store / fingerprint
        if self.provenance and self.provenance.generation_contract and kind != 'host-bootstrap' and 'build_record' not in details:
            raise ImageBuildError('canonical generation producer is required for this publication')
        if target.exists():
            existing = read_selection(target)
            if self.provenance and self.provenance.generation_contract and kind != 'host-bootstrap':
                self._verify_generation(existing)
                if existing.manifest['build_record'] != details['build_record']:
                    raise ImageBuildError('existing generation has a different producing graph')
                self._publish_observation_snapshot(existing)
            return existing
        if _physical_count(store) >= self.maximum_generations:
            raise ImageBuildError(
                "generation capacity reached; prune inactive physical generation roots with generation-retention --keep N --apply"
            )
        outputs = inventory(root)
        manifest = {
            "schema": SCHEMA,
            "generation": fingerprint,
            "kind": kind,
            "inputs": inputs,
            "outputs": outputs,
            **details,
        }
        publication = store.parent / "publication"
        ensure_directory(publication)
        pending = publication / fingerprint
        if pending.exists() or pending.is_symlink():
            try:
                retained = read_selection(pending)
            except ImageBuildError:
                # A partially written publication candidate is staging, not
                # immutable evidence. The exact source root/manifest are still
                # available under the caller's durable operation.
                discard_staging(pending)
            else:
                if retained.manifest != manifest:
                    raise ImageBuildError(
                        "retained generation publication candidate differs"
                    )
        if not pending.exists():
            ensure_directory(pending)
            shutil.copytree(root, pending / "root", symlinks=True)
            if inventory(pending / "root") != outputs:
                raise ImageBuildError(
                    "generation source changed while preparing publication"
                )
            write_json(pending / "manifest.json", manifest)
            sync_tree(pending)
        candidate = read_selection(pending)
        if candidate.manifest != manifest:
            raise ImageBuildError(
                "generation publication candidate differs"
            )
        if self.provenance and self.provenance.generation_contract and kind != 'host-bootstrap':
            self._verify_generation(candidate, repair_indexes=False)
        if target.exists():
            raise ImageBuildError(
                "generation appeared during publication"
            )
        _publish_generation_candidate(pending, target)
        selection = ImageSelection(fingerprint, target / "root", manifest)
        if self.provenance and self.provenance.generation_contract and kind != 'host-bootstrap':
            self._verify_generation(selection)
            self._publish_observation_snapshot(selection)
        return selection

    def _direct_composition_root(self,attempt,inputs):
        """Reserve the exact unpublished generation for this attempt.

        Never adopt a staging tree from another attempt. Durable ownership
        record precedes composition; a partially composed root can be rebuilt
        from retained package outputs by the same attempt.
        """
        base=self.state/'image-build'
        pending=base/'publication'/identity(inputs)
        binding=dict(schema=1,attempt=attempt.name,pipeline=self._pipeline_record['pipeline_id'],
                     generation=identity(inputs),inputs=inputs)
        intent=attempt/'direct-publication.json'
        if intent.exists():
            if intent.is_symlink() or json.loads(intent.read_text())!=binding:
                raise ImageBuildError('direct publication intent differs')
        else:
            if pending.exists() or pending.is_symlink():
                raise ImageBuildError('unowned publication candidate already exists: '+str(pending))
            write_json(intent,binding)
        if pending.is_symlink():
            raise ImageBuildError('publication candidate is a symlink')
        ensure_directory(pending)
        owner=pending/'owner.json'
        if owner.exists():
            if owner.is_symlink() or json.loads(owner.read_text())!=binding:
                raise ImageBuildError('publication candidate belongs to another attempt')
        elif any(pending.iterdir()):
            raise ImageBuildError('publication candidate has no owner binding')
        else:
            write_json(owner,binding)
        return pending/'root'

    def _publish_development(self, root, inputs, kind, details, assembly):
        """Metadata comparison on every path; one optional destination hash capture."""
        from .rootfs_compatibility import validate_manifest, derive, FIELD
        from .runtime_facilities import validate_manifest as validate_runtime_facilities
        value=self.integrity_policy
        validate_manifest(inputs,details)
        validate_runtime_facilities(inputs,details)
        if inputs.get('kind')!=kind:
            raise ImageBuildError('generation publication kind mismatch')
        if kind=='toolchain' and (type(inputs.get('stage')) is not int
                or details.get('stage')!=inputs['stage']
                or details.get('self_hosted')!=(inputs['stage']==2)):
            raise ImageBuildError('toolchain stage mismatch')
        outputs=self._tree(root)
        if FIELD in inputs and derive({'candidate':{'root':str(root),'outputs':outputs}},
                                     inputs[FIELD]['architecture'],integrity_policy=value)!=inputs[FIELD]:
            raise ImageBuildError('rootfs compatibility differs from candidate contents')
        fingerprint=identity(inputs)
        store=self.state/'image-build/generations'
        ensure_directory(store)
        target=store/fingerprint
        if self.provenance and self.provenance.generation_contract and kind!='host-bootstrap' and assembly is None:
            raise ImageBuildError('development generation requires canonical development assembly')
        if target.exists():
            return self._verify_generation(self._select(target)) if kind!='host-bootstrap' else self._select(target)
        if _physical_count(store)>=self.maximum_generations:
            raise ImageBuildError('generation capacity reached; prune inactive physical generation roots with generation-retention --keep N --apply')
        publication=store.parent/'publication'
        ensure_directory(publication)
        pending=publication/fingerprint
        manifest=dict(schema=SCHEMA,generation=fingerprint,kind=kind,inputs=inputs,
                      filesystem_integrity=describe(value),outputs=outputs,**details)
        direct = Path(root)==pending/'root'
        if direct:
            # _compose already made all new bytes durable and recorded its
            # exact metadata inventory. No composed-root copy or second sync.
            if pending.is_symlink() or (pending/'owner.json').is_symlink():
                raise ImageBuildError('direct publication candidate redirected')
            owner=json.loads((pending/'owner.json').read_text())
            if owner.get('generation')!=fingerprint or owner.get('inputs')!=inputs:
                raise ImageBuildError('direct publication owner differs')
            if (pending/'root.composition.json').is_symlink():
                raise ImageBuildError('publication composition redirected')
            composition=json.loads((pending/'root.composition.json').read_text())
            if composition['outputs']!=outputs:
                raise ImageBuildError('direct publication composition differs')
            capture=pending/'publication-inventory.json'
            if value==FINAL:
                if capture.is_symlink():
                    raise ImageBuildError('publication inventory redirected')
                if capture.exists():
                    captured=json.loads(capture.read_text())
                    validate_rows(captured,hashes=True)
                else:
                    with io_phase('final-content-inventory',generation=fingerprint):
                        captured=inventory(root)
                    if metadata_rows(captured)!=outputs:
                        raise ImageBuildError('generation metadata changed while preparing publication')
                    write_json(capture,captured)
                if metadata_rows(captured)!=outputs:
                    raise ImageBuildError('retained publication inventory differs')
                manifest['outputs']=captured
            if assembly is not None:
                from .generation_provenance import finish_development
                attempt,binding=assembly
                manifest['build_record']=finish_development(self.provenance,attempt,binding,manifest,**({'builder':self} if inputs.get('compiler_extension') is not None else {}))
            saved_path=pending/'manifest.json'
            if saved_path.exists():
                if saved_path.is_symlink() or json.loads(saved_path.read_text())!=manifest:
                    raise ImageBuildError('retained direct publication manifest differs')
            else:
                write_json(saved_path,manifest)
            # Re-establish metadata barriers after a visible rename with a
            # lost directory fsync; never traverse/sync the root again.
            for path in (pending/'owner.json',pending/'root.composition.json',capture,saved_path):
                if path.exists():
                    fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
                    try: os.fsync(fd)
                    finally: os.close(fd)
            sync_directory(pending)
        elif pending.exists() or pending.is_symlink():
            try:
                retained=self._select(pending,_publication_candidate=True)
            except ImageBuildError:
                if (pending/'manifest.json').exists():
                    raise ImageBuildError('retained development publication manifest is invalid')
                discard_staging(pending)
            else:
                saved=dict(retained.manifest)
                saved.pop('build_record',None)
                saved['outputs']=metadata_rows(saved['outputs'])
                if saved!=manifest:
                    raise ImageBuildError('retained development publication candidate differs')
                manifest=retained.manifest
        if not pending.exists():
            ensure_directory(pending)
            shutil.copytree(root,pending/'root',symlinks=True)
            if value==FINAL:
                captured=inventory(pending/'root')
                if metadata_rows(captured)!=outputs:
                    raise ImageBuildError('generation metadata changed while preparing publication')
                manifest['outputs']=captured
            elif self._tree(pending/'root')!=outputs:
                raise ImageBuildError('generation metadata changed while preparing publication')
            if assembly is not None:
                from .generation_provenance import finish_development
                attempt,binding=assembly
                manifest['build_record']=finish_development(self.provenance,attempt,binding,manifest)
            write_json(pending/'manifest.json',manifest)
            sync_tree(pending)
        candidate=self._select(pending,_publication_candidate=True)
        if candidate.manifest!=manifest:
            raise ImageBuildError('generation publication candidate differs')
        if assembly is not None:
            self._verify_generation(candidate,repair_indexes=False)
        if target.exists():
            raise ImageBuildError('generation appeared during publication')
        _publish_generation_candidate(pending,target)
        selection=ImageSelection(fingerprint,target/'root',manifest)
        if assembly is not None:
            self._verify_generation(selection)
        return selection

    def _activate(self, selection, name):
        if self.compiler_adoption is not None and selection.generation == self.compiler_adoption['generation']:
            raise ImageBuildError('direct imported generation activation is not yet enabled')
        self._verify_generation(selection)
        directory = self.state / "image-build"
        temporary = directory / (name + ".pending")
        temporary.unlink(missing_ok=True)
        temporary.symlink_to(Path("generations") / selection.generation)
        os.replace(temporary, directory / name)
        sync_directory(directory)

    def import_bootstrap(self, root, host):
        """Host assembly remains developer tooling; import snapshots its explicit inventory."""
        with self.locked():
            root = Path(root)
            outputs = self._tree(root)
            if not outputs:
                raise ImageBuildError("empty host bootstrap")
            inputs = {
                "schema": SCHEMA,
                "kind": "host-bootstrap",
                "host": host,
                "files": outputs,
                "architecture": platform.machine(),
            }
            selection = self._publish(root, inputs, "host-bootstrap", {"host": host})
            if (metadata_rows(selection.manifest["outputs"]) if self.integrity_policy!=FULL else selection.manifest["outputs"]) != outputs:
                raise ImageBuildError("host bootstrap changed while being imported")
            return selection

    def _build_set(self, packages, targets, toolchain, attempt):
        from .cleanup import package_workspace
        built = {}
        selected=order(packages,targets)
        shared=None
        if self.compilation_environment=='shared':
            from .shared_compilation import SharedCompilation
            shared=SharedCompilation(self,attempt,toolchain,selected)
        for name in selected:
            package = packages[name]
            dependencies = order(
                packages,
                list(dict.fromkeys(package.build_dependencies + package.runtime_dependencies + package.test_dependencies)),
                runtime_only=True,
            )
            inputs = {
                "schema": SCHEMA,
                "package": package.fingerprint,
                "toolchain": toolchain.generation,
                "dependencies": {n: built[n]["identity"] for n in dependencies},
                "architecture": platform.machine(),
            }
            inputs = self._bind_integrity(inputs)
            lineage = getattr(self, '_compiler_lineage', None)
            if lineage is not None:
                inputs['compiler_lineage'] = lineage
            if shared:
                inputs.update(shared.input_fields(name))
            elif self.fresh_verification:
                inputs.update(compilation_environment='isolated',verification_pipeline=self._pipeline_record['pipeline_id'])
            replacements = {n: self.dependency_replacements[n]['identity'] for n in dependencies if n in self.dependency_replacements}
            if replacements:
                inputs['dependency_replacements'] = replacements
            from .dependency_composition import replacement_plan, remove_inherited
            inherited_replacements = replacement_plan(toolchain, dependencies)
            if inherited_replacements:
                if set(inherited_replacements['packages']) & set(self.dependency_replacements):
                    raise ImageBuildError('overlapping inherited and bootstrap dependency replacements')
                inputs['inherited_dependency_replacements'] = inherited_replacements
            if package.licensing is not None:
                inputs['license_identity'] = identity(package.licensing)
            if dependencies:
                inputs['composition_policy'] = INFO_INDEX_POLICY
            package_dir = attempt / "packages" / name
            output = package_dir / "output"
            result_path = package_dir / "result.json"
            # Shared outputs are not imported from other attempts.
            if not shared and not self.fresh_verification and lineage is None and not result_path.exists() and not (package_dir / "prepared.json").exists():
                restore_artifact(self, inputs, package_dir)
            if result_path.exists():
                result = json.loads(result_path.read_text())
                if result["inputs"] != inputs or result["outputs"] != self._tree(output):
                    raise ImageBuildError(f"recorded package outputs changed: {name}")
                if self.provenance and (package_dir/'provenance.json').exists():
                    with io_phase('package-provenance-finish',attempt=attempt.name,package=name):
                        provenance_binding=self.provenance.finish(package_dir,result=result)
                    result=dict(result,provenance={'output':provenance_binding['output'],'result':provenance_binding['result']})
                elif self.provenance:
                    if lineage is not None:
                        raise ImageBuildError('adopted completed package lacks canonical producing intent')
                    if 'provenance' not in result:
                        if any((package_dir / f'provenance-{phase}.json').exists() for phase in ('preparing', 'finalizing')):
                            raise ImageBuildError('known package provenance pointer is missing')
                        result=dict(result,provenance=self.provenance.legacy_output(name,result))
                if self.provenance:
                    self.provenance.verify_output(result['provenance'], name, result)
                if shared:
                    shared.integrate(package_dir,result)
                else:
                    self._release_resources(package_dir)
                    from .test_fixtures import release as release_test_fixtures
                    release_test_fixtures(self,package_dir)
                    package_workspace(package_dir)
                built[name] = {**result, "root": output}
                continue
            with io_phase('package-preparation',attempt=attempt.name,package=name):
                prepared = package_dir / "prepared.json"
                if not prepared.exists():
                    if ((package_dir / "controller-resources.json").exists()
                            or (package_dir/'shared-workspace.json').exists()):
                        raise ImageBuildError("unrecorded preparation with controller resources")
                    if package_dir.exists():
                        discard_staging(package_dir)
                    ensure_directory(package_dir)
                    if shared:
                        environment=Path(toolchain.root)
                    else:
                        environment = package_dir / "root"
                        with io_phase('isolated-compiler-copy',attempt=attempt.name,package=name) as meter:
                            shutil.copytree(toolchain.root, environment, symlinks=True,
                                            **({'copy_function':copy_meter(meter)} if meter is not None else {}))
                        remove_inherited(environment, toolchain, inherited_replacements, integrity_policy=self.integrity_policy)
                        for dependency in dependencies:
                            if dependency in self.dependency_replacements:
                                from .native import remove_owned
                                remove_owned(environment, self.dependency_replacements[dependency]['outputs'], integrity_policy=self.integrity_policy)
                            merge(built[dependency]["root"], environment, preserve_existing_directories=True, compose_info=True, content_hashes=self.integrity_policy==FULL)
                        # Reserved mounts are created only in the disposable root.
                        for reserved in (
                            "image-build",
                            "image-build/source",
                            "image-build/output",
                            "tmp",
                            "run",
                        ):
                            location = environment / reserved
                            if location.is_symlink() or (
                                location.exists() and not location.is_dir()
                            ):
                                raise ImageBuildError(f"reserved build path conflict: {reserved}")
                            location.mkdir(exist_ok=True)
                    source, output = package_dir / "source", package_dir / "output"
                    with io_phase('source-acquisition-and-extraction',attempt=attempt.name,package=name):
                        acquisitions = stage(
                            package,
                            source,
                            self.state / "image-build" / "sources",
                            source_mirror=self.source_mirror,
                        )
                    write_json(
                        package_dir / "source-acquisition.json",
                        {"schema": 1, "sources": acquisitions},
                    )
                    from .licensing import prepare_readability
                    write_json(package_dir / "license-readability.json", {
                        "schema": 1, "policy": "declared-notice-read-bits-v1",
                        "changes": prepare_readability(package, source)})
                    output.mkdir()
                    if self.integrity_policy==FULL:
                        sync_tree(package_dir)
                        root_rows=None if shared else self._tree(environment)
                    else:
                        # Only newly prepared source and isolated root bytes need
                        # barriers. Shared root belongs to the controller.
                        sync_tree(source)  # newly extracted sources only, not compiler root
                        sync_directory(output)
                        root_rows=None if shared else self._tree(environment)
                        if not shared:
                            sync_inventory(environment,root_rows)
                        sync_directory(package_dir)
                    write_json(prepared,shared.prepared(package_dir,inputs) if shared else {"inputs": inputs, "root": root_rows})
                else:
                    recorded = json.loads(prepared.read_text())
                    if shared:
                        if recorded!=shared.prepared(package_dir,inputs):
                            raise ImageBuildError('shared package preparation differs')
                        environment,source=Path(toolchain.root),package_dir/'source'
                    else:
                        if recorded["inputs"] != inputs or recorded["root"] != self._tree(package_dir / "root"):
                            raise ImageBuildError("prepared package inputs changed")
                        environment, source = package_dir / "root", package_dir / "source"
                if shared:
                    shared.workspace(package_dir,json.loads(prepared.read_text()))
                if self.provenance:
                    with io_phase('package-provenance-prepare',attempt=attempt.name,package=name):
                        provenance_binding=self.provenance.prepare(self,package,package_dir,attempt,inputs,toolchain,built,dependencies)
            command_directory=package_dir
            for phase, commands in package.steps.items():
                if phase=='test' and package.integration.get('test_fixtures'):
                    from .test_fixtures import prepare as prepare_test_fixtures
                    environment,command_directory=prepare_test_fixtures(self,package,package_dir)
                if commands:
                    logging.info("Package %s: %s", name, phase)
                for command_index, command in enumerate(commands):
                    write_json(command_directory / (phase + '-' + str(command_index) + '.view.json'), {
                        'schema': 1, 'attempt_id': attempt.name,
                        'pipeline_id': getattr(self, '_pipeline_record', {}).get('pipeline_id') if getattr(self, '_pipeline_record', None) else None,
                        'stage_id': package.integration.get('stage_id', 'package-build'),
                        'package': package.integration.get('project', name),
                        'recipe_identity': package.fingerprint,
                        'source_pin_identity': (getattr(self, '_pipeline_record', None) or {}).get('source_pins'),
                        'phase': phase, 'command_index': command_index,
                        'command': list(command), 'checkpoint': phase + '-' + str(command_index) + '.controller.json',
                    })
                    from .trace_records import safe_capture_identity
                    log = command_directory / (phase + '-' + str(command_index) + '.log')
                    safe_capture_identity(log, attempt_id=attempt.name,
                        command_id=str(log.relative_to(attempt).with_suffix('')),
                        package=package.integration.get('project', name),
                        stage_id=package.integration.get('stage_id', 'package-build'),
                        phase=phase, command_index=command_index,
                        pipeline_id=(getattr(self, '_pipeline_record', None) or {}).get('pipeline_id'),
                        provenance={'recipe_identity': package.fingerprint,
                                    'pin_set_identity': (getattr(self, '_pipeline_record', None) or {}).get('source_pins'),
                                    'inputs': inputs, 'sources': list(package.sources),
                                    **({'build_record':{'prepared':provenance_binding['prepared'],
                                        'inputs':provenance_binding['inputs'],
                                        'owner_binding':str((package_dir/'provenance.json').relative_to(self.state/'image-build'))}} if self.provenance else {})})
                    try:
                        with io_phase('command-wait',attempt=attempt.name,package=name,command_phase=phase,index=command_index):
                            self.runner.run(
                                environment,
                                source,
                                output,
                                command,
                                package.environment,
                                command_directory / (phase + "-" + str(command_index) + ".log"),
                            )
                    except Exception as error:
                        if self.provenance:
                            self.provenance.command_failed(package_dir, log, error)
                        raise
            # All commands have completed. Controller release confirms process
            # cleanup and returns directory ownership to the orchestrator before
            # it creates notices. Regular files keep the build UID; new source
            # preparation makes declared notices readable across this handoff. Never chmod/chown a live build workspace here.
            if package.licensing is not None:
                from .licensing import prepare_finalization
                prepare_finalization(package, output, package_dir / "finalization.json", inputs)
                from .test_fixtures import release as release_test_fixtures
                release_test_fixtures(self, package_dir)
                if shared:
                    shared.release_workspace(package_dir)
                else:
                    self._release_resources(package_dir)
            if shared:
                shared.release_workspace(package_dir)
            # Preserve licensing evidence before successful workspace cleanup.
            from .licensing import preserve as preserve_licenses
            licensing = (preserve_licenses(package,source,output,self.state) if self.integrity_policy==FULL
                         else preserve_licenses(package,source,output,self.state,integrity_policy=self.integrity_policy))
            outputs = self._tree(output)
            license_paths = set()
            if licensing:
                parent = str(Path(licensing['receipt']).parent)
                license_paths = {r['path'] for r in outputs if r['path'].startswith(parent + '/')}
            actual = tuple(r["path"] for r in outputs if r["kind"] != "directory" and r["path"] not in license_paths)
            missing = sorted(set(package.outputs) - set(actual))
            if package.output_trees:
                unexpected = sorted(path for path in actual if not any(
                    path == tree or path.startswith(tree + '/')
                    for tree in package.output_trees
                ))
            else:
                unexpected = sorted(set(actual) - set(package.outputs))
            if missing or unexpected:
                if self.provenance:
                    self.provenance.finish(package_dir,outcome='failed',summary='Package output inventory failed acceptance.')
                raise ImageBuildError(
                    f"{name}: produced files differ from produce-manifest; "
                    f"missing required paths: {missing}; "
                    f"paths outside allowed locations: {unexpected}; "
                    f"allowed trees/paths: {package.output_trees or package.outputs}"
                )
            logging.info("Package %s: complete", name)
            result = {
                "identity": identity({"inputs": inputs, "outputs": outputs}),
                "inputs": inputs,
                "outputs": outputs,
                "integration": package.integration,
            }
            if licensing: result["licensing"] = licensing
            if self.dependency_diagnostics:
                from .dependency_diagnostics import inspect
                available={n:r['outputs'] for n,r in toolchain.manifest.get('packages',{}).items()}
                available.update({n:r['outputs'] for n,r in built.items()})
                available[name]=outputs
                implicit_base=set(toolchain.manifest.get('packages',{}))-set(built)
                with io_phase('dependency-diagnostics',attempt=attempt.name,package=name):
                    result['dependency_diagnostics']=inspect(name,output,outputs,available,set(dependencies)|implicit_base)
            with io_phase('package-output-sync',attempt=attempt.name,package=name):
                if self.integrity_policy==FULL:
                    sync_tree(output)
                else:
                    sync_inventory(output,outputs)
            write_json(package_dir / "result.json", result)
            if self.provenance:
                with io_phase('package-provenance-finish',attempt=attempt.name,package=name):
                    provenance_binding=self.provenance.finish(package_dir,result=result)
                result=dict(result,provenance={'output':provenance_binding['output'],'result':provenance_binding['result']})
            if shared:
                shared.integrate(package_dir,result)
            else:
                self._release_resources(package_dir)
                from .test_fixtures import release as release_test_fixtures
                release_test_fixtures(self,package_dir)
                package_workspace(package_dir)
            built[name] = {**result, "root": output}
        if shared:
            shared.finish()
        return built

    def _compose(self, packages, targets, built, root, *, predecessor=None, extension=None):
        composition = root.with_suffix(".composition.json")
        selected = order(packages, targets, runtime_only=True)
        binding = {"packages": {name: built[name]["identity"] for name in selected}, "composition_policy": INFO_INDEX_POLICY}
        added = {name: {k:v for k,v in built[name].items() if k != "root"} for name in selected}
        records = added
        if extension is not None:
            from .compiler_extension import memberships, check_inventory
            records = memberships(predecessor.manifest,added,extension)
            binding["compiler_extension"]=extension
        if composition.exists():
            saved = json.loads(composition.read_text())
            if saved["inputs"] != binding or saved["outputs"] != self._tree(root):
                raise ImageBuildError("recorded composition changed")
            if self.integrity_policy!=FULL:
                with composition.open('rb') as stream:
                    os.fsync(stream.fileno())
                sync_directory(composition.parent)
            if extension is not None:
                check_inventory(predecessor.manifest,added,saved["outputs"])
            return records
        if root.exists():
            discard_staging(root)
        root.mkdir()
        with io_phase('generation-composition',destination=str(root)) as meter:
            if extension is not None:
                # Copy the exact selected immutable root once, then use the
                # ordinary strict package merger. No output slicing or overlay.
                merge(predecessor.root,root,content_hashes=False,
                      **({'copy_file':copy_meter(meter)} if meter is not None else {}))
            for name in selected:
                merge(built[name]["root"], root, compose_info=True, content_hashes=self.integrity_policy==FULL,
                      **({'copy_file':copy_meter(meter)} if meter is not None else {}))
        with io_phase('composition-inventory',destination=str(root)):
            outputs=self._tree(root) if self.integrity_policy!=FULL else None
        with io_phase('composition-sync',destination=str(root)):
            if self.integrity_policy==FULL:
                sync_tree(root)
                outputs=self._tree(root)
            else:
                sync_inventory(root,outputs)
        if extension is not None:
            check_inventory(predecessor.manifest,added,outputs)
        write_json(composition, {"inputs": binding, "outputs": outputs})
        return records

    def _bootstrap(self, host_bootstrap, stages):
        """stages: reviewed targets for first toolchain, then its self-hosted rebuild.

        Each stage can use different explicitly staged package recipes to break
        compiler/libc bootstrap cycles. Stage two never receives stage-zero files.
        """
        if self.provenance and self.provenance.generation_contract:
            raise ImageBuildError('canonical bootstrap assembly requires a dedicated adapter')
        if len(stages) != 2 or not all(stages):
            raise ImageBuildError(
                "bootstrap requires exactly two nonempty source-build stages"
            )
        packages = load_packages(self.package_dir)
        current = self._select(Path(host_bootstrap.root).parent)
        if current.manifest["kind"] != "host-bootstrap":
            raise ImageBuildError("bootstrap requires a recorded host bootstrap")
        if current.manifest["inputs"]["architecture"] != platform.machine():
            raise ImageBuildError("bootstrap architecture differs from this host")
        host_identity = current.generation
        for index, targets in enumerate(stages, 1):
            attempt = self._candidate("toolchain-stage-" + str(index))
            try:
                built = self._build_set(packages, targets, current, attempt)
                records = self._compose(
                    packages, targets, built, attempt / "composed"
                )
                # A smoke test is required before a source-built stage can be promoted.
                source, output = attempt / "probe-source", attempt / "probe-output"
                probe_ready = attempt / "probe-prepared.json"
                probe_done = attempt / "probe-complete.json"
                if not probe_ready.exists():
                    if (attempt / "controller-resources.json").exists():
                        raise ImageBuildError("unrecorded probe preparation")
                    for directory in (source, output, attempt / "probe-root"):
                        if directory.exists(): discard_staging(directory)
                    source.mkdir()
                    output.mkdir()
                    (source / "probe.c").write_text("int main(void) { return 0; }\n")
                    probe = attempt / "probe-root"
                    shutil.copytree(attempt / "composed", probe, symlinks=True)
                    for path in (
                        "image-build",
                        "image-build/source",
                        "image-build/output",
                        "tmp",
                        "run",
                    ):
                        if (probe / path).is_symlink():
                            raise ImageBuildError("reserved probe path is a symlink")
                        (probe / path).mkdir(exist_ok=True)
                    sync_tree(source)
                    sync_tree(output)
                    sync_tree(probe)
                    write_json(probe_ready, {"root": self._tree(probe), **({"integrity_policy":self.integrity_policy} if self.integrity_policy!=FULL else {})})
                probe = attempt / "probe-root"
                if json.loads(probe_ready.read_text())["root"] != self._tree(probe):
                    raise ImageBuildError("prepared probe root changed")
                if not probe_done.exists():
                    for command_index, command in enumerate((
                        ["cc", "probe.c", "-o", "/image-build/output/probe"],
                        ["/image-build/output/probe"],
                    )):
                        self.runner.run(
                            probe, source, output, command, {}, attempt / ("probe-" + str(command_index) + ".log")
                        )
                    sync_tree(output)
                    write_json(probe_done, {"outputs": self._tree(output)})
                elif json.loads(probe_done.read_text())["outputs"] != self._tree(output):
                    raise ImageBuildError("probe outputs changed")
                self._release_resources(attempt)
                inputs = {
                    "schema": SCHEMA,
                    "kind": "toolchain",
                    "composition_policy": INFO_INDEX_POLICY,
                    "stage": index,
                    "parent": current.generation,
                    "host_bootstrap": host_identity,
                    "targets": list(targets),
                    "architecture": platform.machine(),
                    "packages": {n: v["identity"] for n, v in built.items()},
                }
                current = self._publish(
                    attempt / "composed",
                    inputs,
                    "toolchain",
                    {
                        "stage": index,
                        "self_hosted": index == 2,
                        "packages": records,
                    },
                )
                write_json(
                    attempt / "status.json",
                    {"status": "complete", "generation": current.generation},
                )
            except BaseException as error:
                self._failed(attempt, error)
                raise
        self._activate(current, "toolchain-active")
        return current

    def _failed(self, attempt, error):
        from .box_control_adapter import BuildExecutionPending
        pending = isinstance(error, (BuildExecutionPending, KeyboardInterrupt, SystemExit))
        try:
            from zog.box_control.errors import PersistenceError
            pending = pending or isinstance(error, PersistenceError)
        except ImportError:
            pass

        # Never remove evidence or attempt automatic rollback after storage failures.
        try:
            write_json(
                attempt / "status.json",
                {
                    "status": "pending" if pending else "failed",
                    "error": str(error),
                    "traceback": "".join(
                        traceback.format_exception(
                            type(error), error, error.__traceback__
                        )
                    ),
                },
            )
        except OSError:
            pass

    def _ensure(self, targets, *, toolchain, seed_check=False, native_check=False,
                _validated_toolchain=False):
        # Pipeline continuation has just read/validated the immutable selection
        # (or received the same call's verified selection at initial submit).
        # Standalone callers still get their own full integrity check.
        if not _validated_toolchain:
            toolchain = self._select(Path(toolchain.root).parent)
        if native_check:
            kind = toolchain.manifest["kind"]
            if kind not in {"native-temporary-toolchain", "native-final-libc", "native-compiler-candidate"}:
                raise ImageBuildError("native verification requires a recorded native build environment")
            if kind in {"native-final-libc", "native-compiler-candidate"}:
                execution = toolchain.manifest.get("verification_execution", {})
                if (toolchain.manifest.get("source_built") is not True
                    or toolchain.manifest.get("build_environment_complete") is not True
                    or execution.get("exit_code") != 0
                    or execution.get("cleanup_complete") is not True
                    or not toolchain.manifest["inputs"].get("verification")):
                    raise ImageBuildError("native environment lacks successful acceptance evidence")
        lineage = self._selection_lineage(toolchain)
        if lineage is not None and (seed_check or native_check):
            raise ImageBuildError('adopted compiler requires ordinary image pipeline')
        if lineage != getattr(self, '_compiler_lineage', None):
            raise ImageBuildError('compiler lineage is not bound to pipeline intent')
        validation_only = seed_check or native_check
        if seed_check and toolchain.manifest["kind"] != "host-bootstrap":
            raise ImageBuildError("seed verification requires a recorded host bootstrap")
        if not validation_only and (
            toolchain.manifest["kind"] not in {"image", "toolchain"}
            or (toolchain.manifest["kind"] == "toolchain"
                and (toolchain.manifest.get("stage") != 2
                     or not toolchain.manifest.get("self_hosted")))
        ):
            raise ImageBuildError(
                "ordinary builds require a usable selected image or promoted toolchain"
            )
        if toolchain.manifest["inputs"].get("architecture") != platform.machine():
            raise ImageBuildError("toolchain architecture differs from this host")
        packages = load_packages(self.package_dir)
        selected = order(packages, targets)
        inputs = {
            "schema": SCHEMA,
            "kind": "native-check" if native_check else ("seed-check" if seed_check else "image"),
            "composition_policy": INFO_INDEX_POLICY,
            "toolchain": toolchain.generation,
            "targets": list(targets),
            "recipes": {n: packages[n].fingerprint for n in selected},
            "architecture": platform.machine(),
        }
        from .compiler_extension import selected_binding
        extension = selected_binding(self,toolchain,packages,targets,lineage=lineage)
        if extension is not None:
            inputs['compiler_extension']=extension
        if lineage is not None:
            inputs['compiler_lineage'] = lineage
            # A distinct adopted pipeline cannot claim another pipeline's assembly.
            inputs['adopted_pipeline'] = self._pipeline_record['pipeline_id']
        from .dependency_composition import replacement_plan
        dependency_names = {d for n in selected for d in
            (*packages[n].build_dependencies, *packages[n].runtime_dependencies, *packages[n].test_dependencies)}
        inherited_replacements = replacement_plan(toolchain, dependency_names)
        if inherited_replacements:
            inputs['inherited_dependency_replacements'] = inherited_replacements
        if self.dependency_replacements:
            if not set(self.dependency_replacements).issubset(packages):
                raise ImageBuildError('replacement names absent from recipe graph')
            inputs['dependency_replacements'] = {n: r['identity'] for n, r in self.dependency_replacements.items()}
        inputs = self._bind_integrity(inputs)
        if self.compilation_environment=='shared':
            inputs['compilation_environment']='shared'
        elif self.fresh_verification:
            inputs.update(compilation_environment='isolated',verification_pipeline=self._pipeline_record['pipeline_id'])
        existing = self.state / "image-build" / "generations" / identity(inputs)
        if existing.exists():
            result = self._select(existing)
            if lineage is not None:
                self._verify_adopted_pipeline_output(self._pipeline_record,result,terminal=False)
            result = self._verify_generation(result)
            if self.integrity_policy!=FULL:
                # Publication rename may have become visible before barriers.
                sync_directory(existing.parent)
                publication=existing.parent.parent/'publication'
                if publication.is_dir(): sync_directory(publication)
            self._publish_observation_snapshot(result)
            if not validation_only:
                self._activate(result, "active")
            return result
        if lineage is not None:
            from .portable_import import _capacity
            _capacity(self,existing.parent)
        attempt = self._candidate("image")
        try:
            with io_phase('package-build-set',attempt=attempt.name):
                built = self._build_set(packages, targets, toolchain, attempt)
            if self.provenance and self.provenance.generation_contract:
                from .generation_provenance import prepare, finish
                with io_phase('assembly-provenance-prepare',attempt=attempt.name):
                    assembly_materials = []
                    if lineage is not None:
                        from .portable_adoption import capture_material, receipt_for_binding
                        receipt=receipt_for_binding(self,lineage)
                        assembly_materials.append(capture_material(self.provenance, receipt, lineage))
                        if lineage["schema"]==2:
                            from .compiler_baseline import capture
                            assembly_materials.append(capture(self.provenance,receipt["approval"]["subject"]))
                    assembly = prepare(self.provenance, attempt, packages, targets, built, inputs,
                                       compiler_materials=assembly_materials, integrity_policy=self.integrity_policy,
                                       **({'compiler_predecessor':toolchain,'builder':self} if extension is not None else {}))
            root=attempt/'composed'
            if self.integrity_policy!=FULL:
                root=self._direct_composition_root(attempt,inputs)
            records = self._compose(packages, targets, built, root,
                                    **({'predecessor':toolchain,'extension':extension} if extension is not None else {}))
            details = {"packages": records}
            development_assembly = None
            if self.provenance and self.provenance.generation_contract:
                if self.integrity_policy==FULL:
                    details['build_record'] = finish(self.provenance, attempt, assembly, attempt / 'composed')
                else:
                    development_assembly = (attempt,assembly)
            with io_phase('generation-publication',attempt=attempt.name):
                result = (self._publish(attempt / "composed", inputs, inputs["kind"], details)
                          if self.integrity_policy==FULL else self._publish(root,inputs,inputs["kind"],details,development_assembly=development_assembly))
            if not validation_only:
                self._activate(result, "active")
            write_json(
                attempt / "status.json",
                {"status": "complete", "generation": result.generation},
            )
            return result
        except BaseException as error:
            self._failed(attempt, error)
            raise
