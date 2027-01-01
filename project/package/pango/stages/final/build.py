# Data only; parsed with ast.literal_eval.
{'configure': [['/bin/bash',
                '-eu',
                '-o',
                'pipefail',
                '-c',
                'pkgconf --exists harfbuzz freetype2 fontconfig cairo glib-2.0 gobject-2.0 fribidi\n'
                'test -f /usr/include/harfbuzz/hb-ft.h\n'
                'nm -D --defined-only /usr/lib/libharfbuzz.so | grep -E " [TW] hb_ft_face_create$"\n'
                'test -n "${PKG_CONFIG_LIBDIR:-}"\n'
                'meson setup build-pango upstream/pango-1.56.4 --prefix=/usr --libdir=lib '
                '--buildtype=release --wrap-mode=nofallback -Dauto_features=disabled '
                '-Ddocumentation=false -Dman-pages=false -Dintrospection=disabled '
                '-Dbuild-testsuite=false -Dbuild-examples=false -Dlibthai=disabled -Dxft=disabled '
                '-Dfreetype=enabled -Dfontconfig=enabled -Dcairo=enabled']],
 'build': [['/bin/bash', '-eu', '-o', 'pipefail', '-c', 'meson compile -C build-pango -j 4']],
 'test': [],
 'install': [['/bin/bash',
              '-eu',
              '-o',
              'pipefail',
              '-c',
              'test -n "${DESTDIR:-}"\n'
              'DESTDIR="$DESTDIR" meson install -C build-pango\n'
              'install -Dm644 upstream/pango-1.56.4/COPYING '
              '"$DESTDIR/usr/share/licenses/pango/COPYING"']],
 'environment': {'PKG_CONFIG_LIBDIR': '/usr/lib/pkgconfig:/usr/share/pkgconfig',
                 'PKG_CONFIG_PATH': '',
                 'CMAKE_PREFIX_PATH': '/usr'}}
