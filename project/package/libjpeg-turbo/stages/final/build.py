# Data only; parsed with ast.literal_eval.
{'configure': [['/bin/bash',
                '-eu',
                '-o',
                'pipefail',
                '-c',
                'cd upstream/libjpeg-turbo-3.2.0\n'
                'cmake -S . -B build-zog -G Ninja -DCMAKE_INSTALL_PREFIX=/usr -DCMAKE_INSTALL_LIBDIR=lib '
                '-DCMAKE_BUILD_TYPE=Release -DENABLE_SHARED=ON -DENABLE_STATIC=OFF -DWITH_TURBOJPEG=ON '
                '-DWITH_JNA=OFF -DWITH_TOOLS=OFF -DWITH_TESTS=OFF -DWITH_SIMD=OFF']],
 'build': [['/bin/bash',
            '-eu',
            '-o',
            'pipefail',
            '-c',
            'cd upstream/libjpeg-turbo-3.2.0\ncmake --build build-zog --parallel 2']],
 'test': [['/bin/bash',
           '-eu',
           '-o',
           'pipefail',
           '-c',
           'cd upstream/libjpeg-turbo-3.2.0\n'
           "cat > build-zog/zog-tjpeg-smoke.c <<'ZOG_JPEG'\n"
           '#include <stddef.h>\n'
           '#include <stdlib.h>\n'
           '#include <string.h>\n'
           '#include "turbojpeg.h"\n'
           'int main(void) {\n'
           '    unsigned char input[8*8*3], output[8*8*3], *encoded = NULL;\n'
           '    size_t length = 0;\n'
           '    tjhandle c = tj3Init(TJINIT_COMPRESS), d = tj3Init(TJINIT_DECOMPRESS);\n'
           '    int rc = 1;\n'
           '    memset(input, 96, sizeof(input));\n'
           '    if (!c || !d ||\n'
           '        tj3Set(c, TJPARAM_QUALITY, 90) ||\n'
           '        tj3Set(c, TJPARAM_SUBSAMP, TJSAMP_444) ||\n'
           '        tj3Compress8(c, input, 8, 0, 8, TJPF_RGB, &encoded, &length) ||\n'
           '        !length || tj3DecompressHeader(d, encoded, length) ||\n'
           '        tj3Get(d, TJPARAM_JPEGWIDTH) != 8 ||\n'
           '        tj3Get(d, TJPARAM_JPEGHEIGHT) != 8 ||\n'
           '        tj3Decompress8(d, encoded, length, output, 0, TJPF_RGB))\n'
           '        goto done;\n'
           '    for (size_t i = 0; i < sizeof(output); ++i)\n'
           '        if (abs((int)output[i] - input[i]) > 2)\n'
           '            goto done;\n'
           '    rc = 0;\n'
           'done:\n'
           '    if (encoded) tj3Free(encoded);\n'
           '    if (c) tj3Destroy(c);\n'
           '    if (d) tj3Destroy(d);\n'
           '    return rc;\n'
           '}\n'
           'ZOG_JPEG\n'
           'cc -Isrc build-zog/zog-tjpeg-smoke.c -Lbuild-zog -lturbojpeg -o build-zog/zog-tjpeg-smoke\n'
           'LD_LIBRARY_PATH="$PWD/build-zog" build-zog/zog-tjpeg-smoke']],
 'install': [['/bin/bash',
              '-eu',
              '-o',
              'pipefail',
              '-c',
              'cd upstream/libjpeg-turbo-3.2.0\n'
              'test -n "$DESTDIR"\n'
              'DESTDIR="$DESTDIR" cmake --install build-zog --prefix /usr\n'
              'install -Dm644 LICENSE.md "$DESTDIR/usr/share/licenses/libjpeg-turbo/LICENSE.md"']],
 'environment': {'PKG_CONFIG_LIBDIR': '/usr/lib/pkgconfig:/usr/share/pkgconfig',
                 'PKG_CONFIG_PATH': '',
                 'CMAKE_PREFIX_PATH': '/usr'}}
