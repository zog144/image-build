"""Mesa-only closure against real recipe loader; no native generation fabricated."""
from pathlib import Path
import ast
import json
import os
import runpy
import shutil
import sys
import subprocess
import tempfile
import unittest

from zog.image_build.errors import ImageBuildError
from zog.image_build.filesystem import digest, inventory
from zog.image_build.metadata import identity, load_packages, order
from zog.image_build.pins import validate
from graphical_pin_fixture import PIN, PIN_DATE, PIN_IDENTITY, PIN_SHA256, require_pin

PROJECT = Path(__file__).resolve().parents[1] / "project"
PREP = runpy.run_path(str(PROJECT / "bootstrap/prepare-graphical-recipes.py"))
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

# Frozen two-job fixture expectations; an actual manifest must be checked separately.
EXPECTED_RECIPES = {
    "libX11-final": "55a6a57f1b7a5e0f1a4ed02a08ce21ef10502d4ac8bb1fdf60f5fbb33ceaecbf",
    "libXext-final": "d35b0ca3803e07a575679f08ca96d3ab092ffb2a10172ff3de01fc1930b6e517",
    "libXfixes-final": "d0df3c661fdd7d2484cc7f803c10ebe463ec5596e65f2e769ef356178e74d454",
    "libXxf86vm-final": "61b87ee6ab327c6421804d4beb9efd49098fd2f39212d7411387c455550b0b62",
    "libdrm-final": "fd5a0d8e636cba80eecfecbb5d6d55911d2480c7450f58ebaa5cf6d6c1471dbf",
    "libxshmfence-final": "738c595828d83f783ca48cfaa3f9abf8cc6860ea0b7f9ea055ef3d8c4ca2cf64",
    "llvm-final": "36e2117c5188f7c1c9374b87860d21b6aac2c568cb9a1a771ad4af8bf009dcf6",
    "mako-final": "b50f5e0ad4376028bd44fbb08e76c94b20ac9a074cfc714d0f2ec12e891e5f4a",
    "mesa-final": "25c488ed38540105107568d9c5a6c8c6cde92427810564f38e7c04cfc4ec3daa",
    "pyyaml-final": "c9a69007293bc2458c2dfba1ad264fc590131cba12645f4e5d915b75060dee56",
    "xtrans-final": "6c055196595e7a6b9cffd9fb272d02fe2d7231a6c291172c114ad9be9e57e0c4",
}
EXPECTED_INVENTORY = "e1ddc04bada6128c7e736a749ea2d65061efa4012fd35276162d838abd0c1f71"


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
    inputs = {"architecture": "x86_64", "fixture": True, "inherited": sorted(inherited)}
    generation = identity(inputs)
    manifest = directory/"manifest.json"
    manifest.write_text(json.dumps({"generation": generation, "inputs": inputs,
        "packages": {n: {} for n in inherited},
        "outputs": [{"kind": "file", "path": p} for p in sorted(paths - {omit})]}))
    return manifest, generation


def imported_base_fixture(directory):
    """Synthetic owner/root rows for the actual imported-base *shape* only."""
    requirements = PREP["BASE_REQUIREMENTS"]
    inherited = [n for n in INHERITED if n not in requirements] + ["accepted-python-base"]
    m, generation = fixture(directory, inherited)
    data = json.loads(m.read_text())
    rows = {r["path"]: r for r in data["outputs"]}
    owned = {}
    for paths in requirements.values():
        for path in paths:
            row = {"path": path, "kind": "file",
                   "mode": 0o755 if path.startswith("usr/bin/") else 0o644}
            if path in {"usr/bin/python3", "usr/lib/libexpat.so", "usr/lib/libz.so"}:
                target = path + ".fixture"
                owned[target] = {"path": target, "kind": "file", "mode": 0o755}
                row.update(kind="symlink", target=target.rsplit("/", 1)[-1], mode=0o777)
            owned[path] = row
    rows.update(owned)
    # Development root rows lack file hashes; historical owned outputs retain them.
    data["outputs"] = list(rows.values())
    data["packages"]["accepted-python-base"]["outputs"] = [
        dict(r, sha256="a"*64) if r["kind"] == "file" else dict(r)
        for r in owned.values()]
    m.write_text(json.dumps(data))
    return m, generation, data


