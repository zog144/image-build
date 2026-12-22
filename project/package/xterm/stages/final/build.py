# Data only; parsed with ast.literal_eval.
{'configure': [['/bin/bash',
                '-eu',
                '-o',
                'pipefail',
                '-c',
                'infocmp xterm >/dev/null\n'
                'infocmp xterm-256color >/dev/null\n'
                'cd upstream/xterm-412\n'
                './configure --prefix=/usr --libdir=/usr/lib --with-app-defaults=/usr/share/X11/app-defaults '
                '--disable-setuid --disable-setgid --enable-256-color --disable-freetype --disable-luit']],
 'build': [['/bin/bash', '-eu', '-o', 'pipefail', '-c', 'cd upstream/xterm-412\nmake -j2']],
 'test': [['/bin/bash',
           '-eu',
           '-o',
           'pipefail',
           '-c',
           'cd upstream/xterm-412\n"$PWD/xterm" -version | grep -Fx \'XTerm(412)\'']],
 'install': [['/bin/bash',
              '-eu',
              '-o',
              'pipefail',
              '-c',
              'cd upstream/xterm-412\n'
              'test -n "$DESTDIR"\n'
              'make DESTDIR="$DESTDIR" install\n'
              'install -Dm644 COPYING "$DESTDIR/usr/share/licenses/xterm/COPYING"\n'
              'cat >> "$DESTDIR/usr/share/X11/app-defaults/XTerm" <<\'ZOG_FONT\'\n'
              'XTerm*VT100.font: -xos4-terminus-medium-r-normal--16-160-72-72-c-80-iso10646-1\n'
              'XTerm*VT100.boldFont: -xos4-terminus-bold-r-normal--16-160-72-72-c-80-iso10646-1\n'
              'XTerm*VT100.utf8Fonts.font: -xos4-terminus-medium-r-normal--16-160-72-72-c-80-iso10646-1\n'
              'XTerm*VT100.utf8Fonts.boldFont: -xos4-terminus-bold-r-normal--16-160-72-72-c-80-iso10646-1\n'
              'XTerm*VT100.renderFont: false\n'
              'ZOG_FONT']],
 'environment': {'PKG_CONFIG_LIBDIR': '/usr/lib/pkgconfig:/usr/share/pkgconfig',
                 'PKG_CONFIG_PATH': '',
                 'CMAKE_PREFIX_PATH': '/usr'}}
