"""Exact input parameters common to the independent checks."""
from fractions import Fraction as Q
from pathlib import Path

equations = {
    1:'C1,O0,O0,O0', 2:'C1,O0,O0,O0',
    3:'C2,C3,O1,O1,O1,O1',
    4:'C2,C4,O1,O1,O1,O2',
    5:'C3,C3,C3,C5,O1,O1,O1,O2,O2,O2',
    6:','.join(['C3']*5+['C5']*2+['C6']+['O1']*3+['O2']*9),
    7:','.join(['C3']*2+['C4']*3+['C6']*2+['C7']+['O2']*7+['O3']*5),
    11:'C7,C7,C7,O2,O5,O5',
    12:'C6,C7,C8,O2,O3,O7',
    13:'C7,C8,C9,O2,O6,O7'
}
targets={8:Q(3,16),9:Q(14,81),10:Q(4,25)}
upper={}
orders={}
for line in Path('orders/controls.txt').read_text().splitlines():
    n,l,h,*a=map(int,line.split())
    if n in targets or h!=l+1 or len(a)!=3*n:
        raise ValueError('controls')
    targets[n]=Q(l,10**10)
    upper[n]=Q(h,10**10)
    orders[n]=[a[i:i+n] for i in range(0,len(a),n)]
if set(orders)!=set(equations):
    raise ValueError('missing orders')

def args(n,mode,path):
    v=[str(n),str(targets[n]),str(int(n in equations)),str(int(mode=='sym')),str(path)]
    if n in equations:
        v.extend((str(upper[n]),equations[n]))
    return v

def factors(n):
    return [(int(t[1:]),int(t[0]=='O')) for t in equations[n].split(',')]
