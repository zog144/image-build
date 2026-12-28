"""Explicit portable generation commands. No controller grant or auto-activation."""
import json
import sys
from contextlib import nullcontext
from pathlib import Path

from .errors import ImageBuildError
from .portable_generation import export, inspect, _json, _read, MAX_ENVELOPE
from .portable_import import import_generation, recover_import, retire_import
from .portable_adoption import inspect_adoption, adopt, reapprove, inspect_compiler_lineage

OPERATIONS = {
    "generation-export", "generation-inspect", "generation-import",
    "generation-recover", "generation-retire", "generation-adoption-inspect",
    "generation-adopt", "generation-reapprove", "generation-select", "generation-lineage",
    "generation-retention", "generation-stage-filesystem-baseline",
}


def numeric_owner(value):
    import argparse
    try:
        uid, gid = value.split(":")
        if not uid.isdecimal() or not gid.isdecimal():
            raise ValueError()
        return [int(uid), int(gid)]
    except ValueError:
        raise argparse.ArgumentTypeError("explicit numeric UID:GID required") from None


def add_commands(sub):
    ex = sub.add_parser("generation-export", help="export metadata and one root stream")
    ex.add_argument("generation")
    ex.add_argument("metadata", type=Path)
    ex.add_argument("root_stream", help="new binary file or - for stdout")
    ex.add_argument("--source-owner", type=numeric_owner, required=True)
    ex.add_argument("--include-archives", action="store_true")
    ex.add_argument("--trusted-historical", action="store_true")
    for name in ("generation-inspect", "generation-import"):
        p = sub.add_parser(name)
        p.add_argument("metadata", type=Path)
        p.add_argument("--expected-transfer-id", required=True)
        p.add_argument("--trusted-historical", action="store_true")
        p.add_argument("--source-host", required=True)
        p.add_argument("--source-project", required=True)
        if name == "generation-import":
            p.add_argument("root_stream", help="binary file or - for stdin")
            p.add_argument("--destination-owner", type=numeric_owner, required=True)
        else:
            p.add_argument("--architecture", required=True)
    for name in ("generation-recover", "generation-retire"):
        p = sub.add_parser(name)
        p.add_argument("generation")
        p.add_argument("--expected-transfer-id", required=name=="generation-recover")
        p.add_argument("--destination-owner", type=numeric_owner, required=name=="generation-recover")
        if name == "generation-retire":
            p.add_argument("--published", action="store_true", help="retire physical published root, retaining generation metadata")
            p.add_argument("--apply", action="store_true", help="apply published-root retirement (default inventory)")
    p = sub.add_parser("generation-stage-filesystem-baseline",
                       help="move verified filesystem receive staging into inactive baseline custody")
    p.add_argument("staging", type=Path)
    p.add_argument("--expected-transfer-id", required=True)
    p.add_argument("--source-host", required=True)
    p.add_argument("--source-project", required=True)
    p.add_argument("--destination-owner", type=numeric_owner, required=True)
    p = sub.add_parser("generation-adoption-inspect")
    p.add_argument("generation")
    p.add_argument("--expected-transfer-id", required=True)
    p.add_argument("--destination-owner", type=numeric_owner, required=True)
    p.add_argument("--controller-peer", type=numeric_owner, required=True)
    p.add_argument("--installation-evidence", type=Path, required=True)
    for name in ("generation-adopt","generation-reapprove"):
        p = sub.add_parser(name)
        p.add_argument("generation")
        p.add_argument("--approval", type=Path, required=True)
        p.add_argument("--expected-approval-id", required=True)
    for name in ("generation-select", "generation-lineage"):
        p = sub.add_parser(name)
        p.add_argument("generation")
    p = sub.add_parser("generation-retention")
    p.add_argument("--keep", type=int, help="retain newest N physical roots plus protected roots")
    p.add_argument("--apply", action="store_true", help="apply explicit pruning (default inventory)")


def _report(value, *, output=None):
    print(json.dumps(value, sort_keys=True, indent=2), file=output or sys.stdout)


def _file(path):
    return _json(_read(path, MAX_ENVELOPE))


