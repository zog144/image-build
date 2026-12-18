"""Streaming root payload primitive for portable compiler generations.

Not a public importer: callers must hold the source publication lock, supply a
private unpublished destination, and separately validate canonical provenance.
Ownership is explicitly single-Project-owner mapped, never Host-install state.
"""
import hashlib
import os
import re
import stat
import tarfile
from pathlib import Path, PurePosixPath
from decimal import Decimal, InvalidOperation

from .errors import ImageBuildError
from .filesystem import inventory, sync_directory
from .host_export import safe_payload_name, _secret_path
from .metadata import identity

CHUNK = 1024 * 1024
FORMAT = "compiler-root-pax-v1"


def _fail(message):
    raise ImageBuildError(message)


def _owner(value):
    if (not isinstance(value, (list, tuple)) or len(value) != 2
            or any(type(x) is not int or x < 0 for x in value)):
        _fail("explicit numeric Project owner required")
    return tuple(value)


def _link(name, target):
    if not isinstance(target, str) or not target or "\x00" in target:
        _fail("invalid symlink target")
    # Absolute links have rootfs semantics; never resolve them on the Host.
    depth = 0 if target.startswith("/") else len(PurePosixPath(name).parts)-1
    for component in target.split("/"):
        if component == "..":
            depth -= 1
            if depth < 0:
                _fail("symlink escapes compiler root: " + name)
        elif component not in ("", "."):
            depth += 1


def _rows(rows):
    if not isinstance(rows, list):
        _fail("invalid root inventory")
    seen = {}
    for row in rows:
        if not isinstance(row, dict):
            _fail("invalid root inventory entry")
        name = safe_payload_name(row.get("path"))
        kind = row.get("kind")
        mode = row.get("mode")
        if (name in seen or type(mode) is not int or mode < 0 or mode & ~0o1777
                or kind not in ("directory", "file", "symlink")):
            _fail("invalid or duplicate root inventory entry: " + name)
        keys = {"path", "kind", "mode"}
        if kind == "symlink":
            keys.add("target")
            _link(name, row.get("target"))
            if mode != 0o777:
                _fail("unsupported symlink mode")
        if kind == "file" and "sha256" in row:
            keys.add("sha256")
            if not isinstance(row["sha256"], str) or not re.fullmatch("[0-9a-f]{64}", row["sha256"]):
                _fail("invalid root file digest")
        if set(row) != keys:
            _fail("unexpected root inventory metadata")
        parent = str(PurePosixPath(name).parent)
        if parent != "." and seen.get(parent) != "directory":
            _fail("missing or non-directory root parent: " + name)
        if kind != "directory" and (_secret_path(name) or name in {"root", "home", "run", "tmp", "dev", "proc", "sys", "STATE", "APPLICATIONS"} or name.startswith(
                ("run/", "tmp/", "dev/", "proc/", "sys/", "STATE/", "APPLICATIONS/",
                 "var/lib/zog/", "var/lib/root-control/", "var/lib/box-control/"))):
            _fail("live state forbidden in compiler root: " + name)
        seen[name] = kind
    if [r["path"] for r in rows] != sorted(seen, key=PurePosixPath):
        _fail("noncanonical root inventory order")
    return [{k: v for k, v in row.items() if k != "sha256"} for row in rows]


def _stamp(info):
    return (info.st_dev, info.st_ino, info.st_mode, info.st_uid, info.st_gid,
            info.st_size, info.st_mtime_ns, info.st_ctime_ns, info.st_nlink)


def _entry(path, owner, *, destination=False):
    info = path.lstat()
    if (info.st_uid, info.st_gid) != owner:
        _fail("mixed physical ownership is unsupported: " + str(path))
    attributes = set(os.listxattr(path, follow_symlinks=False))
    # Only locally assigned SELinux labels on newly created receiver objects.
    # The archive header allowlist never permits transferred xattrs.
    if destination:
        attributes.discard("security.selinux")
    if attributes:
        _fail("extended attributes are unsupported: " + str(path))
    if stat.S_ISREG(info.st_mode) and info.st_nlink != 1:
        _fail("hard links are unsupported: " + str(path))
    if stat.S_IMODE(info.st_mode) & ~0o1777:
        _fail("set-id permissions are unsupported")
    return info


