# Data only; parsed with ast.literal_eval.
{'project': 'libxkbcommon',
 'stage_id': 'final',
 'version': '1.13.2',
 'base_contract': 'Exact authenticated immutable Zog compiler, Python tools, headers, pkgconf and predecessor '
                  'XCB/X11 libraries only; external Host fallback forbidden. Source CI does not authenticate '
                  'native environment.',
 'dependency_review': {'date': '2026-11-02',
                       'archive_inspection_run': '41498150323',
                       'remaining_native_holds': 'Genuine configured native output and link/header provenance, '
                                                 'no Host library fallback, and output notice delivery.'},
 'patches': [],
 'patches_complete': True,
 'test_scope': 'Original 1.13.2 Meson explicitly builds both shared libraries only, avoiding redundant '
               'internal test library and full suite; bounded keymap smoke uses selected installed '
               'xkeyboard-config data without X server. Native build and smoke not yet executed.',
 'customization_tag': 'CC'}