def dispatch(builder, args):
    op = args.operation
    if op == "generation-export":
        if args.root_stream == "-":
            stream = nullcontext(sys.stdout.buffer)
        else:
            path = Path(args.root_stream).absolute()
            if path.resolve() != path or path.is_relative_to(builder.state.resolve().parent):
                raise ImageBuildError("export stream must be a new file outside source Project")
            stream = path.open("xb")
        with stream as out:
            result = export(builder, args.generation, args.metadata, out,
                            source_owner=args.source_owner, include_archives=args.include_archives,
                            trusted_historical=args.trusted_historical)
            out.flush()
            if args.root_stream != "-":
                import os
                os.fsync(out.fileno())
        # Never interleave JSON with a binary stream.
        _report(result, output=sys.stderr if args.root_stream == "-" else sys.stdout)
        return
    if op == "generation-inspect":
        result = inspect(args.metadata, expected_id=args.expected_transfer_id,
                         expected_source=[args.source_host,args.source_project],
                         architecture=args.architecture, trusted_historical=args.trusted_historical)
        result.pop("original_manifest")
        _report(result)
        return
    if op == "generation-import":
        stream = nullcontext(sys.stdin.buffer) if args.root_stream == "-" else Path(args.root_stream).open("rb")
        with stream as source:
            result = import_generation(builder,args.metadata,source,
                        expected_id=args.expected_transfer_id,
                        expected_source=[args.source_host,args.source_project],
                        destination_owner=args.destination_owner, trusted_historical=args.trusted_historical)
    elif op == "generation-stage-filesystem-baseline":
        from .compiler_baseline import stage
        result = stage(builder,args.staging,expected_id=args.expected_transfer_id,
                       expected_source=[args.source_host,args.source_project],
                       destination_owner=args.destination_owner)
    elif op in ("generation-recover","generation-retire"):
        if op == "generation-retire" and args.published:
            if args.expected_transfer_id is not None or args.destination_owner is not None:
                raise ImageBuildError("published retirement is distinct from incomplete-import retirement")
            from .portable_retention import retire_generations
            result = retire_generations(builder,generation=args.generation,apply=args.apply)
        else:
            if args.expected_transfer_id is None or args.destination_owner is None or getattr(args,"apply",False):
                raise ImageBuildError("incomplete-import operation requires exact transfer and destination owner")
            fn = recover_import if op == "generation-recover" else retire_import
            result = fn(builder,args.generation,expected_id=args.expected_transfer_id,
                        destination_owner=args.destination_owner)
    elif op == "generation-adoption-inspect":
        result = inspect_adoption(builder,args.generation,
                    expected_transfer_id=args.expected_transfer_id,
                    destination_owner=args.destination_owner,controller_peer=args.controller_peer,
                    installation=_file(args.installation_evidence))
    elif op in ("generation-adopt","generation-reapprove"):
        fn = adopt if op == "generation-adopt" else reapprove
        result = fn(builder,args.generation,approval=_file(args.approval),
                       expected_approval_id=args.expected_approval_id)
    elif op == "generation-select":
        from .portable_generation import _hex
        with builder.locked():
            selected = builder._select(builder.state/"image-build/generations"/_hex(args.generation))
            lineage = builder._selection_lineage(selected)
            if lineage is None and builder.provenance and builder.provenance.generation_contract:
                from .generation_provenance import verify
                verify(builder.provenance,selected)
            result = dict(generation=selected.generation,root=str(selected.root),
                          compiler_lineage=lineage,
                          activated=False)
    elif op == "generation-lineage":
        result = inspect_compiler_lineage(builder,args.generation)
    elif op == "generation-retention":
        from .portable_retention import protected_generations, retire_generations
        if args.keep is not None:
            result = retire_generations(builder,keep=args.keep,apply=args.apply)
        else:
            if args.apply:
                raise ImageBuildError("generation-retention --apply requires --keep")
            with builder.locked():
                result = dict(protected_generations=sorted(protected_generations(builder.state)))
    else:
        raise ImageBuildError("unsupported portable generation operation")
    _report(result)