class _Stream:
    def __init__(self, stream, limit=None):
        self.stream = stream
        self.hash = hashlib.sha256()
        self.count = 0
        self.limit = limit

    def _record(self, data):
        self.count += len(data)
        if self.limit is not None and self.count > self.limit:
            _fail("root archive exceeds authorized length")
        self.hash.update(data)

    def write(self, data):
        n = self.stream.write(data)
        if n != len(data):
            _fail("short root archive write")
        self._record(data)
        return n

    def read(self, size):
        # Never permit an unbounded read, even from a malformed archive.
        if size < 0:
            _fail("unbounded root archive read")
        if self.limit is not None:
            size = min(size, self.limit-self.count+1)
        data = self.stream.read(size)
        self._record(data)
        return data


def _mtime(info):
    return str(Decimal(info.st_mtime_ns) / Decimal(1000000000))


def _ns(member):
    try:
        value = Decimal(member.pax_headers["mtime"]) * 1000000000
        if not value.is_finite() or value != value.to_integral_value() or abs(value) >= 2**63:
            _fail("invalid root member mtime")
        return int(value)
    except (KeyError, InvalidOperation, ValueError) as error:
        raise ImageBuildError("invalid root member mtime") from error


def _check_hash(stream, row):
    if "sha256" in row and stream.hash.hexdigest() != row["sha256"]:
        _fail("root file differs from captured generation digest: " + row["path"])


def write_root(root, stream, rows, *, source_owner):
    """Write one TAR stream; return a descriptor to authorize independently."""
    return _write_root(root, stream, rows, source_owner=source_owner, destination=False)


def verify_received_root(root, rows, descriptor, *, destination_owner):
    """One-time readback of the existing PR54/55 stream identity, without a TAR file."""
    class Sink:
        def write(self, data):
            return len(data)
    validate_descriptor(rows, descriptor, expected_id=identity(descriptor))
    observed = _write_root(root, Sink(), rows, source_owner=destination_owner, destination=True)
    observed["source_owner"] = descriptor["source_owner"]
    if observed != descriptor:
        _fail("received root content differs from authorized transfer")


def _write_root(root, stream, rows, *, source_owner, destination):
    owner = _owner(source_owner)
    root = Path(root)
    metadata = _rows(rows)
    if inventory(root, content_hashes=False) != metadata:
        _fail("source root differs from generation inventory")
    info = _entry(root, owner, destination=destination)
    root_stamp = _stamp(info)
    stamps = {}
    output = _Stream(stream)
    with tarfile.open(fileobj=output, mode="w|", format=tarfile.PAX_FORMAT) as archive:
        for row in rows:
            path = root / row["path"]
            st = _entry(path, owner, destination=destination)
            stamps[row["path"]] = _stamp(st)
            member = tarfile.TarInfo(row["path"])
            member.mode = row["mode"]
            member.uid = member.gid = 0
            member.pax_headers = {"mtime": _mtime(st)}
            if row["kind"] == "directory":
                member.type = tarfile.DIRTYPE
                archive.addfile(member)
            elif row["kind"] == "symlink":
                member.type = tarfile.SYMTYPE
                member.linkname = row["target"]
                archive.addfile(member)
            else:
                member.size = st.st_size
                fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
                with os.fdopen(fd, "rb") as source:
                    if _stamp(os.fstat(source.fileno())) != stamps[row["path"]]:
                        _fail("source changed before streaming")
                    hashed = _Stream(source)
                    archive.addfile(member, hashed)
                    _check_hash(hashed, row)
                    if _stamp(os.fstat(source.fileno())) != stamps[row["path"]]:
                        _fail("source changed during streaming")
    if (inventory(root, content_hashes=False) != metadata or _stamp(_entry(root, owner, destination=destination)) != root_stamp
            or any(_stamp(_entry(root / name, owner, destination=destination)) != value for name, value in stamps.items())):
        _fail("source root changed during transfer")
    descriptor = dict(format=FORMAT, bytes=output.count, sha256=output.hash.hexdigest(),
                      inventory=identity(rows), source_owner=list(owner),
                      root_mode=stat.S_IMODE(info.st_mode), root_mtime_ns=info.st_mtime_ns)
    return descriptor


