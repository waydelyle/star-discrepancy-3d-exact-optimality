"""Check full rational grids under frozen code. Compare entire JSON outputs."""
from pathlib import Path
from fractions import Fraction as Q
import sys,json,subprocess
from targets import targets,upper
for n in range(7,14):
    name='counter7' if n==7 else f'N{n:03d}'
    path=Path('witnesses')/(name+'.txt')
    cap=Q(3,14) if n==7 else upper[n] if n>10 else targets[n]
    flags=['--strict'] if n==7 or n>10 else []
    data=subprocess.check_output([sys.executable,'-B','../verifier/verify_discrepancy.py',
                                  str(path),str(n),'3',str(cap),*flags])
    result=json.loads(data)
    exact=Q(result['exact_D'])
    if not result['accepted'] or n==7 and exact!=Q(2377149,11200000) or 8<=n<=10 and exact!=targets[n]:
        raise ValueError(name)
    if n>=11:
        def cubic(d):
            t=d*n
            return 2*t**3-9*t**2+{11:192,12:187,13:259}[n]*t-{11:293,12:294,13:420}[n]
        if not (cubic(exact-Q(3,10**42))<0<cubic(exact) and targets[n]<exact<upper[n]):
            raise ValueError(name)
    log=Path('logs')/f'upper{n}.json'
    if sys.argv[1:]==['--write']:log.write_bytes(data)
    if log.read_bytes()!=data:raise ValueError(log)
    print(name,result['grid_corners'],result['decimal_D'],exact)
