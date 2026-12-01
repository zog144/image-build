#!/usr/bin/env python3
"""Run corrected selected setuptools source recipe in disposable CI, not native."""
import ast
import base64
import csv
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import urllib.request
import zipfile

ROOT=Path(__file__).resolve().parents[1]
DIST="setuptools-82.0.1.dist-info/"
PINNED={"distutils-precedence.pth":["2638ce9e2500e572a5e0de7faed6661eb569d1b696fcba07b0dd223da5f5d224",151],"_distutils_hack/__init__.py":["df81e6bcba34ee3e3952f776551fb669143b9490fdd6c4caeb32609f97e985b4",6755],"_distutils_hack/override.py":["12efecf8d17a5486780aa774b5b6c0e70b56932d8864f35df1eb7a18bb759b3a",44]}

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def rows(raw):
    result={}
    for row in csv.reader(io.StringIO(raw.decode()),strict=True):
        assert len(row)==3 and row[0] not in result
        result[row[0]]=tuple(row[1:])
    return result

def entry(raw):
    return ("sha256="+base64.urlsafe_b64encode(hashlib.sha256(raw).digest()).decode().rstrip("="),str(len(raw)))

def main():
    stage=ROOT/"project/package/resident312-setuptools/stages/final"
    scratch=Path(os.environ["RUNNER_TEMP"])/"setuptools-recipe"
    upstream=scratch/"upstream"
    upstream.mkdir(parents=True)
    dest=scratch/"root"
    dest.mkdir()
    source,=ast.literal_eval((stage/"sources.py").read_text())
    with urllib.request.urlopen(source["url"],timeout=90) as response:
        raw=response.read(8*1024*1024+1)
    assert len(raw)<=8*1024*1024 and sha(raw)==source["sha256"]
    with tarfile.open(fileobj=io.BytesIO(raw),mode="r:gz") as archive:
        members=archive.getmembers()
        assert sum(m.size for m in members)<64*1024*1024 and all(m.isfile() or m.isdir() for m in members)
        archive.extractall(upstream,filter="data")
    recipe=ast.literal_eval((stage/"build.py").read_text())
    env={**os.environ,"PIP_NO_INDEX":"1","PYTHONNOUSERSITE":"1","PYTHONSAFEPATH":"1","DESTDIR":str(dest)}
    for key in ("PYTHONPATH","PYTHONHOME","SETUPTOOLS_USE_DISTUTILS"):
        env.pop(key,None)
    # No edits to test or hook policy: only runner interpreter, install
    # prefix and its ABI path are substituted. Native configure is not run.
    for phase in ("build","test","install"):
        command,=recipe[phase]
        adapted=command[-1].replace("/usr/bin/python3.12",sys.executable)
        if phase=="install":
            assert "--no-compile-bytecode" in adapted
            adapted=adapted.replace("--destdir","--prefix=/usr --destdir")
            adapted=adapted.replace("/usr/lib/python3.12/","/usr/lib/python"+f"{sys.version_info.major}.{sys.version_info.minor}"+"/")
        subprocess.run([*command[:-1],adapted],cwd=scratch,env=env,check=True)
    wheel,=upstream.glob("*/dist/setuptools-82.0.1-py3-none-any.whl")
    site,=dest.glob("usr/lib/python*/site-packages")
    record=(site/DIST/"RECORD").read_bytes()
    installed=rows(record)
    with zipfile.ZipFile(wheel) as z:
        archive=rows(z.read(DIST+"RECORD"))
        assert set(installed)==set(archive)==set(z.namelist())
        assert installed[DIST+"RECORD"]==("","")
        for name in installed:
            target=site/name
            assert target.is_file() and not target.is_symlink()
            if name!=DIST+"RECORD":
                raw=target.read_bytes()
                assert raw==z.read(name) and installed[name]==archive[name]==entry(raw)
            if name in PINNED:
                assert [sha(target.read_bytes()),target.stat().st_size]==PINNED[name]
                assert target.stat().st_mode&0o777==0o644
        vendored=sum(n.startswith("setuptools/_vendor/") for n in archive)
        assert vendored>0
    assert not list(dest.rglob("*.pyc"))
    assert {p.relative_to(site).as_posix() for p in site.rglob("*") if p.is_file() or p.is_symlink()}==set(installed)
    venv=scratch/"probe"
    subprocess.run([sys.executable,"-m","venv","--without-pip",str(venv)],check=True)
    probe_site,=venv.glob("lib/python*/site-packages")
    assert not list(probe_site.iterdir())
    shutil.copytree(site,probe_site,dirs_exist_ok=True)
    code=r"""
import json,os,sys
from pathlib import Path
site=Path(sys.argv[1])
assert "_distutils_hack" in sys.modules
assert str(site) in sys.path and not any("site-packages" in p and p!=str(site) for p in sys.path)
finders=[[getattr(f,"__module__",type(f).__module__),getattr(f,"__name__",type(f).__name__)] for f in sys.meta_path]
assert finders==[["_distutils_hack","DistutilsMetaFinder"],["_frozen_importlib","BuiltinImporter"],["_frozen_importlib","FrozenImporter"],["_frozen_importlib_external","PathFinder"]]
assert sys.flags.isolated and not sys.flags.no_site and sys.dont_write_bytecode
assert os.environ.get("SETUPTOOLS_USE_DISTUTILS") is None
assert Path(sys.modules["_distutils_hack"].__file__).relative_to(site).as_posix()=="_distutils_hack/__init__.py"
import distutils
assert Path(distutils.__file__).relative_to(site).as_posix()=="setuptools/_distutils/__init__.py"
print(json.dumps({"policy":"setuptools-82.0.1-distutils-local-v1","isolated":True,"site_enabled":True,"dont_write_bytecode":True,"setuptools_use_distutils":None,"meta_path":finders,"shim_origin":"usr/lib/python3.12/site-packages/_distutils_hack/__init__.py","distutils_origin":"usr/lib/python3.12/site-packages/setuptools/_distutils/__init__.py","shim_loaded_at_startup":True},sort_keys=True))
"""
    output=subprocess.check_output([str(venv/"bin/python"),"-I","-B","-c",code,str(probe_site)],env=env,text=True)
    out=Path(os.environ["RUNNER_TEMP"])/"setuptools-runner-only"
    out.mkdir()
    shutil.copy2(wheel,out/wheel.name)
    (out/"installed.RECORD").write_bytes(record)
    result={"status":"RUNNER_ONLY_NOT_NATIVE","source_sha256":source["sha256"],"archive_sha256":sha(wheel.read_bytes()),"record_sha256":sha(record),"record_members":len(installed),"vendored_members":vendored,"bytecode_count":0,"startup":json.loads(output),"native_generation_accepted":False,"installation_accepted":False}
    (out/"observation.json").write_text(json.dumps(result,sort_keys=True)+"\n")
    print("SETUPTOOLS_RECIPE_RUNNER_ONLY",json.dumps(result,sort_keys=True))

if __name__=="__main__":
    main()
