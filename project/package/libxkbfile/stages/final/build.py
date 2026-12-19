# Data only; parsed with ast.literal_eval.
{'configure': [['/bin/bash',
                '-eu',
                '-o',
                'pipefail',
                '-c',
                'pkgconf --exists kbproto x11 xproto\n'
                'meson setup --wrap-mode=nofallback build-xkbfile upstream/libxkbfile-1.2.0 --prefix=/usr '
                '--libdir=lib --buildtype=release --default-library=shared']],
 'build': [['/bin/bash', '-eu', '-o', 'pipefail', '-c', 'meson compile -C build-xkbfile -j 2']],
 'test': [['/bin/bash',
           '-eu',
           '-o',
           'pipefail',
           '-c',
           'test -f build-xkbfile/xkbfile.pc\ntest -e build-xkbfile/src/libxkbfile.so']],
 'install': [['/bin/bash',
              '-eu',
              '-o',
              'pipefail',
              '-c',
              'test -n "$DESTDIR"\n'
              'DESTDIR="$DESTDIR" meson install -C build-xkbfile --no-rebuild\n'
              'install -Dm644 upstream/libxkbfile-1.2.0/COPYING '
              '"$DESTDIR/usr/share/licenses/libxkbfile/COPYING"']],
 'environment': {'PKG_CONFIG_LIBDIR': '/usr/lib/pkgconfig:/usr/share/pkgconfig',
                 'PKG_CONFIG_PATH': '',
                 'CMAKE_PREFIX_PATH': '/usr'}}
