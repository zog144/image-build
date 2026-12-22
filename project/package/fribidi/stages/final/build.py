# Data only; parsed with ast.literal_eval.
{'configure': [['/bin/bash',
                '-eu',
                '-o',
                'pipefail',
                '-c',
                'cd upstream/fribidi-1.0.16\n'
                'meson setup build-zog --prefix=/usr --libdir=lib --buildtype=release '
                '--wrap-mode=nofallback -Dauto_features=disabled -Ddefault_library=shared -Dbin=false '
                '-Ddocs=false -Dtests=false']],
 'build': [['/bin/bash',
            '-eu',
            '-o',
            'pipefail',
            '-c',
            'cd upstream/fribidi-1.0.16\nninja -C build-zog']],
 'test': [['/bin/bash',
           '-eu',
           '-o',
           'pipefail',
           '-c',
           'cd upstream/fribidi-1.0.16\nninja -C build-zog test']],
 'install': [['/bin/bash',
              '-eu',
              '-o',
              'pipefail',
              '-c',
              'cd upstream/fribidi-1.0.16\n'
              'test -n "$DESTDIR"\n'
              'DESTDIR="$DESTDIR" ninja -C build-zog install\n'
              'install -Dm644 COPYING "$DESTDIR/usr/share/licenses/fribidi/COPYING"']],
 'environment': {'PKG_CONFIG_LIBDIR': '/usr/lib/pkgconfig:/usr/share/pkgconfig',
                 'PKG_CONFIG_PATH': '',
                 'CMAKE_PREFIX_PATH': '/usr'}}
