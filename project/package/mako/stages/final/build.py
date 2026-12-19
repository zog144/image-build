# Data only; parsed with ast.literal_eval.
{'environment': {'PIP_NO_INDEX': '1',
                 'PYTHONNOUSERSITE': '1',
                 'PYTHONPATH': '',
                 'PKG_CONFIG_LIBDIR': '/usr/lib/pkgconfig:/usr/share/pkgconfig',
                 'PKG_CONFIG_PATH': '',
                 'CMAKE_PREFIX_PATH': '/usr'},
 'build': [['/bin/bash',
            '-eu',
            '-o',
            'pipefail',
            '-c',
            'cd upstream/mako-1.4.3\n'
            "python3 -I - <<'PYBUILD'\n"
            'import pathlib,tomllib,importlib\n'
            'from importlib.metadata import version\n'
            "p=tomllib.loads(pathlib.Path('pyproject.toml').read_text())\n"
            'assert '
            "p['build-system']=={'requires':['setuptools>=77.0.0'],'build-backend':'setuptools.build_meta'}\n"
            "assert p['project']['dependencies']==['MarkupSafe >= 2.0']\n"
            "assert int(version('setuptools').split('.')[0])>=77\n"
            "assert int(version('MarkupSafe').split('.')[0])>=2\n"
            "backend=importlib.import_module('setuptools.build_meta')\n"
            'from packaging.requirements import Requirement\n'
            'from importlib.metadata import version\n'
            'for text in backend.get_requires_for_build_wheel({}):\n'
            ' req=Requirement(text)\n'
            " assert req.name.lower().replace('_','-') in ('wheel','setuptools','packaging'),text\n"
            ' assert req.specifier.contains(version(req.name),prereleases=True),text\n'
            "pathlib.Path('dist').mkdir(exist_ok=True)\n"
            "print(backend.build_wheel(str(pathlib.Path('dist').resolve()),{}))\n"
            'PYBUILD']],
 'test': [['/bin/bash',
           '-eu',
           '-o',
           'pipefail',
           '-c',
           'test "$(find upstream/mako-1.4.3/dist -name \'*.whl\' | wc -l)" -eq 1']],
 'install': [['/bin/bash',
              '-eu',
              '-o',
              'pipefail',
              '-c',
              'test -n "${DESTDIR:-}"; cd upstream/mako-1.4.3; python3 -I -m installer '
              '--destdir="$DESTDIR" dist/*.whl; install -Dm644 LICENSE '
              '"$DESTDIR/usr/share/licenses/mako/LICENSE"']]}
