# Data only; parsed with ast.literal_eval.
{'configure': [['/bin/bash',
                '-eu',
                '-o',
                'pipefail',
                '-c',
                'cd upstream/fontconfig-2.18.3\n'
                './configure --prefix=/usr --libdir=/usr/lib --disable-static --sysconfdir=/etc '
                '--localstatedir=/var --disable-docs --enable-libxml2=no']],
 'build': [['/bin/bash', '-eu', '-o', 'pipefail', '-c', 'cd upstream/fontconfig-2.18.3\nmake -j2']],
 'test': [['/bin/bash',
           '-eu',
           '-o',
           'pipefail',
           '-c',
           'cd upstream/fontconfig-2.18.3\nmake -j2 check']],
 'install': [['/bin/bash',
              '-eu',
              '-o',
              'pipefail',
              '-c',
              'cd upstream/fontconfig-2.18.3\n'
              'test -n "$DESTDIR"\n'
              'make -j2 DESTDIR="$DESTDIR" install\n'
              'install -d "$DESTDIR/usr/share/licenses/fontconfig"\n'
              'install -Dm644 COPYING "$DESTDIR/usr/share/licenses/fontconfig/COPYING"']]}
