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
                '-Degl=enabled -Dgbm=enabled -Dlibgbm-external=false -Dglvnd=disabled -Dllvm=enabled '
                '-Dshared-llvm=enabled -Dopengl=true -Dbuild-tests=false -Ddraw-use-llvm=true -Dgallium-rusticl=false '
                '-Dvideo-codecs= -Dtools= -Dvulkan-layers= -Dallow-fallback-for= -Dexpat=enabled -Dxmlconfig=enabled '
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
           "assert options['platforms']==['x11']\n"
           "assert options['gbm']=='enabled'\n"
           "assert options['libgbm-external'] is False\n"
           "assert options['egl']=='enabled'\n"
           "assert options['glvnd']=='disabled'\n"
           "assert options['shared-llvm']=='enabled'\n"
           "assert options['opengl'] is True\n"
           "assert options['auto_features']=='disabled'\n"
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
              "# Validate Mesa's own DRI loader, GBM plugin and EGL (loaded with dlopen by dril).\n"
              "python3 -I - <<'PYVERIFY'\n"
              'import os, re, subprocess\n'
              'from pathlib import Path\n'
              '\n'
              "stage = (Path(os.environ['DESTDIR']) / 'usr/lib').resolve(strict=True)\n"
              "inherited = Path('/usr/lib').resolve(strict=True)\n"
              "loader = inherited / 'ld-linux-x86-64.so.2'\n"
              "objects = ('libGL.so.1', 'dri/swrast_dri.so', 'dri/libdril_dri.so',\n"
              "           'libgallium-25.3.0.so', 'libgbm.so.1', 'gbm/dri_gbm.so', 'libEGL.so.1')\n"
              'for name in objects:\n'
              '    obj = stage / name\n'
              '    real = obj.resolve(strict=True)\n'
              '    assert real.is_relative_to(stage) and real.is_file() and real.stat().st_size, name\n'
              "    header = subprocess.check_output(['readelf', '-h', str(obj)], text=True)\n"
              "    assert re.search(r'Type:\\s+DYN\\b', header), name\n"
              "for link, target in (('libGL.so', 'libGL.so.1'), ('libgbm.so', 'libgbm.so.1'),\n"
              "                     ('libEGL.so', 'libEGL.so.1'),\n"
              "                     ('dri/swrast_dri.so', 'dri/libdril_dri.so')):\n"
              '    assert (stage / link).samefile(stage / target), link\n'
              "symbols = subprocess.check_output(['readelf', '--dyn-syms', '--wide',\n"
              "                                   str(stage / 'dri/swrast_dri.so')], text=True)\n"
              "assert any('__driDriverGetExtensions_swrast' in line and ' UND ' not in line\n"
              "           for line in symbols.splitlines()), 'swrast DRI entry point missing'\n"
              "dynamic = subprocess.check_output(['readelf', '-d', str(stage / 'libgallium-25.3.0.so')], text=True)\n"
              "assert 'Shared library: [libLLVM.so.21.1]' in dynamic, 'monolithic LLVM linkage missing'\n"
              '# Resolve complete transitive DT_NEEDED closure with the actual in-root loader.\n'
              '# Do not consult the build tree, ambient loader variables or the ld.so cache.\n'
              "env = {k: v for k, v in os.environ.items() if not k.startswith('LD_')}\n"
              "mesa_dsos = {'libGL.so.1', 'libgbm.so.1', 'libEGL.so.1', 'libgallium-25.3.0.so'}\n"
              'for name in objects:\n'
              '    obj = stage / name\n'
              "    result = subprocess.run([str(loader), '--inhibit-cache', '--library-path',\n"
              "                             f'{stage}:{inherited}', '--list', str(obj)],\n"
              '                            env=env, text=True, stdout=subprocess.PIPE,\n'
              '                            stderr=subprocess.STDOUT, check=True)\n'
              "    print(f'{name}:\\n{result.stdout}', flush=True)\n"
              "    assert 'not found' not in result.stdout, name\n"
              '    resolved = {}\n'
              '    for line in result.stdout.splitlines():\n'
              "        match = re.match(r'\\s*(\\S+)\\s+=>\\s+(/.+?)\\s+\\(', line)\n"
              '        if match:\n'
              '            soname, path = match.groups()\n'
              '            real = Path(path).resolve(strict=True)\n'
              '            assert real.is_relative_to(stage) or real.is_relative_to(inherited), line\n'
              '            if soname in mesa_dsos:\n'
              '                assert real.samefile(stage / soname), line\n'
              '            resolved[soname] = real\n'
              '        else:\n'
              "            direct = re.match(r'\\s*(/.+?)\\s+\\(', line)\n"
              '            if direct:\n'
              '                real = Path(direct.group(1)).resolve(strict=True)\n'
              '                assert real.is_relative_to(stage) or real.is_relative_to(inherited), line\n'
              '            elif line.strip():\n'
              "                assert re.match(r'\\s*linux-vdso\\.so\\.1\\s+\\(', line), line\n"
              "    if name == 'libgallium-25.3.0.so':\n"
              "        assert resolved['libLLVM.so.21.1'].samefile(inherited / 'libLLVM.so.21.1')\n"
              'PYVERIFY\n'
              '# Require staged metadata as well as its complete static dependency names.\n'
              'for pc in gl dri gbm egl; do test -f "$DESTDIR/usr/lib/pkgconfig/$pc.pc"; done\n'
              'PKG_CONFIG_LIBDIR="$DESTDIR/usr/lib/pkgconfig:/usr/lib/pkgconfig:/usr/share/pkgconfig" pkgconf --exists '
              '--static gl dri gbm egl\n'
              'install -Dm644 "upstream/mesa-25.3.0/docs/license.rst" "$DESTDIR/usr/share/licenses/mesa/license.rst"\n'
              'install -Dm644 "upstream/mesa-25.3.0/src/mesa/glapi/glapi/gen/license.py" '
              '"$DESTDIR/usr/share/licenses/mesa/glapi-generator-license.py"\n'
              'test -f "$DESTDIR/usr/include/GL/internal/dri_interface.h"\n'
              'test -f "$DESTDIR/usr/lib/pkgconfig/dri.pc"']],
 'environment': {'PKG_CONFIG_LIBDIR': '/usr/lib/pkgconfig:/usr/share/pkgconfig',
                 'PKG_CONFIG_PATH': '',
                 'CMAKE_PREFIX_PATH': '/usr'}}
