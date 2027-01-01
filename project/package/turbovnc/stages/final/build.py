# Data only; parsed with ast.literal_eval.
{'configure': [['/bin/bash',
                '-eu',
                '-o',
                'pipefail',
                '-c',
                'test -f /usr/include/turbojpeg.h\n'
                'test -e /usr/lib/libturbojpeg.so\n'
                'test -e /usr/lib/dri/swrast_dri.so\n'
                'test -e /usr/lib/dri/libdril_dri.so\n'
                'test -e /usr/lib/libLLVM.so\n'
                'test "$(llvm-config --version)" = 21.1.6\n'
                'test "$(llvm-config --shared-mode)" = shared\n'
                'test -e /usr/lib/libgallium-25.3.0.so\n'
                'test -e /usr/lib/libEGL.so.1\n'
                'test -e /usr/lib/libgbm.so.1\n'
                'test -e /usr/lib/gbm/dri_gbm.so\n'
                'test -f /usr/include/GL/internal/dri_interface.h\n'
                'test -x /usr/bin/xkbcomp\n'
                'test -f /usr/share/xkeyboard-config-2/rules/evdev\n'
                'test -n "$PKG_CONFIG_LIBDIR"\n'
                'test -n "$CMAKE_PREFIX_PATH"\n'
                'pkgconf --exists xfont2 pixman-1 x11 xau xdmcp xkbfile gl zlib xproto glproto kbproto dri '
                'openssl\n'
                'cmake -S upstream/turbovnc-3.3.1 -B build-xvnc -G Ninja -DCMAKE_BUILD_TYPE=Release '
                '-DCMAKE_INSTALL_PREFIX=/usr -DCMAKE_INSTALL_LIBDIR=lib -DCMAKE_INSTALL_SYSCONFDIR=/etc '
                '-DTVNC_BUILDVIEWER=OFF -DTVNC_BUILDSERVER=ON -DTVNC_BUILDWEBSERVER=OFF -DTVNC_NVCONTROL=OFF '
                '-DTVNC_BUILDSYSTEMD=OFF -DTVNC_STATIC_XORG_PATHS=ON -DTVNC_USETLS=OpenSSL -DTVNC_USEPAM=OFF '
                '-DTVNC_DLOPENSSL=OFF -DTVNC_ZLIBNG=OFF -DTVNC_DRI3=OFF -DTJPEG_INCLUDE_DIR=/usr/include '
                '-DTJPEG_LIBRARY=/usr/lib/libturbojpeg.so -DXKB_BASE_DIRECTORY=/usr/share/xkeyboard-config-2 '
                '-DXKB_BIN_DIRECTORY=/usr/bin -DXORG_DRI_DRIVER_PATH=/usr/lib/dri '
                '-DXORG_FONT_PATH=/usr/share/fonts/X11/misc,/usr/share/fonts/X11/terminus '
                '-DXORG_REGISTRY_PATH=/usr/share/X11/xserver\n'
                '# CC: require the software X server, not viewer/systemd/GPU components.\n'
                'for setting in TVNC_BUILDVIEWER TVNC_BUILDWEBSERVER TVNC_BUILDSYSTEMD TVNC_DRI3 '
                'TVNC_NVCONTROL TVNC_USEPAM TVNC_ZLIBNG TVNC_DLOPENSSL; do grep -Fx "$setting:BOOL=OFF" '
                'build-xvnc/CMakeCache.txt; done\n'
                'grep -Fx "TVNC_BUILDSERVER:BOOL=ON" build-xvnc/CMakeCache.txt\n'
                'grep -Fx "TVNC_STATIC_XORG_PATHS:BOOL=ON" build-xvnc/CMakeCache.txt']],
 'build': [['/bin/bash', '-eu', '-o', 'pipefail', '-c', 'cmake --build build-xvnc --parallel 2']],
 'test': [['/bin/bash',
           '-eu',
           '-o',
           'pipefail',
           '-c',
           'build-xvnc/bin/Xvnc -help > build-xvnc/zog-xvnc-help.txt 2>&1\n'
           'grep -F -- -rfbunixpath build-xvnc/zog-xvnc-help.txt\n'
           'grep -F -- -rfbunixmode build-xvnc/zog-xvnc-help.txt\n'
           'grep -F -- -noreverse build-xvnc/zog-xvnc-help.txt\n'
           'grep -F -- -securitytypes build-xvnc/zog-xvnc-help.txt\n'
           'grep -F -- -geometry build-xvnc/zog-xvnc-help.txt\n'
           'grep -F -- -nolisten build-xvnc/zog-xvnc-help.txt\n'
           'grep -F -- -auth build-xvnc/zog-xvnc-help.txt']],
 'install': [['/bin/bash',
              '-eu',
              '-o',
              'pipefail',
              '-c',
              'test -n "$DESTDIR"\n'
              'DESTDIR="$DESTDIR" cmake --install build-xvnc --prefix /usr\n'
              '# CC: fixed viewer geometry; retain upstream authentication defaults.\n'
              'grep -Fx -- "#no-remote-resize" "$DESTDIR/etc/turbovncserver-security.conf"\n'
              'sed -i "s/^#no-remote-resize$/no-remote-resize/" "$DESTDIR/etc/turbovncserver-security.conf"\n'
              'grep -Fx -- no-remote-resize "$DESTDIR/etc/turbovncserver-security.conf"\n'
              'install -d -m 1777 "$DESTDIR/tmp"\n'
              'install -d -m 1777 "$DESTDIR/tmp/.X11-unix"\n'
              'test -d "$DESTDIR/tmp/.X11-unix" && test ! -L "$DESTDIR/tmp/.X11-unix"\n'
              'install -Dm644 upstream/turbovnc-3.3.1/LICENSE.txt '
              '"$DESTDIR/usr/share/licenses/turbovnc/LICENSE.txt"\n'
              'install -Dm644 upstream/turbovnc-3.3.1/unix/Xvnc/programs/Xserver/COPYING '
              '"$DESTDIR/usr/share/licenses/turbovnc/Xserver-COPYING"\n'
              'install -Dm644 upstream/turbovnc-3.3.1/unix/Xvnc/lib/libsha1/COPYING '
              '"$DESTDIR/usr/share/licenses/turbovnc/libsha1-COPYING"\n'
              '# CC: actual staged server ELF plus the inherited dynamically loaded Mesa module.\n'
              'test -x "$DESTDIR/usr/bin/Xvnc"\n'
              'test ! -e "$DESTDIR/usr/bin/vncviewer"\n'
              'test ! -e "$DESTDIR/usr/bin/webserver"\n'
              'readelf -d "$DESTDIR/usr/bin/Xvnc" > build-xvnc/zog-xvnc-needed.txt\n'
              'for lib in libturbojpeg libpixman-1 libXfont2 libGL libssl; do grep -F "[$lib.so" '
              'build-xvnc/zog-xvnc-needed.txt; done\n'
              'loader=/usr/lib/ld-linux-x86-64.so.2\n'
              'test -x "$loader"\n'
              'for object in "$DESTDIR/usr/bin/Xvnc" /usr/bin/xkbcomp /usr/lib/dri/swrast_dri.so '
              '/usr/lib/libGL.so.1 /usr/lib/libEGL.so.1 /usr/lib/libgbm.so.1 /usr/lib/gbm/dri_gbm.so; do\n'
              '    "$loader" --inhibit-cache --library-path /usr/lib --list "$object"\n'
              'done\n'
              '"$loader" --inhibit-cache --library-path /usr/lib --list /usr/lib/dri/swrast_dri.so > '
              'build-xvnc/zog-dri-linkage.txt\n'
              "grep -E 'libLLVM[^ ]* => /usr/lib/' build-xvnc/zog-dri-linkage.txt\n"
              "python3 - <<'ZOG_DRI'\n"
              'import ctypes\n'
              'import os\n'
              'driver = ctypes.CDLL("/usr/lib/dri/swrast_dri.so", mode=os.RTLD_NOW | os.RTLD_LOCAL)\n'
              'assert getattr(driver, "__driDriverGetExtensions_swrast", None) or getattr(driver, '
              '"__driDriverExtensions", None)\n'
              'ZOG_DRI\n'
              '# Check both actual font directories, not merely the existence of their indexes.\n'
              "python3 - <<'ZOG_FONTS'\n"
              'from pathlib import Path\n'
              'for name in ("misc", "terminus"):\n'
              '    directory = Path("/usr/share/fonts/X11") / name\n'
              '    rows = (directory / "fonts.dir").read_text().splitlines()\n'
              '    assert int(rows[0]) == len(rows) - 1 and len(rows) > 1, name\n'
              '    for row in rows[1:]:\n'
              '        filename, xlfd = row.split(None, 1)\n'
              '        assert (directory / filename).is_file() and xlfd.startswith("-"), row\n'
              'misc = Path("/usr/share/fonts/X11/misc")\n'
              'alias = (misc / "fonts.alias").read_text().split()\n'
              'assert alias[0] == "fixed" and alias[1] in (misc / "fonts.dir").read_text()\n'
              'ZOG_FONTS\n'
              '# Read and compile a real keymap using the selected XKB data and executable.\n'
              'test -f /usr/share/xkeyboard-config-2/rules/evdev\n'
              'test -f /usr/share/xkeyboard-config-2/keycodes/evdev\n'
              'test -f /usr/share/xkeyboard-config-2/symbols/us\n'
              'test -f /usr/share/xkeyboard-config-2/types/complete\n'
              'test -f /usr/share/xkeyboard-config-2/compat/complete\n'
              'test "$(readlink -f /usr/share/X11/xkb)" = /usr/share/xkeyboard-config-2\n'
              "cat > build-xvnc/zog-keymap.xkb <<'ZOG_KEYMAP'\n"
              'xkb_keymap {\n'
              '    xkb_keycodes { include "evdev+aliases(qwerty)" };\n'
              '    xkb_types { include "complete" };\n'
              '    xkb_compatibility { include "complete" };\n'
              '    xkb_symbols { include "pc+us+inet(evdev)" };\n'
              '};\n'
              'ZOG_KEYMAP\n'
              '/usr/bin/xkbcomp -I/usr/share/xkeyboard-config-2 -w 1 -xkm build-xvnc/zog-keymap.xkb '
              'build-xvnc/zog-keymap.xkm\n'
              'test -s build-xvnc/zog-keymap.xkm']],
 'environment': {'PKG_CONFIG_LIBDIR': '/usr/lib/pkgconfig:/usr/share/pkgconfig',
                 'PKG_CONFIG_PATH': '',
                 'CMAKE_PREFIX_PATH': '/usr'}}
