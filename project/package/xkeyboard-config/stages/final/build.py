# Data only; parsed with ast.literal_eval.
{'configure': [['/bin/bash',
                '-eu',
                '-o',
                'pipefail',
                '-c',
                'cd upstream/xkeyboard-config-2.48\n'
                'command -v perl; python3 -c "import sys; assert sys.version_info >= (3,11)"\n'
                'meson setup --wrap-mode=nofallback build-zog --prefix=/usr --libdir=lib --buildtype=release '
                '-Dnon-latin-layouts-list=false -Dnls=false']],
 'build': [['/bin/bash',
            '-eu',
            '-o',
            'pipefail',
            '-c',
            'cd upstream/xkeyboard-config-2.48\nninja -C build-zog']],
 'test': [],
 'install': [['/bin/bash',
              '-eu',
              '-o',
              'pipefail',
              '-c',
              'cd upstream/xkeyboard-config-2.48\n'
              'test -n "$DESTDIR"\n'
              'DESTDIR="$DESTDIR" ninja -C build-zog install\n'
              'install -Dm644 COPYING "$DESTDIR/usr/share/licenses/xkeyboard-config/COPYING"\n'
              'test -f "$DESTDIR/usr/share/xkeyboard-config-2/rules/evdev"\n'
              'test -f "$DESTDIR/usr/share/xkeyboard-config-2/symbols/us"\n'
              'test -L "$DESTDIR/usr/share/X11/xkb"']],
 'environment': {'PKG_CONFIG_LIBDIR': '/usr/lib/pkgconfig:/usr/share/pkgconfig',
                 'PKG_CONFIG_PATH': '',
                 'CMAKE_PREFIX_PATH': '/usr'}}
