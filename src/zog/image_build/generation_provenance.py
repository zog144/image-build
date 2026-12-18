"""Required canonical generation producer. Caller holds the image-build owner lock.

Only local, repeatable composition is performed here; command recovery remains with
image-build/box-control. The canonical schema and graph/export logic are build-record's.
"""
import json
from pathlib import Path
import tempfile

from .errors import ImageBuildError
from .filesystem import ensure_directory, inventory, write_json
from .info_index import POLICY
from .metadata import identity, order
from .provenance import _now
from .integrity import FULL, DEVELOPMENT, from_inputs, matches, describe

ASSEMBLY_PACKAGE = '@rootfs-assembly'
FORMAT = 'image-build-rootfs-ustar-all-root-v1'


def _read(path):
    if path.is_symlink():
        raise ImageBuildError('provenance owner pointer must not be a symlink')
    return json.loads(path.read_bytes())


def _intent(p, path, kind, data, *, clock=None):
    """Replay a fixed record/timestamp after an uncertain store or pointer write."""
    if path.exists():
        record = _read(path)
        p.library.validate(record)
        saved = dict(record['data'])
        if clock:
            saved.pop(clock)
        if record['kind'] != kind or saved != data or record['gaps']:
            raise ImageBuildError('generation provenance intent changed')
    else:
        record = p.library.make_record(kind, dict(data, **({clock: _now()} if clock else {})))
        write_json(path, record)
    return p.store.put(record)


def _same_pointer(path, value):
    if path.exists():
        if _read(path) != value:
            raise ImageBuildError('immutable generation provenance pointer differs')
    # Also replay directory fsync when a previous pointer write was uncertain.
    write_json(path, value)


def prepare(p, attempt, packages, targets, built, owner_inputs, *, composition_materials=(), composition_actions=(), compiler_materials=(), integrity_policy=FULL, compiler_predecessor=None, builder=None):
    """Bind exact installed outputs and assembler before composition starts."""
    selected = order(packages, targets, runtime_only=True)
    bindings = []
    extension=owner_inputs.get('compiler_extension')
    if extension is not None:
        from .compiler_extension import binding
        if (builder is None or compiler_predecessor is None or integrity_policy!=DEVELOPMENT
                or extension!=binding(compiler_predecessor.manifest,list(selected),baseline_packages=extension.get('baseline_packages'))):
            raise ImageBuildError('compiler extension assembly predecessor differs')
        inherited=[n for n in extension['inherited_packages'] if n not in extension.get('baseline_packages',())]
        bindings.extend(compiler_predecessor.manifest['packages'][n]['provenance'] for n in inherited)
        compiler_materials=(*compiler_materials,p._bytes('toolchain-manifest.json',compiler_predecessor.manifest))
        composition_actions=(*composition_actions,'retain exact selected compiler root and package bindings; add only new runtime package outputs')
    elif compiler_predecessor is not None:
        raise ImageBuildError('unexpected compiler predecessor')
    for name in selected:
        result = built[name]
        reference = result.get('provenance')
        if reference is None:
            raise ImageBuildError('generation package has no provenance binding')
        if not matches(result['root'],result['outputs'],integrity_policy):
            raise ImageBuildError('generation package output changed')
        p.verify_output(reference, name, result)
        bindings.append(reference)
    if extension is not None:
        selected=inherited+list(selected)
    directory = attempt/'assembly'
    if ((attempt/'composed').exists() or (attempt/'composed.composition.json').exists()) and not (directory/'preparing.json').exists():
        raise ImageBuildError('existing assembly has no frozen provenance; legacy assembly cannot be retrofitted')
    ensure_directory(directory)
    generation = identity(owner_inputs)
    files = [p._file('image_build/'+file.name, file)
             for file in sorted(Path(__file__).parent.glob('*.py'))]
    fmt=FORMAT if integrity_policy==FULL else 'development-rootfs-inventory-v1'
    recipe = p._bytes('assembly-recipe.json', dict(schema=1, format=fmt,
        owner_inputs=owner_inputs, package_order=selected, packages=bindings,
        composition_policy=POLICY, files=files,
        actions=['merge selected runtime outputs in package_order',
                 'compose usr/share/info/dir using composition_policy',
                 *(['omit only security.selinux host labels during copying; bind omission evidence; reject all other xattrs'] if composition_materials else []),
                 *composition_actions,
                 ('normalize archive uid/gid and mtime to zero; preserve file modes and symlink targets' if integrity_policy==FULL else 'publish directory with explicit development filesystem integrity policy; no rootfs archive')]))
    inputs = p._record('build-inputs', dict(package=ASSEMBLY_PACKAGE, step='assemble',
        purpose='assembly', sources=[], recipe=recipe, patches=[],
        target=owner_inputs['architecture'], options={'owner_generation':generation, 'artifact_format':fmt, **({'integrity_policy':integrity_policy} if integrity_policy!=FULL else {}), **({'compiler_extension':'additive-v1'} if extension is not None else {})},
        environment={}, materials=files + list(composition_materials) + list(compiler_materials), dependencies=bindings))
    owner_id = json.dumps([p.host_id, p.project_id, attempt.name, ASSEMBLY_PACKAGE], separators=(',', ':'))
    prepared = _intent(p, directory/'preparing.json', 'attempt-start',
        dict(attempt_id=owner_id, inputs=inputs, retry_of=None), clock='prepared_at')
    expected = dict(schema=1, host_id=p.host_id, project_id=p.project_id,
                    generation=generation, build_id='attempt:'+attempt.name,
                    prepared=prepared, inputs=inputs)
    path = directory/'prepared.json'
    if path.exists() and _read(path) != expected:
        raise ImageBuildError('frozen assembly binding changed')
    if extension is not None:
        _verify_extension_root(builder,prepared,owner_inputs,current_assembly=(prepared,inputs))
    else:
        p._verify([prepared])
    _same_pointer(path, expected)
    return expected


