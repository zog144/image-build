#!/usr/bin/env python3
"""Read-only native I/O boundary snapshot, no root-tree traversal.

Use explicit non-overlapping backing devices. Linux diskstats sector counts
are 512-byte units. cgroup io.stat is a separate attribution source, not
additive with whole-device stats. Run before/after each agreed phase.
"""
import argparse
import json
from pathlib import Path
import time


def read_devices(selected):
    rows={}
    for line in Path('/proc/diskstats').read_text().splitlines():
        fields=line.split()
        key=fields[0]+':'+fields[1]
        if key in selected:
            rows[key]=dict(name=fields[2],read_bytes=int(fields[5])*512,
                write_bytes=int(fields[9])*512,reads=int(fields[3]),writes=int(fields[7]))
    if set(rows)!=set(selected):
        raise SystemExit('requested backing device missing from diskstats')
    return rows


def read_process(pid):
    directory=Path('/proc')/str(pid)
    # Field 22, with a comm that may contain spaces or parentheses.
    stat=directory.joinpath('stat').read_text().rsplit(')',1)[1].split()
    return dict(start_ticks=int(stat[19]),io={k:int(v) for k,v in
        (line.split(':',1) for line in directory.joinpath('io').read_text().splitlines())})


def read_cgroup(path):
    values={}
    for line in (Path(path)/'io.stat').read_text().splitlines():
        device,*fields=line.split()
        values[device]={k:int(v) for k,v in (field.split('=',1) for field in fields)}
    return values


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--phase',required=True)
    parser.add_argument('--device',action='append',required=True,help='explicit backing major:minor; never sum stacked/partition and parent')
    parser.add_argument('--pid',action='append',type=int,default=[])
    parser.add_argument('--cgroup',action='append',default=[],help='exact disjoint cgroup-v2 path')
    args=parser.parse_args()
    if len(set(args.device))!=len(args.device):parser.error('duplicate device')
    print(json.dumps(dict(schema=1,phase=args.phase,monotonic_ns=time.monotonic_ns(),
        boot_id=Path('/proc/sys/kernel/random/boot_id').read_text().strip(),
        devices=read_devices(args.device),processes={str(p):read_process(p) for p in args.pid},
        cgroups={p:read_cgroup(p) for p in args.cgroup}),sort_keys=True))


if __name__=='__main__':main()
