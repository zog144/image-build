"""Filesystem-only transfer into unpublished custody; never compiler adoption."""
import argparse
import fcntl
import os
import tempfile
from pathlib import Path

from .engine import read_selection
from .filesystem import discard_staging, require_staging_path, sync_directory, write_json
from .integrity import DEVELOPMENT
from .metadata import identity
from .portable_generation import (_directory, _read, _json, _write, _hash, _hex,
                                  _fail, MAX_MANIFEST, MAX_ENVELOPE)
from .portable_root import write_root, receive_root, validate_descriptor

KIND = "image-build-filesystem-only-v1"


def fresh(path):
    path = Path(path).absolute()
    _directory(path.parent)
    if path.exists() or path.is_symlink():
        _fail("new transfer directory required")
    return path


def export(state, generation, destination, stream, *, source_owner):
    state = _directory(state)
    destination = fresh(destination)
    if destination.is_relative_to(state.parent):
        _fail("export must be outside source Project")
    with (state / "image-build.lock").open("a+") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        selected = _directory(state / "image-build/generations" / _hex(generation))
        _directory(selected / "root")
        raw = _read(selected / "manifest.json", MAX_MANIFEST)
        selection = read_selection(selected, integrity_policy=DEVELOPMENT)
        if selection.manifest != _json(raw):
            _fail("source manifest changed")
        pending = Path(tempfile.mkdtemp(prefix=".filesystem-export-", dir=destination.parent))
        try:
            root = write_root(selection.root, stream, selection.manifest["outputs"],
                              source_owner=source_owner)
            if _read(selected / "manifest.json", MAX_MANIFEST) != raw:
                _fail("source manifest changed")
            body = dict(schema=1, kind=KIND, generation=generation,
                        manifest_sha256=_hash(raw), root=root)
            transfer = dict(body, transfer_id=identity(body))
            if hasattr(stream, "fileno"):
                stream.flush()
                try:
                    fd = stream.fileno()
                except OSError:
                    fd = None
                if fd is not None:
                    os.fsync(fd)
            _write(pending / "manifest.json", raw)
            write_json(pending / "transfer.json", transfer)
            sync_directory(pending)
            fresh(destination)
            os.rename(pending, destination)
            sync_directory(destination.parent)
            return transfer
        finally:
            if pending.exists():
                discard_staging(pending)


def receive(metadata, destination, stream, *, expected_id, destination_owner):
    metadata = _directory(metadata)
    destination = fresh(destination)
    require_staging_path(destination)
    if destination.is_relative_to(metadata) or metadata.is_relative_to(destination):
        _fail("separate staging directory required")
    if set(p.name for p in metadata.iterdir()) != {"manifest.json", "transfer.json"}:
        _fail("unexpected transfer metadata")
    transfer = _json(_read(metadata / "transfer.json", MAX_ENVELOPE))
    if (set(transfer) != {"schema","kind","generation","manifest_sha256","root","transfer_id"}
            or transfer["schema"] != 1 or transfer["kind"] != KIND
            or transfer["transfer_id"] != _hex(expected_id)
            or identity({k:v for k,v in transfer.items() if k != "transfer_id"}) != expected_id):
        _fail("unauthorized filesystem transfer")
    raw = _read(metadata / "manifest.json", MAX_MANIFEST)
    manifest = _json(raw)
    if (_hash(raw) != transfer["manifest_sha256"]
            or manifest["generation"] != _hex(transfer["generation"])
            or identity(manifest["inputs"]) != transfer["generation"]):
        _fail("original manifest differs")
    descriptor = transfer["root"]
    validate_descriptor(manifest["outputs"], descriptor, expected_id=identity(descriptor))
    pending = Path(tempfile.mkdtemp(prefix=".filesystem-receive-", dir=destination.parent))
    try:
        receive_root(stream, pending / "root", manifest["outputs"], descriptor,
                     expected_id=identity(descriptor), destination_owner=destination_owner)
        _write(pending / "manifest.json", raw)
        write_json(pending / "transfer.json", transfer)
        sync_directory(pending)
        fresh(destination)
        os.rename(pending, destination)
        sync_directory(destination.parent)
        return transfer
    finally:
        if pending.exists():
            discard_staging(pending)


def main():
    import json
    from .portable_cli import numeric_owner
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="operation", required=True)
    e = sub.add_parser("export")
    e.add_argument("state", type=Path)
    e.add_argument("generation")
    e.add_argument("metadata", type=Path)
    e.add_argument("stream", type=Path)
    e.add_argument("--source-owner", type=numeric_owner, required=True)
    r = sub.add_parser("receive")
    r.add_argument("metadata", type=Path)
    r.add_argument("destination", type=Path)
    r.add_argument("stream", type=Path)
    r.add_argument("--expected-id", required=True)
    r.add_argument("--destination-owner", type=numeric_owner, required=True)
    a = p.parse_args()
    if a.operation == "export":
        path = fresh(a.stream)
        if path.is_relative_to(a.state.resolve().parent) or path.is_relative_to(a.metadata.absolute()):
            _fail("stream must be outside source Project and metadata")
        with path.open("xb") as stream:
            result = export(a.state,a.generation,a.metadata,stream,source_owner=a.source_owner)
            stream.flush()
            os.fsync(stream.fileno())
    else:
        with a.stream.open("rb") as stream:
            result = receive(a.metadata,a.destination,stream,expected_id=a.expected_id,
                             destination_owner=a.destination_owner)
    print(json.dumps(result,sort_keys=True,indent=2))


if __name__ == "__main__":
    main()