def finish(p, attempt, binding, root, *, verification=()):
    """Build and verify an actual archive, then fix the assembly result and root."""
    from .host_export import _payload
    directory = attempt/'assembly'
    if _read(directory/'prepared.json') != binding:
        raise ImageBuildError('assembly prepared pointer differs')
    bundle = p._verify([binding['prepared']])
    start = bundle['records'][binding['prepared']]
    if start['kind'] != 'attempt-start' or start['data']['inputs'] != binding['inputs']:
        raise ImageBuildError('assembly prepared record differs')
    inputs = bundle['records'][binding['inputs']]['data']
    recipe = _read(p.root/'artifacts'/inputs['recipe']['digest'][7:])
    from .installed_verification import validate as validate_reports
    verification = list(verification)
    validate_reports(p, binding, root, recipe['owner_inputs'], verification)
    if verification or (directory/'verification.json').exists():
        _same_pointer(directory/'verification.json', verification)
    # Host export's existing strict USTAR serializer supplies normalized ownership,
    # xattr/hardlink refusal and before/after/decoded archive inventory checks.
    with tempfile.TemporaryDirectory(prefix='.payload-', dir=directory) as scratch:
        archive = Path(scratch)/'rootfs.tar'
        payload = _payload(root, archive)
        artifact = p._file('rootfs.tar', archive, 'sha256:'+payload['sha256'])
    validate_reports(p, binding, root, recipe['owner_inputs'], verification)
    content = p._bytes('rootfs-content.json', dict(schema=1, format=FORMAT, entries=payload['entries']))
    output = p._record('package-output', dict(package=ASSEMBLY_PACKAGE, attempt=binding['prepared'],
                                            artifacts=[artifact, content]))
    result = _intent(p, directory/'finalizing.json', 'attempt-result',
        dict(attempt=binding['prepared'], outcome='succeeded', outputs=[output], jobs=[],
             traces=[dict(host_id=p.host_id, build_id=binding['build_id'])],
             summary='image-build verified local rootfs assembly and normalized archive'), clock='finished_at')
    record = p._record('generation', dict(
        generation_id=json.dumps([p.host_id,p.project_id,binding['generation']], separators=(',', ':')),
        assembly_result=result, packages=inputs['dependencies'], artifact=artifact,
        content_manifest=content, verification=verification))
    pointer = dict(binding, record=record, result=result, output=output)
    p._verify([record])  # Includes prior attempts and transitive dependency materials.
    _same_pointer(directory/'generation.json', pointer)
    return pointer


