# Data only; parsed with ast.literal_eval.
{'configure': [['/bin/bash',
                '-eu',
                '-o',
                'pipefail',
                '-c',
                'cd upstream/xtrans-1.6.0\n./configure --prefix=/usr --libdir=/usr/lib']],
 'build': [['/bin/bash', '-eu', '-o', 'pipefail', '-c', 'cd upstream/xtrans-1.6.0\nmake -j2']],
 'test': [['/bin/bash', '-eu', '-o', 'pipefail', '-c', 'cd upstream/xtrans-1.6.0\nmake check']],
 'install': [['/bin/bash',
              '-eu',
              '-o',
              'pipefail',
              '-c',
              'cd upstream/xtrans-1.6.0\n'
              'test -n "$DESTDIR"\n'
              'make DESTDIR="$DESTDIR" install\n'
              'install -d "$DESTDIR/usr/share/licenses/xtrans"\n'
              'install -Dm644 COPYING "$DESTDIR/usr/share/licenses/xtrans/COPYING"']]}
