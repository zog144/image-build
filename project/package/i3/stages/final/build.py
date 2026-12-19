# Data only; parsed with ast.literal_eval.
{'configure': [['/bin/bash',
                '-eu',
                '-o',
                'pipefail',
                '-c',
                'test -n "${PKG_CONFIG_LIBDIR:-}"\n'
                'pkgconf --exists libstartup-notification-1.0 xcb xcb-xkb xcb-xinerama xcb-randr xcb-shape '
                'xcb-util xcb-cursor xcb-keysyms xcb-icccm xcb-xrm xkbcommon xkbcommon-x11 yajl libpcre2-8 '
                'cairo pangocairo glib-2.0 gobject-2.0\n'
                'export GIT_CEILING_DIRECTORIES="$PWD"\n'
                'meson setup build-i3 upstream/i3-4.25.1 --prefix=/usr --libdir=lib --sysconfdir=/etc '
                '--buildtype=release --wrap-mode=nofallback -Dauto_features=disabled -Ddocs=false '
                '-Dmans=false']],
 'build': [['/bin/bash',
            '-eu',
            '-o',
            'pipefail',
            '-c',
            'export GIT_CEILING_DIRECTORIES="$PWD"\nmeson compile -C build-i3 -j 2']],
 'test': [['/bin/bash',
           '-eu',
           '-o',
           'pipefail',
           '-c',
           'test -f build-i3/config.h\n'
           'grep -Fx \'#define I3_VERSION "4.25.1 (2026-02-06)"\' build-i3/config.h\n'
           'test -f build-i3/meson-info/intro-dependencies.json\n'
           '# Actual selected pkgconf/header/link closure remains a native gate.']],
 'install': [['/bin/bash',
              '-eu',
              '-o',
              'pipefail',
              '-c',
              'test -n "${DESTDIR:-}"\n'
              'DESTDIR="$DESTDIR" meson install -C build-i3\n'
              'install -Dm644 upstream/i3-4.25.1/LICENSE "$DESTDIR/usr/share/licenses/i3/LICENSE"']],
 'environment': {'PKG_CONFIG_LIBDIR': '/usr/lib/pkgconfig:/usr/share/pkgconfig',
                 'PKG_CONFIG_PATH': '',
                 'CMAKE_PREFIX_PATH': '/usr'}}
