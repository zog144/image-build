# Data only; parsed with ast.literal_eval.
{'configure': [['/bin/bash',
                '-eu',
                '-o',
                'pipefail',
                '-c',
                'cd upstream/pixman-0.46.4\n'
                'meson setup build-zog --prefix=/usr --libdir=lib --buildtype=release '
                '--wrap-mode=nofallback -Ddefault_library=shared']],
 'build': [['/bin/bash',
            '-eu',
            '-o',
            'pipefail',
            '-c',
            'cd upstream/pixman-0.46.4\nninja -C build-zog']],
 'test': [['/bin/bash',
           '-eu',
           '-o',
           'pipefail',
           '-c',
           'cd upstream/pixman-0.46.4\nninja -C build-zog test']],
 'install': [['/bin/bash',
              '-eu',
              '-o',
              'pipefail',
              '-c',
              'cd upstream/pixman-0.46.4\n'
              'test -n "$DESTDIR"\n'
              'DESTDIR="$DESTDIR" ninja -C build-zog install\n'
              'install -Dm644 COPYING "$DESTDIR/usr/share/licenses/pixman/COPYING"']],
 'environment': {'PKG_CONFIG_LIBDIR': '/usr/lib/pkgconfig:/usr/share/pkgconfig',
                 'PKG_CONFIG_PATH': '',
                 'CMAKE_PREFIX_PATH': '/usr'}}
