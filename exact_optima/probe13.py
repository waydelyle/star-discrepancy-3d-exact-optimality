"""One shared CPU budget for all N=13 lower probes and exact replay."""
import os, resource, sys, subprocess
from fractions import Fraction as Q
from pathlib import Path
ledger=Path('logs/probes13.txt')
used=sum(float(l.split()[1]) for l in ledger.read_text().splitlines()) if ledger.exists() else 0
def cpu():
    r=resource.getrusage(resource.RUSAGE_CHILDREN)
    return r.ru_utime+r.ru_stime
for s in sys.argv[1:]:
    t=Q(s)
    limit=298-used
    if limit<.1:break
    path=Path('logs/N13_'+s)
    start=cpu()
    with Path(str(path)+".engine").open('x') as f:
        p=subprocess.run(['./stream','13',str(t),'1','1','-'],env=dict(os.environ,CPU_LIMIT=str(limit)),stdout=subprocess.PIPE,stderr=f)
    delta=cpu()-start
    used+=delta
    with ledger.open('a') as f:print(s,round(delta,5),p.returncode,file=f)
    print(s,delta,used,p.returncode,flush=True)
    if p.returncode:sys.exit(p.returncode)
    Path(str(path)+'.txt').write_bytes(p.stdout)
    print(p.stdout.decode(),flush=True)
