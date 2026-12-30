"""Staged generation with synchronous exact replay on the producer thread."""
import sys, os, subprocess, time
from pathlib import Path
from targets import args
for name in sys.argv[1:]:
    a,mode=name.split('_')
    n=int(a[1:])
    path=Path(f'proofs/{name}.bin.gz')
    archive=name not in ("N12_plain","N13_sym")
    tmp=path.with_suffix('.part')
    logfile=Path(f'logs/{name}.txt')
    if path.exists() or logfile.exists():
        raise RuntimeError(f'{name} already exists')
    with open(f'logs/{name}.engine','w') as err:
        env=os.environ.copy()
        if not archive:
            env['CPU_LIMIT']='119' if n==12 else '80'
        start=time.monotonic()
        result=subprocess.run(['./stream',*args(n,mode,tmp if archive else '-')],env=env,stderr=err,stdout=subprocess.PIPE)
        print('elapsed',round(time.monotonic()-start,3),file=err)
    result.check_returncode()
    if archive:
        if n==12 and tmp.stat().st_size>=30000000:
            tmp.unlink()
        else:
            tmp.rename(path)
    logfile.write_bytes(result.stdout)
    print(result.stdout.decode().strip(),flush=True)
