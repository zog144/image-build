# Graphical workload: exact-source hosted validation — 2026-12-19

Follow-up to PR57 at `f8bb55ebcf0bef006f590cf6bf5c5b1a7a39a3b7`.
This supersedes the earlier archive-access limitation and the 48-stage synthetic
selection in the [native handoff](graphical-native-handoff-2026-12-19.md).
No native Host operations, controller changes, admission, merge, deployment,
runtime or distribution-rights approval. All tests are in scratch source/build
directories on a hosted executor, with two or fewer compilation jobs. Source
archives, tool installations, upstream bytes and compiled outputs are not added
to the repository.

## Exact inputs and rights

- Compared every selected source identity with the existing candidate monthly-style
  [historical review ledger](https://github.com/zog144/image-build/blob/4945368d8b9856c0d3af39ba8b5045b87d288d66/project/bootstrap/graphics-reconciliation-source-pin.py), SHA-256
  `596b590e2e069dd5bc5d4684ec7d303788b6cb7ddf1ea89bdd91b163b85517e0`.
  **54/54** inputs of the original 48-stage fixture were retrieved through their
  existing URL and matched SHA-256: 50 archives and four existing libX11 patches.
  The reduced 46-stage closure uses 52 of these inputs (48 archives, four
  patches). No source URL, version, digest, patch, or monthly lock was changed.
  This describes the original hosted verification. From December 28 onward the
  [canonical amended October pin](https://github.com/zog144/image-build/blob/ff2d274b63e8ea631b1b538634d7e2adb6848309/project/pins/2026-10-01/commit-pin.py) is the selected source lock; the
  December ledger is not an executable input.
- In particular, all three [LLVM 21.1.6 release assets](https://github.com/llvm/llvm-project/releases/tag/llvmorg-21.1.6)
  and the [Terminus 4.49.1 release archive](https://sourceforge.net/projects/terminus-font/files/terminus-font-4.49/)
  were retrieved and verified. Extracted exact archives for hosted tests, including
  the CMake sibling and third-party sibling. No Git blob or mirror substituted
  for release-archive evidence.
- Matched **79/79** declared original notice members across the final 46-stage
  selection to the actual archives. LLVM evidence expands from five to eleven:
  CMake SPDX-bearing module, SipHash header with attribution, benchmark
  LICENSE/AUTHORS, and both GoogleTest and GoogleMock LICENSE members. Terminus
  adds actual OFL.TXT, separate build-tools COPYING, and README evidence.
  The existing license-schema source bindings were validated; hosted
  `prepare_readability` passed with no mode change on LLVM and Terminus.
  Explicitly excluded benchmark/unittest *builds* do not imply approval to
  redistribute their *source*. All unresolved independent rights statuses remain.
- No native duplicate full-root hashing, rootfs TAR, or new retention or
  provenance mechanism. Archive downloads were isolated to this source test,
  not populated into the native Host cache. Work uses ordinary selected
  acquisition from its archive-mirror/cache or upstream.

## Concrete corrections

| Recipe | Source finding and correction |
| --- | --- |
| LLVM | The exact companion directory layout configured successfully. An actual SipHash.cpp object compiled against the selected companion header. Keep X86 shared libLLVM, RTTI, LLVM tools required by Mesa, and previously narrowed feature selection. |
| Mesa | Exact 25.3.0 option declarations match. Meson global auto-feature disable had silently disabled expat despite the declared dependency. Explicitly enable expat and XML config using the already inherited expat; no added stage. Retain llvmpipe, direct GLX, software DRI, no EGL/GBM/Vulkan/Rusticl. |
| TurboVNC | Exact 3.3.1 CMake options and paths exist upstream. Server-only configure's TurboJPEG link probe succeeds with hosted built 3.2.0. Keep viewer, web server, systemd service, NV-CONTROL, DRI3, bundled zlib-ng and PAM disabled. No separate X server or GPU. |
| xterm | Exact 412 configure supports both --disable-freetype and --disable-luit. Select native UTF-8 plus core ISO10646-1 Terminus bitmap fonts instead of Xft and external legacy encoding translation. Drop libXft and luit from selection (their catalogue recipes/pins remain available). |
| Terminus | Actual configure/build/test/install passed. The font index resolves the selected normal and bold 16-pixel XLFDs. Preserve separately scoped font and build-tool notices. |
| xtrans | Header-only release does not accept --disable-static; remove ignored option and unnecessary libtool cleanup. Hosted all phases pass. |
| libxkbfile | 1.2.0 archive is **Meson only**; no configure script. Correct shared-library build/install, pkgconf probes for kbproto/x11/xproto, explicit selected build-tool edges and actual expected header/pc/library. Check kbproto in inherited Xorgproto outputs without changing its recipe. |
| YAJL | Upstream 2.1.0 defines explicit static and shared libraries, uses CMake 2.6-era policies and obsolete LOCATION calls. BUILD_SHARED_LIBS cannot select only shared output. Build precisely the nine upstream shared-library C sources with the original header/pkg-config templates, preserve upstream soname and public API, install only shared library and development metadata/notices. Bounded JSON parser/SONAME smoke passed. No upstream source patch or new dependency. |
| xkeyboard-config | 2.48 actually invokes Perl xml2lst.pl and Python >=3.11. Make inherited tool edges and paths explicit. Disable optional translation descriptions and already-disabled non-Latin list (keyboard layout data remains intact); exact hosted build/install passes. |
| libxkbcommon | 1.13.2 requires bison >=3.6 and XCB XKB. Explicit inherited tools and metadata; build only two installed shared libs rather than redundant test-internal library, examples and full suite. Bounded selected keymap smoke replaces full suite and requires no X server. Native build/smoke still unobserved. |
| i3 | Exact Meson docs/mans switches and dependency declarations checked. Meson discovered the hosted enclosing repository when generating a release version; isolate Git lookup with GIT_CEILING_DIRECTORIES and require the actual 4.25.1 release fallback. Hosted vcstagger exercise passed; native compilation remains unobserved. |

The actual selected upstream configure/option files across the above and
supporting recipes were inspected. The CMake dynamically generated LLVM
GOLD/LTO/driver tool options were also verified in the resulting CMake cache.
No CMake 2.6 compatibility policy override is added. CC is applied to the
customized graphical recipes; no protected Fonts/initial XCB recipe is changed.

## Hosted execution results

Hosted GNU GCC 14.2.0, CMake 4.4.4, Ninja 1.13.0, Meson 1.10.0;
hosted Python/Perl and isolated scratch DESTDIR. These tools are diagnostic
and are **not** approved replacements for the actual selected native compiler.

| Package or check | Observed result |
| --- | --- |
| Terminus | PASS configure, two-job build, test, install, normal/bold XLFDs and required outputs |
| libjpeg-turbo | PASS configure, two-job build, install, required outputs; newly added bounded RGB TurboJPEG compress/decompress smoke passes |
| xtrans | PASS configure, make, make check, install and required header |
| libdrm | PASS configure, two-job build, feature checks and install including shared library, header and pc |
| YAJL | PASS corrected direct build, JSON parse/version/SONAME test, required installed library links/headers/pc |
| xkeyboard-config | PASS configure, build, install; canonical evdev and US data, absolute /usr/share/X11/xkb symlink verified against its target inside staged root. A host-relative exists() probe alone would wrongly call this symlink missing. |
| LLVM | PASS exact CMake configuration; X86/RTTI/shared settings in cache; actual LLVMSupport SipHash.cpp compilation. Full libraries, tblgen/llvm-config builds, native shared ABI, installed output not established. |
| Mesa | Diagnostic exact-source Meson accepted selected options, found expat and relocated hosted core libdrm 2.4.128, then stopped at no llvm-config. Full configure/build/link/install not established. |
| TurboVNC | Diagnostic exact-source CMake recognized server-only selection and passed TurboJPEG compatibility test (scratch paths overridden solely for test); stopped at missing hosted X11 development header/library. Full server configure/build not established. |
| xterm | Diagnostic configure reached missing hosted Athena -lXaw linkage. Actual corrected flags verified in exact configure --help/generated script; build/install not established. |
| libxkbfile | Diagnostic corrected Meson generated config.h and xkbfile.pc, reached missing hosted kbproto; no compile claimed. |
| i3 | Diagnostic exact Meson reached missing hosted libstartup-notification; separately exercised generated release version fallback without enclosing repository contamination. No actual i3 compile claimed. |
| Recipe regressions | 13/13 passed on actual PR56 loader/pin/license/snapshot code with source fixture. All selected shell syntax, capacity cases, Make recursion, selected pin refusal, predecessor paths, frozen fingerprints, and exact additive boundaries. |

No hardware device, display or actual Workspace session was accessed. Full
native configuration and consumer acceptance remain the later existing Work
responsibility. No new CI workflow, system install, new controller, or
operational prerequisite added.

## Additive sequence and handoff

Verified synthetic fixture includes the accepted Fonts and initial XCB stages,
including inherited image/renderutil, and selected common compiler tools
(including Perl, Python, bison/flex). Count is conditional on the actual
published predecessor membership and outputs. Do not copy this fixture as a
native manifest.

| Boundary | New stages | Ordered sequence |
| --- | ---: | --- |
| Xvnc + renderer | 25 | bdftopcf, libfontenc, mkfontscale, basic-font, xtrans, libX11, libXext, libXfont2, libXrender, libjpeg-turbo, libxkbfile, libXfixes, libXxf86vm, libdrm, llvm, mako, pyyaml, mesa, pixman, terminus, xkbcomp, xkeyboard-config, turbovnc, mesa-demos |
| xterm | 7 | libICE, libSM, libXt, libXmu, libXpm, libXaw, xterm |
| i3 | 14 | cairo, glib, libev, libxkbcommon, fribidi, harfbuzz, pango, startup-notification, xcb-util-cursor, xcb-util-keysyms, xcb-util-wm, xcb-util-xrm, yajl, i3 |

The dependency order is tested for both the combined 46-stage selection and
three additive boundaries. The order above is the descriptive earlier sequence
with optional terminal stages removed; actual sorting may place inherited
tool checks or independent stages differently. The prepare command remains
the same as the native handoff, and its returned ordered targets are authoritative.
Prefer one shared compilation pipeline when first-display publication is not
needed early; otherwise reuse each published descendant. Apply effective
processors 2 and jobs limit 2; preserve the existing development integrity
mode, incremental integration, direct publication and frozen recipe custody.

When the native compiler becomes available, read the actual accepted
post-XCB manifest and owner-approved source lock, materialize a **new** selected
graphical snapshot, review its fingerprints and preflight (including xorgproto
kbproto, selected Perl/Python, and existing XCB GLX/DRI2/DRI3/XKB outputs).
Do not start a new compilation run from this document. No need to wait for
additional architecture or provenance work. The acceptance goal stays direct
Xvnc at 1920x1080 with private RFB, llvmpipe via brief glxgears, xterm with
normal/bold Terminus and native UTF-8, and i3 in the existing Workspace model.
