"""Immutable first-Fonts source continuity across the identity-only revision.

The original producer is retained as historical evidence. The replacement
must retain the original command/dependency source blobs except for the explicit
Milestone A two-job make limit, and retain the historical October pin
outside the public tree; a distinct reviewed successor strengthens final-stage
output/notice manifests, while no longer
allowing a selected execution UID/GID. This test never invokes a compiler.
"""
import hashlib
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def git_blob(path, *, original_make_limit=False):
    payload = path.read_bytes()
    if original_make_limit:
        # Preserve the historical byte anchor. Only these exact substitutions
        # are permitted; the prepared-pipeline test also checks their presence.
        payload = (payload.replace(b'make -j2 check', b'make check')
                   .replace(b'make -j2 DESTDIR=', b'make DESTDIR=')
                   .replace(b'make -j2', b'make -j8'))
    return hashlib.sha1(b"blob " + str(len(payload)).encode() + b"\0" + payload).hexdigest()


def test_historical_october_pin_is_not_republished_in_public_producer():
    # Public export preflight has always forbidden this private historical
    # file. The exact original byte digest remains retained separately; it
    # must not be re-created or smuggled into the successor source tree.
    assert not (ROOT / "project/pins/2026-10-01/commit-pin.py").exists()
    policy = (ROOT / "tools/public_candidate_preflight.py").read_text()
    assert '"project/pins/2026-10-01/commit-pin.py"' in policy
    # Original SHA-256 d3104eeddbbbe63fe3279c58ce9807f3b5250632ecdca4826abc028bcf923b36
    # remains in the retained source/host-deploy review, not in this public tree.
    # The successor runtime cannot itself provide the protected pin path.
    # Native source binding must explicitly address this independent hold.



def test_fonts_executable_successor_keeps_commands_except_bounded_make_edges_and_plan():
    assert git_blob(ROOT / "project/bootstrap/graphics-fonts.py") == (
        "3c97eea9a93e20fa40bb69687f5e9613e8178e98"
    )
    selected = {
        "libpng": {
            "build.py": "24becdc4f6c9841156285c23cdc9b62c1f8f2166",
            "dependencies.py": "c6905845e9b2ff16a1a6709a682fd02986af42c7",
            "produce-manifest.py": "bfa273180a215012504284734bf33cf94e3318d6",
        },
        "freetype": {
            "build.py": "407f78f4520ac8725f668693e9dcc3206bc0dda8",  # retained successor includes explicit libtool --tag=CC
            "dependencies.py": "111f1d565099efc29b5b5a5ef6c944a91825eb6a",
            "produce-manifest.py": "1521731455385bb2839b58941f24d6b9beab4d62",
        },
        "fontconfig": {
            "build.py": "1fda6ea9e7eaf9aff196166ba9b94d0271d37691",
            "dependencies.py": "14984eb765eb26136b7a529f3d222658b0a0d1b7",
            "produce-manifest.py": "4aff4ab4487bbd3d812c161b32651159ded19f9e",
        },
    }
    for project, files in selected.items():
        for name, expected in files.items():
            assert git_blob(ROOT / "project/package" / project / "stages/final" / name,
                            original_make_limit=(name == "build.py")) == expected


def test_no_compiler_identity_selection_in_runtime_and_configuration():
    for path in (
        "src/zog/image_build/box_control_adapter.py",
        "src/zog/image_build/configuration.py",
    ):
        source = (ROOT / path).read_text()
        assert "execution_user_id" not in source
        assert "execution_group_id" not in source
        assert "os.setuid" not in source and "os.setgid" not in source
        assert "runuser " not in source and "sudo " not in source
