# Data only; parsed with ast.literal_eval.
{'configure': [['/bin/bash',
                '-eu',
                '-o',
                'pipefail',
                '-c',
                'cd upstream/libXft-2.3.9\n'
                './configure --prefix=/usr --libdir=/usr/lib --disable-silent-rules --disable-static']],
 'build': [['/bin/bash', '-eu', '-o', 'pipefail', '-c', 'cd upstream/libXft-2.3.9\nmake -j8']],
 'test': [['/bin/bash', '-eu', '-o', 'pipefail', '-c', 'cd upstream/libXft-2.3.9\nmake check']],
 'install': [['/bin/bash',
              '-eu',
              '-o',
              'pipefail',
              '-c',
              'cd upstream/libXft-2.3.9\n'
              'test -n "${DESTDIR:-}"\n'
              'make DESTDIR="$DESTDIR" install\n'
              'install -Dm644 COPYING "$DESTDIR/usr/share/licenses/libXft/COPYING"']],
 'environment': {'PKG_CONFIG_LIBDIR': '/usr/lib/pkgconfig:/usr/share/pkgconfig',
                 'PKG_CONFIG_PATH': '',
                 'CMAKE_PREFIX_PATH': '/usr'}}
