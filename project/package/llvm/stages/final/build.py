# Data only; parsed with ast.literal_eval.
{'configure': [['/bin/bash',
                '-eu',
                '-o',
                'pipefail',
                '-c',
                'test ! -e upstream/cmake && test ! -e upstream/third-party\n'
                'ln -s ../cmake-input/cmake-21.1.6.src upstream/cmake\n'
                'ln -s ../third-party-input/third-party-21.1.6.src upstream/third-party\n'
                'test -f upstream/cmake/Modules/LLVMVersion.cmake\n'
                'test -f upstream/third-party/siphash/include/siphash/SipHash.h\n'
                'command -v cmake; command -v ninja; command -v g++\n'
                'cmake -S upstream/llvm-21.1.6.src -B build-llvm -G Ninja -DCMAKE_BUILD_TYPE=Release '
                '-DCMAKE_INSTALL_PREFIX=/usr -DCMAKE_INSTALL_LIBDIR=lib -DLLVM_TARGETS_TO_BUILD=X86 '
                '-DLLVM_TARGET_ARCH=X86 -DLLVM_ENABLE_PROJECTS= -DLLVM_ENABLE_RTTI=ON -DLLVM_BUILD_LLVM_DYLIB=ON '
                '-DLLVM_LINK_LLVM_DYLIB=ON -DLLVM_ENABLE_ZLIB=FORCE_ON -DLLVM_ENABLE_ZSTD=OFF '
                '-DLLVM_ENABLE_LIBEDIT=OFF -DLLVM_ENABLE_LIBXML2=OFF -DLLVM_ENABLE_LIBPFM=OFF '
                '-DLLVM_ENABLE_Z3_SOLVER=OFF -DLLVM_INCLUDE_TESTS=OFF -DLLVM_INCLUDE_EXAMPLES=OFF '
                '-DLLVM_INCLUDE_BENCHMARKS=OFF -DLLVM_ENABLE_BINDINGS=OFF -DLLVM_INCLUDE_UTILS=OFF '
                '-DLLVM_INCLUDE_DOCS=OFF -DLLVM_INCLUDE_RUNTIMES=OFF -DLLVM_INCLUDE_TOOLS=ON '
                '-DLLVM_BUILD_TOOLS=OFF -DLLVM_TOOL_LLVM_DRIVER_BUILD=OFF -DLLVM_TOOL_LTO_BUILD=OFF '
                '-DLLVM_TOOL_GOLD_BUILD=OFF']],
 'build': [['/bin/bash',
            '-eu',
            '-o',
            'pipefail',
            '-c',
            'cmake --build build-llvm --target llvm-tblgen llvm-config --parallel 2\n'
            'cmake --build build-llvm --parallel 2']],
 'test': [['/bin/bash',
           '-eu',
           '-o',
           'pipefail',
           '-c',
           'test -x build-llvm/bin/llvm-tblgen\n'
           'test -x build-llvm/bin/llvm-config\n'
           'build-llvm/bin/llvm-config --version | grep -Fx 21.1.6\n'
           "build-llvm/bin/llvm-config --targets-built | tr ' ' '\\n' | grep -Fx X86\n"
           'test "$(build-llvm/bin/llvm-config --has-rtti)" = YES\n'
           '# LLVM 21.1 installs the libLLVM-21.so compatibility alias only at install time.\n'
           'test -s build-llvm/lib/libLLVM.so.21.1\n'
           'test build-llvm/lib/libLLVM.so -ef build-llvm/lib/libLLVM.so.21.1\n'
           "LC_ALL=C readelf -h build-llvm/lib/libLLVM.so.21.1 | grep -E 'Type:[[:space:]]+DYN'\n"
           "LC_ALL=C readelf -d build-llvm/lib/libLLVM.so.21.1 | grep -F '(SONAME)' | grep -F '[libLLVM.so.21.1]'"]],
 'install': [['/bin/bash',
              '-eu',
              '-o',
              'pipefail',
              '-c',
              'test -n "${DESTDIR:-}"; DESTDIR="$DESTDIR" cmake --install build-llvm --prefix /usr\n'
              'test -x build-llvm/bin/llvm-tblgen\n'
              'install -Dm755 build-llvm/bin/llvm-tblgen "$DESTDIR/usr/bin/llvm-tblgen"\n'
              'install -Dm755 build-llvm/bin/llvm-config "$DESTDIR/usr/bin/llvm-config"\n'
              'test -x "$DESTDIR/usr/bin/llvm-tblgen"\n'
              'test -x "$DESTDIR/usr/bin/llvm-config"\n'
              'test -s "$DESTDIR/usr/lib/libLLVM.so.21.1"\n'
              'test "$DESTDIR/usr/lib/libLLVM.so" -ef "$DESTDIR/usr/lib/libLLVM.so.21.1"\n'
              'test -L "$DESTDIR/usr/lib/libLLVM-21.so"\n'
              'test "$DESTDIR/usr/lib/libLLVM-21.so" -ef "$DESTDIR/usr/lib/libLLVM.so.21.1"\n'
              '# Query the staged executable, not the build-tree or inherited llvm-config.\n'
              'test "$("$DESTDIR/usr/bin/llvm-config" --libdir)" -ef "$DESTDIR/usr/lib"\n'
              '"$DESTDIR/usr/bin/llvm-config" --shared-mode | grep -Fx shared\n'
              '"$DESTDIR/usr/bin/llvm-config" --link-shared --libs bitwriter engine mcdisassembler mcjit core '
              'executionengine scalaropts transformutils instcombine native | grep -Fx -- -lLLVM-21\n'
              '# Verify installed libLLVM ELF/linkage closure independently before native admission.\n'
              'install -Dm644 "upstream/llvm-21.1.6.src/LICENSE.TXT" '
              '"$DESTDIR/usr/share/licenses/llvm/LICENSE.TXT"\n'
              'install -Dm644 "upstream/llvm-21.1.6.src/lib/Support/BLAKE3/LICENSE" '
              '"$DESTDIR/usr/share/licenses/llvm/BLAKE3-LICENSE"\n'
              'install -Dm644 upstream/llvm-21.1.6.src/lib/Support/COPYRIGHT.regex '
              '"$DESTDIR/usr/share/licenses/llvm/COPYRIGHT.regex"']],
 'environment': {'PKG_CONFIG_LIBDIR': '/usr/lib/pkgconfig:/usr/share/pkgconfig',
                 'PKG_CONFIG_PATH': '',
                 'CMAKE_PREFIX_PATH': '/usr'}}
