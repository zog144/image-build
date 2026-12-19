# Data only; parsed with ast.literal_eval.
{'configure': [['/bin/bash',
                '-eu',
                '-o',
                'pipefail',
                '-c',
                'cd upstream/harfbuzz-11.5.0\n'
                'meson setup build-zog --prefix=/usr --libdir=lib --buildtype=release '
                '--wrap-mode=nofallback -Dauto_features=disabled -Ddefault_library=shared '
                '-Dglib=disabled -Dgobject=disabled -Dcairo=disabled -Dfreetype=enabled -Dicu=disabled '
                '-Dgraphite2=disabled -Ddocs=disabled -Dtests=disabled -Dutilities=disabled '
                '-Dintrospection=disabled -Dchafa=disabled']],
 'build': [['/bin/bash',
            '-eu',
            '-o',
            'pipefail',
            '-c',
            'cd upstream/harfbuzz-11.5.0\nninja -C build-zog']],
 'test': [['/bin/bash',
           '-eu',
           '-o',
           'pipefail',
           '-c',
           'cd upstream/harfbuzz-11.5.0\nninja -C build-zog test']],
 'install': [['/bin/bash',
              '-eu',
              '-o',
              'pipefail',
              '-c',
              'cd upstream/harfbuzz-11.5.0\n'
              'test -n "$DESTDIR"\n'
              'DESTDIR="$DESTDIR" ninja -C build-zog install\n'
              'install -Dm644 COPYING "$DESTDIR/usr/share/licenses/harfbuzz/COPYING"\n'
              'test -f "$DESTDIR/usr/include/harfbuzz/hb-ft.h"\n'
              'nm -D --defined-only "$DESTDIR/usr/lib/libharfbuzz.so" | grep -E " [TW] '
              'hb_ft_face_create$"']],
 'environment': {'PKG_CONFIG_LIBDIR': '/usr/lib/pkgconfig:/usr/share/pkgconfig',
                 'PKG_CONFIG_PATH': '',
                 'CMAKE_PREFIX_PATH': '/usr'}}
