# First graphical Workspace — source reconciliation, 2026-12-19

**Superseded in part by the [hosted validation follow-up](graphical-hosted-validation-2026-12-19.md).** The native custody and acceptance instructions below remain applicable; use the follow-up for archive verification, corrected recipes and the current 46-stage fixture.

**Historical first source pass.** See [follow-up review and native handoff](graphical-native-handoff-2026-12-19.md) for updated corrections, ordered fixture and test results.

**Source preparation only.** No native build, admission, installation, release or
rights acceptance is claimed. Base: Image-build PR56
`3d30d77b9a66c8efbbda546dd686edec6a7975f0`, selected for Host-install PR83.
The older unstable head is not the producer baseline. The actual installed
revision, selected descendant manifest and owner-approved monthly lock are
still to be read back by Image-build Work after Fonts/XCB. The existing source
tree does not contain the independently supplied October monthly catalogue
(SHA-256 `d3104eeddbbbe63fe3279c58ce9807f3b5250632ecdca4826abc028bcf923b36`).
Do not reconstruct or replace that catalogue. Preserve the separate Fonts pin
and all PR51/52 selected recipe and custody bytes.

## Source selection

- Reconcile PR8 `02b3df243a61a9a441f5ab6b437cc87c4e560859` and PR9
  `a1ad8fd41186d70cc2f7d8f4ebe7b0ae54e4f023` stage recipes rather than merge
  their historical branches into the producer. Preserve their original source
  pins and unresolved rights declarations; existing PR56 libX11 source and
  four selected security patch identities remain byte-identical.
