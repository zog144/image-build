# Data only; parsed with ast.literal_eval.
{'configure': [['/bin/bash',
                '-eu',
                '-o',
                'pipefail',
                '-c',
                'cd upstream/libxkbcommon-1.13.2\n'
                'command -v bison; command -v m4; pkgconf --exists xcb xcb-xkb\n'
                'meson setup --wrap-mode=nofallback build-zog --prefix=/usr --libdir=lib --buildtype=release '
                '--default-library=shared -Denable-x11=true -Dauto_features=disabled -Denable-wayland=false '
                '-Denable-tools=false -Denable-docs=false -Denable-xkbregistry=false '
                '-Denable-bash-completion=false -Dxkb-config-root=/usr/share/xkeyboard-config-2']],
 'build': [['/bin/bash',
            '-eu',
            '-o',
            'pipefail',
            '-c',
            'cd upstream/libxkbcommon-1.13.2\nmeson compile -C build-zog -j 2 xkbcommon xkbcommon-x11']],
 'test': [['/bin/bash',
           '-eu',
           '-o',
           'pipefail',
           '-c',
           'cd upstream/libxkbcommon-1.13.2\n'
           'test -e build-zog/libxkbcommon.so\n'
           'test -e build-zog/libxkbcommon-x11.so\n'
           "cat > build-zog/zog-keymap-smoke.c <<'ZOG_XKB'\n"
           '#include <xkbcommon/xkbcommon.h>\n'
           'int main(void) {\n'
           '    struct xkb_rule_names names = {.rules = "evdev", .model = "pc105", .layout = "us"};\n'
           '    struct xkb_context *ctx = xkb_context_new(XKB_CONTEXT_NO_DEFAULT_INCLUDES);\n'
           '    if (!ctx) return 1;\n'
           '    if (xkb_context_include_path_append(ctx, "/usr/share/xkeyboard-config-2") != 1) {\n'
           '        xkb_context_unref(ctx);\n'
           '        return 1;\n'
           '    }\n'
           '    struct xkb_keymap *keymap = xkb_keymap_new_from_names(ctx, &names, XKB_KEYMAP_COMPILE_NO_FLAGS);\n'
           '    int ok = keymap && xkb_keymap_key_by_name(keymap, "AD01") != XKB_KEYCODE_INVALID;\n'
           '    if (keymap) xkb_keymap_unref(keymap);\n'
           '    xkb_context_unref(ctx);\n'
           '    return ok ? 0 : 1;\n'
           '}\n'
           'ZOG_XKB\n'
           'cc -Iinclude build-zog/zog-keymap-smoke.c -Lbuild-zog -lxkbcommon -o build-zog/zog-keymap-smoke\n'
           'LD_LIBRARY_PATH="$PWD/build-zog" build-zog/zog-keymap-smoke']],
 'install': [['/bin/bash',
              '-eu',
              '-o',
              'pipefail',
              '-c',
              'cd upstream/libxkbcommon-1.13.2\n'
              'test -n "$DESTDIR"\n'
              'DESTDIR="$DESTDIR" meson install -C build-zog --no-rebuild\n'
              'install -Dm644 LICENSE "$DESTDIR/usr/share/licenses/libxkbcommon/LICENSE"']],
 'environment': {'PKG_CONFIG_LIBDIR': '/usr/lib/pkgconfig:/usr/share/pkgconfig',
                 'PKG_CONFIG_PATH': '',
                 'CMAKE_PREFIX_PATH': '/usr'}}
