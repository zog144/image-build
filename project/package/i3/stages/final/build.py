# Data only; parsed with ast.literal_eval.
{'configure': [['/bin/bash',
                '-eu',
                '-o',
                'pipefail',
                '-c',
                'test -n "${PKG_CONFIG_LIBDIR:-}"\n'
                'command -v perl\n'
                'pkgconf --exists libstartup-notification-1.0 xcb xcb-xkb xcb-xinerama xcb-randr xcb-shape '
                'xcb-util xcb-cursor xcb-keysyms xcb-icccm xcb-xrm xkbcommon xkbcommon-x11 yajl libpcre2-8 cairo '
                'pangocairo glib-2.0 gobject-2.0\n'
                'export GIT_CEILING_DIRECTORIES="$PWD"\n'
                'meson setup build-i3 upstream/i3-4.25.1 --prefix=/usr --libdir=lib --sysconfdir=/etc '
                '--buildtype=release --wrap-mode=nofallback -Dauto_features=disabled -Ddocs=false -Dmans=false']],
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
              'install -Dm644 upstream/i3-4.25.1/LICENSE "$DESTDIR/usr/share/licenses/i3/LICENSE"\n'
              'install -Dm644 upstream/i3-4.25.1/i3bar/LICENSE "$DESTDIR/usr/share/licenses/i3/i3bar-LICENSE"\n'
              'mkdir -p "$DESTDIR/etc/i3"\n'
              'cat > "$DESTDIR/etc/i3/zog-workspace.conf" <<\'ZOG_I3\'\n'
              '# Zog Workspace: no uncontrolled launchers or external status helpers.\n'
              'set $mod Mod1\n'
              'font -xos4-terminus-medium-r-normal--16-160-72-72-c-80-iso10646-1\n'
              'floating_modifier $mod\n'
              'bindsym $mod+a focus parent\n'
              'bindsym $mod+Shift+q kill\n'
              'bindsym $mod+Left focus left\n'
              'bindsym $mod+Down focus down\n'
              'bindsym $mod+Up focus up\n'
              'bindsym $mod+Right focus right\n'
              'bindsym $mod+Shift+Left move left\n'
              'bindsym $mod+Shift+Down move down\n'
              'bindsym $mod+Shift+Up move up\n'
              'bindsym $mod+Shift+Right move right\n'
              'bindsym $mod+h split h\n'
              'bindsym $mod+v split v\n'
              'bindsym $mod+f fullscreen toggle\n'
              'bindsym $mod+s layout stacking\n'
              'bindsym $mod+w layout tabbed\n'
              'bindsym $mod+e layout toggle split\n'
              'bindsym $mod+Shift+space floating toggle\n'
              'bindsym $mod+space focus mode_toggle\n'
              'bindsym $mod+1 workspace number 1\n'
              'bindsym $mod+2 workspace number 2\n'
              'bindsym $mod+3 workspace number 3\n'
              'bindsym $mod+4 workspace number 4\n'
              'bindsym $mod+Shift+1 move container to workspace number 1\n'
              'bindsym $mod+Shift+2 move container to workspace number 2\n'
              'bindsym $mod+Shift+3 move container to workspace number 3\n'
              'bindsym $mod+Shift+4 move container to workspace number 4\n'
              'ZOG_I3\n'
              'build-i3/i3 -C -c "$DESTDIR/etc/i3/zog-workspace.conf"']],
 'environment': {'PKG_CONFIG_LIBDIR': '/usr/lib/pkgconfig:/usr/share/pkgconfig',
                 'PKG_CONFIG_PATH': '',
                 'CMAKE_PREFIX_PATH': '/usr'}}
