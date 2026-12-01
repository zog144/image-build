"""Require pinned controller wheel METADATA/RECORD and exact source dependency closure."""
import ast,copy,importlib.util
from pathlib import Path
import pytest
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("resident_controller",ROOT/"tools/verify_resident_b_controller_source_stages.py")
verify=importlib.util.module_from_spec(spec)
spec.loader.exec_module(verify)
def stage(name,part):
 return ast.literal_eval((ROOT/"project/package"/name/"stages/final"/part).read_text())

@pytest.mark.parametrize("name,expected",[
 ("box-control",["image-build==0.2.0.dev5","dbus-next==0.2.3"]),
 ("root-control",["box-control==0.1.0","image-build==0.2.0.dev5","dbus-next==0.2.3"])
])
def test_wheel_entrypoint_and_requires_dist_exact(name,expected):
 build=stage(name,"build.py")
 conf=build["configure"][0][-1];wheel=build["test"][0][-1]
 assert "unreviewed build backend" in conf
 assert 'meta["project"]["dependencies"]' in conf
 assert "version(requirement.name) in requirement.specifier" in conf
 assert "meta.get_all(\"Requires-Dist\")" in wheel
 assert "assert observed==expected" in wheel
 assert "dict(parser[\"console_scripts\"])" in wheel
 assert all(x in conf and x in wheel for x in expected)
 assert f'assert meta["Name"].replace("_","-").lower()=="{name}"' in wheel
 assert "pathlib.Path.cwd().resolve(strict=True)" in conf
 assert "--no-compile-bytecode" in build["install"][0][-1]
 manifest=stage(name,"produce-manifest.py")
 module=name.replace("-","_")
 for leaf in ("METADATA","RECORD"):
  assert f"usr/lib/python3.12/site-packages/{module}-0.1.0.dist-info/{leaf}" in manifest["required"]

@pytest.mark.parametrize("name",["box-control","root-control"])
def test_metadata_and_record_cannot_be_removed_as_required_outputs(name):
 path=f"project/package/{name}/stages/final/produce-manifest.py"
 original=stage(name,"produce-manifest.py")
 module=name.replace("-","_")
 for leaf in ("METADATA","RECORD"):
  changed=copy.deepcopy(original)
  changed["required"].remove(f"usr/lib/python3.12/site-packages/{module}-0.1.0.dist-info/{leaf}")
  with pytest.raises(ValueError,match="NOT READY"):
   verify.verify(overrides={(name,"stages/final/produce-manifest.py"):changed})

@pytest.mark.parametrize("name",["box-control","root-control"])
def test_exact_upstream_wheel_assertions_cannot_be_weakened(name):
 original=stage(name,"build.py")
 for source in ('"Requires-Dist"', '"unreviewed build backend"','entry_points.txt'):
  changed=copy.deepcopy(original)
  replacements=0
  for key in ("configure","test"):
   original_text=changed[key][0][-1]
   changed[key][0][-1]=original_text.replace(source,"removed-assertion")
   replacements+=int(changed[key][0][-1]!=original_text)
  assert replacements>0,("synthetic mutation did not touch selected source",source)
  with pytest.raises(ValueError,match="NOT READY"):
   verify.verify(overrides={(name,"stages/final/build.py"):changed})

@pytest.mark.parametrize("name",["resident312-image-build","resident312-dbus-next","resident312-setuptools"])
def test_dependency_installer_bytecode_prohibited(name):
 original=stage(name,"build.py")
 assert "-m installer --no-compile-bytecode --destdir=" in original["install"][0][-1]
 changed=copy.deepcopy(original)
 changed["install"][0][-1]=changed["install"][0][-1].replace("--no-compile-bytecode ","")
 spec=importlib.util.spec_from_file_location("dependency_sources",ROOT/"tools/verify_resident312_transitive_sources.py")
 dependencies=importlib.util.module_from_spec(spec)
 spec.loader.exec_module(dependencies)
 with pytest.raises(ValueError,match="bytecode"):
  dependencies.verify(overrides={(name,"stages/final/build.py"):changed})

@pytest.mark.parametrize("token",["n=='setuptools-82.0.1.dist-info/METADATA'",
 "n=='setuptools-82.0.1.dist-info/RECORD'","set(rows)==set(names)","rows[name]==",
 "setuptools/_vendor/","2638ce9e2500e572a5e0de7faed6661eb569d1b696fcba07b0dd223da5f5d224"])
def test_setuptools_outer_record_and_hook_checks_required(token):
 name="resident312-setuptools"
 changed=stage(name,"build.py")
 assert token in changed["test"][0][-1]
 changed["test"][0][-1]=changed["test"][0][-1].replace(token,"REMOVED")
 spec=importlib.util.spec_from_file_location("dependency_sources",ROOT/"tools/verify_resident312_transitive_sources.py")
 dependencies=importlib.util.module_from_spec(spec)
 spec.loader.exec_module(dependencies)
 with pytest.raises(ValueError,match="setuptools outer RECORD"):
  dependencies.verify(overrides={(name,"stages/final/build.py"):changed})

@pytest.mark.parametrize("leaf",["distutils-precedence.pth","_distutils_hack/__init__.py","_distutils_hack/override.py"])
def test_setuptools_hook_required_output(leaf):
 name="resident312-setuptools"
 changed=stage(name,"produce-manifest.py")
 changed["required"].remove("usr/lib/python3.12/site-packages/"+leaf)
 spec=importlib.util.spec_from_file_location("dependency_sources",ROOT/"tools/verify_resident312_transitive_sources.py")
 dependencies=importlib.util.module_from_spec(spec)
 spec.loader.exec_module(dependencies)
 with pytest.raises(ValueError,match="exact installed module/metadata/RECORD"):
  dependencies.verify(overrides={(name,"stages/final/produce-manifest.py"):changed})