def verify(p, selection, *, builder=None):
    """Validate the owner pointer and the policy-specific canonical closure."""
    if from_inputs(selection.manifest["inputs"])!=FULL:
        return verify_development(p,selection,builder=builder)
    pointer = selection.manifest.get('build_record')
    if not isinstance(pointer, dict):
        raise ImageBuildError('generation has no canonical provenance; explicit legacy use requires an unconfigured owner')
    expected_keys = {'schema','host_id','project_id','generation','build_id','prepared','inputs','record','result','output'}
    if (set(pointer) != expected_keys or type(pointer['schema']) is not int or pointer['schema'] != 1
            or pointer['host_id'] != p.host_id or pointer['project_id'] != p.project_id
            or pointer['generation'] != selection.generation):
        raise ImageBuildError('generation provenance pointer scope differs')
    # A historical full generation consumed by an explicitly development
    # builder keeps its full evidence but does not rehash its filesystem.
    value=getattr(p,'integrity_policy',FULL)
    bundle = p._verify([pointer['record']],integrity_policy=value)
    p.verify_scope(bundle)
    records = bundle['records']
    root = records[pointer['record']]
    if (root['kind'] != 'generation' or root['data']['generation_id'] !=
            json.dumps([p.host_id,p.project_id,selection.generation], separators=(',', ':'))
            or root['data']['assembly_result'] != pointer['result']):
        raise ImageBuildError('generation canonical root differs')
    result = records.get(pointer['result'], {})
    start = records.get(pointer['prepared'], {})
    inputs = records.get(pointer['inputs'], {})
    if (result.get('kind') != 'attempt-result' or start.get('kind') != 'attempt-start'
            or inputs.get('kind') != 'build-inputs'
            or result['data']['attempt'] != pointer['prepared']
            or result['data']['outputs'] != [pointer['output']]
            or start['data']['inputs'] != pointer['inputs']
            or inputs['data']['options'].get('owner_generation') != selection.generation):
        raise ImageBuildError('generation assembly pointer differs')
    owner = json.loads(start['data']['attempt_id'])
    if owner[3] != ASSEMBLY_PACKAGE or pointer['build_id'] != 'attempt:'+owner[2]:
        raise ImageBuildError('generation assembly identity differs')
    recipe = _read(p.root/'artifacts'/inputs['data']['recipe']['digest'][7:])
    if recipe.get('owner_inputs') != selection.manifest['inputs'] or recipe.get('format') != FORMAT:
        raise ImageBuildError('generation owner inputs differ from frozen assembly')
    from .installed_verification import validate as validate_reports
    if value==FULL:
        validate_reports(p, pointer, selection.root, recipe['owner_inputs'],
                         root['data']['verification'], execution=selection.manifest.get('verification_execution'))
    packages = selection.manifest.get('packages', {})
    ordered = recipe['package_order']
    if set(ordered) != set(packages) or len(ordered) != len(packages):
        raise ImageBuildError('generation installed package set differs')
    bindings = []
    for name in ordered:
        reference = packages[name].get('provenance')
        p.verify_output(reference, name, packages[name])
        bindings.append(reference)
    if root['data']['packages'] != bindings or recipe['packages'] != bindings:
        raise ImageBuildError('generation package bindings differ from assembly')
    content = _read(p.root/'artifacts'/root['data']['content_manifest']['digest'][7:])
    from .host_export import records as root_records
    if value==FULL:
        if (content != dict(schema=1, format=FORMAT, entries=root_records(selection.root))
                or selection.manifest['outputs'] != inventory(selection.root)):
            raise ImageBuildError('generation contents differ from canonical inventory')
    else:
        expected=[dict(row,uid=0,gid=0) for row in selection.manifest['outputs']]
        from .integrity import tree,metadata_rows
        if content!=dict(schema=1,format=FORMAT,entries=expected) or tree(selection.root,value)!=metadata_rows(selection.manifest['outputs']):
            raise ImageBuildError('historical generation metadata differs')
    return bundle


def _verify_extension_root(builder, key, owner_inputs, *, current_assembly=None):
    if builder is None:
        raise ImageBuildError('compiler extension requires explicit adopted verification context')
    from .portable_adoption import _verify_lineage_locked
    lineage=owner_inputs['compiler_lineage']
    cfg=builder.compiler_adoption
    if cfg is None or cfg['generation']!=lineage['adopted_generation']:
        raise ImageBuildError('compiler extension adopted scope differs')
    _verify_lineage_locked(builder,lineage['local_roots']+[key],adopted_generation=cfg['generation'],expected_approval_id=cfg['approval_id'],_current_assembly=current_assembly)
    return builder.provenance.store.bundle([key])


