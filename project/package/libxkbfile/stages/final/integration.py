# Data only; parsed with ast.literal_eval.
{'project': 'libxkbfile',
 'stage_id': 'final',
 'version': '1.2.0',
 'base_contract': 'Exact selected Zog compiler, Meson, Ninja, pkgconf, Xorg protocol and Xlib. Upstream 1.2.0 '
                  'release uses Meson only, not Autotools.',
 'dependency_review': {'date': '2026-10-10',
                       'fedora_rawhide': '81b3b98d4e63e84c1c190cd7b4c1416aca4206f6',
                       'upstream_build_metadata': 'Original 1.2.0 archive verified: meson.build, src/meson.build '
                                                  'and xkbfile.pc.in; uses kbproto, x11 and xproto.'},
 'patches': [],
 'patches_complete': True,
 'test_scope': 'Exact source configure, two-job shared build, test and install (all required outputs) pass with '
               'diagnostic X11 and kbproto; native input/ELF closure remains unverified.',
 'customization_tag': 'CC'}
