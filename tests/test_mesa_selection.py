"""Mesa-only closure against real recipe loader; no native generation fabricated."""
from pathlib import Path
import ast
import json
import runpy
import subprocess
import tempfile
import unittest

from zog.image_build.errors import ImageBuildError
from zog.image_build.filesystem import digest, inventory
from zog.image_build.metadata import identity, load_packages, order
from zog.image_build.pins import validate

PROJECT = Path(__file__).resolve().parents[1] / "project"
PREP = runpy.run_path(str(PROJECT / "bootstrap/prepare-graphical-recipes.py"))
PIN = PROJECT / "bootstrap/graphics-reconciliation-source-pin.py"
CATALOGUE = PROJECT / "package"
# Fixture covers the direct inherited dependencies, the three Fonts, all nine
# XCB packages and compiler tools. It is not the native 66-package manifest.
INHERITED = """check-final libevdev-final python-libevdev-final xorgproto-final
libXau-final libXdmcp-final xcb-proto-final libxcb-final xcb-util-final
libpng-final freetype-final fontconfig-final zlib-native-environment
python-final python-setuptools-final python-wheel-final python-installer-final
python-packaging-final python-markupsafe-final expat-final
cmake-final ninja-final meson-final pkgconf-final bison-native-environment
flex-final gcc-final m4-native-verification""".split()
EXPECTED = """xtrans-final libX11-final libXext-final libXfixes-final
libXxf86vm-final libdrm-final libxshmfence-final llvm-final mako-final
pyyaml-final mesa-final""".split()


def fixture(directory, inherited, omit=None):
    paths = {p for n, ps in PREP["INHERITED_PATHS"].items()
             if n in inherited for p in ps}
    paths.update(("usr/bin/cc", "usr/bin/g++", "usr/bin/m4", "usr/bin/make",
                  "usr/bin/patch", "usr/bin/sha256sum",
                  "usr/share/pkgconfig/glproto.pc", "usr/include/zlib.h",
                  "usr/lib/libz.so", "usr/lib/pkgconfig/zlib.pc",
                  "usr/lib/pkgconfig/expat.pc"))
    if "llvm-final" in inherited:
        paths.update(ast.literal_eval(
            (CATALOGUE/"llvm/stages/final/produce-manifest.py").read_text())["required"])
    inputs = {"architecture": "x86_64", "fixture": True}
    generation = identity(inputs)
    manifest = directory/"manifest.json"
    manifest.write_text(json.dumps({"generation": generation, "inputs": inputs,
        "packages": {n: {} for n in inherited},
        "outputs": [{"kind": "file", "path": p} for p in sorted(paths - {omit})]}))
    return manifest, generation


class MesaOnly(unittest.TestCase):
    def prepare(self, directory, groups, inherited=INHERITED, omit=None):
        m, generation = fixture(directory, inherited, omit)
        dest = directory/"recipes"
        report = PREP["prepare"](PROJECT, m, generation, PIN, digest(PIN),
                                 dest, groups, 8, 2)
        return report, dest

    def test_exact_mesa_selection(self):
        with tempfile.TemporaryDirectory() as d:
            report, dest = self.prepare(Path(d), ["mesa"])
            packages = load_packages(dest)
            self.assertEqual(report["targets"], EXPECTED)
            self.assertEqual(list(order(packages, EXPECTED)), EXPECTED)
            self.assertEqual(set(packages), set(EXPECTED))
            self.assertFalse(set(packages) & set(INHERITED))
            self.assertEqual(report["jobs"], 2)
            self.assertIsNone(report["workspace_mount_modes"])
            self.assertEqual(len([s for p in packages.values() for s in p.sources]), 17)
            self.assertEqual(report["inventory_identity"], identity(inventory(dest)))
            self.assertEqual(validate(dest, packages)["date"], "2026-12-01")
            for name, p in packages.items():
                self.assertEqual(report["recipes"][name], p.fingerprint)
                self.assertEqual(list(p.sources), ast.literal_eval(
                    (CATALOGUE/name[:-6]/"stages/final/sources.py").read_text()))
                for phase, commands in p.steps.items():
                    for command in commands:
                        self.assertNotIn("make -j8", command[-1])
                        for line in command[-1].splitlines():
                            if "meson compile " in line:
                                self.assertIn("-j 2", line)
                            if "cmake --build " in line:
                                self.assertIn("--parallel 2", line)
                        subprocess.run(["/bin/bash", "-n"], input=command[-1],
                                       text=True, check=True)
            self.assertEqual(packages["mesa-final"].integration["customization_tag"], "CC")
            self.assertEqual(packages["llvm-final"].integration["customization_tag"], "CC")
            self.assertIn("cmake --build build-llvm --parallel 2",
                          packages["llvm-final"].steps["build"][0][-1])
            self.assertIn("meson compile -C build-mesa -j 2",
                          packages["mesa-final"].steps["build"][0][-1])

    def test_optional_llvm_boundary(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            a, b = root/"a", root/"b"
            a.mkdir(); b.mkdir()
            first, _ = self.prepare(a, ["llvm"])
            second, _ = self.prepare(b, ["mesa"], INHERITED + ["llvm-final"])
            self.assertEqual(first["targets"], ["llvm-final"])
            self.assertEqual(second["targets"], [n for n in EXPECTED if n != "llvm-final"])
            self.assertEqual(set(first["targets"]+second["targets"]), set(EXPECTED))

    def test_missing_inherited_requirements_fail_before_snapshot(self):
        for path in ("usr/bin/m4", "usr/bin/g++", "usr/bin/patch", "usr/lib/pkgconfig/zlib.pc",
                     "usr/lib/pkgconfig/xcb-dri2.pc", "usr/share/pkgconfig/glproto.pc"):
            with self.subTest(path=path), tempfile.TemporaryDirectory() as d:
                root = Path(d)
                with self.assertRaisesRegex(ImageBuildError, "absent"):
                    self.prepare(root, ["mesa"], omit=path)
                self.assertFalse((root/"recipes").exists())
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            with self.assertRaisesRegex(ImageBuildError, "llvm-final"):
                self.prepare(root, ["mesa"], INHERITED + ["llvm-final"], "usr/bin/llvm-config")
            self.assertFalse((root/"recipes").exists())


if __name__ == "__main__":
    unittest.main()
