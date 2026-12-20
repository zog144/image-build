# Graphical source review and native handoff — 2026-12-19

**Updated 2026-12-20.** The [December 19 hosted validation follow-up](graphical-hosted-validation-2026-12-19.md) records historical source-acquisition and configuration results. The current selection and launch contract below reflect the subsequent source changes; no native admission is implied.

**Source-only preparation.** Follow-up to PR57's initial candidate
`cec507dd6d8cc48d2bd0542e18c9fb4971d355b3` on PR56. No native Host request,
deployment, admission, new authority, or merge. Do not substitute this draft
for any selected Fonts or initial XCB recipe directory, including PR51/52
custody. Do not start another historical provenance reconstruction.

## Selected upstream evidence

The existing package source pins are unchanged; the review-only catalogue now
also lists the *existing* libXfixes 6.0.2 selected source identity, not a new
version or replacement. Publisher metadata agrees with the LLVM 21.1.6
(main, CMake and third-party archives), Mesa 25.3.0, TurboVNC 3.3.1 and
Terminus 4.49.1 candidate digests. The source-only connection cannot retrieve
the binary release archives. Preserve the normal digest checks during source
acquisition, without a second independent full-root hash or TAR operation.

- [LLVM release](https://github.com/llvm/llvm-project/releases/tag/llvmorg-21.1.6);
  [Mesa release checksums](https://docs.mesa3d.org/relnotes/25.3.0.html);
  [TurboVNC release](https://github.com/TurboVNC/turbovnc/releases/tag/3.3.1);
  [Terminus upstream](https://sourceforge.net/projects/terminus-font/files/terminus-font-4.49/);
  [MacPorts Terminus source metadata](https://github.com/macports/macports-ports/blob/master/x11/terminus-font/Portfile).
- Read back actual previously successful source verification job logs:
  [LLVM/Mesa/Mesa demos 41310820294](https://github.com/zog144/image-build/actions/runs/41310820294/job/124860612232)
  and [TurboVNC 41500603254](https://github.com/zog144/image-build/actions/runs/41500603254/job/125466770158).
  Matched current original-source digests and all 16 previously recorded
  member declarations across these four packages (5 LLVM, 5 Mesa, 2 Mesa
  demos, 4 TurboVNC). Neither run retains downloadable artifacts.
- Recomputed SHA-256 of six retrieved upstream build files and matched
  historical archive-member evidence: LLVM CMakeLists.txt,
  Mesa meson.options, TurboVNC CMakeLists.txt, unix/CMakeLists.txt,
  unix/Xvnc/CMakeLists.txt, and unix/Xvnc/programs/Xserver/CMakeLists.txt
  (last file bound by the historical recipe integration record). This
  connects static review of those files to the existing selected original
  artifacts. It is not a fresh archive download or complete source audit.
- Exact additional LLVM source review:
  [top-level CMake](https://github.com/llvm/llvm-project/blob/llvmorg-21.1.6/llvm/CMakeLists.txt),
  [tool macros](https://github.com/llvm/llvm-project/blob/llvmorg-21.1.6/llvm/cmake/modules/AddLLVM.cmake),
  [LLVMSupport](https://github.com/llvm/llvm-project/blob/llvmorg-21.1.6/llvm/lib/Support/CMakeLists.txt),
  [SipHash header](https://github.com/llvm/llvm-project/blob/llvmorg-21.1.6/third-party/siphash/include/siphash/SipHash.h).
  CMake companion supplies LLVMVersion.cmake; third-party companion
  supplies SipHash used by LLVMSupport even with test/benchmark directories
  disabled. Header identifies adapted SipHash authors and LLVM license.
  Inspect actual two companion archives, CMake source notices and SipHash
  applicable scope before rights acceptance; do not record Git file hashes
  as original archive-member hashes.
- Terminus corroboration from the
  [initial secondary source import](https://github.com/mikebeaton/terminus-font-4.49.1/tree/2e5e2b865ca91c30d6b022b32a20fe6463cd1661)
  (secondary source, not the release archive): Makefile defaults python3,
  install-pcf installs compressed ISO10646-1 PCFs, configure supports
  --x11dir, README distinguishes OFL font from GPL build tools. Preserve
  both OFL.TXT and separately labeled COPYING from the original archive.
  Actual font, configure/build members and notice hashes are outstanding.
  Do not substitute the fork or an OpenType conversion.
- All existing rights HOLD declarations remain. No publication or
  redistribution approval inferred from technical archive verification.

## Reduced compilation and concrete compatibility corrections

- LLVM: preserve X86 shared libLLVM, RTTI and tblgen, headers and LLVM CMake
  configuration. Disable unrelated utilities, docs, runtimes, default tools,
  LTO/gold, libxml2, libpfm and Z3; remove obsolete terminfo option. Upstream
  `add_llvm_tool` with LLVM_BUILD_TOOLS=OFF both excludes default builds and
  omits automatic tool installation. Explicitly build and install llvm-config
  and llvm-tblgen; retain LLVM_INCLUDE_TOOLS=ON for the shared LLVM target.
  Verify LLVM module linking query required by Mesa. Keep all LLVM library
  components rather than guessing a fragile subset. No measured time saving
  or upstream native configure/build claimed; this is a narrower candidate.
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
   now supplies the X11 target. No persistent /run files or new scaffold.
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
   `/usr/bin/Xvnc {workspace-display} -geometry 1920x1080 -depth 24 -auth {workspace-xauthority} -rfbunixpath {workspace-vnc-socket} -rfbunixmode 0600 -nolisten tcp -noreverse`.
   These are discrete argv entries (no shell). Administrator retains selection
   of compatible VNC security policy; the X cookie is **not** RFB
   authentication. Do not assume or force SecurityTypes=None. The actual
   trusted proxy, launch definition, installed revisions, and existing
   credential policy are still to be verified by Work.
5. Launch xterm and then i3 as existing Workspace clients with controller
   supplied DISPLAY/XAUTHORITY and same desktop identity. Avoid adding a
   session manager. Invoke xterm as /usr/bin/xterm -u8, then /usr/bin/i3 -c
   /etc/i3/zog-workspace.conf. The first-party i3 config selects a core Terminus
   font, preserves Mod1 navigation, and does not run an external launcher/status
   command or session helper; upstream configs remain available. Actual rendering
   is empirical; choose a scalable font only if evidence shows one needed.

## Native handoff — not an instruction to execute now

Read actual published post-XCB manifest, exact compiler/producer revision,
selected monthly catalogue and recipe source identities from Work. Candidate
monthly-style pin SHA-256:
`596b590e2e069dd5bc5d4684ec7d303788b6cb7ddf1ea89bdd91b163b85517e0`.
This ledger is source-review only, not the owner-selected monthly pin.
Read back XCB and Fonts outputs, including the DRI2 extension added to the
preflight. Resolve missing paths precisely rather than rebuilding inherited
packages. Existing 2-vCPU Host: effective processors 2 and jobs limit 2
unless independently measured capacity is lower.

**Later, after separate authorization**, use the existing installed
Image-build context with a reviewed source checkout and selected inputs:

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

The unchanged candidate monthly-style ledger binds all 54 verified inputs;
52 are in the 46-stage closure when the fixture includes the existing PCRE2
and both initial XCB utilities. The actual monthly pin remains owner-selected.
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
then i3 and normal resource release. Hold on concrete failures; no hardware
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

11 local source tests passed with the exact PR56 loader, pin, metadata,
filesystem, licensing and snapshot modules in an isolated source fixture:
four capacity cases, shell syntax, GNU Make recursive guard, PCRE2 fallback,
pin and inherited paths rejection, controlled mount-target-mode materialization,
reproducible identical snapshot and distinct fingerprints for changed
capacity. Actual output paths, configure/link, archive extraction, producer
deployment, controller recovery replay, rights review and runtime acceptance
remain unobserved. Snapshot reproducibility test does not simulate a live
controller resume. No full installed producer or native Host operations.
