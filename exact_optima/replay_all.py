"""Run separate CLI readers serially. Compare every counter and decoded digest."""
from pathlib import Path
from targets import args
import sys, subprocess

for n in range(1,14):
    for mode in (['sym','plain'] if 8<=n<=12 else ['sym']):
        name=f'N{n}_{mode}'
        file=Path('proofs',name+'.bin.gz')
        streamed=name in ('N12_plain','N13_sym')
        expected=Path('logs',name+'.txt').read_bytes()
        if not expected.startswith(b'ACCEPT ') or expected.count(b'\n')!=1:
            raise ValueError(name)
        if streamed:
            if sys.argv[1:]==["--stored"]:
                print("Stored-only run excludes",name,flush=True)
                continue
            programs=[['./stream']]
        else:
            programs=[['./verify_cert']]
            if n<=10:
                programs.append([sys.executable,'-OB','verify_cert.py'])
        for cmd in programs:
            data=subprocess.check_output(cmd+args(n,mode,'-' if streamed else file))
            if data!=expected:raise ValueError((name,cmd,expected,data))
            print(cmd[-1],name,data.decode().strip(),flush=True)
