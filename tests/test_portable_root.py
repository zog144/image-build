import hashlib
import io
import os
import tarfile

import pytest

from zog.image_build.errors import ImageBuildError
from zog.image_build.filesystem import inventory
from zog.image_build.metadata import identity
from zog.image_build.portable_root import receive_root, write_root

OWNER = (os.geteuid(), os.getegid())


def make_root(tmp_path, full):
    root = tmp_path / "source"
    root.mkdir()
    (root / "usr").mkdir()
    (root / "usr" / "bin").mkdir()
    path = root / "usr" / "bin" / "compiler"
    path.write_bytes(b"compiler payload" * 10000)
    path.chmod(0o755)
    os.utime(path, ns=(1234567890000000000, 1234567890123456789))
    (root / "usr" / "bin" / "cc").symlink_to("compiler")
    (root / "bin").symlink_to("/usr/bin")
    return root, inventory(root, content_hashes=full)


def transfer(root, rows):
    stream = io.BytesIO()
    descriptor = write_root(root, stream, rows, source_owner=OWNER)
    return stream.getvalue(), descriptor


def receive(tmp_path, data, rows, descriptor, **kwargs):
    return receive_root(io.BytesIO(data), tmp_path / "destination", rows, descriptor,
                        expected_id=kwargs.get("expected_id", identity(descriptor)),
                        destination_owner=OWNER)


@pytest.mark.parametrize("full", [True, False])
def test_roundtrip(tmp_path, full):
    root, rows = make_root(tmp_path, full)
    data, descriptor = transfer(root, rows)
    assert descriptor["bytes"] == len(data)
    assert descriptor["sha256"] == hashlib.sha256(data).hexdigest()
    receive(tmp_path, data, rows, descriptor)
    dest = tmp_path / "destination"
    assert inventory(dest, content_hashes=full) == rows
    assert (dest / "usr/bin/compiler").read_bytes() == (root / "usr/bin/compiler").read_bytes()
    assert (dest / "usr/bin/compiler").stat().st_mtime_ns == (root / "usr/bin/compiler").stat().st_mtime_ns
    assert os.readlink(dest / "bin") == "/usr/bin"
    with pytest.raises(FileExistsError):
        receive(tmp_path, data, rows, descriptor)


def test_trusted_identity_required(tmp_path):
    root, rows = make_root(tmp_path, False)
    data, descriptor = transfer(root, rows)
    with pytest.raises(ImageBuildError):
        receive(tmp_path, data, rows, descriptor, expected_id="0" * 64)
    assert not (tmp_path / "destination").exists()


@pytest.mark.parametrize("change", ["truncate", "append", "payload"])
def test_changed_stream(tmp_path, change):
    root, rows = make_root(tmp_path, False)
    data, descriptor = transfer(root, rows)
    if change == "truncate":
        data = data[:len(data)//2]
    elif change == "append":
        data += b"unexpected"
    else:
        data = data.replace(b"compiler payload", b"tampered payload", 1)
    with pytest.raises(ImageBuildError):
        receive(tmp_path, data, rows, descriptor)


@pytest.mark.parametrize("name", ["../escape", "/escape", "bin/child", "etc/shadow"])
def test_unsafe_member_even_with_authorized_stream_digest(tmp_path, name):
    root, rows = make_root(tmp_path, False)
    _, descriptor = transfer(root, rows)
    stream = io.BytesIO()
    with tarfile.open(fileobj=stream, mode="w", format=tarfile.PAX_FORMAT) as archive:
        member = tarfile.TarInfo(name)
        member.pax_headers = {"mtime": "0"}
        archive.addfile(member)
    data = stream.getvalue()
    descriptor.update(bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
    with pytest.raises(ImageBuildError):
        receive(tmp_path, data, rows, descriptor)
    assert not (tmp_path / "escape").exists()


def test_full_digest_not_silently_downgraded(tmp_path):
    root, rows = make_root(tmp_path, True)
    (root / "usr/bin/compiler").write_bytes(b"changed")
    with pytest.raises(ImageBuildError):
        transfer(root, rows)


@pytest.mark.parametrize("kind", ["hardlink", "escaping-symlink", "credential"])
def test_unsupported_source(tmp_path, kind):
    root, _ = make_root(tmp_path, False)
    if kind == "hardlink":
        os.link(root / "usr/bin/compiler", root / "copy")
    elif kind == "escaping-symlink":
        (root / "bad").symlink_to("../outside")
    else:
        (root / "etc").mkdir()
        (root / "etc/shadow").write_text("not transferable")
    with pytest.raises(ImageBuildError):
        transfer(root, inventory(root, content_hashes=False))


@pytest.mark.parametrize("extra", [None, "user.unsupported", "security.capability"])
def test_destination_assigned_selinux(tmp_path, monkeypatch, extra):
    root, rows = make_root(tmp_path, True)
    data, descriptor = transfer(root, rows)
    dest = tmp_path / "destination"
    real = os.listxattr
    checked = []
    def labels(path, *, follow_symlinks=True):
        attrs = real(path, follow_symlinks=follow_symlinks)
        if path == dest or dest in path.parents:
            assert not follow_symlinks
            checked.append(path)
            return attrs + ["security.selinux"] + ([extra] if extra else [])
        return attrs
    monkeypatch.setattr(os, "listxattr", labels)
    def forbidden(*args, **kwargs):
        pytest.fail("receiver must never change destination security labels")
    monkeypatch.setattr(os, "setxattr", forbidden)
    monkeypatch.setattr(os, "removexattr", forbidden)
    if extra:
        with pytest.raises(ImageBuildError, match="extended attributes"):
            receive(tmp_path, data, rows, descriptor)
    else:
        receive(tmp_path, data, rows, descriptor)
        assert set(checked) == {dest, *(dest / row["path"] for row in rows)}
        assert inventory(dest) == rows


@pytest.mark.parametrize("attribute", ["security.selinux", "user.unsupported", "security.capability"])
def test_source_attributes_still_refused(tmp_path, monkeypatch, attribute):
    root, rows = make_root(tmp_path, False)
    monkeypatch.setattr(os, "listxattr", lambda *a, **k: [attribute])
    with pytest.raises(ImageBuildError, match="extended attributes"):
        transfer(root, rows)


@pytest.mark.parametrize("attribute", ["SCHILY.xattr.security.selinux", "SCHILY.xattr.security.capability", "SCHILY.xattr.user.unsupported"])
def test_transferred_attributes_still_refused(tmp_path, attribute):
    root, rows = make_root(tmp_path, False)
    data, descriptor = transfer(root, rows)
    output = io.BytesIO()
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:") as original:
        with tarfile.open(fileobj=output, mode="w", format=tarfile.PAX_FORMAT) as archive:
            for member in original:
                member.pax_headers[attribute] = "untrusted"
                archive.addfile(member, original.extractfile(member) if member.isfile() else None)
    data = output.getvalue()
    descriptor.update(bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
    with pytest.raises(ImageBuildError, match="unexpected root archive member"):
        receive(tmp_path, data, rows, descriptor)
