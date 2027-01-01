# Data only; parsed with ast.literal_eval.
{'configure': [['/bin/bash',
                '-eu',
                '-o',
                'pipefail',
                '-c',
                'cd upstream/libXpm-3.5.17\n'
                './configure --prefix=/usr --libdir=/usr/lib --disable-silent-rules --disable-static']],
 'build': [['/bin/bash', '-eu', '-o', 'pipefail', '-c', 'cd upstream/libXpm-3.5.17\nmake -j8']],
 'test': [['/bin/bash', '-eu', '-o', 'pipefail', '-c', 'cd upstream/libXpm-3.5.17\nmake check']],
 'install': [['/bin/bash',
              '-eu',
              '-o',
              'pipefail',
              '-c',
              'cd upstream/libXpm-3.5.17\n'
              'test -n "${DESTDIR:-}"\n'
              'make DESTDIR="$DESTDIR" install\n'
              'install -Dm644 COPYING "$DESTDIR/usr/share/licenses/libXpm/COPYING"']],
 'environment': {'PKG_CONFIG_LIBDIR': '/usr/lib/pkgconfig:/usr/share/pkgconfig',
                 'PKG_CONFIG_PATH': '',
                 'CMAKE_PREFIX_PATH': '/usr'}}