- The [historical December review ledger](https://github.com/zog144/image-build/blob/4945368d8b9856c0d3af39ba8b5045b87d288d66/project/bootstrap/graphics-reconciliation-source-pin.py) is retained in Git history only. On December 28 the owning unstable branch incorporated all
  51 recipe mappings into the [canonical October pin](https://github.com/zog144/image-build/blob/ff2d274b63e8ea631b1b538634d7e2adb6848309/project/pins/2026-10-01/commit-pin.py).
  The existing October mappings and source identities remain unchanged.
  Do not maintain or select a second monthly lock in this recipe branch.
  The exact December 29 preparation/fixture selection uses that canonical
  file, byte SHA-256 `64b3ad0d5b9e0ade2dc62f566d6aae67ea71e68225b2c6b3cc12ed225d8eb61e`.
- The preparation script uses existing materialize/load/validate/order,
  an explicitly supplied pin digest and predecessor manifest identity, emits
  exact selected commands, fingerprints, source lock and inventory identity
  and never submits work. Source-preparation artifacts are not grants.
  Use the independently selected canonical October pin; the helper refuses
  a non-October month and reports the original byte digest and logical identity.
  The initial XCB/Fonts recipes are not changed. PR51's exact preparation
  script (original blob `12ac386276f8829d8e5419b47a0c46e6ef2c2b97`) is reused
  unchanged for its job resolution and GNU Make jobserver guard.

## Concrete corrections

- Mesa 25.3.0: select the Gallium option `llvmpipe`, not `swrast`; retain
  `/usr/lib/dri/swrast_dri.so` as the DRI loader path. Require GL/GLX headers,
  GL pkgconfig, LLVM 21.1.6 X86 shared/RTTI/tblgen, selected Python modules,
  xcb extensions and actual direct libraries. No GLVND, GPU, Vulkan or
  Wayland branch is added. Relevant exact source:
  https://github.com/chaotic-cx/mesa-mirror/blob/f7aeb0d677e71b68bf2ea04b07c0b7274451deab/meson.options
- LLVM 21.1.6: standalone llvm source CMakeLists includes sibling
  `../cmake/Modules/LLVMVersion.cmake`. Add matching official CMake and
  third-party release archives, with explicit separate extraction destinations
  and sibling links. Their publisher-displayed SHA-256 values are in the
  same exact release metadata:
  https://github.com/llvm/llvm-project/releases/tag/llvmorg-21.1.6
  Original archive-member bytes and additional component notice scope still
  need verification; do not infer notice hashes from release metadata.
- HarfBuzz 11.5.0: enable FreeType; both dependency lists include
  freetype-final. Require hb-ft.h and the exported hb_ft_face_create symbol.
  Existing FreeType deliberately disables HarfBuzz, so no new cycle.
  Pango 1.56.4 includes hb-ft.h:
  https://github.com/GNOME/pango/blob/1.56.4/pango/pangofc-fontmap.c#L49
- TurboVNC 3.3.1: server-only, no Java viewer, web server, PAM, NV-CONTROL,
  DRI3 or systemd wrapper. TLS OpenSSL, system zlib, explicit xkbcomp,
  TurboJPEG, Mesa and indexed font paths. xkeyboard-config 2.48 stores the
  data in `/usr/share/xkeyboard-config-2` and gives X11 its compatibility
  symlink. Require evdev rules and US symbols; no libxkbcommon test dependency
  cycle or optional pytest xdist workload. Xvnc's xkb output directory falls
  back to /tmp (verify actual writable private runtime /tmp). Missing
  protocol.txt is an upstream warning under X_REGISTRY_REQUEST, not a reason
  to build a standalone X server. Direct Xvnc avoids the upstream Perl
  wrapper's xauth prerequisite; existing root-control creates the cookie.
  https://github.com/TurboVNC/turbovnc/blob/3.3.1/unix/Xvnc/programs/Xserver/xkb/ddxLoad.c
  https://github.com/TurboVNC/turbovnc/blob/3.3.1/unix/Xvnc/programs/Xserver/dix/registry.c
- Terminus 4.49.1: new separately pinned upstream source candidate. Official
  displayed SHA-256 and MacPorts distfile record agree:
  `d961c1b781627bf417f9b340693d64fc219e0113ad3a3af1a3424c7aa373ef79`.
  https://sourceforge.net/projects/terminus-font/files/terminus-font-4.49/terminus-font-4.49.1.tar.gz/download
  https://github.com/macports/macports-ports/blob/master/x11/terminus-font/Portfile
  Build only Unicode PCF files with bdftopcf and index via mkfontscale.
  Distinct directory `/usr/share/fonts/X11/terminus` (no shared fonts.dir
  collision); check 16 px normal/bold XLFDs and OFL.TXT. The source mirror's
  BDF headers corroborate the XLFDs, not the archive's measured member hashes.
  https://github.com/mikebeaton/terminus-font-4.49.1
  Preserve unresolved licence status pending original source verification.
  The basic-font package supplies a separate indexed fallback with a fixed
  alias. xterm selects the Terminus normal/bold X core fonts by default and
  verifies inherited xterm and xterm-256color terminfo rather than installing
  over inherited paths. No assumption that fontconfig accepts bitmap fonts.
- Mesa-demos 9.0.0: top-level Meson requires GLU when X11 is active.
  For the first smoke build the unmodified glxgears.c alone using the
  source-built GL/X11/Xext libraries and libm. The source preflight checks
  that it exposes -info and GL_RENDERER. Run glxgears -info for the renderer
  diagnostic; glxinfo remains deferred until its GLU/GLAD closure is actually
  needed. This does not change the selected source archive or loosen its
  original notice evidence. No throughput benchmark.
  https://codegraph.jelmer.uk/mesa-demos/9.0.0-2/meson.build
  https://fossies.org/dox/mesa-demos-9.0.0/glxgears_8c.html
- Remove obsolete graphical toolchain attestation/verifier variables which
  are not inputs of PR56's actual runner; use the selected immutable root,
  frozen recipe/source lock, explicit dependencies and pkgconf/file checks.
  Preserve the established preparation-side literal command approach:
  GNU Make jobserver, bounded CMake/Ninja/Meson, no implicit rebuild on Meson
  install/test; deliberate serial direct C and pure-Python build steps.
  No producer changes. CC marks customized stage integration metadata.

## Additive sequence

A source fixture containing the expected pre-graphics packages (not the
actual Host manifest) resolved the following closure. The actual manifest
may already contain some of these stages, which must be excluded and reused.

1. **Xvnc + renderer smoke (24 new stages in fixture):** bdftopcf, libfontenc,
   mkfontscale, basic-font, xtrans, libX11, libXext, libXfont2, libXrender,
   libjpeg-turbo, libxkbfile, libXxf86vm, libdrm, libxshmfence, LLVM, Mako,
   PyYAML, Mesa, Pixman, Terminus, xkbcomp, xkeyboard-config, TurboVNC,
   mesa-demos.
2. **Terminal (+9):** libICE, libSM, libXt, libXmu, libXpm, libXaw, libXft,
   luit, xterm.
3. **i3 (+16):** Cairo, GLib, libev, libxkbcommon, FriBidi, HarfBuzz,
   Pango, startup-notification, xcb-util-image, xcb-util-renderutil,
   xcb-util-cursor, xcb-util-keysyms, xcb-util-wm, xcb-util-xrm, YAJL, i3.
   Reuse any accepted XCB utility already in the selected generation.
   PCRE2 is inherited in the fixture; otherwise its existing recipe is
   available but requires its selected monthly pin. The i3 text stack may
   need an owner-selected scalable font if Pango does not display the
   selected bitmap font; do not add an unrelated font without evidence.

Prefer one shared additive operation for the chosen groups if practical;
or publish and reuse the first usable Xvnc descendant before xterm/i3.
Every selected new package, including build-only tools, is an explicit
target so it remains in the resulting compiler. Do not include inherited
package names as new targets. A missing path in recorded inherited output
inventory is reported before materialization, not automatically rebuilt.
Verify actual library/header/tool availability inside the chosen root
before proceeding. No extra protected import, filesystem hash pass or TAR.

## Validation and limits

Source-only local tests ran using exact PR56 metadata, pins, filesystem,
licensing, source_provenance and recipe_snapshots modules. The fixture is
not a real native manifest. Eight stdlib tests passed, with four capacity
cases (1, 2, 12 capped at 2, 8 capped at 4); Bash syntax checking of every
resolved command; actual GNU Make recursive jobserver and override refusal; bounded optional PCRE2 fallback;
additive closure, pin mismatch, selected directory reuse refusal, and
missing XCB extension refusal. No companion daemon imports or Host calls.
Full installed producer and upstream archive extraction/configure, link,
ELF/output closure and native acceptance have not been run. Existing
rights HOLD boundaries remain. New archive actual byte/notice inspection
and exact owner-selected graphics lock remain outstanding.

Native acceptance, when separately authorized: direct Xvnc 1920x1080
with existing cookie and private RFB endpoint; keyboard/mouse; disconnect
and reconnect; glxgears -info showing llvmpipe briefly without crash;
xterm normal/bold Terminus and box drawing; i3 startup and ordinary
shutdown. No FPS threshold, hardware GPU, larger Host, xauth wrapper,
standalone Xorg, new controller, or new provenance mechanism.
