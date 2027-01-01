"""Source-only tests: actual PR56 literal loader, pins and snapshot operations."""
import ast
import json
from pathlib import Path
import runpy
import subprocess

import tempfile
import unittest
from zog.image_build.errors import ImageBuildError
from zog.image_build.filesystem import inventory
from zog.image_build.metadata import identity, load_packages, order
from zog.image_build.licensing import validate as validate_license
from zog.image_build.pins import validate
from graphical_pin_fixture import PIN, PIN_SHA256, require_pin

PROJECT = Path(__file__).resolve().parents[1] / "project"
PREP = runpy.run_path(str(PROJECT / "bootstrap/prepare-graphical-recipes.py"))
CATALOGUE = PROJECT / "package"
INHERITED = """check-final libevdev-final python-libevdev-final xorgproto-final
libXau-final libXdmcp-final xcb-proto-final libxcb-final xcb-util-final
libpng-final freetype-final fontconfig-final zlib-native-environment
python-final python-setuptools-final python-wheel-final python-installer-final
python-packaging-final python-markupsafe-final expat-final openssl-final
ncurses-temporary util-linux-native-environment libffi-final pcre2-final
cmake-final ninja-final meson-final pkgconf-final bison-native-environment flex-final perl-native-environment""".split()


def fixture_manifest(tmp_path, inherited=INHERITED, omit=None):
    # Synthetic source test only; never a claimed native compiler manifest.
    inputs = {"architecture": "x86_64", "fixture": True}
    generation = identity(inputs)
    paths = sorted({p for n, ps in PREP["INHERITED_PATHS"].items()
                    if n in inherited for p in ps} - {omit})
    if "xorgproto-final" in inherited:
        paths.extend(p for p in ("usr/share/pkgconfig/glproto.pc", "usr/share/pkgconfig/kbproto.pc") if p != omit)
    data = {"generation": generation, "inputs": inputs,
            "packages": {n: {} for n in inherited},
            "outputs": [{"path": p, "kind": "file"} for p in paths]}
    path = tmp_path / "manifest.json"
    path.write_text(json.dumps(data))
    return path, generation


def prepare(tmp_path, jobs=2, limit=None, inherited=INHERITED, groups=("xvnc", "xterm", "i3"),
            omit=None):
    manifest, generation = fixture_manifest(tmp_path, inherited, omit)
    dest = tmp_path / "recipes"
    report = PREP["prepare"](PROJECT, manifest, generation, PIN, PIN_SHA256,
                             dest, groups, jobs, limit)
    return report, dest


def _check_snapshot(tmp_path, processors, limit, expected):
    report, dest = prepare(tmp_path, processors, limit)
    assert report["jobs"] == expected
    packages = load_packages(dest)
    validate(dest, packages)
    assert not set(packages) & set(INHERITED)
    assert set(order(packages, report["targets"], runtime_only=True)) == set(packages)
    assert report["inventory_identity"] == identity(inventory(dest))
    assert report["recipes"] == {n:packages[n].fingerprint for n in report["targets"]}
    for n, p in packages.items():
        for phase, commands in p.steps.items():
            for cmd in commands:
                script = cmd[-1]
                assert subprocess.run(["/bin/bash", "-n"], input=script,
                                      text=True, capture_output=True).returncode == 0, (n, phase)
                assert "ZOG_GRAPHICS_TOOLCHAIN_ATTESTATION" not in script
                assert "ZOG_GRAPHICAL_TOOLCHAIN_ATTESTATION" not in script
                for line in script.splitlines():
                    if "meson compile " in line: assert f"-j {expected}" in line
                    if "meson test " in line: assert f"--num-processes {expected}" in line
                    if "cmake --build " in line: assert f"--parallel {expected}" in line
                    if "ctest " in line: assert f"-j {expected}" in line
                    if "/usr/bin/make -j" in line: assert f"-j{expected} " in line
    assert order(packages,report["targets"]).index("harfbuzz-final") < order(packages,report["targets"]).index("pango-final")


