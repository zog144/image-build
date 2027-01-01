"""Post-Mesa source-only regressions; never substitute this fixture for a native manifest."""
import json
import tempfile
import unittest
from pathlib import Path

from zog.image_build.errors import ImageBuildError
from zog.image_build.metadata import identity, load_packages
from zog.image_build.filesystem import inventory
from zog.image_build.pins import validate
from graphical_pin_fixture import PIN, PIN_SHA256, require_pin
from test_mesa_selection import PREP, PROJECT, EXPECTED, imported_base_fixture

ORDER = """bdftopcf-final libfontenc-final mkfontscale-final basic-font-final
libXfont2-final libjpeg-turbo-final libxkbfile-final pixman-final terminus-final
xkbcomp-final xkeyboard-config-final turbovnc-final mesa-demos-final""".split()


def fixture(directory):
    manifest, _, data = imported_base_fixture(directory)
    data["packages"].update({n: {} for n in EXPECTED})
    rows = {r["path"]: r for r in data["outputs"]}
    for n in EXPECTED:
        for path in PREP["INHERITED_PATHS"].get(n, ()):
            rows[path] = {"path": path, "kind": "file"}
    rows["usr/share/pkgconfig/kbproto.pc"] = {
        "path": "usr/share/pkgconfig/kbproto.pc", "kind": "file"}
    data["outputs"] = list(rows.values())
    data["inputs"]["fixture"] = "post-Mesa, not native"
    data["inputs"]["inherited"] = sorted(data["packages"])
    data["generation"] = identity(data["inputs"])
    manifest.write_text(json.dumps(data))
    return manifest, data


class XvncOnly(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        require_pin()

    def test_selection_and_staged_runtime_contract(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            manifest, data = fixture(root)
            dest = root / "recipes"
            report = PREP["prepare"](PROJECT, manifest, data["generation"], PIN,
                                     PIN_SHA256, dest, ["xvnc"], 2, 2)
            self.assertEqual(report["targets"], ORDER)
            self.assertEqual(report["jobs"], 2)
            self.assertEqual(report["successor_package_count"], len(data["packages"]) + len(ORDER))
            self.assertEqual(report["inherited_dependency_suppliers"]["openssl-final"], "accepted-python-base")
            self.assertEqual(report["inherited_dependency_suppliers"]["perl-native-environment"], "accepted-python-base")
            self.assertEqual(report["inherited_dependency_suppliers"]["llvm-final"], "llvm-final")
            self.assertEqual(report["inherited_dependency_suppliers"]["mesa-final"], "mesa-final")
            self.assertIn("llvm-final", report["inherited_dependencies"])
            packages = load_packages(dest)
            validate(dest, packages)
            self.assertEqual(set(packages), set(ORDER))
            self.assertEqual(report["inventory_identity"], identity(inventory(dest)))
            script = packages["turbovnc-final"].steps["install"][0][-1]
            for term in ("--list", "swrast_dri.so", "libLLVM", "RTLD_NOW",
                         "libEGL.so.1", "dri_gbm.so", "fonts.dir", "fonts.alias",
                         "xkbcomp -I/usr/share/xkeyboard-config-2", "no-remote-resize"):
                self.assertIn(term, script)
            self.assertNotIn("rfbport -1", script)
            self.assertNotIn("vncviewer-final", packages)
            self.assertNotIn("libXrender-final", packages)
            self.assertEqual(sum(len(p.sources) for p in packages.values()), len(ORDER))

    def test_inherited_driver_and_llvm_refusals(self):
        for path in ("usr/lib/dri/swrast_dri.so", "usr/lib/dri/libdril_dri.so",
                     "usr/lib/libLLVM.so", "usr/lib/libEGL.so.1",
                     "usr/lib/gbm/dri_gbm.so"):
            with self.subTest(path=path), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                manifest, data = fixture(root)
                data["outputs"] = [r for r in data["outputs"] if r["path"] != path]
                manifest.write_text(json.dumps(data))
                with self.assertRaisesRegex(ImageBuildError, "inherited output"):
                    PREP["prepare"](PROJECT, manifest, data["generation"], PIN,
                                    PIN_SHA256, root/"recipes", ["xvnc"], 2, 2)
                self.assertFalse((root/"recipes").exists())

    def test_inherited_openssl_and_perl_ownership(self):
        for path in ("usr/lib/libssl.so", "usr/bin/perl"):
            with self.subTest(path=path), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                manifest, data = fixture(root)
                pkg = data["packages"]["accepted-python-base"]
                pkg["outputs"] = [r for r in pkg["outputs"] if r["path"] != path]
                manifest.write_text(json.dumps(data))
                with self.assertRaisesRegex(ImageBuildError, "inherited base output"):
                    PREP["prepare"](PROJECT, manifest, data["generation"], PIN,
                                    PIN_SHA256, root/"recipes", ["xvnc"], 2, 2)
