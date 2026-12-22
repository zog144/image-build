# Data only; parsed with ast.literal_eval.
{'configure': [['/bin/bash',
                '-eu',
                '-o',
                'pipefail',
                '-c',
                'cd upstream/yajl-2.1.0\n'
                'mkdir -p build-zog/include/yajl\n'
                "grep -F 'SET (YAJL_MAJOR 2)' CMakeLists.txt\n"
                "grep -F 'SET (YAJL_MINOR 1)' CMakeLists.txt\n"
                "grep -F 'SET (YAJL_MICRO 0)' CMakeLists.txt\n"
                'for header in yajl_parse.h yajl_gen.h yajl_common.h yajl_tree.h; do\n'
                '  cp "src/api/$header" build-zog/include/yajl/\n'
                'done\n'
                "sed -e 's/${YAJL_MAJOR}/2/g' -e 's/${YAJL_MINOR}/1/g' -e 's/${YAJL_MICRO}/0/g' "
                'src/api/yajl_version.h.cmake > build-zog/include/yajl/yajl_version.h\n'
                "sed -e 's@${CMAKE_INSTALL_PREFIX}@/usr@g' -e 's/${dollar}/$/g' -e 's/${LIB_SUFFIX}//g' -e "
                "'s/${YAJL_MAJOR}/2/g' -e 's/${YAJL_MINOR}/1/g' -e 's/${YAJL_MICRO}/0/g' src/yajl.pc.cmake > "
                'build-zog/yajl.pc']],
 'build': [['/bin/bash',
            '-eu',
            '-o',
            'pipefail',
            '-c',
            'cd upstream/yajl-2.1.0\n'
            'cc -O2 -std=c99 -fPIC -fvisibility=hidden -DYAJL_BUILD -DYAJL_SHARED -Ibuild-zog/include -Isrc '
            '-shared -Wl,-soname,libyajl.so.2 -o build-zog/libyajl.so.2.1.0 src/yajl.c src/yajl_lex.c '
            'src/yajl_parser.c src/yajl_buf.c src/yajl_encode.c src/yajl_gen.c src/yajl_alloc.c '
            'src/yajl_tree.c src/yajl_version.c\n'
            'ln -s libyajl.so.2.1.0 build-zog/libyajl.so.2\n'
            'ln -s libyajl.so.2 build-zog/libyajl.so']],
 'test': [['/bin/bash',
           '-eu',
           '-o',
           'pipefail',
           '-c',
           'cd upstream/yajl-2.1.0\n'
           "cat > build-zog/zog-json-smoke.c <<'ZOG_JSON'\n"
           '#include <yajl/yajl_tree.h>\n'
           '#include <yajl/yajl_version.h>\n'
           'int main(void) {\n'
           '    const char *path[] = {"answer", NULL};\n'
           '    yajl_val root = yajl_tree_parse("{\\"answer\\":42}", NULL, 0);\n'
           '    if (!root || yajl_version() != 20100) return 1;\n'
           '    yajl_val value = yajl_tree_get(root, path, yajl_t_number);\n'
           '    int ok = value && YAJL_IS_INTEGER(value) && YAJL_GET_INTEGER(value) == 42;\n'
           '    yajl_tree_free(root);\n'
           '    return ok ? 0 : 1;\n'
           '}\n'
           'ZOG_JSON\n'
           'cc -Ibuild-zog/include build-zog/zog-json-smoke.c -Lbuild-zog -lyajl -o build-zog/zog-json-smoke\n'
           'LD_LIBRARY_PATH="$PWD/build-zog" build-zog/zog-json-smoke\n'
           "readelf -d build-zog/libyajl.so.2.1.0 | grep -F 'libyajl.so.2' "]],
 'install': [['/bin/bash',
              '-eu',
              '-o',
              'pipefail',
              '-c',
              'cd upstream/yajl-2.1.0\n'
              'test -n "$DESTDIR"\n'
              'install -Dm755 build-zog/libyajl.so.2.1.0 "$DESTDIR/usr/lib/libyajl.so.2.1.0"\n'
              'ln -s libyajl.so.2.1.0 "$DESTDIR/usr/lib/libyajl.so.2"\n'
              'ln -s libyajl.so.2 "$DESTDIR/usr/lib/libyajl.so"\n'
              'install -d "$DESTDIR/usr/include/yajl"\n'
              'install -m644 build-zog/include/yajl/*.h "$DESTDIR/usr/include/yajl/"\n'
              'install -Dm644 build-zog/yajl.pc "$DESTDIR/usr/share/pkgconfig/yajl.pc"\n'
              'install -Dm644 COPYING "$DESTDIR/usr/share/licenses/yajl/COPYING"']],
 'environment': {'PKG_CONFIG_LIBDIR': '/usr/lib/pkgconfig:/usr/share/pkgconfig',
                 'PKG_CONFIG_PATH': '',
                 'CMAKE_PREFIX_PATH': '/usr'}}
