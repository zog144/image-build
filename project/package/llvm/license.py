# Data only; parsed with ast.literal_eval.
{'schema': 1,
 'package': 'llvm',
 'version': '21.1.6',
 'source': {'url': 'https://github.com/llvm/llvm-project/releases/download/llvmorg-21.1.6/llvm-21.1.6.src.tar.xz',
            'sha256': '908bce97be0275943414b45af2e2b20e8f6d5d9266fdc120bd59f096ebc547ad'},
 'status': 'unresolved',
 'expression': 'Apache-2.0 WITH LLVM-exception',
 'evidence': [{'path': 'llvm-21.1.6.src/LICENSE.TXT',
               'sha256': '8d85c1057d742e597985c7d4e6320b015a9139385cff4cbae06ffc0ebe89afee',
               'source_sha256': '908bce97be0275943414b45af2e2b20e8f6d5d9266fdc120bd59f096ebc547ad'},
              {'path': 'llvm-21.1.6.src/include/llvm/Support/LICENSE.TXT',
               'sha256': '54cbc326a78b9400065bfc5830a57fdcdaf808286d4ac35d8a9e324aa77b7241',
               'source_sha256': '908bce97be0275943414b45af2e2b20e8f6d5d9266fdc120bd59f096ebc547ad'},
              {'path': 'llvm-21.1.6.src/lib/Support/BLAKE3/LICENSE',
               'sha256': '6a94bedb8b707ed97f6e310d0d015ab14e0683ffa0a612b02958581b9cc9fc0e',
               'source_sha256': '908bce97be0275943414b45af2e2b20e8f6d5d9266fdc120bd59f096ebc547ad'},
              {'path': 'llvm-21.1.6.src/test/YAMLParser/LICENSE.txt',
               'sha256': 'd0d8b09800a45cd982e9568fc7669d9c1a4c330e275a821bbe24d54366d16fe9',
               'source_sha256': '908bce97be0275943414b45af2e2b20e8f6d5d9266fdc120bd59f096ebc547ad'},
              {'path': 'llvm-21.1.6.src/utils/lit/LICENSE.TXT',
               'sha256': '8d85c1057d742e597985c7d4e6320b015a9139385cff4cbae06ffc0ebe89afee',
               'source_sha256': '908bce97be0275943414b45af2e2b20e8f6d5d9266fdc120bd59f096ebc547ad'},
              {'path': 'cmake-21.1.6.src/Modules/FindLibcCommonUtils.cmake',
               'sha256': 'f2a04cc1e1d618ed4ba46b5d22814bc388dcd7c431534bfb575336ade16d9676',
               'source_sha256': 'e364f135fa14c343d70cac96f577f44e8e20bf026682f647f8c3c5687a0bebd1'},
              {'path': 'third-party-21.1.6.src/siphash/include/siphash/SipHash.h',
               'sha256': '0a39a86eef97c27c63d40586c9ae7d19445ffc5e3f05362677a73d1bc3e6fdb5',
               'source_sha256': '8d09dc219cdb3da7dafd2161836aacdd6e02c1a113498ab5f37688599406dc8a'},
              {'path': 'third-party-21.1.6.src/benchmark/LICENSE',
               'sha256': 'cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30',
               'source_sha256': '8d09dc219cdb3da7dafd2161836aacdd6e02c1a113498ab5f37688599406dc8a'},
              {'path': 'third-party-21.1.6.src/benchmark/AUTHORS',
               'sha256': '01381fc0a41026d63b697593dcdef93ed6fe4402f02f6378e9c3b739aca592ed',
               'source_sha256': '8d09dc219cdb3da7dafd2161836aacdd6e02c1a113498ab5f37688599406dc8a'},
              {'path': 'third-party-21.1.6.src/unittest/googlemock/LICENSE.txt',
               'sha256': '9702de7e4117a8e2b20dafab11ffda58c198aede066406496bef670d40a22138',
               'source_sha256': '8d09dc219cdb3da7dafd2161836aacdd6e02c1a113498ab5f37688599406dc8a'},
              {'path': 'third-party-21.1.6.src/unittest/googletest/LICENSE.TXT',
               'sha256': '9702de7e4117a8e2b20dafab11ffda58c198aede066406496bef670d40a22138',
               'source_sha256': '8d09dc219cdb3da7dafd2161836aacdd6e02c1a113498ab5f37688599406dc8a'},
              {'path': 'llvm-21.1.6.src/lib/Support/COPYRIGHT.regex',
               'sha256': '0424e57d4303164dc59a8509c20dae0518b853692e5c2b0e98b11816fdbc97c7',
               'source_sha256': '908bce97be0275943414b45af2e2b20e8f6d5d9266fdc120bd59f096ebc547ad'}],
 'components': [{'scope': 'Source/bundled components',
                 'expression': None,
                 'status': 'unresolved',
                 'notes': 'Original archive bytes verified; independent component copyright and '
                          'distribution-rights review remains required.'},
                {'scope': 'Matching CMake release source archive',
                 'expression': None,
                 'status': 'unresolved',
                 'notes': 'Selected original CMake companion archive verified; preserve SPDX-bearing '
                          'FindLibcCommonUtils.cmake. Archive has no standalone LICENSE; complete companion scope '
                          'remains unresolved.'},
                {'scope': 'Matching third-party release archive: siphash/include/siphash/SipHash.h is compiled '
                          'through LLVMSupport',
                 'expression': 'Apache-2.0 WITH LLVM-exception',
                 'status': 'unresolved',
                 'notes': 'Selected original third-party archive and attribution-bearing SipHash.h verified; '
                          'LLVMSupport SipHash.cpp compiled in hosted test. Complete adaptation rights remain '
                          'unresolved.'},
                {'scope': 'Excluded benchmark and unittest source trees in third-party companion',
                 'expression': None,
                 'status': 'unresolved',
                 'notes': 'Original benchmark LICENSE/AUTHORS and both GoogleTest/GoogleMock LICENSE members '
                          'verified and retained. Configuration excludes benchmark and unittest builds; source '
                          'redistribution review remains unresolved.'},
                {'scope': 'LLVMSupport regcomp.c, regerror.c, regexec.c, regfree.c',
                 'expression': None,
                 'status': 'declared',
                 'notes': 'Selected CMake Support source list includes these files; preserve the original Spencer '
                          'and Regents notices and source-origin credit. Full LLVM component rights remain '
                          'unresolved.'}],
 'patches': [],
 'notes': ['Do not publish or redistribute until extracted source notices and complete file-level rights are '
           'reviewed.',
           'Source archive exact digest and selected original-member hashes verified by GitHub Actions run '
           '41310820294; independent legal/feature-scoped component rights remain unresolved.',
           'Selected upstream rights members: LICENSE.TXT, include/llvm/Support/LICENSE.TXT, '
           'lib/Support/BLAKE3/LICENSE, test/YAMLParser/LICENSE.txt, utils/lit/LICENSE.TXT. Previous '
           'review-evidence status: archive-member-hashes-verified-rights-review-pending.',
           'Benchmark and unittest directories excluded by configuration; main, CMake and third-party original '
           'archive rights remain unresolved.',
           '2026-12-19 hosted pass retrieved all three exact official release archives, verified their source '
           'digests and all declared original-member hashes. This does not change independent rights status.'],
 'scope': 'Exact llvm source/member SHA-256 evidence only; complete component rights/public redistribution review '
          'not approved'}
