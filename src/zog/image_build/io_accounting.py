"""Opt-in, non-authoritative I/O phase measurements.

No filesystem walks or content reads for measurement. Process counters are
not device counters or a substitute for the controller's per-job metrics.
Events are emitted to ordinary logs; they are not recovery evidence.
"""
from contextlib import contextmanager
import json
import logging
import os
from pathlib import Path
import shutil
import time


def enabled():
    return os.environ.get('ZOG_DEVELOPMENT_IO_METRICS')=='1'


def process_io():
    try:
        return {key:int(value) for key,value in
                (line.split(':',1) for line in Path('/proc/self/io').read_text().splitlines())}
    except (OSError,ValueError):
        return None


def emit(event):
    logging.getLogger(__name__).info('DEVELOPMENT_IO %s',json.dumps(event,sort_keys=True))


@contextmanager
def phase(name, **binding):
    counter={'logical_copy_bytes':0,'regular_files_copied':0}
    if not enabled():
        yield None
        return
    start=time.monotonic_ns()
    before=process_io()
    outcome='success'
    try:
        yield counter
    except BaseException:
        outcome='interrupted'
        raise
    finally:
        after=process_io()
        delta=None if before is None or after is None else {
            key:after[key]-before[key] for key in before.keys() & after.keys()}
        emit(dict(schema=1,phase=name,**binding,outcome=outcome,
                  elapsed_ns=time.monotonic_ns()-start,process_io_delta=delta,**counter))


def copy_meter(counter):
    if counter is None:
        return shutil.copy2
    def copy(source,destination):
        size=Path(source).stat().st_size
        result=shutil.copy2(source,destination)
        counter['logical_copy_bytes']+=size
        counter['regular_files_copied']+=1
        return result
    return copy
