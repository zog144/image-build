# Graphical source review and native handoff — 2026-12-19

**Updated 2026-12-22.** Current launch selection and post-XCB compilation
boundaries below. Historical [hosted validation follow-up](graphical-hosted-validation-2026-12-19.md)
records prior acquisition and configuration tests. No native admission is implied.

**Source-only preparation.** Follow-up to PR57's initial candidate
`cec507dd6d8cc48d2bd0542e18c9fb4971d355b3` on PR56. No native Host request,
deployment, admission, new authority, or merge. Do not substitute this draft
for any selected Fonts or initial XCB recipe directory, including PR51/52
custody. Do not start another historical provenance reconstruction.

## Selected upstream evidence

The [historical December 1 review candidate ledger](https://github.com/zog144/image-build/blob/4945368d8b9856c0d3af39ba8b5045b87d288d66/project/bootstrap/graphics-reconciliation-source-pin.py) remains available byte-identically in Git history:
`596b590e2e069dd5bc5d4684ec7d303788b6cb7ddf1ea89bdd91b163b85517e0`.
The ledger contains 57 input declarations, of which three (PCRE2, XCB image
and renderutil) belong to the inherited fixture. Rehashed all 54 downloaded
original inputs in hosted scratch on December 22: 50 archives and four libX11
patches. 52/54 are selected by the 46-stage closure; the two unused sources
are luit and libXft. No archive, digest or source pin changed. Source cache is
hosted only, not native prepositioning. All three LLVM 21.1.6 assets and
Terminus 4.49.1 are among the verified inputs. Use ordinary source acquisition.

The [canonical October pin](https://github.com/zog144/image-build/blob/ff2d274b63e8ea631b1b538634d7e2adb6848309/project/pins/2026-10-01/commit-pin.py) at exact revision
`ff2d274b63e8ea631b1b538634d7e2adb6848309` is now the one active source lock.
Byte SHA-256: `64b3ad0d5b9e0ade2dc62f566d6aae67ea71e68225b2c6b3cc12ed225d8eb61e`; logical identity:
`af13c69b3fbd0deb0e494ec4ff3c9724ec44080b50052431afb211c39f73fd98`.
It includes all 51 graphical stage source lists (15 existing, 36 added)
and preserves the 139 original recipe mappings. No new monthly version.
Existing Fonts/XCB captured source custody and pins remain unchanged.
All 84 applicable original notice members were verified in the previous hosted
pass, including LLVM companion and Terminus font/build-tool notices. Independent
rights HOLD remains; technical source verification is not redistribution approval.
See the hosted validation follow-up for detailed original source and notice evidence.

## Reduced compilation and concrete compatibility corrections

- LLVM: preserve X86 shared libLLVM, RTTI and tblgen, headers and LLVM CMake
  configuration. Disable unrelated utilities, docs, runtimes, default tools,
  LTO/gold, libxml2, libpfm and Z3; remove obsolete terminfo option. Upstream
  `add_llvm_tool` with LLVM_BUILD_TOOLS=OFF both excludes default builds and
  omits automatic tool installation. Explicitly build and install llvm-config
  and llvm-tblgen; retain LLVM_INCLUDE_TOOLS=ON for the shared LLVM target.
  Verify LLVM module linking query required by Mesa. Keep all LLVM library
  components rather than guessing a fragile subset. No measured native time saving claimed. Hosted pinned
  llvm-config now builds
  and reports 21.1.6, X86, RTTI YES; full shared libLLVM remains unbuilt.
- Mesa: [exact build source](https://github.com/chaotic-cx/mesa-mirror/blob/f7aeb0d677e71b68bf2ea04b07c0b7274451deab/meson.build#L2207-L2224)
  puts Xfixes and XCB DRI2 in GL private requirements. Reuse the already
  authored PR56 libXfixes recipe if not inherited; require its header/library/pc.
  Check inherited XCB DRI2 in addition to DRI3/present, and glproto, bison,
  flex, cmake/ninja/meson/pkgconf at the selected compiler boundaries. No
  XCB recipe edit/rebuild. Explicitly empty Vulkan layers, tools and video
  codecs; disable rusticl while retaining LLVM draw, X11 DRI and llvmpipe.
  Check static pkg-config dependency metadata (not a static GL build).
- [TurboVNC install source](https://github.com/TurboVNC/turbovnc/blob/3.3.1/unix/CMakeLists.txt#L119-L124)
  emits two /etc configuration files, not merely usr. Explicitly select
  /etc and retain the two upstream files. Align integration flags with actual
  XKB/font paths. Provide empty immutable /tmp/.X11-unix mount target as a
  package output. Resolve its directory and parent modes from the selected
  predecessor inventory (default 01777 only if absent), reject redirection
  or existing contents, do not replace existing directory permissions.
  Actual runtime mount remains Box-control-owned.
- [i3 source](https://github.com/i3/i3/blob/4.25.1/meson.build#L595-L605)
  installs config/config.keycodes into sysconfdir/i3. Explicit /etc output
  policy, require those files and i3-sensible-terminal. No extra launch
  menu, status service or font introduced. [xterm Makefile](https://github.com/ThomasDickey/xterm-snapshots/blob/xterm-412/Makefile.in)
  confirms ordinary install excludes install-ti and install-full, preserving
  inherited terminfo ownership. xterm core bitmap font resources remain.
- Only the existing source snapshot helper and normal package declarations
  are used. CC customization applied; no new runner, controller, provenance,
  rootfs rebuild or hash policy.

## Workspace interface readback (non-live)

Inspected exact unstable commits:
[Box-control 73d64fb8](https://github.com/zog144/box-control/tree/73d64fb8b643e27667ac719080a37913c008b5dd),
[Root-control 846a76b4](https://github.com/zog144/root-control/tree/846a76b4c9f281af47e89a92916631ccb02005a5),
[Station-access 287b2dd8](https://github.com/zog144/station-access/tree/287b2dd8972db1606ab4b7550c7a27ddf03de0c0).
These are inspection snapshots, not installed-runtime assertions.

1. Box-control's [desktop contract](https://github.com/zog144/box-control/blob/73d64fb8b643e27667ac719080a37913c008b5dd/docs/box-control/WORKSPACE-APPLICATIONS.md#L76-L110)
   uses an administrator-defined single foreground program, nonpersistent
   desktop, multi-instance and externally controlled. Entire argument tokens
   resolve display, Xauthority and private VNC socket. Its
   [mount validator](https://github.com/zog144/box-control/blob/73d64fb8b643e27667ac719080a37913c008b5dd/box-control/src/zog/box_control/mounts.py)
   specifically requires immutable /tmp/.X11-unix without redirection;
   /run is the controller's private runtime scaffold. This is why the recipe
   supplies the X11 target. No persistent /run files or new scaffold.
2. [Root-control](https://github.com/zog144/root-control/blob/846a76b4c9f281af47e89a92916631ccb02005a5/src/zog/root_control/workspace.py#L65-L93)
   writes the per-desktop cookie and private directories. Readiness verifies
   X11 cookie authentication, RFB banner, socket peer identity/cgroup and
   network namespace. Do not use the Perl vncserver wrapper, xauth, TCP RFB,
   a second cookie, or a separate controller.
3. [Station-access](https://github.com/zog144/station-access/blob/287b2dd8972db1606ab4b7550c7a27ddf03de0c0/src/zog/station_access/services/controller_workspaces.py#L69-L88)
   accepts only the controller-returned Unix endpoint in Workspace v1.
   [VNC grants](https://github.com/zog144/station-access/blob/287b2dd8972db1606ab4b7550c7a27ddf03de0c0/src/zog/station_access/services/vnc.py#L76-L127)
   bind an expiring token to the active runtime/endpoint; browser uses noVNC
   scale mode and never gets authority files or chooses host socket paths.
   Existing trusted proxy must have appropriate access to the 0700 runtime
   directory and 0600 socket; verify real account/access path before launch.
   Do not loosen permissions, expose TCP, introduce a new account or change
   authentication to make a smoke test pass.
4. TurboVNC 3.3.1 [Xvnc man page](https://github.com/TurboVNC/turbovnc/blob/3.3.1/unix/Xvnc/programs/Xserver/Xvnc.man.in)
   and [sockets.c](https://github.com/TurboVNC/turbovnc/blob/3.3.1/unix/Xvnc/programs/Xserver/hw/vnc/sockets.c)
   confirm `-rfbunixpath` selects Unix socket and bypasses TCP;
   `-rfbport -1` is rejected by [init.c](https://github.com/TurboVNC/turbovnc/blob/3.3.1/unix/Xvnc/programs/Xserver/hw/vnc/init.c).
   The inspected Station-access legacy launcher declaration is explicitly
   noninstallable and references a not-yet-supplied wrapper. Prefer direct
   executable under the existing desktop contract, with argv tokens:
   `/usr/bin/Xvnc {workspace-display} -geometry 1920x1080 -depth 24 -auth {workspace-xauthority} -rfbunixpath {workspace-vnc-socket} -rfbunixmode 0600 -nolisten tcp -noreverse -securitytypes None`.
   These are discrete argv entries (no shell). User explicitly approved
   Station-access-only authentication on December 22, exclusively on the
   controller-private Unix endpoint, never TCP. Xauthority remains mandatory
   for X11. Existing proxy must be privately authorized; no arbitrary
   same-UID access, permission relaxation or TCP fallback. The recipe enables
   upstream `no-remote-resize` in its installed security config (CC), without
   changing upstream allowed security types. Viewer resize is prohibited;
   this is not a local X11 RandR security boundary. Actual socket, route and
   browser acceptance remain Work's ordinary authorized operations.
5. Launch i3 and then xterm as existing Workspace clients with controller
   supplied DISPLAY/XAUTHORITY and same desktop identity. Avoid adding a
   session manager. Invoke /usr/bin/i3 -c /etc/i3/zog-workspace.conf, then
   /usr/bin/xterm -u8. The first-party i3 config selects a core Terminus
   font, preserves Mod1 navigation, and does not run an external launcher/status
   command or session helper; upstream configs remain available. Actual rendering
   is empirical; choose a scalable font only if evidence shows one needed.

The source-only [Station-access PR32](https://github.com/zog144/station-access/pull/32)
contains the [exact reviewed launch/termination procedure and declaration generator](https://github.com/zog144/station-access/tree/31e95c4dc7c9fd499228d45bb4ce0a6ca07c1095/integration/graphical-workspace).
Two offline tests pass with the exact Box-control parser. No installed identity or
actual proxy access is asserted.

## Native handoff — not an instruction to execute now

Read actual published post-XCB manifest, exact compiler/producer revision,
selected monthly catalogue and recipe source identities from Work. Retrieve
the exact canonical October pin from the owning unstable revision above.
No independent December monthly lock is used.
Read back XCB and Fonts outputs, including the DRI2 extension added to the
preflight. Resolve missing paths precisely rather than rebuilding inherited
packages. Existing 2-vCPU Host: effective processors 2 and jobs limit 2
unless independently measured capacity is lower.

**Immediate next batch is Mesa/LLVM only.** Prepare against the actual post-XCB
manifest, with the canonical October pin obtained separately from the owning
branch. Set `APPROVED_MONTHLY_PIN` to that exact file and
`APPROVED_MONTHLY_PIN_SHA256` to its fixed digest above. Use an unused
snapshot directory and separate report; the report includes the raw manifest
SHA-256, logical manifest identity, predecessor/successor membership counts,
source pin and resolved recipe/inventory identities. Preparation is not submission.

```sh
python project/bootstrap/prepare-graphical-recipes.py \
  --predecessor-manifest "$SELECTED_MANIFEST" \
  --generation "$SELECTED_GENERATION" \
  --monthly-pin "$APPROVED_MONTHLY_PIN" \
  --pin-sha256 "$APPROVED_MONTHLY_PIN_SHA256" \
  --destination "$NEW_SNAPSHOT_DIRECTORY" \
  --groups mesa --effective-processors 2 --jobs-limit 2 > "$SEPARATE_PREPARATION_REPORT"
```

The optional independently useful LLVM-only publication uses `--groups llvm`;
then use a new actual LLVM successor manifest for the remaining Mesa selection.
Do not include TurboVNC, xterm or i3 in the immediate batch.

**Later only, after separate authorization**, the wider graphical preparation
can use the existing installed Image-build context and the same canonical pin:

```sh
python project/bootstrap/prepare-graphical-recipes.py \
  --predecessor-manifest "$SELECTED_MANIFEST" \
  --generation "$SELECTED_GENERATION" \
  --monthly-pin "$APPROVED_MONTHLY_PIN" \
  --pin-sha256 "$APPROVED_MONTHLY_PIN_SHA256" \
  --destination "$NEW_SNAPSHOT_DIRECTORY" \
  --groups xvnc xterm i3 \
  --effective-processors 2 --jobs-limit 2 > "$SEPARATE_PREPARATION_REPORT"
```

Never write the report into the frozen snapshot. Validate its ordered targets,
predecessor identity, selected pin and recipe/directory fingerprints using
the actual custody path from PR52/accepted producer; reuse the identical
snapshot and limit on resume instead of re-materializing. For earlier
first-display publication select only `--groups xvnc`; later resolve the
actual descendant before selecting xterm/i3. Keep one protected import per
shared pipeline, incremental integration, development integrity policy, and
direct publication. No new root hashes or rootfs TAR. Existing native Work
submits/publishes through its authorized API, not this source script.

Synthetic fixture with accepted XCB image/renderutil and common compiler tools
inherited resolves **46** new stages (25 Xvnc + renderer, 7 terminal, 14 i3).
Exact ordered fixture:
- xvnc: bdftopcf, libfontenc, mkfontscale, basic-font, xtrans, libX11, libXext,
  libXfont2, libXrender, libjpeg-turbo, libxkbfile, libXfixes, libXxf86vm,
  libdrm, libxshmfence, llvm, mako, pyyaml, mesa, pixman, terminus, xkbcomp,
  xkeyboard-config, turbovnc, mesa-demos.
- xterm: libICE, libSM, libXt, libXmu, libXpm, libXaw, xterm.
- i3: cairo, glib, libev, libxkbcommon, fribidi, harfbuzz, pango,
  startup-notification, xcb-util-cursor, xcb-util-keysyms, xcb-util-wm,
  xcb-util-xrm, yajl, i3.

The amended canonical October pin binds all 54 verified inputs;
52 are in the 46-stage fixture closure when PCRE2 and both additional XCB
utilities are inherited. Actual membership controls the later Work selection.
If the graph selected for Work differs, use actual dependency-sort output.
The synthetic PCRE2 fallback remains bounded. Verify inherited /usr/bin/m4
(Bison invokes it), Perl (i3 parser generation), and the other declared tools
without adding stages. Mesa must publish /usr/include/GL/internal/dri_interface.h
and /usr/lib/pkgconfig/dri.pc as well as swrast_dri.so and libGL; TurboVNC
consumes the DRI header from the selected predecessor. Validate configuration probes
before investing in large LLVM/Mesa builds; do not rerun full upstream
test suites simply as another admission mechanism. Preserve the ordinary
selected command and acquisition evidence.

Acceptance is exactly the original first Workspace goal:
(1) direct Xvnc, 1920x1080, private RFB and actual cookie; (2) authenticated
Station-access/noVNC window and input, reconnect same session; (3) briefly
run glxgears -info, establish llvmpipe and in-root GL/LLVM/DRI library origins
(no performance threshold); (4) xterm Terminus normal/bold and box drawing,
under i3, then normal resource release. Hold on concrete failures; no hardware
GPU, separate X server, GLU, new proxy, or larger Host prerequisite.

## Workspace consumer contract

Use existing Box-control Workspace desktop and client declarations. Xvnc is
the desktop executable; no vncserver wrapper, session manager, systemd service,
GPU device, or additional graphical server. Station-access should use the
existing authorized client-launch path, not spawn applications directly.

| Item | Expected path or value |
| --- | --- |
| Desktop server | /usr/bin/Xvnc, discrete argv from step 4 |
| Terminal | /usr/bin/xterm -u8, /usr/share/X11/app-defaults/XTerm (normal/bold and UTF-8 subresources) |
| Window manager | /usr/bin/i3 -c /etc/i3/zog-workspace.conf |
| Software OpenGL | /usr/lib/libGL.so.1, /usr/lib/dri/swrast_dri.so, /usr/lib/libLLVM.so; diagnostic /usr/bin/glxgears -info |
| Core font directories | /usr/share/fonts/X11/misc and /usr/share/fonts/X11/terminus (indexed PCFs) |
| Keyboard | /usr/bin/xkbcomp, /usr/share/xkeyboard-config-2/rules/evdev and symbols/us, /usr/share/X11/xkb in-root compatibility link |
| X11 | /tmp/.X11-unix (real image directory, 1777), per-Workspace writable socket attachment |
| Controller-owned | /run/zog-workspace/Xauthority (0600), /run/zog-workspace/vnc.sock (0600), DISPLAY, XAUTHORITY |
| Server security | /etc/turbovncserver-security.conf and existing administrator-approved RFB authentication policy |

Use the already existing private temporary directory facility for writable
X11 lock and compiled XKB temporary output (Xvnc falls back to /tmp).
Do not make the image writable or add a shared /tmp mount. Verify the actual
systemd mount ordering and endpoint ownership at the ordinary runtime
acceptance boundary. The image provides only real directory targets; /run is
the controller's private runtime scaffold. The Desktop and clients must
share the X11 endpoint with the supplied identity/cookie, not the Host X server.
The Station-access RFB proxy consumes the controller-published private Unix
endpoint and readiness/grant; the browser never needs a direct socket path.
Use the selected UTF-8 locale where available; -u8 sets xterm encoding.
For the first renderer check, use the selected image's GLX and software
libraries; no GPU or runtime environment architecture change.

## Tests and limits

14 local source tests passed with the exact PR56 loader, pin, metadata,
filesystem, licensing and snapshot modules in an isolated source fixture:
four capacity cases, shell syntax, GNU Make recursive guard, PCRE2 fallback,
pin and inherited paths rejection, controlled mount-target-mode materialization,
reproducible identical snapshot and distinct fingerprints for changed
capacity; actual materialization of each 25/7/14-stage boundary with the
exact loader at effective 8/jobs-limit 2 verifies distinct selections, 52
source inputs, no inherited rebuild and unchanged ordering. Synthetic
successor manifests are not native generation records. The 120-second
bounded LLVM resume finished 108/108 remaining llvm-config build commands
(two jobs), reporting 21.1.6 / X86 / YES; no complete shared LLVM or pinned
Mesa shared-driver link claim. Hosted Xvnc help confirmed exact options.
Applying the exact CC policy commands to its previously installed upstream
configuration changed only the commented no-remote-resize directive. Prior
hosted builds and notice checks remain as recorded; no RFB/X11 runtime,
producer deployment, controller recovery replay or live acceptance claim. Snapshot reproducibility does not simulate a live controller resume. No full installed producer or native Host operations.

## Offline regression against the canonical pin (December 29)

Retrieve the exact canonical October pin at the immutable revision above; do not
copy its contents into this recipe branch or fetch a moving head. Tests require
its exact byte digest and logical identity, and refuse an absent or substituted
fixture. With the reviewed installed loader available in Python:

```sh
ZOG_GRAPHICAL_MONTHLY_PIN="$APPROVED_MONTHLY_PIN" \
  python -m unittest discover -s tests -p test_mesa_selection.py -v
```

The seven Mesa source tests use explicitly synthetic predecessors, checking the
11 stages/17 inputs, 16 expected inherited dependency IDs, reproducible two-job
fingerprints/inventory, lower job limit, optional LLVM boundary, and refusal
of a different month, wrong source digest, missing tools or packages, duplicate
paths and mismatched generation identity. The broader 14 source regressions
also pass with the canonical October pin and reviewed PR60/PR61 loader.

The actual 66-member imported compiler manifest disclosed that five historical
dependency IDs (bison-native-environment, flex-final, python-final, expat-final
and zlib-native-environment) are supplied by accepted-python-base rather than
separate package entries. The selector now resolves only those explicit
capabilities when absent as individual entries and only after verifying matching
owned and composed output rows, including in-root symlink targets and executable
tool modes. It records logical requirements and their actual suppliers separately;
it does not alter the predecessor or invent membership. Synthetic regression
covers this layout and refuses unowned, missing, inconsistent, dangling,
non-executable or duplicate recorded outputs. The local diagnostic against the
actual retained manifest resolves the same 11 targets and original/resolved
fingerprints and two-job inventory, with 66 to 77 projected membership. The
private manifest is not a repository fixture. Independently accepted custody and
fresh reference/selected preparation under existing authority remain necessary;
in-root LLVM/Mesa compilation and linking have not run.

## LLVM 21.1.6 shared-library verification sequencing (December 31)

Native Work inspection of the retained 029feb3f attempt reports that all 1,872
LLVM build steps succeeded; the monolithic ELF libLLVM.so.21.1 and build-tree
libLLVM.so link exist, but libLLVM-21.so is absent before install.
llvm-config --shared-mode returned static; --link-shared failed on the
missing libLLVM-21.so. This matches the exact upstream
[llvm-shlib CMake target](https://github.com/llvm/llvm-project/blob/llvmorg-21.1.6/llvm/tools/llvm-shlib/CMakeLists.txt)
and [llvm-config implementation](https://github.com/llvm/llvm-project/blob/llvmorg-21.1.6/llvm/tools/llvm-config/llvm-config.cpp):
the compatibility alias is installed, not created in the build tree.
Keep both monolithic LLVM dylib options enabled; do not enable
BUILD_SHARED_LIBS or substitute static linkage. Keep the default build and
explicit two-job llvm-config/tblgen targets.

Test the versioned ELF, its DYN type, SONAME and build-tree libLLVM.so
target before install. After CMake staged installation and explicit tool
installation, require both installed library names to resolve to the staged
versioned object; require staged llvm-config's libdir to identify the staged
library directory, shared-mode to be shared, and the exact existing Mesa
component query to emit -lLLVM-21. Do not manufacture the compatibility link.
Both strict checks must pass before integration; Mesa's own inherited in-root
shared-mode check and shared-llvm=enabled remain unchanged.

The actual retained 66-member manifest was used for a new offline diagnostic:
same 11 stages, 17 October pin source inputs, two jobs, projected 77 members;
only llvm-final/build.py differs in the selected snapshot. New inventory
identity f7892da2267f060d3fc1f8dd858fcb6a7cea2bdac687f6b55fe7a411b5bb8b38.
Eight Mesa source regressions and fourteen broader source regressions pass,
including exact staged-verification ordering and bash syntax. This is not
a native corrected install or runtime acceptance. Do not edit an admitted
frozen snapshot to force continuation; Regular and Work must reconcile
the exact new recipe/custody with the retained failed attempt under existing
authority. Preserve the already built LLVM objects and seven integrations
pending that recovery decision.

## Mesa 25.3.0 DRI loader, GBM and EGL correction (January 1)

Work reports that all 1,064 Mesa build steps completed, but staged installation
failed the swrast_dri.so check. This is a missing configuration-selected
target, not a missing GBM source package. At upstream exact commit
[f7aeb0d677e71b68bf2ea04b07c0b7274451deab](https://github.com/chaotic-cx/mesa-mirror/tree/f7aeb0d677e71b68bf2ea04b07c0b7274451deab),
[src/meson.build](https://github.com/chaotic-cx/mesa-mirror/blob/f7aeb0d677e71b68bf2ea04b07c0b7274451deab/src/meson.build)
selects dril only with Gallium and GBM; the llvmpipe selection makes
with_gallium_swrast true. The
[dril target](https://github.com/chaotic-cx/mesa-mirror/blob/f7aeb0d677e71b68bf2ea04b07c0b7274451deab/src/gallium/targets/dril/meson.build)
installs swrast_dri.so as an alias of the actual libdril_dri.so.
[dril_target.c](https://github.com/chaotic-cx/mesa-mirror/blob/f7aeb0d677e71b68bf2ea04b07c0b7274451deab/src/gallium/targets/dril/dril_target.c)
also dynamically opens libEGL.so.1, so ELF DT_NEEDED alone cannot establish
that EGL exists.

Enable gbm and egl expressly with libgbm-external=false. Keep GLVND disabled
(the direct libEGL.so.1 provider is needed), desktop OpenGL, X11, DRI GLX,
llvmpipe, shared LLVM, expat/xmlconfig, auto_features=disabled and no fallback.
The upstream EGL branch requires existing X11/XCB/GLX, libdrm and the in-tree
GBM; the backend's extra Wayland requirements only apply with Wayland
selected. Existing libdrm, X11/XCB randr/xfixes/shm/present/dri3,
xshmfence, expat, zlib (explicit enabled default), libc and LLVM satisfy the
necessary source dependency closure. GLES, Wayland, Vulkan, hardware
drivers, GLVND, zstd and display-info are not required; libudev and
xcb-keysyms are optional probes (do not add additional stages).
No GPU, /dev/dri device or new runtime prerequisite is introduced.

Fedora [25.3.6 DRI outputs](https://packages.fedoraproject.org/pkgs/mesa/mesa-dri-drivers/fedora-43-updates.html)
include the DRI loader, swrast alias, GBM backend and Gallium DSO; its
separate GBM and EGL binary RPMs are built from the same Mesa source.
openSUSE [Mesa-dri 26.2.5](https://www.rpmfind.net/linux/RPM/opensuse/tumbleweed/x86_64/Mesa-dri-26.2.5-1.1.x86_64.html)
likewise provides libdril_dri.so and versioned libgallium; that later
version is a comparison, not validation of the exact 25.3.0 pin.

Before integration require actual staged libGL.so.1, dri/swrast_dri.so
resolving to dri/libdril_dri.so (with defined swrast driver entry point),
libgallium-25.3.0.so, libgbm.so.1, gbm/dri_gbm.so, libEGL.so.1 and their
development links, headers and metadata. Require ELF DYN, Gallium's actual
DT_NEEDED libLLVM.so.21.1 and in-root dynamic-loader --list closure for all
seven DSOs: staged Mesa plus inherited /usr/lib, no ambient LD_* or cache,
no missing library, no substituted Mesa or LLVM. Explicitly check EGL
and GBM backend separately because dlopen paths are not DT_NEEDED.
The existing renderer/runtime smoke remains native validation, not claimed
from these checks.

Actual 66-package predecessor offline preparation reproduces 11 stages,
17 sources, two jobs, 66→77. Only mesa-final/build.py and
mesa-final/produce-manifest.py differ from the accepted LLVM correction.
New inventory e1ddc04bada6128c7e736a749ea2d65061efa4012fd35276162d838abd0c1f71;
original Mesa fingerprint ca038e493588848cfbf74b9b994e4b8a8eee158b1f242cdd7ca55788950baafb;
resolved Mesa fingerprint 25c488ed38540105107568d9c5a6c8c6cde92427810564f38e7c04cfc4ec3daa.
Nine focused Mesa and fourteen broader source tests pass, including a hosted
synthetic ELF graph with a real loader and negative missing-driver, EGL,
GBM plugin, transitive dependency and missing shared-LLVM-link tests.
No corrected native configure/build/install or actual renderer acceptance.
Do not modify the previously frozen failed selection. Regular must reconcile
exact custody and Work must preserve retained completed package integrations
and native evidence under the existing supported recovery authority.
