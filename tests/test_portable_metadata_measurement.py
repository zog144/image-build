"""Diagnostic only; PR48 source remains unchanged. Hosted synthetic controller.

Count actual metadata inventories of the original compiler root, not inferred
physical read/write bytes. Timing includes fixture overhead and is not a Fonts
or native-systemd estimate.
"""
import json
from pathlib import Path
import sys
import time
import tarfile
from dataclasses import replace

from zog.image_build import filesystem, portable_adoption
from zog.image_build.integrity import DEVELOPMENT
from zog.image_build.runner import BoxControlRunner
from test_portable_compiler import selected_fixture
from test_shared_compilation import FixtureController


def test_metadata_traversal_measurement(tmp_path,monkeypatch):
    reopen,b,source,target,_,calls=selected_fixture(tmp_path)
    original_root=target/"root"
    shared=reopen(compilation_environment="shared")
    selection=shared._select(target)
    callback=shared.runner.execute
    class Control(FixtureController):
        def execute_for_attempt(self,req,checkpoint):
            return callback(replace(req,root=self.root))
    control=Control(tmp_path,selection,DEVELOPMENT,"shared")
    shared.runner=BoxControlRunner(execute=control)
    phase="select"
    rows=[]
    original=filesystem.inventory
    def observed(root,*,content_hashes=True):
        start=time.perf_counter()
        result=original(root,content_hashes=content_hashes)
        if Path(root)==original_root:
            rows.append(dict(phase=phase,kind="compiler-inventory",seconds=time.perf_counter()-start,
                             entries=len(result),hashed=content_hashes,
                             logical_content_hash_bytes=sum(r.get("size",0) for r in result if r["kind"]=="file") if content_hashes else 0))
        return result
    for module in tuple(sys.modules.values()):
        if getattr(module,"__name__","").startswith("zog.image_build") and getattr(module,"inventory",None) is original:
            monkeypatch.setattr(module,"inventory",observed)
    for name in ("_subject","_verify_lineage_locked"):
        fn=getattr(portable_adoption,name)
        def measure(*args,_fn=fn,_name=name,**kwargs):
            start=time.perf_counter()
            try:
                return _fn(*args,**kwargs)
            finally:
                rows.append(dict(phase=phase,kind=_name,seconds=time.perf_counter()-start))
        monkeypatch.setattr(portable_adoption,name,measure)
    archives=[]
    open_tar=tarfile.open
    def tracked_tar(name=None,mode="r",*args,**kwargs):
        if mode.startswith(("w","a","x")):
            archives.append(phase)
        return open_tar(name,mode,*args,**kwargs)
    monkeypatch.setattr(tarfile,"open",tracked_tar)
    timings={}
    def timed(label,fn):
        nonlocal phase
        phase=label
        start=time.perf_counter()
        out=fn()
        timings[label]=time.perf_counter()-start
        return out
    # The initial read before instrumentation is fixture setup, not admission.
    selected=timed("select",lambda:shared._select(target))
    plan=timed("plan",lambda:shared.plan_shared_open(["fixture"],toolchain=selected))
    result=timed("build",lambda:shared.ensure(["fixture"],toolchain=selected,shared_open_plan=plan))
    pid=plan["opening"]["pipeline_id"]
    assert timed("completed-resume",lambda:shared.resume(pid)).generation==result.generation
    inventories=[r for r in rows if r["kind"]=="compiler-inventory"]
    assert inventories and not any(r["hashed"] for r in inventories)
    assert control.copies==1 and len(calls)==2 and not archives
    phases={}
    for label,elapsed in timings.items():
        selected_rows=[r for r in rows if r["phase"]==label]
        def aggregate(kind):
            items=[r for r in selected_rows if r["kind"]==kind]
            return dict(calls=len(items),inclusive_seconds=round(sum(r["seconds"] for r in items),6))
        phases[label]=dict(elapsed_seconds=round(elapsed,6),
                           compiler_inventory=aggregate("compiler-inventory"),
                           subject=aggregate("_subject"),lineage=aggregate("_verify_lineage_locked"),
                           compiler_entries_visited=sum(r["entries"] for r in selected_rows if r["kind"]=="compiler-inventory"))
    print("PORTABLE_METADATA_MEASUREMENT "+json.dumps(dict(
        phases=phases,modeled_imports=control.copies,modeled_logical_copy_bytes=control.copied_bytes,
        modeled_copy_seconds=control.preparation,compiler_root_hash_bytes=0,
        tar_write_calls=len(archives),commands=len(calls),scope="hosted fixture; inclusive timings overlap"),sort_keys=True))