def _skip_exact_already_inherited_xcb_utilities(tmp_path):
    inherited = INHERITED + ["xcb-util-image-final","xcb-util-renderutil-final"]
    report, dest = prepare(tmp_path, inherited=inherited)
    assert not set(inherited) & set(load_packages(dest))
    assert "xcb-util-image-final" in report["inherited_dependencies"]
    assert "xcb-util-renderutil-final" in report["inherited_dependencies"]


def _missing_extension_refused_before_snapshot(tmp_path):
    with unittest.TestCase().assertRaisesRegex(ImageBuildError, "xcb-glx"):
        prepare(tmp_path, omit="usr/lib/pkgconfig/xcb-glx.pc")
    assert not (tmp_path / "recipes").exists()


def _pin_and_existing_snapshot_refusals(tmp_path):
    manifest, generation = fixture_manifest(tmp_path)
    dest = tmp_path / "recipes"
    with unittest.TestCase().assertRaisesRegex(ImageBuildError, "source lock differs"):
        PREP["prepare"](PROJECT, manifest, generation, PIN, "0"*64, dest, ["xvnc"], 2)
    report, dest = prepare(tmp_path)
    with unittest.TestCase().assertRaisesRegex(ImageBuildError, "new recipe destination"):
        PREP["prepare"](PROJECT, manifest, generation, PIN, PIN_SHA256, dest, ["xvnc"], 2)
    assert report["inventory_identity"] == identity(inventory(dest))


def _no_unnecessary_i3_or_glu_in_xvnc(tmp_path):
    report, dest = prepare(tmp_path, groups=["xvnc"])
    assert {"turbovnc-final", "mesa-demos-final", "terminus-final", "basic-font-final",
            "llvm-final","mesa-final"} <= set(report["targets"])
    assert not {"i3-final","pango-final","xterm-final","glu-final","virtualgl-final",
                "xorg-server-final","libXrender-final"} & set(report["targets"])
    assert "glxgears.c" in load_packages(dest)["mesa-demos-final"].steps["build"][0][-1]


