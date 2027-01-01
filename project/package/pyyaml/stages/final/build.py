# Data only; parsed with ast.literal_eval.
{'environment': {'PIP_NO_INDEX': '1',
                 'PYTHONNOUSERSITE': '1',
                 'PYTHONPATH': '',
                 'PYYAML_FORCE_LIBYAML': '0',
                 'PYYAML_FORCE_CYTHON': '0',
                 'PKG_CONFIG_LIBDIR': '/usr/lib/pkgconfig:/usr/share/pkgconfig',
                 'PKG_CONFIG_PATH': '',
                 'CMAKE_PREFIX_PATH': '/usr'},
 'prepare': [['/bin/bash',
              '-eu',
              '-o',
              'pipefail',
              '-c',
              'cd upstream/pyyaml-6.0.3\n'
              "python3 -I - <<'PYTRANSFORM'\n"
              'import pathlib,tomllib,json,hashlib\n'
              "p=pathlib.Path('pyproject.toml'); raw=p.read_text(); orig=tomllib.loads(raw)\n"
              'assert orig[\'build-system\']=={\'requires\':[\'setuptools\',"Cython; python_version < '
              '\'3.13\'","Cython>=3.0; python_version >= '
              '\'3.13\'"],\'backend-path\':[\'packaging\'],\'build-backend\':\'_pyyaml_pep517\'}\n'
              "a=raw.index('requires = ['); b=raw.index(']',a)+1\n"
              'revised=raw[:a]+"requires = [\'setuptools\']"+raw[b:]\n'
              'assert '
              "tomllib.loads(revised)['build-system']=={'requires':['setuptools'],'backend-path':['packaging'],'build-backend':'_pyyaml_pep517'}\n"
              'p.write_text(revised)\n'
              "pathlib.Path('zog-pure-python-transform.json').write_text(json.dumps({'original_sha256':hashlib.sha256(raw.encode()).hexdigest(),'revised_sha256':hashlib.sha256(revised.encode()).hexdigest(),'feature':'pure-python-only'},sort_keys=True)+'\\n')\n"
              'PYTRANSFORM']],
 'build': [['/bin/bash',
            '-eu',
            '-o',
            'pipefail',
            '-c',
            'cd upstream/pyyaml-6.0.3\n'
            "python3 -I - <<'PYBUILD'\n"
            'import pathlib,tomllib,importlib,sys,os\n'
            "p=tomllib.loads(pathlib.Path('pyproject.toml').read_text())['build-system']\n"
            'assert '
            "p=={'requires':['setuptools'],'backend-path':['packaging'],'build-backend':'_pyyaml_pep517'}\n"
            "assert os.environ['PYYAML_FORCE_LIBYAML']=='0' and os.environ['PYYAML_FORCE_CYTHON']=='0'\n"
            "sys.path.insert(0,str(pathlib.Path('packaging').resolve()))\n"
            "backend=importlib.import_module('_pyyaml_pep517')\n"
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
           'test "$(find upstream/pyyaml-6.0.3/dist -name "*none-any.whl" | wc -l)" -eq 1']],
 'install': [['/bin/bash',
              '-eu',
              '-o',
              'pipefail',
              '-c',
              'test -n "${DESTDIR:-}"; cd upstream/pyyaml-6.0.3; python3 -I -m installer '
              '--destdir="$DESTDIR" dist/*.whl; install -Dm644 LICENSE '
              '"$DESTDIR/usr/share/licenses/pyyaml/LICENSE"']]}
