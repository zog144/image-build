# Data only; parsed with ast.literal_eval.
{'project': 'xterm',
 'stage_id': 'final',
 'version': '412',
 'native_admission': 'HOLD: native termcap/Xaw/font closure, rights and Workspace smoke.',
 'base_contract': 'Exact xterm 412; inherited selected X11 libraries, ncurses/terminfo and indexed core X11 '
                  'fonts. Native UTF-8/ISO10646-1 bitmap path; no Xft or external legacy encoding filter.',
 'selected_build_flags': ['--with-app-defaults=/usr/share/X11/app-defaults',
                          '--disable-setuid',
                          '--disable-setgid',
                          '--enable-256-color',
                          '--disable-freetype',
                          '--disable-luit'],
 'dependency_review': {'source_inspection': 'Original xterm 412 release SHA-256, COPYING/selected notices and '
                                            'configure options verified; diagnostic hosted configure stopped '
                                            'at unavailable Athena dev library.',
                       'runtime_resources': ['XTerm',
                                             'xterm terminfo entry',
                                             'X11 font path',
                                             'Terminus normal/bold ISO10646-1 PCFs'],
                       'excluded_optional': ['Xft/FreeType rendering (bitmap font selected)',
                                             'external luit legacy encoding translation (native UTF-8 '
                                             'retained)']},
 'test_scope': 'No native compilation, terminfo ownership, environment isolation, rights/redistribution or '
               'Workspace launch verified.',
 'customization_tag': 'CC'}
