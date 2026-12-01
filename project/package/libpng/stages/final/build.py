# Data only; parsed with ast.literal_eval.
{'configure': [['/bin/bash',
                '-eu',
                '-o',
                'pipefail',
                '-c',
                'cd upstream/libpng-1.6.58\n'
                './configure --prefix=/usr --libdir=/usr/lib --disable-static']],
 'build': [['/bin/bash', '-eu', '-o', 'pipefail', '-c', 'cd upstream/libpng-1.6.58\nmake -j2']],
 'test': [['/bin/bash', '-eu', '-o', 'pipefail', '-c', 'cd upstream/libpng-1.6.58\nmake -j2 check']],
 'install': [['/bin/bash',
              '-eu',
              '-o',
              'pipefail',
              '-c',
              'cd upstream/libpng-1.6.58\n'
              'test -n "$DESTDIR"\n'
              'make -j2 DESTDIR="$DESTDIR" install\n'
              'install -d "$DESTDIR/usr/share/licenses/libpng"\n'
              'install -Dm644 LICENSE "$DESTDIR/usr/share/licenses/libpng/LICENSE"']]}
