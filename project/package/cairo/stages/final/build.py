# Data only; parsed with ast.literal_eval.
{'configure': [['/bin/bash',
                '-eu',
                '-o',
                'pipefail',
                '-c',
                'test -n "${PKG_CONFIG_LIBDIR:-}"\n'
                'meson setup build-cairo upstream/cairo-1.18.4 --prefix=/usr --libdir=lib '
                '--buildtype=release --wrap-mode=nofallback -Dauto_features=disabled -Dxcb=enabled '
                '-Dxlib=enabled -Dfontconfig=enabled -Dfreetype=enabled -Dpng=enabled -Dzlib=enabled '
                '-Dglib=disabled -Dxlib-xcb=disabled -Dtee=disabled -Dlzo=disabled '
                '-Dsymbol-lookup=disabled -Dtests=disabled']],
 'build': [['/bin/bash', '-eu', '-o', 'pipefail', '-c', 'meson compile -C build-cairo -j 4']],
 'test': [],
 'install': [['/bin/bash',
              '-eu',
              '-o',
              'pipefail',
              '-c',
              'test -n "${DESTDIR:-}"\n'
              'DESTDIR="$DESTDIR" meson install -C build-cairo\n'
              'install -Dm644 upstream/cairo-1.18.4/COPYING '
              '"$DESTDIR/usr/share/licenses/cairo/COPYING"']],
 'environment': {'PKG_CONFIG_LIBDIR': '/usr/lib/pkgconfig:/usr/share/pkgconfig',
                 'PKG_CONFIG_PATH': '',
                 'CMAKE_PREFIX_PATH': '/usr'}}
