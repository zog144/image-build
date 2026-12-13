"""Advisory installed-output dependency candidates, never recipe mutations."""
from pathlib import Path,PurePosixPath
import re
import shutil
import subprocess

def inspect(package,output,rows,available,declared):
    providers={};exact={}
    for name,entries in available.items():
        for row in entries:
            if row['kind'] in ('file','symlink'):
                path='/'+row['path']
                providers.setdefault(PurePosixPath(path).name,set()).add(name)
                exact.setdefault(path,set()).add(name)
    allowed=set(declared)|{package}
    report={'schema':1,'scope':'installed-output-advisory','findings':[],'uninspected':[],
        'limitations':['Candidate basename/path matches only; no proof of build-time, static-link or dynamic-loader dependency closure.']}
    readelf=shutil.which('readelf')
    for row in rows:
        if row['kind']!='file':
            continue
        path=Path(output)/row['path']
        try:
            with path.open('rb') as stream:
                header=stream.read(256)
            refs=[]
            if header.startswith(b'\x7fELF'):
                if not readelf:
                    report['uninspected'].append(dict(path=row['path'],reason='readelf unavailable'));continue
                result=subprocess.run([readelf,'-W','-d','-l',str(path)],capture_output=True,text=True,timeout=15,check=False)
                if result.returncode:
                    report['uninspected'].append(dict(path=row['path'],reason='readelf failed'));continue
                refs.extend((name,providers.get(name,set()),'elf-needed') for name in re.findall(r'\(NEEDED\).*?\[([^\]]+)\]',result.stdout))
                refs.extend((name,exact.get(name,set()),'elf-interpreter') for name in re.findall(r'Requesting program interpreter: ([^\]]+)\]',result.stdout))
            elif header.startswith(b'#!') and row['mode']&0o111:
                parts=header.splitlines()[0][2:].decode(errors='replace').strip().split()
                if parts and parts[0].startswith('/'):
                    refs.append((parts[0],exact.get(parts[0],set()),'shebang'))
            for needed,owners,kind in refs:
                if owners and not owners&allowed:
                    report['findings'].append(dict(path=row['path'],reference=needed,kind=kind,
                        candidate_providers=sorted(owners),disposition='potential-undeclared-dependency'))
        except (OSError,subprocess.SubprocessError) as error:
            report['uninspected'].append(dict(path=row['path'],reason=type(error).__name__))
    return report
