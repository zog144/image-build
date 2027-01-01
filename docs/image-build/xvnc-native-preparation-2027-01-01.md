# Post-Mesa virtual-display server recipe preparation — 2027-01-01

## Exact original predecessor readback (supersedes initial missing-manifest HOLD)

The original 17,416,327-byte 77-package manifest was delivered privately by
Work and independently verified by Regular: generation
`34e70673a7dd02a10d32e1ec5f14b92d13e8293274c385168baa88f43d112baf`,
raw SHA-256 `244ad4847c373b2ff6600736cc637abdfc1799c28fbe0f8913668107040b47dc`,
logical manifest identity `caa6328ff1e57c06b0120b3588d63f8c7f43a1f66e23f062122c9666510090eb`.
Two independent Xvnc-only preparations of those original bytes with the
canonical October pin and two jobs produce precisely the previously diagnostic
13 targets, now an actual-manifest selection (90 packages projected).
Inventory `9e60e0375abc33cf9ff0061fd42c736a708aaf4cad768e68a54778f7fe83a938`,
source snapshot identity `11762af46c9330c53c7da5f774728dc4663f3cd167752582e4224bc2ded081be`,
mount modes tmp 0755 and absent X11 mount target default 01777.
The preparation edge explicitly includes the already published llvm-final as
an inherited supplier (llvm-config and Mesa's shared LLVM driver); no rebuild.
Only the report's inherited dependencies and supplier mapping change compared
to the original candidate on the same genuine manifest. All original/resolved
recipe fingerprints, literal commands, source entries and inventory are unchanged.
Perl, OpenSSL, Python and zlib remain supplied by accepted-python-base.
The historical comparison and conditional fixture below are retained as
source review evidence. Native admission remains HOLD until independent
protected custody acceptance and fresh Work opening authorization; no runtime
or native compilation was executed here.


**Source review candidate; native submission HOLD.** The owner selects Xvnc
rather than standalone Xorg following the published 77-package generation
`34e70673a7dd02a10d32e1ec5f14b92d13e8293274c385168baa88f43d112baf`.
Expected manifest SHA-256
`244ad4847c373b2ff6600736cc637abdfc1799c28fbe0f8913668107040b47dc`.
The original 77-package bytes have not been made available to this review yet.
Do not substitute a reconstructed manifest. Work owns the native compiler and
the owner asks to wait for its retained manifest. This document supersedes the
earlier Xvnc dependency count; the existing Fonts/XCB/Mesa custody is unchanged.

## Actual distribution source comparison

* TurboVNC 3.3.1 vendor SRPM (release 20260820) is available from
  [the upstream package repository](https://packagecloud.io/dcommander/turbovnc/packages/rpm_any/rpm_any/turbovnc-3.3.1-20260820.src.rpm?distro_version_id=227).
  Its exact tag resolves to `afb793371a79240171f6eadb7bbcee2aaa422b44`.
  Inspected the original [RPM spec template](https://github.com/TurboVNC/turbovnc/blob/afb793371a79240171f6eadb7bbcee2aaa422b44/release/rpm.spec.in)
  (blob `efdcd2157f9d340ae9e2f0368a8d8779748714b1`).
  It conditions viewer, server, webserver and systemd packaging, runs CMake
  on the bundled X server, and specifies Perl and libjpeg-turbo build
  requirements; the full server package also declares xauth, xkbcomp,
  xkeyboard-config, dbus-launch, and conditional systemd/semanage.
  The Zog foreground server deliberately bypasses the Perl session wrapper
  and its xauth, dbus-launch, systemd, service/polkit and desktop-session
  prerequisites. Root-control owns the Xauthority and Station-access routing.
  The standard vendor RPM is not imported or installed.
* Fedora TigerVNC 1.15.0-10.fc43 exact source-revision
  [60956de213a467392ccf034088eecf3f9918e54b](https://src.fedoraproject.org/rpms/tigervnc/tree/60956de213a467392ccf034088eecf3f9918e54b),
  observed from the [SCM-to-SRPM task](https://openkoji.iscas.ac.cn/koji/taskinfo?taskID=8353122).
  Fedora dist-git raw/blob retrieval failed; no claim to have obtained the
  complete spec bytes. Instead inspected actual spec-expanded
  [build.log](https://openkoji.iscas.ac.cn/kojifiles/work/tasks/3151/8353151/build.log)
  and [builddep/root.log](https://openkoji.iscas.ac.cn/kojifiles/work/tasks/3151/8353151/root.log)
  from the Fedora RISC-V rebuild. It takes separately packaged Xserver source
  21.1.20, copies it into TigerVNC, patches it with xserver21.patch, and
  applies vncsession restore and bin-merge patches, viewer fullscreen fix,
  and Xvnc banner parsing patch. The expanded configure disables Xorg and
  other standalone servers, enables GLX/DRI2/DRI3, disables old DRI, uses
  catalogue and built-ins fonts, /var/lib/xkb, no udev/HAL. Builddep explicitly
  includes the X server source and SDK; those belong to its externally
  patched server and module packaging, not TurboVNC's bundled CMake server.
  Fedora's separate Xorg module/session/viewer targets are not needed.
  This is actual source-build evidence, not a binary RPM dependency list.
* openSUSE Factory's [rev 118, request 1393767, TigerVNC 1.16.1, 2026-11-01](https://www.mail-archive.com/commit@lists.opensuse.org/msg154680.html)
  is a source-control spec diff; it removes obsolete service migration and
  NSS build dependency, retains separate server, module, Java/noVNC
  packaging, and PAM/systemd/firewall infrastructure. Direct current OBS
  complete spec retrieval failed. The archived full original
  [openSUSE Leap 15.1 update tigervnc.14864 spec for 1.9.0](https://www.mail-archive.com/opensuse-commit@opensuse.org/msg211782.html)
  contains actual %prep, %build, server requirements and patches, including
  Xserver-source copy, xserver120.patch, disabled standalone servers,
  GLX/DRI2, XKB output in /var/lib/xkb/compiled and /usr/share/fonts, no
  udev/HAL, xkbcomp/xkeyboard-config/core fonts as runtime requirements.
  SUSE's old patches include framebuffer sizing, key state and VNC viewer,
  stream/pixel-format fixes, TLS and separate Xvnc library. These target a
  different revision and implementation; none can be indiscriminately
  imported. The 1.9 spec is historical, not the entire 1.16.1 spec.
  Current distro spec byte/patch audit remains partial; no runtime
  sufficiency assertion is derived solely from either distribution.

Decision is driven by the exact selected upstream source:
[Unix CMake](https://github.com/TurboVNC/turbovnc/blob/afb793371a79240171f6eadb7bbcee2aaa422b44/unix/CMakeLists.txt),
[Xvnc CMake](https://github.com/TurboVNC/turbovnc/blob/afb793371a79240171f6eadb7bbcee2aaa422b44/unix/Xvnc/CMakeLists.txt),
[server CMake](https://github.com/TurboVNC/turbovnc/blob/afb793371a79240171f6eadb7bbcee2aaa422b44/unix/Xvnc/programs/Xserver/CMakeLists.txt),
[GLX CMake](https://github.com/TurboVNC/turbovnc/blob/afb793371a79240171f6eadb7bbcee2aaa422b44/unix/Xvnc/programs/Xserver/glx/CMakeLists.txt),
[GLX loader](https://github.com/TurboVNC/turbovnc/blob/afb793371a79240171f6eadb7bbcee2aaa422b44/unix/Xvnc/programs/Xserver/glx/glxdricommon.c),
[software GLX screen](https://github.com/TurboVNC/turbovnc/blob/afb793371a79240171f6eadb7bbcee2aaa422b44/unix/Xvnc/programs/Xserver/glx/glxdriswrast.c).
TurboVNC builds Render, XFixes, XV, Xi, Present and GLX within the server;
it needs no separate Xorg nor libXrender client library. Move libXrender to
the existing later Cairo/i3 closure. DRI3 is an optional GPU mechanism and
is OFF; GLX is compiled unconditionally and links OpenGL::GL, dlopens
swrast_dri.so, obtains the DRI core/software extensions and initializes a
screen. No standalone Xorg server/module/SDK, separate GBM package, hardware
drivers, Wayland, viewer, PAM, webserver, systemd service, i3 or xterm.
Keep OpenSSL TLS capability linked directly (not used for RFB None) and the
existing system zlib. TurboJPEG shared API smoke already exists; no NASM
requirement or SIMD change. Pixman and Xfont2 provide server rendering/fonts.
The server's
[SetDefaultFontPath](https://github.com/TurboVNC/turbovnc/blob/afb793371a79240171f6eadb7bbcee2aaa422b44/unix/Xvnc/programs/Xserver/dix/dixfonts.c)
appends built-ins, providing the cursor and fallback fixed font; retain the
previous reviewed misc and Terminus indexed font paths. The
[XKB loader](https://github.com/TurboVNC/turbovnc/blob/afb793371a79240171f6eadb7bbcee2aaa422b44/unix/Xvnc/programs/Xserver/xkb/ddxLoad.c)
falls back to /tmp for writable compiled keymaps; no new persistent XKB
directory. Registry protocol.txt is optional diagnostics (warning only);
bundled server does not install a standalone Xorg registry.

## Preparation and outputs

Original accepted 66-package manifest a3f08e68… has SHA-256
ce81652e74e64eb669dab042a370ef7f306fc62adec891c4d150eb8d505c935c.
It directly verifies that `accepted-python-base` owns Perl, Python, zlib
and the OpenSSL header, pkg-config file and both libssl.so and libcrypto.so
links resolving to .so.4 files. Xvnc-only preparation must not rebuild these.
Add only explicit Perl/OpenSSL aliases through existing root/package owner
checks; no broad fallback. The 11 previously selected Mesa/LLVM stages plus
that membership imply 77 packages, but this arithmetic is only a diagnostic
until the new retained manifest bytes are independently checked. Pending that
check, the candidate orders 13 stages (90 packages after success):

| Stage directory (project/package/…/stages/final) | Pinned source version/archive | Required outputs |
|---|---|---|
| `bdftopcf` | [bdftopcf-1.1.2.tar.xz](https://www.x.org/releases/individual/util/bdftopcf-1.1.2.tar.xz) | `usr/bin/bdftopcf`, `usr/share/licenses/bdftopcf/COPYING` |
| `libfontenc` | [libfontenc-1.1.9.tar.xz](https://www.x.org/releases/individual/lib/libfontenc-1.1.9.tar.xz) | `usr/lib/libfontenc.so`, `usr/lib/pkgconfig/fontenc.pc`, `usr/share/licenses/libfontenc/COPYING` |
| `mkfontscale` | [mkfontscale-1.2.3.tar.xz](https://www.x.org/releases/individual/app/mkfontscale-1.2.3.tar.xz) | `usr/bin/mkfontscale`, `usr/share/licenses/mkfontscale/COPYING` |
| `basic-font` | [font-misc-misc-1.1.3.tar.xz](https://www.x.org/releases/individual/font/font-misc-misc-1.1.3.tar.xz) | `usr/share/fonts/X11/misc/6x13.pcf.gz`, `usr/share/fonts/X11/misc/fonts.dir`, `usr/share/licenses/basic-font/COPYING`, `usr/share/fonts/X11/misc/fonts.alias` |
| `libXfont2` | [libXfont2-2.0.9.tar.xz](https://www.x.org/releases/individual/lib/libXfont2-2.0.9.tar.xz) | `usr/lib/libXfont2.so`, `usr/include/X11/fonts/libxfont2.h`, `usr/lib/pkgconfig/xfont2.pc`, `usr/share/licenses/libXfont2/COPYING` |
| `libjpeg-turbo` | [libjpeg-turbo-3.2.0.tar.gz](https://github.com/libjpeg-turbo/libjpeg-turbo/releases/download/3.2.0/libjpeg-turbo-3.2.0.tar.gz) | `usr/lib/libturbojpeg.so`, `usr/include/turbojpeg.h`, `usr/share/licenses/libjpeg-turbo/LICENSE.md`, `usr/lib/pkgconfig/libturbojpeg.pc` |
| `libxkbfile` | [libxkbfile-1.2.0.tar.xz](https://www.x.org/releases/individual/lib/libxkbfile-1.2.0.tar.xz) | `usr/lib/libxkbfile.so`, `usr/include/X11/extensions/XKBfile.h`, `usr/lib/pkgconfig/xkbfile.pc`, `usr/share/licenses/libxkbfile/COPYING` |
| `pixman` | [pixman-0.46.4.tar.xz](https://cairographics.org/releases/pixman-0.46.4.tar.xz) | `usr/lib/libpixman-1.so`, `usr/include/pixman-1/pixman.h`, `usr/share/licenses/pixman/COPYING`, `usr/lib/pkgconfig/pixman-1.pc` |
| `terminus` | [terminus-font-4.49.1.tar.gz](https://downloads.sourceforge.net/project/terminus-font/terminus-font-4.49/terminus-font-4.49.1.tar.gz) | `usr/share/fonts/X11/terminus/ter-x16n.pcf.gz`, `usr/share/fonts/X11/terminus/ter-x16b.pcf.gz`, `usr/share/fonts/X11/terminus/fonts.dir`, `usr/share/licenses/terminus/OFL.TXT`, `usr/share/licenses/terminus/build-tools-COPYING` |
| `xkbcomp` | [xkbcomp-1.5.0.tar.xz](https://www.x.org/releases/individual/app/xkbcomp-1.5.0.tar.xz) | `usr/bin/xkbcomp`, `usr/share/licenses/xkbcomp/COPYING` |
| `xkeyboard-config` | [xkeyboard-config-2.48.tar.xz](https://xorg.freedesktop.org/archive/individual/data/xkeyboard-config/xkeyboard-config-2.48.tar.xz) | `usr/share/X11/xkb`, `usr/share/xkeyboard-config-2/rules/evdev`, `usr/share/xkeyboard-config-2/symbols/us`, `usr/share/xkeyboard-config-2/keycodes/evdev`, `usr/share/xkeyboard-config-2/types/complete`, `usr/share/xkeyboard-config-2/compat/complete`, `usr/share/licenses/xkeyboard-config/COPYING` |
| `turbovnc` | [turbovnc-3.3.1.tar.gz](https://github.com/TurboVNC/turbovnc/releases/download/3.3.1/turbovnc-3.3.1.tar.gz) | `usr/bin/Xvnc`, `usr/bin/vncserver`, `usr/bin/vncpasswd`, `usr/share/licenses/turbovnc/LICENSE.txt`, `usr/share/licenses/turbovnc/Xserver-COPYING`, `usr/share/licenses/turbovnc/libsha1-COPYING`, `etc/turbovncserver.conf`, `etc/turbovncserver-security.conf`, `usr/share/doc/TurboVNC/LICENSE.txt` |
| `mesa-demos` | [mesa-demos-9.0.0.tar.xz](https://archive.mesa3d.org/demos/mesa-demos-9.0.0.tar.xz) | `usr/bin/glxgears`, `usr/share/licenses/mesa-demos/glxgears.c` |

Canonical October pin: [ff2d274b63e8ea631b1b538634d7e2adb6848309](https://github.com/zog144/image-build/blob/ff2d274b63e8ea631b1b538634d7e2adb6848309/project/pins/2026-10-01/commit-pin.py), SHA-256 `64b3ad0d5b9e0ade2dc62f566d6aae67ea71e68225b2c6b3cc12ed225d8eb61e`. 13/13 selected source lists validated through the actual literal snapshot pin loader. The original archives were verified in the earlier hosted 54-source pass; no new archive download or rights approval claimed here. Existing October pin unchanged.

Synthetic two-job fixture recipe fingerprints and source SHA-256 (diagnostic only, old genuine directory modes 0755/01777; exact 77-package generation is still required):

| Stage | Recipe fingerprint | Source SHA-256 |
|---|---|---|
| bdftopcf-final | `af396d04470ea4e5bb587f8d7df476b4e0c2f69e9dcda35612be1d75a970c074` | `bc60be5904330faaa3ddd2aed7874bee2f29e4387c245d6787552f067eb0523a` |
| libfontenc-final | `7b54c955347e8b08188a20bdaf36b89b44c58a48f67066751445674b21a24661` | `9d8392705cb10803d5fe1d27d236cbab3f664e26841ce01916bbbe430cf273e2` |
| mkfontscale-final | `5127c1d195ab389b5cdd02f27ac3d54c41365c8e374daecee48d60197be1bd72` | `2921cdc344f1acee04bcd6ea1e29565c1308263006e134a9ee38cf9c9d6fe75e` |
| basic-font-final | `88ee5098f7acd559f4eaa29a6d0fb29ae81fe495f2e653262e22a5b946bb2556` | `79abe361f58bb21ade9f565898e486300ce1cc621d5285bec26e14b6a8618fed` |
| libXfont2-final | `8da543c55811c79d2aae68fb557020af4d7991a623124787aff2fdb9d0de4478` | `f042a370666815e7b941e9b7019024755bd1c6c2954afbfa515af378251799e2` |
| libjpeg-turbo-final | `1afa6174dfb653e0b930e5b182da2c7999510412091833a34bb75273106b690a` | `6f30092cef9fb839779646608f4ee14ae3cbac989c47fa05e841b0841f09878e` |
| libxkbfile-final | `7bb895b4bb55c4bb204e6a3f9abf8ad6a212c76d2aa799fdb212888cbb42a762` | `7f71884e5faf56fb0e823f3848599cf9b5a9afce51c90982baeb64f635233ebf` |
| pixman-final | `6872c06cf119bc117169b1d220a0baaa3ddaabb55d40154b96944fb6d61da814` | `a098c33924754ad43f981b740f6d576c70f9ed1006e12221b1845431ebce1239` |
| terminus-final | `f8f6ed860b00647c2e154bd3307535b937f55518d068020763fa48ea647c91b2` | `d961c1b781627bf417f9b340693d64fc219e0113ad3a3af1a3424c7aa373ef79` |
| xkbcomp-final | `24c4ac7dce03a1f540f00a0cec7b6f5591197cd98b00ebb0d23c43f558ef574a` | `2ac31f26600776db6d9cd79b3fcd272263faebac7eb85fb2f33c7141b8486060` |
| xkeyboard-config-final | `d4729dfbb3f522df5bde7c9e2dc0bcd71b3b45e8e317e313582a121c9908c3d3` | `b77041324f0109f77161ee43743fe04baa485866af8460d31e476ad3f7648fd5` |
| turbovnc-final | `bb23507a5850184a51678b6318f2f70a53a30d6539be6cdf2d53fb36167c83ef` | `9be0a0764d89f1a234cad7775ea142a01c0efe198523456899883bd6466691da` |
| mesa-demos-final | `f078a1a47a9c0fab46e6f72d65cf82273dd823c9dbe2870b3abee747974a21ab` | `3046a3d26a7b051af7ebdd257a5f23bfeb160cad6ed952329cdff1e9f1ed496b` |

Fixture inventory identity: `9e60e0375abc33cf9ff0061fd42c736a708aaf4cad768e68a54778f7fe83a938`. Not an independently selected native reference.

After receiving the exact manifest bytes, independently hash and validate
the generation identity, count, package-owned output paths, aliases and
mount modes; select the exact PR57 source revision through Regular custody.
Use the existing source-only preparer:

```sh
sha256sum "$PREDECESSOR_MANIFEST" "$OCTOBER_PIN"
python project/bootstrap/prepare-graphical-recipes.py \
  --project project --predecessor-manifest "$PREDECESSOR_MANIFEST" \
  --generation 34e70673a7dd02a10d32e1ec5f14b92d13e8293274c385168baa88f43d112baf \
  --monthly-pin "$OCTOBER_PIN" \
  --pin-sha256 64b3ad0d5b9e0ade2dc62f566d6aae67ea71e68225b2c6b3cc12ed225d8eb61e \
  --destination "$NEW_EMPTY_RECIPE_PATH" \
  --groups xvnc --effective-processors 2 --jobs-limit 2 > "$SEPARATE_PREPARATION_REPORT"
```

No automatic TAR, no reconstruction, no extra controller interface. Keep
shared development integrity compilation with the published Mesa predecessor
and select all 13 targets (including reusable build-only font utilities).
One additive generation is preferred; font/XKB support may form a separately
useful checkpoint only if Work has a concrete storage/recovery reason.

## Runtime acceptance boundary

Preserve controller-owned foreground direct invocation, no wrapper:
```text
/usr/bin/Xvnc {workspace-display} -geometry 1920x1080 -depth 24
  -auth {workspace-xauthority} -rfbunixpath {workspace-vnc-socket}
  -rfbunixmode 0600 -nolisten tcp -noreverse -securitytypes None
```
The owner approved RFB None only on the private controller Unix socket
behind Station-access authentication. The
[socket implementation](https://github.com/TurboVNC/turbovnc/blob/afb793371a79240171f6eadb7bbcee2aaa422b44/unix/Xvnc/programs/Xserver/hw/vnc/sockets.c)
selects the Unix socket and returns before RFB TCP setup; the
[argument parser](https://github.com/TurboVNC/turbovnc/blob/afb793371a79240171f6eadb7bbcee2aaa422b44/unix/Xvnc/programs/Xserver/hw/vnc/init.c)
rejects negative RFB port, so never use -rfbport -1. Keep X11 cookie,
private /run scaffold, immutable /tmp/.X11-unix target, existing teardown
and 1920x1080 no-remote-resize CC setting. Preserve original authentication
defaults in global configuration; never permit RFB None over TCP. No
controller/interface changes.

New staged verification: inspect direct Xvnc ELF NEEDED entries and dynamic
loader closure for staged Xvnc, xkbcomp, swrast, libGL, libEGL, libgbm and
dri_gbm module. Require driver linkage to shared LLVM; load the actual
swrast object with RTLD_NOW and check the DRI entry symbol; no fabricated
symlink. Check both indexed font directories and every named PCF, fixed
alias, XKB compiled defaults and real keymap compile. Correct basic-font
index to use only the compressed PCF which is actually installed.
No runtime display launch in compilation test. For native acceptance
after publication, launch with the existing controller only, verify Unix
socket and no TCP RFB/X11 listening, cookie and RFB authentication scope,
initial 1920x1080/linkage/font/XKB readiness, then run selected
`/usr/bin/glxgears -info` from an authorized same-Workspace client
(`LIBGL_ALWAYS_SOFTWARE=1`); require llvmpipe renderer and graceful
controller termination/cleanup. No glxinfo/GLU or FPS gate. Xvnc screen
initialization is necessary to prove actual driver ABI and render function.

Hosted status: original pinned Xvnc configure/build/link and -help were
verified on diagnostic dependencies per existing integration record, not the
native successor. New offline regressions 14 graphical + 9 Mesa + 3 Xvnc
passed, including the unchanged Mesa inventory assertion. New actual hosted
keymap compilation produced a nonempty 9852-byte XKM using hosted system
data, and RTLD_NOW resolved the swrast DRI extension symbol from hosted
Mesa. These are diagnostic tests, not the pinned driver/version or actual
77-package runtime check. Full exact native server compile/staged install
and controlled foreground launch remain pending. No native Host operations
were performed.