class MesaOnly(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.monthly = require_pin()
        cls.addClassCleanup(os.umask, os.umask(0o022))

    def prepare(self, directory, groups, inherited=INHERITED, omit=None, jobs=2):
        m, generation = fixture(directory, inherited, omit)
        dest = directory/"recipes"
        report = PREP["prepare"](PROJECT, m, generation, PIN, PIN_SHA256,
                                 dest, groups, 8, jobs)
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
            self.assertEqual(report["inventory_identity"], EXPECTED_INVENTORY)
            self.assertEqual(report["recipes"], EXPECTED_RECIPES)
            pin = validate(dest, packages)
            self.assertEqual(pin["date"], PIN_DATE)
            self.assertEqual(pin["monthly_identity"], PIN_IDENTITY)
            self.assertEqual(report["monthly_date"], PIN_DATE)
            self.assertEqual(report["monthly_identity"], PIN_IDENTITY)
            self.assertEqual(report["pin_sha256"], PIN_SHA256)
            self.assertEqual(report["predecessor_manifest_sha256"], digest(Path(d)/"manifest.json"))
            self.assertEqual(report["predecessor_package_count"], len(INHERITED))
            self.assertEqual(report["successor_package_count"], len(INHERITED) + 11)
            self.assertEqual(report["inherited_dependencies"], sorted("""
                bison-native-environment cmake-final expat-final flex-final libxcb-final
                meson-final ninja-final pkgconf-final python-final python-installer-final
                python-markupsafe-final python-packaging-final python-setuptools-final
                python-wheel-final xorgproto-final zlib-native-environment
            """.split()))
            self.assertEqual(set(pin["packages"]), set(EXPECTED))
            for name, p in packages.items():
                self.assertEqual(report["recipes"][name], p.fingerprint)
                project = name[:-6]
                key = project+"/stages/final"
                self.assertEqual(list(p.sources), self.monthly["packages"][project]["recipes"][key])
                self.assertEqual(pin["packages"][name]["sources"], list(p.sources))
                self.assertEqual(list(p.sources), ast.literal_eval(
                    (CATALOGUE/name[:-6]/"stages/final/sources.py").read_text()))
                for phase, commands in p.steps.items():
                    for command in commands:
                        self.assertNotIn("make -j8", command[-1])
                        for line in command[-1].splitlines():
                            if "/usr/bin/make -j" in line:
                                self.assertIn("-j2 ", line)
                            if "meson install " in line:
                                self.assertIn("--no-rebuild", line)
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

    def test_imported_base_supplies_five_historical_requirements(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            m, generation, data = imported_base_fixture(root)
            dest = root/"recipes"
            report = PREP["prepare"](PROJECT, m, generation, PIN, PIN_SHA256,
                                     dest, ["mesa"], 2, 2)
            self.assertEqual(report["targets"], EXPECTED)
            self.assertEqual(report["recipes"], EXPECTED_RECIPES)
            self.assertEqual(report["inventory_identity"], EXPECTED_INVENTORY)
            self.assertEqual(report["predecessor_package_count"], len(data["packages"]))
            self.assertEqual(report["successor_package_count"], len(data["packages"]) + 11)
            self.assertEqual({k for k, v in report["inherited_dependency_suppliers"].items()
                              if v == "accepted-python-base"}, {"bison-native-environment", "flex-final",
                              "python-final", "expat-final", "zlib-native-environment"})
            self.assertFalse(set(load_packages(dest)) & set(data["packages"]))

    def test_llvm_shared_library_verification_sequencing(self):
        with tempfile.TemporaryDirectory() as d:
            _, dest = self.prepare(Path(d), ["mesa"])
            packages = load_packages(dest)
            llvm = packages["llvm-final"].steps
            configure, build, test, install = (
                llvm[phase][0][-1] for phase in ("configure", "build", "test", "install"))
            self.assertIn("-DLLVM_BUILD_LLVM_DYLIB=ON", configure)
            self.assertIn("-DLLVM_LINK_LLVM_DYLIB=ON", configure)
            self.assertNotIn("-DBUILD_SHARED_LIBS=ON", configure)
            self.assertEqual(build, "cmake --build build-llvm --target llvm-tblgen llvm-config --parallel 2\n"
                                    "cmake --build build-llvm --parallel 2")
            self.assertIn("test -s build-llvm/lib/libLLVM.so.21.1", test)
            self.assertIn("readelf -h build-llvm/lib/libLLVM.so.21.1", test)
            self.assertIn("readelf -d build-llvm/lib/libLLVM.so.21.1", test)
            self.assertIn("[libLLVM.so.21.1]", test)
            self.assertNotIn("--shared-mode", test)
            self.assertNotIn("--link-shared", test)
            checks = ['cmake --install build-llvm',
                      'install -Dm755 build-llvm/bin/llvm-config "$DESTDIR/usr/bin/llvm-config"',
                      'test -L "$DESTDIR/usr/lib/libLLVM-21.so"',
                      'test "$DESTDIR/usr/lib/libLLVM-21.so" -ef "$DESTDIR/usr/lib/libLLVM.so.21.1"',
                      'test "$("$DESTDIR/usr/bin/llvm-config" --libdir)" -ef "$DESTDIR/usr/lib"',
                      '"$DESTDIR/usr/bin/llvm-config" --shared-mode | grep -Fx shared',
                      '"$DESTDIR/usr/bin/llvm-config" --link-shared --libs bitwriter engine mcdisassembler mcjit core '
                      'executionengine scalaropts transformutils instcombine native | grep -Fx -- -lLLVM-21']
            positions = [install.index(check) for check in checks]
            self.assertEqual(positions, sorted(positions))
            self.assertNotIn("ln -s", install)
            mesa = packages["mesa-final"].steps["configure"][0][-1]
            self.assertIn("-Dshared-llvm=enabled", mesa)
            self.assertIn('test "$(llvm-config --shared-mode)" = shared', mesa)

    def test_mesa_gbm_egl_configuration_and_staged_elf_closure(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            _, dest = self.prepare(root, ["mesa"])
            mesa = load_packages(dest)["mesa-final"]
            configure = mesa.steps["configure"][0][-1]
            for option in ("-Dgbm=enabled", "-Dlibgbm-external=false",
                           "-Degl=enabled", "-Dglvnd=disabled", "-Dglx=dri",
                           "-Dshared-llvm=enabled", "-Dgallium-drivers=llvmpipe",
                           "-Dplatforms=x11", "-Dauto_features=disabled"):
                self.assertIn(option, configure.split())
            script = mesa.steps["install"][0][-1]
            self.assertLess(script.index("meson install"), script.index("PYVERIFY"))
            self.assertIn("--exists --static gl dri gbm egl", script)
            verify = script.split("<<'PYVERIFY'\n", 1)[1].split("\nPYVERIFY", 1)[0]

            # Hosted diagnostic ELF graph; never native Mesa evidence. Change only
            # the inherited directory to the isolated fixture, use the real loader.
            inherited = root / "inherited"
            inherited.mkdir()
            shutil.copyfile("/lib64/ld-linux-x86-64.so.2",
                            inherited / "ld-linux-x86-64.so.2")
            (inherited / "ld-linux-x86-64.so.2").chmod(0o755)
            verify = verify.replace("Path('/usr/lib')", f"Path({str(inherited)!r})")
            stage = root / "staged/usr/lib"
            (stage / "dri").mkdir(parents=True)
            (stage / "gbm").mkdir()
            src = root / "fixture.c"
            src.write_text("void *__driDriverGetExtensions_swrast(void) { return 0; }\n")

            def dso(path, deps=()):
                subprocess.run(["cc", "-shared", "-fPIC", "-nostdlib",
                                "-Wl,--no-as-needed", "-Wl,-soname," + path.name,
                                "-o", str(path), str(src), *map(str, deps)],
                               check=True, capture_output=True)

            base = inherited / "libfixture-base.so"
            llvm = inherited / "libLLVM.so.21.1"
            dso(base)
            dso(llvm, [base])
            gallium = stage / "libgallium-25.3.0.so"
            dso(gallium, [llvm])
            for library in ("libGL.so.1", "libgbm.so.1", "libEGL.so.1",
                            "dri/libdril_dri.so", "gbm/dri_gbm.so"):
                dso(stage / library, [gallium])
            for link, target in (("libGL.so", "libGL.so.1"),
                                 ("libgbm.so", "libgbm.so.1"),
                                 ("libEGL.so", "libEGL.so.1"),
                                 ("dri/swrast_dri.so", "libdril_dri.so")):
                (stage / link).symlink_to(target)

            def check():
                return subprocess.run([sys.executable, "-I", "-c", verify],
                                      env=dict(os.environ, DESTDIR=str(root / "staged")),
                                      capture_output=True, text=True)

            good = check()
            self.assertEqual(good.returncode, 0, good.stdout + good.stderr)
            for path in (stage / "dri/swrast_dri.so", stage / "libEGL.so.1",
                         stage / "gbm/dri_gbm.so", base):
                with self.subTest(missing=path.name):
                    hidden = path.with_name(path.name + ".missing")
                    path.rename(hidden)
                    try:
                        self.assertNotEqual(check().returncode, 0)
                    finally:
                        hidden.rename(path)
            # The presence of LLVM alone is not proof that Gallium links to it.
            dso(gallium, [base])
            self.assertNotEqual(check().returncode, 0)

    def test_imported_base_requires_owned_matching_resolved_outputs(self):
        for defect in ("not-owned", "not-in-root", "changed-link", "dangling-link",
                       "not-executable", "duplicate-owner"):
            with self.subTest(defect=defect), tempfile.TemporaryDirectory() as d:
                root = Path(d)
                m, generation, data = imported_base_fixture(root)
                owned = data["packages"]["accepted-python-base"]["outputs"]
                outputs = data["outputs"]
                if defect == "not-owned":
                    owned[:] = [r for r in owned if r["path"] != "usr/bin/bison"]
                elif defect == "not-in-root":
                    outputs[:] = [r for r in outputs if r["path"] != "usr/lib/pkgconfig/expat.pc"]
                elif defect == "changed-link":
                    next(r for r in outputs if r["path"] == "usr/lib/libz.so")["target"] = "unrelated"
                elif defect == "dangling-link":
                    for rows in (owned, outputs):
                        rows[:] = [r for r in rows if r["path"] != "usr/bin/python3.fixture"]
                elif defect == "not-executable":
                    for rows in (owned, outputs):
                        next(r for r in rows if r["path"] == "usr/bin/flex")["mode"] = 0o644
                elif defect == "duplicate-owner":
                    owned.append(dict(owned[0]))
                m.write_text(json.dumps(data))
                dest = root/"recipes"
                with self.assertRaisesRegex(ImageBuildError, "inherited base"):
                    PREP["prepare"](PROJECT, m, generation, PIN, PIN_SHA256,
                                     dest, ["mesa"], 2, 2)
                self.assertFalse(dest.exists())

    def test_reproducible_snapshot_and_one_job_fallback(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            a,b,c = (root / name for name in ("a","b","c"))
            for path in (a,b,c): path.mkdir()
            first, _ = self.prepare(a, ["mesa"])
            second, _ = self.prepare(b, ["mesa"])
            self.assertEqual(first, second)
            fallback, dest = self.prepare(c, ["mesa"], jobs=1)
            self.assertEqual(fallback["targets"], first["targets"])
            self.assertEqual(fallback["jobs"], 1)
            self.assertNotEqual(fallback["inventory_identity"], first["inventory_identity"])
            packages = load_packages(dest)
            self.assertIn("--parallel 1", packages["llvm-final"].steps["build"][0][-1])
            self.assertIn("-j 1", packages["mesa-final"].steps["build"][0][-1])

    def test_alternate_month_and_manifest_identity_refusals(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            m, gen = fixture(root, INHERITED)
            dest = root/"recipes"
            changed = root/"alternative.py"
            changed.write_text(repr({**self.monthly, "date": "2026-12-01"}))
            with self.assertRaisesRegex(ImageBuildError, "canonical October"):
                PREP["prepare"](PROJECT, m, gen, changed, digest(changed), dest, ["mesa"], 2, 2)
            with self.assertRaisesRegex(ImageBuildError, "source lock differs"):
                PREP["prepare"](PROJECT, m, gen, PIN, "0"*64, dest, ["mesa"], 2, 2)
            with self.assertRaisesRegex(ImageBuildError, "manifest identity differs"):
                PREP["prepare"](PROJECT, m, "0"*64, PIN, PIN_SHA256, dest, ["mesa"], 2, 2)
            row = json.loads(m.read_text())
            row["outputs"].append(row["outputs"][0])
            m.write_text(json.dumps(row))
            with self.assertRaisesRegex(ImageBuildError, "duplicate predecessor inventory"):
                PREP["prepare"](PROJECT, m, gen, PIN, PIN_SHA256, dest, ["mesa"], 2, 2)
            self.assertFalse(dest.exists())

    def test_optional_llvm_boundary(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            a, b = root/"a", root/"b"
            a.mkdir(); b.mkdir()
            first, _ = self.prepare(a, ["llvm"])
            second, _ = self.prepare(b, ["mesa"], INHERITED + ["llvm-final"])
            self.assertEqual(first["targets"], ["llvm-final"])
            self.assertNotEqual(first["predecessor"], second["predecessor"])
            self.assertEqual(second["targets"], [n for n in EXPECTED if n != "llvm-final"])
            self.assertEqual(set(first["targets"]+second["targets"]), set(EXPECTED))

    def test_missing_inherited_requirements_fail_before_snapshot(self):
        for package in ("cmake-final", "python-wheel-final", "python-markupsafe-final", "zlib-native-environment"):
            with self.subTest(package=package), tempfile.TemporaryDirectory() as d:
                root = Path(d)
                inherited = [n for n in INHERITED if n != package]
                with self.assertRaisesRegex(ImageBuildError, package):
                    self.prepare(root, ["mesa"], inherited=inherited)
                self.assertFalse((root/"recipes").exists())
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
