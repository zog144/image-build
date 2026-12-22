# Data only; parsed with ast.literal_eval.
{'configure': [['/bin/bash',
                '-eu',
                '-o',
                'pipefail',
                '-c',
                'test -f /usr/include/turbojpeg.h\n'
                'test -e /usr/lib/libturbojpeg.so\n'
                'test -e /usr/lib/dri/swrast_dri.so\n'
                'test -f /usr/include/GL/internal/dri_interface.h\n'
                'test -x /usr/bin/xkbcomp\n'
                'test -f /usr/share/xkeyboard-config-2/rules/evdev\n'
                'test -n "$PKG_CONFIG_LIBDIR"\n'
                'test -n "$CMAKE_PREFIX_PATH"\n'
                'pkgconf --exists xfont2 pixman-1 x11 xau xdmcp xkbfile gl zlib xproto glproto\n'
                'cmake -S upstream/turbovnc-3.3.1 -B build-xvnc -G Ninja -DCMAKE_BUILD_TYPE=Release '
                '-DCMAKE_INSTALL_PREFIX=/usr -DCMAKE_INSTALL_LIBDIR=lib -DCMAKE_INSTALL_SYSCONFDIR=/etc '
                '-DTVNC_BUILDVIEWER=OFF -DTVNC_BUILDSERVER=ON -DTVNC_BUILDWEBSERVER=OFF -DTVNC_NVCONTROL=OFF '
                '-DTVNC_BUILDSYSTEMD=OFF -DTVNC_STATIC_XORG_PATHS=ON -DTVNC_USETLS=OpenSSL -DTVNC_USEPAM=OFF '
                '-DTVNC_DLOPENSSL=OFF -DTVNC_ZLIBNG=OFF -DTVNC_DRI3=OFF -DTJPEG_INCLUDE_DIR=/usr/include '
                '-DTJPEG_LIBRARY=/usr/lib/libturbojpeg.so -DXKB_BASE_DIRECTORY=/usr/share/xkeyboard-config-2 '
                '-DXKB_BIN_DIRECTORY=/usr/bin -DXORG_DRI_DRIVER_PATH=/usr/lib/dri '
                '-DXORG_FONT_PATH=/usr/share/fonts/X11/misc,/usr/share/fonts/X11/terminus '
                '-DXORG_REGISTRY_PATH=/usr/share/X11/xserver']],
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
           'grep -F -- -geometry build-xvnc/zog-xvnc-help.txt']],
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
              '"$DESTDIR/usr/share/licenses/turbovnc/libsha1-COPYING"']],
 'environment': {'PKG_CONFIG_LIBDIR': '/usr/lib/pkgconfig:/usr/share/pkgconfig',
                 'PKG_CONFIG_PATH': '',
                 'CMAKE_PREFIX_PATH': '/usr'}}
