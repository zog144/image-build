# Data only; parsed with ast.literal_eval.
{'configure': [['/bin/bash',
                '-eu',
                '-o',
                'pipefail',
                '-c',
                'cd upstream/terminus-font-4.49.1\n'
                './configure --prefix=/usr --x11dir=/usr/share/fonts/X11/terminus\n'
                'command -v bdftopcf; command -v mkfontscale; command -v python3']],
 'build': [['/bin/bash', '-eu', '-o', 'pipefail', '-c', 'cd upstream/terminus-font-4.49.1\nmake pcf']],
 'test': [['/bin/bash',
           '-eu',
           '-o',
           'pipefail',
           '-c',
           'cd upstream/terminus-font-4.49.1\ntest -s ter-x16n.pcf; test -s ter-x16b.pcf']],
 'install': [['/bin/bash',
              '-eu',
              '-o',
              'pipefail',
              '-c',
              'cd upstream/terminus-font-4.49.1\n'
              'test -n "$DESTDIR"\n'
              'make DESTDIR="$DESTDIR" install-pcf\n'
              'fontdir="$DESTDIR/usr/share/fonts/X11/terminus"\n'
              'mkfontscale -b -s -o fonts.dir "$fontdir"\n'
              'test -s "$fontdir/fonts.dir"\n'
              'grep -Fi -- "-xos4-terminus-medium-r-normal--16-160-72-72-c-80-iso10646-1" '
              '"$fontdir/fonts.dir"\n'
              'grep -Fi -- "-xos4-terminus-bold-r-normal--16-160-72-72-c-80-iso10646-1" '
              '"$fontdir/fonts.dir"\n'
              'install -Dm644 OFL.TXT "$DESTDIR/usr/share/licenses/terminus/OFL.TXT"\n'
              'install -Dm644 COPYING "$DESTDIR/usr/share/licenses/terminus/build-tools-COPYING"']],
 'environment': {'PKG_CONFIG_LIBDIR': '/usr/lib/pkgconfig:/usr/share/pkgconfig',
                 'PKG_CONFIG_PATH': '',
                 'CMAKE_PREFIX_PATH': '/usr'}}