def _source_corrections():
    def stage(n, f): return ast.literal_eval((CATALOGUE/n/"stages/final"/f).read_text())
    mesa = stage("mesa","build.py")
    assert "-Dgallium-drivers=llvmpipe" in mesa["configure"][0][-1]
    assert "-Dexpat=enabled -Dxmlconfig=enabled" in mesa["configure"][0][-1]
    assert "['llvmpipe']" in mesa["test"][0][-1]
    assert "usr/lib/dri/swrast_dri.so" in stage("mesa","produce-manifest.py")["required"]
    assert len(stage("llvm","sources.py")) == 3
    llvm = stage("llvm","build.py")
    cfg = llvm["configure"][0][-1]
    assert "-DLLVM_INCLUDE_TOOLS=ON" in cfg and "-DLLVM_BUILD_TOOLS=OFF" in cfg
    assert "-DLLVM_INCLUDE_UTILS=OFF" in cfg and "LLVM_ENABLE_TERMINFO" not in cfg
    assert "llvm-tblgen llvm-config" in llvm["build"][0][-1]
    assert 'install -Dm755 build-llvm/bin/llvm-config' in llvm["install"][0][-1]
    assert "libXfixes-final" in stage("mesa","dependencies.py")["runtime"]
    assert "xcb-dri2" in mesa["configure"][0][-1]
    assert "etc/turbovncserver-security.conf" in stage("turbovnc","produce-manifest.py")["required"]
    assert "#no-remote-resize$/no-remote-resize/" in stage("turbovnc","build.py")["install"][0][-1]
    assert "-securitytypes" in stage("turbovnc","build.py")["test"][0][-1]
    assert "etc/i3/config" in stage("i3","produce-manifest.py")["required"]
    assert "etc/i3/zog-workspace.conf" in stage("i3","produce-manifest.py")["required"]
    assert "usr/share/licenses/i3/i3bar-LICENSE" in stage("i3","produce-manifest.py")["required"]
    profile = stage("i3","build.py")["install"][0][-1].split("<<'ZOG_I3'\n", 1)[1].split("\nZOG_I3", 1)[0]
    assert "iso10646-1" in profile and "Mod1" in profile
    assert not any(line.startswith(("exec ", "exec_always ", "bar {")) or " exec " in line for line in profile.splitlines())
    assert "i3 -C -c" in stage("i3","build.py")["install"][0][-1]
    assert "usr/include/GL/internal/dri_interface.h" in stage("mesa","produce-manifest.py")["required"]
    assert "usr/include/GL/internal/dri_interface.h" in stage("turbovnc","build.py")["configure"][0][-1]
    assert "usr/share/doc/TurboVNC/LICENSE.txt" in stage("turbovnc","produce-manifest.py")["required"]
    assert "tmp" in stage("turbovnc","produce-manifest.py")["trees"]
    assert "build-tools-COPYING" in " ".join(stage("terminus","produce-manifest.py")["required"])
    assert "-Dfreetype=enabled" in stage("harfbuzz","build.py")["configure"][0][-1]
    assert "freetype-final" in stage("harfbuzz","dependencies.py")["build"]
    assert "usr/include/harfbuzz/hb-ft.h" in stage("harfbuzz","produce-manifest.py")["required"]
    turbovnc = stage("turbovnc","build.py")["configure"][0][-1]
    assert "-DTVNC_DRI3=OFF" in turbovnc and "/usr/share/fonts/X11/misc,/usr/share/fonts/X11/terminus" in turbovnc
    assert "terminus-final" in stage("xterm","dependencies.py")["runtime"]
    xterm = stage("xterm","build.py")["configure"][0][-1]
    assert "--disable-freetype" in xterm and "--disable-luit" in xterm
    assert "meson setup" in stage("libxkbfile","build.py")["configure"][0][-1]
    assert "--disable-static" not in stage("xtrans","build.py")["configure"][0][-1]
    assert "yajl_tree_parse" in stage("yajl","build.py")["test"][0][-1]
    assert "xkbcommon xkbcommon-x11" in stage("libxkbcommon","build.py")["build"][0][-1]
    assert "-Dnls=false" in stage("xkeyboard-config","build.py")["configure"][0][-1]
    assert "tj3Compress8" in stage("libjpeg-turbo","build.py")["test"][0][-1]
    assert "tj3Decompress8" in stage("libjpeg-turbo","build.py")["test"][0][-1]
    assert 'GIT_CEILING_DIRECTORIES="$PWD"' in stage("i3","build.py")["build"][0][-1]
    assert '4.25.1 (2026-02-06)' in stage("i3","build.py")["test"][0][-1]
    assert "install-ti" not in stage("xterm","build.py")["install"][0][-1]
    assert "XTerm*VT100.utf8Fonts.font: -xos4-terminus" in stage("xterm","build.py")["install"][0][-1]
    assert "XTerm*VT100.utf8Fonts.boldFont: -xos4-terminus-bold" in stage("xterm","build.py")["install"][0][-1]
    assert "perl-native-environment" in stage("i3","dependencies.py")["build"]
    assert "command -v m4" in stage("libxkbcommon","build.py")["configure"][0][-1]
    assert "fonts.alias" in " ".join(stage("basic-font","produce-manifest.py")["required"])



class GraphicalReconciliationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        require_pin()

    def test_snapshots_and_bounded_commands(self):
        for processors, limit, expected in [(1,None,1),(2,None,2),(12,2,2),(8,4,4)]:
            with self.subTest(processors=processors, limit=limit), tempfile.TemporaryDirectory() as directory:
                _check_snapshot(Path(directory), processors, limit, expected)

    def test_skip_exact_already_inherited_xcb_utilities(self):
        with tempfile.TemporaryDirectory() as directory:
            _skip_exact_already_inherited_xcb_utilities(Path(directory))

    def test_missing_extension_refused_before_snapshot(self):
        with tempfile.TemporaryDirectory() as directory:
            _missing_extension_refused_before_snapshot(Path(directory))

    def test_pin_and_existing_snapshot_refusals(self):
        with tempfile.TemporaryDirectory() as directory:
            _pin_and_existing_snapshot_refusals(Path(directory))

    def test_no_unnecessary_i3_or_glu_in_xvnc(self):
        with tempfile.TemporaryDirectory() as directory:
            _no_unnecessary_i3_or_glu_in_xvnc(Path(directory))

    def test_existing_pcre2_fallback_is_bounded(self):
        with tempfile.TemporaryDirectory() as directory:
            report, dest = prepare(Path(directory), inherited=[n for n in INHERITED if n != "pcre2-final"])
            p = load_packages(dest)["pcre2-final"]
            self.assertIn("--parallel 2", p.steps["build"][0][-1])
            self.assertIn("-j 2", p.steps["test"][0][-1])
            self.assertIn("pcre2-final", report["targets"])

    def test_real_make_jobserver_and_override_refusal(self):
        if not Path("/usr/bin/make").exists():
            self.skipTest("GNU Make is not installed on source test runner")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root/"Makefile").write_text(
                "all:\n\t+$(MAKE) -f child.mk work\n"
                "override:\n\t+$(MAKE) -j8 -f child.mk work\n")
            (root/"child.mk").write_text("work:\n\t@echo \"$$(printf '%s' $(MAKEFLAGS))\"\n")
            for jobs in (1, 2):
                for target in ("all", "override"):
                    command = PREP["resolve_build"]({"build":[
                        ["/bin/bash","-eu","-o","pipefail","-c",f"make {target}"]
                    ]}, jobs)["build"][0]
                    result = subprocess.run(command, cwd=root, capture_output=True, text=True, timeout=10)
                    if target == "all":
                        self.assertEqual(result.returncode, 0, result.stderr)
                        self.assertIn(f"-j{jobs}", result.stdout)
                        self.assertNotIn("jobserver unavailable", result.stderr)
                    else:
                        self.assertNotEqual(result.returncode, 0)
                        self.assertIn("parallelism override refused", result.stderr)

    def test_selected_snapshot_is_reproducible_and_preserves_originals(self):
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
            first, d1 = prepare(Path(a))
            second, d2 = prepare(Path(b))
            self.assertEqual(first, second)
            self.assertEqual(inventory(d1), inventory(d2))
            self.assertEqual(first["jobs"], 2)
            # Another capacity selection must produce distinct fingerprints.
        with tempfile.TemporaryDirectory() as a:
            changed, _ = prepare(Path(a), jobs=1)
            self.assertNotEqual(first["recipes"], changed["recipes"])
            self.assertEqual(first["original_recipes"], changed["original_recipes"])

    def test_workspace_mount_target_modes_and_conflicts(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            manifest, gen = fixture_manifest(root)
            data = json.loads(manifest.read_text())
            data["outputs"].extend([dict(path="tmp", kind="directory", mode=0o755),
                                    dict(path="tmp/.X11-unix", kind="directory", mode=0o700)])
            manifest.write_text(json.dumps(data))
            dest = root/"recipes"
            report = PREP["prepare"](PROJECT, manifest, gen, PIN, PIN_SHA256, dest, ["xvnc"], 2)
            self.assertEqual(report["workspace_mount_modes"], {"tmp":0o755,"tmp/.X11-unix":0o700})
            script = load_packages(dest)["turbovnc-final"].steps["install"][0][-1]
            commands = "\n".join(line for line in script.splitlines() if line.startswith("install -d -m "))
            output = root/"output"
            output.mkdir()
            subprocess.run(["/bin/bash","-eu","-c",commands], env={"PATH":"/usr/bin:/bin","DESTDIR":str(output)},check=True)
            self.assertEqual((output/"tmp").stat().st_mode & 0o7777, 0o755)
            self.assertEqual((output/"tmp/.X11-unix").stat().st_mode & 0o7777, 0o700)
            data["outputs"].append(dict(path="tmp/.X11-unix/X7",kind="file"))
            with self.assertRaisesRegex(ImageBuildError, "not empty"):
                PREP["workspace_mount_modes"](data)
            data["outputs"].pop()
            data["outputs"][-1]["kind"]="symlink"
            with self.assertRaisesRegex(ImageBuildError, "redirected"):
                PREP["workspace_mount_modes"](data)

    def test_mesa_dri2_and_flex_preflight(self):
        for omit in ("usr/lib/pkgconfig/xcb-dri2.pc", "usr/bin/flex", "usr/share/pkgconfig/glproto.pc", "usr/share/pkgconfig/kbproto.pc", "usr/bin/perl", "usr/bin/python3"):
            with self.subTest(omit=omit), tempfile.TemporaryDirectory() as directory:
                with self.assertRaisesRegex(ImageBuildError, "inherited output"):
                    prepare(Path(directory),groups=["xvnc"],omit=omit)
                self.assertFalse((Path(directory)/"recipes").exists())

    def test_additive_boundaries_without_optional_terminal_stages(self):
        inherited = set(INHERITED + ["xcb-util-image-final", "xcb-util-renderutil-final"])
        combined, _ = PREP["plan"](CATALOGUE, inherited, ["xvnc", "xterm", "i3"])
        predecessor = inherited.copy()
        all_stages = []
        for group, count in (("xvnc", 24), ("xterm", 7), ("i3", 15)):
            selected, used = PREP["plan"](CATALOGUE, predecessor, [group])
            self.assertEqual(len(selected), count)
            self.assertFalse(set(selected) & predecessor)
            self.assertLessEqual(used, predecessor)
            for name in selected:
                deps = PREP["dependencies"](CATALOGUE, name)
                self.assertLessEqual(set(sum((deps.get(k, []) for k in ("build", "runtime", "test")), [])),
                                     predecessor)
                predecessor.add(name)
            all_stages.extend(selected)
        self.assertEqual(combined, all_stages)
        self.assertFalse({"luit-final", "libXft-final"} & set(combined))

    def test_materialize_each_additive_generation(self):
        inherited = set(INHERITED + ["xcb-util-image-final", "xcb-util-renderutil-final"])
        combined, _ = PREP["plan"](CATALOGUE, inherited, ["xvnc", "xterm", "i3"])
        actual, inputs = [], []
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for group, count in (("xvnc", 24), ("xterm", 7), ("i3", 15)):
                step = root / group
                step.mkdir()
                report, dest = prepare(step, jobs=8, limit=2, inherited=sorted(inherited), groups=[group])
                packages = load_packages(dest)
                validate(dest, packages)
                self.assertEqual(report["jobs"], 2)
                self.assertEqual(len(packages), count)
                self.assertFalse(set(packages) & inherited)
                self.assertEqual(report["recipes"], {n: p.fingerprint for n, p in packages.items()})
                self.assertEqual(set(order(packages, report["targets"])), set(packages))
                actual.extend(report["targets"])
                inputs.extend(s["sha256"] for p in packages.values() for s in p.sources)
                inherited.update(packages)
            self.assertEqual(actual, combined)
            self.assertEqual(len(inputs), 52)

    def test_verified_notice_bindings_no_rights_promotion(self):
        with tempfile.TemporaryDirectory() as directory:
            _, dest = prepare(Path(directory))
            packages = load_packages(dest)
            for name, count in (("llvm-final", 12), ("terminus-final", 3)):
                p = packages[name]
                r = validate_license(p.licensing, p.sources)
                self.assertEqual(r["status"], "unresolved")
                self.assertEqual(len(r["evidence"]), count)
                self.assertEqual({e["source_sha256"] for e in r["evidence"]},
                                 {s["sha256"] for s in p.sources})
                self.assertTrue(all(e["sha256"] != "0"*64 for e in r["evidence"]))

    def test_source_corrections(self):
        _source_corrections()


if __name__ == "__main__":
    unittest.main()
