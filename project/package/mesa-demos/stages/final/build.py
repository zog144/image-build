# Data only; parsed with ast.literal_eval.
{'configure': [['/bin/bash',
                '-eu',
                '-o',
                'pipefail',
                '-c',
                'pkgconf --exists gl x11 xext\n'
                'test -f upstream/mesa-demos-9.0.0/src/xdemos/glxgears.c\n'
                'grep -q GL_RENDERER upstream/mesa-demos-9.0.0/src/xdemos/glxgears.c\n'
                "grep -q -- '-info' upstream/mesa-demos-9.0.0/src/xdemos/glxgears.c"]],
 'build': [['/bin/bash',
            '-eu',
            '-o',
            'pipefail',
            '-c',
            'mkdir -p build-demos\n'
            'cc -O2 -D_GNU_SOURCE $(pkgconf --cflags gl x11 xext) '
            'upstream/mesa-demos-9.0.0/src/xdemos/glxgears.c -o build-demos/glxgears $(pkgconf --libs gl x11 '
            'xext) -lm']],
 'test': [['/bin/bash',
           '-eu',
           '-o',
           'pipefail',
           '-c',
           'test -x build-demos/glxgears\nreadelf -d build-demos/glxgears | grep -F libGL.so']],
 'install': [['/bin/bash',
              '-eu',
              '-o',
              'pipefail',
              '-c',
              'test -n "$DESTDIR"\n'
              'install -Dm755 build-demos/glxgears "$DESTDIR/usr/bin/glxgears"\n'
              'install -Dm644 upstream/mesa-demos-9.0.0/src/xdemos/glxgears.c '
              '"$DESTDIR/usr/share/licenses/mesa-demos/glxgears.c"\n'
              '# CC: use the selected compiler loader to verify the renderer client closure.\n'
              '/usr/lib/ld-linux-x86-64.so.2 --inhibit-cache --library-path /usr/lib --list '
              '"$DESTDIR/usr/bin/glxgears"']],
 'environment': {'PKG_CONFIG_LIBDIR': '/usr/lib/pkgconfig:/usr/share/pkgconfig',
                 'PKG_CONFIG_PATH': '',
                 'CMAKE_PREFIX_PATH': '/usr'}}