def finish_development(p, attempt, binding, manifest, *, builder=None):
    """No root archive or fabricated filesystem digest; bind actual inventory JSON."""
    directory=attempt/'assembly'
    value=from_inputs(manifest['inputs'])
    if value==FULL or _read(directory/'prepared.json')!=binding:
        raise ImageBuildError('development assembly binding differs')
    extension=manifest['inputs'].get('compiler_extension')
    graph=(_verify_extension_root(builder,binding['prepared'],manifest['inputs'],current_assembly=(binding['prepared'],binding['inputs'])) if extension is not None
           else p._verify([binding['prepared']],integrity_policy=value))['records']
    inputs=graph[binding['inputs']]['data']
    if inputs['options'].get('integrity_policy')!=value or binding['generation']!=manifest['generation']:
        raise ImageBuildError('development assembly policy differs')
    inventory_asset=p._bytes('development-rootfs-inventory.json',dict(schema=1,
        integrity=manifest['filesystem_integrity'],entries=manifest['outputs']))
    output=p._record('package-output',dict(package=ASSEMBLY_PACKAGE,attempt=binding['prepared'],
        artifacts=[inventory_asset]),['Development rootfs inventory; no complete archive or verified contents claim.'])
    result=_intent(p,directory/'finalizing.json','attempt-result',
        dict(attempt=binding['prepared'],outcome='succeeded',outputs=[output],jobs=[],
             traces=[dict(host_id=p.host_id,build_id=binding['build_id'])],
             summary='image-build published development inventory; full filesystem verification deferred'),clock='finished_at')
    record=p._record('development-generation',dict(
        generation_id=json.dumps([p.host_id,p.project_id,binding['generation']],separators=(',',':')),
        assembly_result=result,packages=inputs['dependencies'],integrity_policy=value,inventory=inventory_asset),
        ['No rootfs archive; filesystem contents not reverified in development.'])
    pointer=dict(binding,record=record,result=result,output=output)
    if extension is not None:
        _verify_extension_root(builder,record,manifest['inputs'])
    else:
        p._verify([record],integrity_policy=value)
    _same_pointer(directory/'generation.json',pointer)
    return pointer


def verify_development(p, selection, *, builder=None):
    value=from_inputs(selection.manifest['inputs'])
    pointer=selection.manifest.get('build_record')
    keys={'schema','host_id','project_id','generation','build_id','prepared','inputs','record','result','output'}
    if (not isinstance(pointer,dict) or set(pointer)!=keys or pointer['schema']!=1
            or pointer['host_id']!=p.host_id or pointer['project_id']!=p.project_id
            or pointer['generation']!=selection.generation):
        raise ImageBuildError('development generation pointer scope differs')
    extension=selection.manifest['inputs'].get('compiler_extension')
    if extension is not None:
        bundle=_verify_extension_root(builder,pointer['record'],selection.manifest['inputs'])
    else:
        bundle=p._verify([pointer['record']],integrity_policy=value)
        p.verify_scope(bundle)
    records=bundle['records']
    root=records[pointer['record']]
    result=records[pointer['result']]
    start=records[pointer['prepared']]
    inputs=records[pointer['inputs']]
    output=records[pointer['output']]
    if (root['kind']!='development-generation'
            or root['data']['generation_id']!=json.dumps([p.host_id,p.project_id,selection.generation],separators=(',',':'))
            or root['data']['integrity_policy']!=value or root['data']['assembly_result']!=pointer['result']
            or result['kind']!='attempt-result' or result['data']['attempt']!=pointer['prepared']
            or result['data']['outcome']!='succeeded' or result['data']['outputs']!=[pointer['output']]
            or start['kind']!='attempt-start' or start['data']['inputs']!=pointer['inputs']
            or inputs['kind']!='build-inputs' or inputs['data']['options'].get('owner_generation')!=selection.generation
            or inputs['data']['options'].get('integrity_policy')!=value
            or output['kind']!='package-output' or output['data']['package']!=ASSEMBLY_PACKAGE
            or output['data']['artifacts']!=[root['data']['inventory']]):
        raise ImageBuildError('development generation graph differs')
    owner=json.loads(start['data']['attempt_id'])
    if owner[3]!=ASSEMBLY_PACKAGE or pointer['build_id']!='attempt:'+owner[2]:
        raise ImageBuildError('development assembly owner differs')
    recipe=_read(p.root/'artifacts'/inputs['data']['recipe']['digest'][7:])
    packages=selection.manifest['packages']
    descriptive=set(extension.get('baseline_packages',())) if extension is not None else set()
    recorded=set(packages)-descriptive
    if (recipe['owner_inputs']!=selection.manifest['inputs'] or recipe['format']!='development-rootfs-inventory-v1'
            or set(recipe['package_order'])!=recorded or len(recipe['package_order'])!=len(recorded)):
        raise ImageBuildError('development generation recipe differs')
    bindings=[packages[name]['provenance'] for name in recipe['package_order']]
    if root['data']['packages']!=bindings or recipe['packages']!=bindings:
        raise ImageBuildError('development generation package bindings differ')
    if extension is not None and extension.get('schema')==2:
        from .compiler_extension import check_manifest
        lineage=selection.manifest['inputs']['compiler_lineage']
        if lineage.get('schema')!=2:
            raise ImageBuildError('baseline extension requires baseline lineage')
        chain_bundle=p.store.bundle(lineage['local_roots']+[pointer['record']])
        check_manifest(selection.manifest,inputs['data'],p.root/'artifacts',
                       set(lineage['local_roots']),chain_bundle['records'])
        for name in recipe['package_order']:
            p.verify_output(packages[name]['provenance'],name,packages[name],integrity_policy=value)
    elif extension is not None:
        from .compiler_extension import check_manifest
        from .portable_generation import _graph, _evidence
        from .portable_adoption import _receipt_chain
        lineage=selection.manifest['inputs']['compiler_lineage']
        chain=_receipt_chain(builder.state/'image-build/imports'/lineage['adopted_generation'])
        historical=set(chain[0]['approval']['subject']['record_ids'])
        _,canonical_root,canonical_inputs=_graph(selection.manifest,bundle,[p.host_id,p.project_id],_historical_ids=historical)
        _evidence(selection.manifest,bundle,canonical_root,canonical_inputs,p.root/'artifacts')
        check_manifest(selection.manifest,canonical_inputs,p.root/'artifacts',set(lineage['local_roots'])|{lineage['provenance_root']})
    else:
        for name in recipe['package_order']:
            p.verify_output(packages[name]['provenance'],name,packages[name],integrity_policy=value)
    inventory_asset=_read(p.root/'artifacts'/root['data']['inventory']['digest'][7:])
    expected=dict(schema=1,integrity=describe(value),entries=selection.manifest['outputs'])
    if (selection.manifest.get('filesystem_integrity')!=describe(value) or inventory_asset!=expected
            or not matches(selection.root,selection.manifest['outputs'],value,captured=True)):
        raise ImageBuildError('development generation metadata differs')
    return bundle


