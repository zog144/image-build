"""Add-only compiler composition for an explicitly adopted local compiler.

The imported composed root is the retained predecessor. No extraction of
synthetic package outputs, no foreign retry, no inherited package rebuilding
as a publication side effect, no new transfer format.
"""
import hashlib
import json
from pathlib import Path

from .errors import ImageBuildError
from .integrity import DEVELOPMENT, metadata_rows
from .metadata import identity, order


def fail(message):
    raise ImageBuildError("compiler extension: " + message)


def binding(predecessor, added):
    """Freeze exact predecessor membership and ordered new runtime outputs."""
    inherited=predecessor["packages"]
    if (not isinstance(inherited,dict) or not inherited or not added
            or len(set(added))!=len(added)
            or set(added)&set(inherited)):
        fail("requires nonempty predecessor and disjoint new runtime membership")
    if any(not isinstance(row.get("provenance"),dict) for row in inherited.values()):
        fail("predecessor package provenance missing")
    return dict(schema=1, predecessor=predecessor["generation"],
                predecessor_manifest=identity(predecessor),
                inherited_packages=sorted(inherited), added_packages=list(added))


def selected_binding(builder, selection, packages, targets):
    if not builder.extend_compiler:
        return None
    if (builder.compiler_adoption is None or builder.integrity_policy!=DEVELOPMENT
            or builder.provenance is None
            or (selection.generation!=builder.compiler_adoption["generation"]
                and "compiler_lineage" not in selection.manifest["inputs"])):
        fail("requires adopted canonical development compiler")
    # This first useful compiler route is the existing x86_64 GCC C
    # toolchain. Metadata presence is only a preflight; actual package
    # compilation remains the execution proof.
    compiler_layout(selection.manifest)
    return binding(selection.manifest,order(packages,targets,runtime_only=True))


def compiler_layout(manifest):
    rows={row["path"]:row for row in manifest["outputs"]}
    required=("usr/bin/gcc","usr/bin/cc","usr/bin/as","usr/bin/ld","usr/include/stdio.h")
    missing=[name for name in required if rows.get(name,{}).get("kind") not in ("file","symlink")]
    leaves={Path(name).name for name,row in rows.items() if row["kind"] in ("file","symlink")}
    missing.extend(sorted({"cc1","collect2","libc.so.6","libc.so","libgcc.a","crt1.o","ld-linux-x86-64.so.2"}-leaves))
    if manifest["inputs"]["architecture"]!="x86_64" or missing:
        fail("selected predecessor lacks required GCC C compiler closure: "+", ".join(missing))


def memberships(predecessor, added_records, extension):
    added=extension["added_packages"]
    if extension!=binding(predecessor,added) or set(added_records)!=set(added):
        fail("frozen package composition differs")
    return {**predecessor["packages"], **added_records}


def check_inventory(predecessor, added_records, rows):
    """Exact additive metadata union. Only existing Info composition may merge.

    At construction the strict merger checks bytes/path ownership; development
    verification intentionally makes no new file-content hash claim.
    """
    expected={row["path"]:row for row in metadata_rows(predecessor["outputs"])}
    for package in added_records.values():
        for row in metadata_rows(package["outputs"]):
            path=row["path"]
            if path in expected:
                if path=="usr/share/info/dir" and row["kind"]==expected[path]["kind"]=="file":
                    expected[path]=dict(path=path,kind="file",mode=0o644)
                    continue
                if row["kind"]!="directory" or row!=expected[path]:
                    fail("inherited path ownership conflict: "+path)
            else:
                if path=="usr/share/info/dir" and row["kind"]=="file":
                    row=dict(row,mode=0o644)
                expected[path]=row
    actual=metadata_rows(rows)
    if len(actual)!=len(expected) or {row["path"]:row for row in actual}!=expected:
        fail("composed inventory is not exact predecessor plus new outputs")


def _asset(directory, ref):
    from .portable_generation import _read, _json, MAX_MANIFEST
    raw=_read(Path(directory)/ref["digest"][7:],MAX_MANIFEST)
    if "sha256:"+hashlib.sha256(raw).hexdigest()!=ref["digest"] or len(raw)!=ref["size"]:
        fail("canonical composition material differs")
    return _json(raw)