def validate_descriptor(rows, descriptor, *, expected_id):
    """Validate the complete root transfer description without reading payload."""
    _rows(rows)
    if (not isinstance(descriptor, dict) or set(descriptor) !=
            {"format", "bytes", "sha256", "inventory", "source_owner", "root_mode", "root_mtime_ns"}
            or identity(descriptor) != expected_id or descriptor["format"] != FORMAT
            or descriptor["inventory"] != identity(rows)
            or type(descriptor["bytes"]) is not int or descriptor["bytes"] <= 0
            or not isinstance(descriptor["sha256"], str) or not re.fullmatch("[0-9a-f]{64}", descriptor["sha256"])
            or type(descriptor["root_mode"]) is not int or not 0 <= descriptor["root_mode"] <= 0o1777
            or type(descriptor["root_mtime_ns"]) is not int or abs(descriptor["root_mtime_ns"]) >= 2**63):
        _fail("invalid or unauthorized root transfer descriptor")
    _owner(descriptor["source_owner"])
    return descriptor


def receive_root(stream, destination, rows, descriptor, *, expected_id, destination_owner):
    """Verify while extracting into a NEW private staging root; never publish.

    On failure the caller must retire the partial root using staging recovery.
    The descriptor identity must come from an independently trusted channel.
    """
    owner = _owner(destination_owner)
    metadata = _rows(rows)
    validate_descriptor(rows, descriptor, expected_id=expected_id)
    if owner != (os.geteuid(), os.getegid()):
        _fail("destination execution identity differs from selected Project owner")
    destination = Path(destination)
    destination.mkdir(mode=0o700)
    destination.chmod(0o700)
    _entry(destination, owner, destination=True)
    incoming = _Stream(stream, descriptor["bytes"])
    directories = []
    try:
        with tarfile.open(fileobj=incoming, mode="r|") as archive:
            # next(), not extractall(): only expected leaves in canonical order.
            for row in rows:
                member = archive.next()
                if member is None:
                    _fail("missing root archive member")
                name = safe_payload_name(member.name)
                if (name != row["path"] or member.mode != row["mode"]
                        or member.uid != 0 or member.gid != 0
                        or set(member.pax_headers) - {"path", "linkpath", "mtime", "size"}
                        or member.sparse is not None):
                    _fail("unexpected root archive member: " + name)
                ns = _ns(member)
                path = destination / name
                if row["kind"] == "directory" and member.type == tarfile.DIRTYPE and member.size == 0:
                    path.mkdir(mode=0o700)
                    path.chmod(0o700)
                    directories.append((path, row["mode"], ns))
                elif row["kind"] == "symlink" and member.type == tarfile.SYMTYPE and member.size == 0:
                    if member.linkname != row["target"]:
                        _fail("root symlink target differs")
                    path.symlink_to(row["target"])
                    os.utime(path, ns=(ns, ns), follow_symlinks=False)
                elif row["kind"] == "file" and member.type == tarfile.REGTYPE:
                    if member.size < 0 or member.size > descriptor["bytes"]:
                        _fail("invalid root file size")
                    with archive.extractfile(member) as source, path.open("xb") as target:
                        hashed = _Stream(source)
                        remaining = member.size
                        while remaining:
                            data = hashed.read(min(CHUNK, remaining))
                            if not data:
                                _fail("truncated root file")
                            target.write(data)
                            remaining -= len(data)
                        _check_hash(hashed, row)
                        target.flush()
                        os.fchmod(target.fileno(), row["mode"])
                        os.utime(target.fileno(), ns=(ns, ns))
                        os.fsync(target.fileno())
                else:
                    _fail("unsupported or mismatched root archive member type")
                _entry(path, owner, destination=True)
            if archive.next() is not None:
                _fail("unexpected extra root archive member")
        while incoming.read(CHUNK):
            pass
    except (tarfile.TarError, EOFError) as error:
        raise ImageBuildError("invalid root archive") from error
    if incoming.count != descriptor["bytes"] or incoming.hash.hexdigest() != descriptor["sha256"]:
        _fail("root archive digest or length differs")
    for path, mode, ns in reversed(directories):
        path.chmod(mode)
        os.utime(path, ns=(ns, ns))
        sync_directory(path)
    destination.chmod(descriptor["root_mode"])
    ns = descriptor["root_mtime_ns"]
    os.utime(destination, ns=(ns, ns))
    sync_directory(destination)
    if inventory(destination, content_hashes=False) != metadata:
        _fail("received root inventory differs")
    return descriptor
