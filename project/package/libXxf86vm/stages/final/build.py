# Data only; parsed with ast.literal_eval.
{'configure': [['/bin/bash',
                '-eu',
                '-o',
                'pipefail',
                '-c',
                'command -v meson; command -v ninja\n'
                'pkg-config --exists x11 xext\n'
                'meson setup --wrap-mode=nofallback build-xxf86vm upstream/libXxf86vm-1.1.7 '
                '--prefix=/usr --libdir=lib --buildtype=release -Dauto_features=disabled']],
 'build': [['/bin/bash', '-eu', '-o', 'pipefail', '-c', 'meson compile -C build-xxf86vm -j 2']],
 'test': [['/bin/bash',
           '-eu',
           '-o',
           'pipefail',
           '-c',
           'test -f build-xxf86vm/meson-info/intro-buildoptions.json']],
 'install': [['/bin/bash',
              '-eu',
              '-o',
              'pipefail',
              '-c',
              'test -n "${DESTDIR:-}"; DESTDIR="$DESTDIR" meson install -C build-xxf86vm\n'
              'for f in "$DESTDIR/usr/lib/libXxf86vm.so" "$DESTDIR/usr/lib/pkgconfig/xxf86vm.pc"; do '
              'test -e "$f"; done\n'
              'install -Dm644 "upstream/libXxf86vm-1.1.7/COPYING" '
              '"$DESTDIR/usr/share/licenses/libXxf86vm/COPYING"']],
 'environment': {'PKG_CONFIG_LIBDIR': '/usr/lib/pkgconfig:/usr/share/pkgconfig',
                 'PKG_CONFIG_PATH': '',
                 'CMAKE_PREFIX_PATH': '/usr'}}
