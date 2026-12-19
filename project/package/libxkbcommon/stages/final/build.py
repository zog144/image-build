# Data only; parsed with ast.literal_eval.
{'configure': [['/bin/bash',
                '-eu',
                '-o',
                'pipefail',
                '-c',
                'cd upstream/libxkbcommon-1.13.2\n'
                'meson setup --wrap-mode=nofallback build-zog --prefix=/usr --libdir=lib '
                '--buildtype=release -Denable-x11=true -Denable-wayland=false -Denable-tools=false '
                '-Denable-docs=false -Denable-xkbregistry=false -Denable-bash-completion=false '
                '-Dxkb-config-root=/usr/share/xkeyboard-config-2']],
 'build': [['/bin/bash',
            '-eu',
            '-o',
            'pipefail',
            '-c',
            'cd upstream/libxkbcommon-1.13.2\nninja -C build-zog']],
 'test': [['/bin/bash',
           '-eu',
           '-o',
           'pipefail',
           '-c',
           'cd upstream/libxkbcommon-1.13.2\nninja -C build-zog test']],
 'install': [['/bin/bash',
              '-eu',
              '-o',
              'pipefail',
              '-c',
              'cd upstream/libxkbcommon-1.13.2\n'
              'test -n "$DESTDIR"\n'
              'DESTDIR="$DESTDIR" ninja -C build-zog install\n'
              'install -Dm644 LICENSE "$DESTDIR/usr/share/licenses/libxkbcommon/LICENSE"']],
 'environment': {'PKG_CONFIG_LIBDIR': '/usr/lib/pkgconfig:/usr/share/pkgconfig',
                 'PKG_CONFIG_PATH': '',
                 'CMAKE_PREFIX_PATH': '/usr'}}
