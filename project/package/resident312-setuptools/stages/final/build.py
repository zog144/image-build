# Held Resident B CPython 3.12 source stage; original-source metadata checked, native build not executed.
{
  "configure": [
    [
      "/bin/bash",
      "-eu",
      "-o",
      "pipefail",
      "-c",
      "set -eu\ncd upstream/setuptools-82.0.1\ntest -x /usr/bin/python3.12\n/usr/bin/python3.12 -I - <<'ZOG_SELECTED_SOURCE'\nimport importlib.metadata,importlib.util,os,pathlib,sys,tomllib\nassert sys.version_info[:3]==(3,12,16) and sys.flags.isolated\nassert sys.executable=='/usr/bin/python3.12'\nassert not os.environ.get('PYTHONPATH') and not os.environ.get('PYTHONHOME')\nassert not any(p.startswith(('/usr/local/','/home/','/opt/host/')) for p in sys.path)\nroot=pathlib.Path.cwd(); p=tomllib.loads((root/'pyproject.toml').read_text())\nassert p['project']['name'].replace('_','-').lower()=='setuptools'\nassert str(p['project']['version'])=='82.0.1'\nrequired=[{\"dist\":\"packaging\",\"version\":\"26.3\",\"module\":\"packaging\"},{\"dist\":\"installer\",\"version\":\"1.0.1\",\"module\":\"installer\"},{\"dist\":\"wheel\",\"version\":\"0.48.0\",\"module\":\"wheel\"}]\nfor x in required:\n assert importlib.metadata.version(x['dist'])==x['version'], ('wrong selected tool',x)\n spec=importlib.util.find_spec(x['module'])\n assert spec and spec.origin and spec.origin.startswith('/usr/lib/python3.12/site-packages/'), ('Host module fallback',x)\nprint('ZOG_RESIDENT312_SELECTED_TOOLS_CONSISTENT')\nZOG_SELECTED_SOURCE"
    ]
  ],
  "build": [
    [
      "/bin/bash",
      "-eu",
      "-o",
      "pipefail",
      "-c",
      "set -eu\ncd upstream/setuptools-82.0.1\n/usr/bin/python3.12 -I - <<'ZOG_PINNED_WHEEL_BUILD'\nimport importlib,importlib.util,pathlib,sys,tomllib\nroot=pathlib.Path.cwd(); info=tomllib.loads((root/'pyproject.toml').read_text())\nfor x in info['build-system'].get('backend-path',[]):\n loc=(root/x).resolve()\n assert loc.is_relative_to(root)\n sys.path.insert(0,str(loc))\nsys.path.insert(0,str(root))\nbackend=importlib.import_module(info['build-system']['build-backend'])\nassert backend.__name__=='setuptools.build_meta'\nif info['build-system']['build-backend'].startswith('flit_core') and 'setuptools'=='flit-core':\n assert pathlib.Path(backend.__file__).resolve().is_relative_to(root)\nextra=getattr(backend,'get_requires_for_build_wheel',lambda *args: [])({})\nassert not extra,('unreviewed dynamic build requirements',extra)\n(root/'dist').mkdir(exist_ok=True)\nout=backend.build_wheel(str((root/'dist').resolve()),{})\nassert out.endswith('.whl') and len(list((root/'dist').glob('*.whl')))==1\nZOG_PINNED_WHEEL_BUILD"
    ]
  ],
  "test": [
    [
      "/bin/bash",
      "-eu",
      "-o",
      "pipefail",
      "-c",
      "set -eu\ncd upstream/setuptools-82.0.1\n/usr/bin/python3.12 -I - <<'ZOG_WHEEL_VERIFY'\nimport base64,csv,email,hashlib,io,pathlib,zipfile\nwheels=list(pathlib.Path('dist').glob('*.whl'))\nassert len(wheels)==1\nwith zipfile.ZipFile(wheels[0]) as f:\n assert f.testzip() is None\n names=f.namelist()\n assert names and len(names)==len(set(names)) and all(not p.startswith('/') and '..' not in pathlib.PurePosixPath(p).parts for p in names)\n metadata=[n for n in names if n=='setuptools-82.0.1.dist-info/METADATA']\n record=[n for n in names if n=='setuptools-82.0.1.dist-info/RECORD']\n assert len(metadata)==len(record)==1\n m=email.message_from_bytes(f.read(metadata[0]))\n assert m['Name'].lower().replace('_','-')=='setuptools' and m['Version']=='82.0.1'\n assert 'setuptools/__init__.py' in names\n rows={}\n for row in csv.reader(io.StringIO(f.read(record[0]).decode()),strict=True):\n  assert len(row)==3 and row[0] not in rows\n  rows[row[0]]=tuple(row[1:])\n assert set(rows)==set(names) and rows[record[0]]==('','')\n for name in names:\n  assert not name.endswith(('.pyc','.so')) and '__pycache__' not in name.split('/')\n  assert not name.endswith('.pth') or name=='distutils-precedence.pth'\n  if name!=record[0]:\n   data=f.read(name)\n   assert rows[name]==('sha256='+base64.urlsafe_b64encode(hashlib.sha256(data).digest()).decode().rstrip('='),str(len(data))),name\n assert any(n.startswith('setuptools/_vendor/') and n.endswith('.dist-info/METADATA') for n in names)\n assert any(n.startswith('setuptools/_vendor/') and n.endswith('.dist-info/RECORD') for n in names)\n pinned={\"distutils-precedence.pth\":[\"2638ce9e2500e572a5e0de7faed6661eb569d1b696fcba07b0dd223da5f5d224\",151],\"_distutils_hack/__init__.py\":[\"df81e6bcba34ee3e3952f776551fb669143b9490fdd6c4caeb32609f97e985b4\",6755],\"_distutils_hack/override.py\":[\"12efecf8d17a5486780aa774b5b6c0e70b56932d8864f35df1eb7a18bb759b3a\",44]}\n for name,(digest,size) in pinned.items():\n  data=f.read(name)\n  assert (hashlib.sha256(data).hexdigest(),len(data))==(digest,size),name\n print('ZOG_RESIDENT312_EXACT_WHEEL_METADATA',m['Name'],m['Version'])\nZOG_WHEEL_VERIFY"
    ]
  ],
  "install": [
    [
      "/bin/bash",
      "-eu",
      "-o",
      "pipefail",
      "-c",
      "set -eu\ntest -n \"${DESTDIR:-}\"\ncd upstream/setuptools-82.0.1\n/usr/bin/python3.12 -I -m installer --no-compile-bytecode --destdir=\"$DESTDIR\" dist/*.whl\ntest -s \"$DESTDIR/usr/lib/python3.12/site-packages/setuptools-82.0.1.dist-info/METADATA\"\ntest -s \"$DESTDIR/usr/lib/python3.12/site-packages/setuptools-82.0.1.dist-info/RECORD\"\ntest -s \"$DESTDIR/usr/lib/python3.12/site-packages/setuptools/__init__.py\"\ntest -s \"$DESTDIR/usr/lib/python3.12/site-packages/distutils-precedence.pth\"\ntest -s \"$DESTDIR/usr/lib/python3.12/site-packages/_distutils_hack/__init__.py\"\ntest -s \"$DESTDIR/usr/lib/python3.12/site-packages/_distutils_hack/override.py\"\n"
    ]
  ],
  "environment": {
    "PATH": "/usr/bin:/bin",
    "PYTHONNOUSERSITE": "1",
    "PYTHONSAFEPATH": "1",
    "PIP_NO_INDEX": "1",
    "PKG_CONFIG_LIBDIR": "/usr/lib/pkgconfig:/usr/share/pkgconfig",
    "PKG_CONFIG_SYSROOT_DIR": "/"
  }
}