def _members(bundle):
    """Indexes describe reachability; installed membership is explicitly distinct."""
    root = bundle['records'][bundle['roots'][0]]['data']
    installed = {item['output'] for item in root['packages']}
    result = bundle['records'][root['assembly_result']]['data']
    assembly = set(result['outputs']) | {result['attempt']}
    installed_starts = {bundle['records'][key]['data']['attempt'] for key in installed}
    for key, record in bundle['records'].items():
        if record['kind'] not in ('package-output', 'attempt-start'):
            continue
        relation = ('assembly' if key in assembly else 'installed' if key in installed | installed_starts
                    else 'dependency-or-history')
        yield ('outputs' if record['kind']=='package-output' else 'attempts'), key, relation


def index(p, selection, bundle=None):
    """Replayable owner discovery pointers; canonical records remain authoritative."""
    bundle = verify(p, selection) if bundle is None else bundle
    pointer = selection.manifest['build_record']
    for kind, key, relation in _members(bundle):
        path = p.root/'generation-members'/kind/key[7:]/(pointer['record'][7:]+'.json')
        value = dict(schema=1, host_id=p.host_id, project_id=p.project_id,
                     generation=selection.generation, record=pointer['record'],
                     member=key, relation=relation)
        _same_pointer(path, value)


def generation_roots(p, *, output=None, attempt=None, limit=100):
    from zog.build_record.model import digest
    from .engine import read_selection
    if (output is None) == (attempt is None) or type(limit) is not int or not 1 <= limit <= 1000:
        raise ImageBuildError('select one output/attempt record and a limit from 1 to 1000')
    key = output if output is not None else attempt
    digest(key)
    kind = 'outputs' if output is not None else 'attempts'
    directory = p.root/'generation-members'/kind/key[7:]
    paths = []
    for path in directory.glob('*.json'):
        paths.append(path)
        if len(paths) > limit:
            raise ImageBuildError('generation membership limit exceeded')
    found = []
    for path in sorted(paths):
        value = _read(path)
        generation = value.get('generation')
        if not isinstance(generation, str) or len(generation)!=64 or any(c not in '0123456789abcdef' for c in generation):
            raise ImageBuildError('invalid generation membership locator')
        selection = read_selection(p.state/'image-build/generations'/generation,
                                   **({'integrity_policy':p.integrity_policy} if p.integrity_policy!=FULL else {}))
        bundle = verify(p, selection)
        actual = next((relation for k, member, relation in _members(bundle) if k==kind and member==key), None)
        expected = dict(schema=1, host_id=p.host_id, project_id=p.project_id,
                        generation=generation, record=selection.manifest['build_record']['record'],
                        member=key, relation=actual)
        if actual is None or value != expected or path.name != expected['record'][7:]+'.json':
            raise ImageBuildError('generation membership differs from canonical graph')
        found.append(value)
    return found
