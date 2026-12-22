# Data only; parsed with ast.literal_eval.
{'configure': [['/bin/bash',
                '-eu',
                '-o',
                'pipefail',
                '-c',
                'python3 -I -c "import mako, yaml, packaging"\n'
                'command -v meson; command -v ninja; command -v llvm-config; command -v flex; command -v bison; '
                'command -v m4\n'
                'test -x /usr/bin/llvm-tblgen\n'
                '# LLVM must be the selected in-root llvm-final output.\n'
                'llvm-config --version | grep -Fx 21.1.6\n'
                "llvm-config --targets-built | tr ' ' '\\n' | grep -Fx X86\n"
                'test "$(llvm-config --has-rtti)" = YES\n'
                'test "$(llvm-config --shared-mode)" = shared\n'
                'pkg-config --exists x11 xext x11-xcb xcb xcb-randr xcb-glx xcb-shm xcb-dri2 xcb-dri3 xcb-present '
                'xcb-sync xcb-xfixes xshmfence xxf86vm xfixes glproto libdrm expat zlib\n'
                'meson setup --wrap-mode=nofallback build-mesa upstream/mesa-25.3.0 --prefix=/usr --libdir=lib '
                '--buildtype=release -Dplatforms=x11 -Dgallium-drivers=llvmpipe -Dvulkan-drivers= -Dglx=dri '
                '-Degl=disabled -Dgbm=disabled -Dglvnd=disabled -Dllvm=enabled -Dshared-llvm=enabled '
                '-Dopengl=true -Dbuild-tests=false -Ddraw-use-llvm=true -Dgallium-rusticl=false -Dvideo-codecs= '
                '-Dtools= -Dvulkan-layers= -Dallow-fallback-for= -Dexpat=enabled -Dxmlconfig=enabled '
                '-Dauto_features=disabled']],
 'build': [['/bin/bash', '-eu', '-o', 'pipefail', '-c', 'meson compile -C build-mesa -j 2']],
 'test': [['/bin/bash',
           '-eu',
           '-o',
           'pipefail',
           '-c',
           'test -f build-mesa/meson-info/intro-buildoptions.json\n'
           "python3 - <<'PY'\n"
           'import json\n'
           'from pathlib import Path\n'
           "options={x['name']:x['value'] for x in "
           "json.loads(Path('build-mesa/meson-info/intro-buildoptions.json').read_text())}\n"
           "assert options['gallium-drivers']==['llvmpipe']\n"
           "assert options['glx']=='dri'\n"
           "assert options['vulkan-drivers']==[]\n"
           "assert options['vulkan-layers']==[]\n"
           "assert options['tools']==[]\n"
           "assert options['video-codecs']==[]\n"
           "assert options['draw-use-llvm'] is True\n"
           "assert options['gallium-rusticl'] is False\n"
           "assert options['expat']=='enabled'\n"
           "assert options['xmlconfig']=='enabled'\n"
           "assert options['llvm'] in ('enabled','True',True)\n"
           'PY\n'
           '# Renderer and GLX functional verification is native-only, never source CI.']],
 'install': [['/bin/bash',
              '-eu',
              '-o',
              'pipefail',
              '-c',
              'test -n "${DESTDIR:-}"; meson install -C build-mesa --destdir "$DESTDIR"\n'
              'test -e "$DESTDIR/usr/lib/libGL.so"\n'
              'test -e "$DESTDIR/usr/lib/dri/swrast_dri.so"\n'
              '# Test both dynamic and static pkg-config dependency metadata without loading host libraries.\n'
              'PKG_CONFIG_LIBDIR="$DESTDIR/usr/lib/pkgconfig:/usr/lib/pkgconfig:/usr/share/pkgconfig" pkgconf '
              '--exists --static gl\n'
              'install -Dm644 "upstream/mesa-25.3.0/docs/license.rst" '
              '"$DESTDIR/usr/share/licenses/mesa/license.rst"\n'
              'install -Dm644 "upstream/mesa-25.3.0/src/mesa/glapi/glapi/gen/license.py" '
              '"$DESTDIR/usr/share/licenses/mesa/glapi-generator-license.py"\n'
              'test -f "$DESTDIR/usr/include/GL/internal/dri_interface.h"\n'
              'test -f "$DESTDIR/usr/lib/pkgconfig/dri.pc"']],
 'environment': {'PKG_CONFIG_LIBDIR': '/usr/lib/pkgconfig:/usr/share/pkgconfig',
                 'PKG_CONFIG_PATH': '',
                 'CMAKE_PREFIX_PATH': '/usr'}}
