# Data only; parsed with ast.literal_eval.
{'schema': 1,
 'package': 'i3',
 'version': '4.25.1',
 'source': {'url': 'https://i3wm.org/downloads/i3-4.25.1.tar.xz',
            'sha256': '4a742bbe81b9e5ee6057f42a8e3c691d88894e93f1a5d81fe239128512ac05c0'},
 'status': 'declared',
 'expression': 'LicenseRef-i3-Selected-Scope-Unreviewed',
 'scope': 'Original LICENSE source hash verified; included generated Meson source, attribution and redistribution '
          'still HOLD.',
 'evidence': [{'path': 'i3-4.25.1/LICENSE',
               'sha256': 'cefa5e57afbfcdc39cdf3434d6d9381216ba015d4a0768ad87e358f78ea3733e',
               'source_sha256': '4a742bbe81b9e5ee6057f42a8e3c691d88894e93f1a5d81fe239128512ac05c0'},
              {'path': 'i3-4.25.1/i3bar/LICENSE',
               'sha256': '5e2eabf66d39f5ebe1eb82d8f59a7a3035e91794612e9115fe621ad8d38ff673',
               'source_sha256': '4a742bbe81b9e5ee6057f42a8e3c691d88894e93f1a5d81fe239128512ac05c0'}],
 'components': [{'scope': 'Generated config.h, Meson project tools, installed scripts and selected dependency '
                          'source',
                 'expression': None,
                 'status': 'unresolved',
                 'notes': 'Independent compiled-output and license delivery review required.'},
                {'scope': 'Installed i3bar program original standalone notice',
                 'expression': 'BSD-3-Clause',
                 'status': 'declared',
                 'notes': 'Retain original attribution and conditions for the built i3bar, even though the '
                          'initial Workspace profile has no bar; complete independent rights status unchanged.'}],
 'patches': [],
 'notes': ['No native i3 launch or redistribution authorized.']}
