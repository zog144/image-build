# Data only; parsed with ast.literal_eval.
{'configure': [],
 'build': [['/bin/bash',
            '-eu',
            '-o',
            'pipefail',
            '-c',
            'test -f upstream/font-misc-misc-1.1.3/6x13.bdf\n'
            'mkdir -p build-basic-font\n'
            'bdftopcf -o build-basic-font/6x13.pcf upstream/font-misc-misc-1.1.3/6x13.bdf\n'
            'gzip -n -9 -c build-basic-font/6x13.pcf > build-basic-font/6x13.pcf.gz\n'
            '# CC: index only the bitmap that will actually be installed.\n'
            'rm build-basic-font/6x13.pcf\n'
            'mkfontscale -b -s -o fonts.dir build-basic-font\n'
            'awk \'NR == 1 { n=$1; next } { if ($1 != "6x13.pcf.gz") exit 1; count++ } END { if (n != count '
            "|| count < 1) exit 1 }' build-basic-font/fonts.dir\n"
            "grep -E '^6x13[.]pcf[.]gz [^-]*-' build-basic-font/fonts.dir\n"
            'awk \'NR == 2 { sub(/^[^ ]+ +/, ""); print "fixed " $0 }\' build-basic-font/fonts.dir > '
            'build-basic-font/fonts.alias\n'
            'test -s build-basic-font/fonts.alias']],
 'test': [],
 'install': [['/bin/bash',
              '-eu',
              '-o',
              'pipefail',
              '-c',
              'test -n "${DESTDIR:-}"\n'
              'install -Dm644 build-basic-font/6x13.pcf.gz "$DESTDIR/usr/share/fonts/X11/misc/6x13.pcf.gz"\n'
              'install -Dm644 build-basic-font/fonts.dir "$DESTDIR/usr/share/fonts/X11/misc/fonts.dir"\n'
              'install -Dm644 upstream/font-misc-misc-1.1.3/COPYING '
              '"$DESTDIR/usr/share/licenses/basic-font/COPYING"\n'
              'install -Dm644 build-basic-font/fonts.alias "$DESTDIR/usr/share/fonts/X11/misc/fonts.alias"']],
 'environment': {'PKG_CONFIG_LIBDIR': '/usr/lib/pkgconfig:/usr/share/pkgconfig',
                 'PKG_CONFIG_PATH': '',
                 'CMAKE_PREFIX_PATH': '/usr'}}