def assembly_parts(inputs, directory, allowed_roots, canonical_records=None):
    """Recognize inherited edges only at the explicit extension assembly.

    The predecessor manifest is a mandatory, content-bound material. Its
    canonical root must be the immediately selected lineage root. All new
    package edges remain subject to ordinary local-attempt verification.
    """
    if inputs.get("options",{}).get("compiler_extension") != "additive-v1":
        return None
    if inputs["purpose"]!="assembly" or inputs["package"]!="@rootfs-assembly":
        fail("extension flag outside assembly")
    recipe=_asset(directory,inputs["recipe"])
    owner=recipe["owner_inputs"]
    ext=owner["compiler_extension"]
    lineage=owner["compiler_lineage"]
    refs=[row for row in inputs["materials"] if row["name"]=="toolchain-manifest.json"]
    if len(refs)!=1:
        fail("exact predecessor manifest material required")
    predecessor=_asset(directory,refs[0])
    prior_key=(lineage["local_roots"][-1] if lineage["local_roots"] else lineage["provenance_root"])
    if (predecessor["build_record"]["record"]!=prior_key or prior_key not in allowed_roots
            or identity(predecessor["inputs"])!=predecessor["generation"]
            or owner["toolchain"]!=predecessor["generation"]
            or ext!=binding(predecessor,ext["added_packages"])
            or inputs["options"]["owner_generation"]!=identity(owner)):
        fail("predecessor is not the frozen lineage selection")
    inherited=[predecessor["packages"][name]["provenance"] for name in ext["inherited_packages"]]
    if canonical_records is not None:
        # Never allow a manifest to invent an inherited edge. The exact
        # independently admitted predecessor root must own every binding.
        prior=canonical_records[prior_key]
        pointer=predecessor["build_record"]
        data=prior["data"]
        if (prior["kind"] not in ("generation","development-generation")
                or json.loads(data["generation_id"])!=[pointer["host_id"],pointer["project_id"],predecessor["generation"]]
                or data["assembly_result"]!=pointer["result"]):
            fail("predecessor canonical root differs")
        old={canonical_records[row["output"]]["data"]["package"]:row for row in data["packages"]}
        if old!={name:predecessor["packages"][name]["provenance"] for name in ext["inherited_packages"]}:
            fail("predecessor canonical inherited package set differs")
    names=ext["inherited_packages"]+ext["added_packages"]
    if (recipe["package_order"]!=names or recipe["packages"]!=inputs["dependencies"]
            or inputs["dependencies"][:len(inherited)]!=inherited
            or len(inputs["dependencies"])!=len(names)):
        fail("inherited assembly package bindings differ")
    new=inputs["dependencies"][len(inherited):]
    old_edges={v for row in inherited for v in row.values() if v is not None}
    if old_edges & {v for row in new for v in row.values() if v is not None}:
        fail("new output aliases inherited provenance")
    return predecessor, inherited, new, old_edges


def local_records(records, roots, directory, allowed_roots, *, current_assembly=None):
    """Walk canonical local execution edges, not inherited assembly edges.

    Do not exempt a shared record merely because the historical graph also
    contains it. If a new package reaches it independently, it remains local.
    """
    from zog.build_record.model import references
    # Authority is attached to exact assembly record identities, not to
    # self-declared purpose/options on arbitrary dependency inputs.
    roots=list(roots)
    assemblies={}
    generation_parts={}

    def admit(start_key, input_key):
        start=records[start_key]
        inputs=records[input_key]
        if (start["kind"]!="attempt-start" or start["data"]["inputs"]!=input_key
                or inputs["kind"]!="build-inputs"
                or json.loads(start["data"]["attempt_id"])[-1]!="@rootfs-assembly"):
            fail("extension assembly start/input binding differs")
        part=assembly_parts(inputs["data"],directory,allowed_roots,records)
        if part is None:
            fail("extension assembly marker absent")
        assemblies[start_key]=input_key
        return part

    for key in roots:
        row=records[key]
        if row["kind"]!="development-generation":
            continue
        data=row["data"]
        result=records[data["assembly_result"]]
        start_key=result["data"]["attempt"]
        start=records[start_key]
        input_key=start["data"]["inputs"]
        inputs=records[input_key]["data"]
        if inputs.get("options",{}).get("compiler_extension")!="additive-v1":
            continue
        if (result["kind"]!="attempt-result" or result["data"]["outcome"]!="succeeded"
                or json.loads(data["generation_id"])[-1]!=inputs["options"]["owner_generation"]
                or data["packages"]!=inputs["dependencies"]):
            fail("generation inherited edges differ from assembly")
        generation_parts[key]=admit(start_key,input_key)[3]

    if current_assembly is not None:
        start_key,input_key=current_assembly
        if start_key not in roots:
            fail("current extension assembly is not an explicit root")
        admit(start_key,input_key)

    admitted_inputs=set(assemblies.values())
    visited={}
    pending=list(roots)
    while pending:
        key=pending.pop()
        if key in visited:
            continue
        row=records[key]
        visited[key]=row
        data=row["data"]
        omit=set()
        if row["kind"]=="build-inputs":
            if data.get("options",{}).get("compiler_extension")=="additive-v1":
                if key not in admitted_inputs:
                    fail("extension marker outside admitted assembly input")
                omit=assembly_parts(data,directory,allowed_roots,records)[3]
        elif row["kind"]=="attempt-start":
            inputs=records[data["inputs"]]["data"]
            if (inputs.get("options",{}).get("compiler_extension")=="additive-v1"
                    and assemblies.get(key)!=data["inputs"]):
                fail("extension marker outside admitted assembly start")
        elif row["kind"]=="development-generation":
            omit=generation_parts.get(key,set())
        pending.extend(target for target,_ in references(row) if target not in omit)
    return visited


def check_manifest(manifest, inputs, directory, allowed_roots):
    parts=assembly_parts(inputs,directory,allowed_roots)
    if parts is None:
        fail("extension assembly marker absent")
    predecessor,inherited,new,_=parts
    ext=manifest["inputs"]["compiler_extension"]
    added={name:manifest["packages"][name] for name in ext["added_packages"]}
    if manifest["packages"]!=memberships(predecessor,added,ext):
        fail("published inherited membership differs")
    if [added[n]["provenance"] for n in ext["added_packages"]]!=new:
        fail("new package binding differs")
    check_inventory(predecessor,added,manifest["outputs"])
    return predecessor,new
