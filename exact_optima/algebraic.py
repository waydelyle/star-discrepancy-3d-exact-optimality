"""Exact point construction and verification. All comparisons use Q or Q[D]."""
from collections import Counter
from itertools import product
from math import prod, isqrt
from pathlib import Path
import sys
import sympy as sp
from targets import Q,targets,upper,orders,factors

D=sp.Symbol('D')
def check(ok,*reason):
    if not ok:
        raise ValueError(reason)

def base(h,s,d):
    if s==2:
        return Q(999999,1000000)
    return Q(h,n)+(d if s else -d)

def value(E,d):
    return prod(base(h,s,d)**w for (h,s),w in E.items() if w)

def lower(E):
    return prod(base(h,s,lo if (w>0)==bool(s) else hi)**w
                for (h,s),w in E.items() if w)

def numerator(E):
    a=b=sp.Integer(1)
    for (h,s),w in E.items():
        f=sp.sympify(base(h,s,D))
        if w>0:a*=f**w
        if w<0:b*=f**(-w)
    return sp.Poly(a-b,D,domain=sp.QQ)

def combine(*parts):
    E=Counter()
    for v,sign in parts:
        for key,e in v.items():
            E[key]+=sign*e
    return E

def positive(E,strict=False):
    if lower(E)>1:return 0
    check(not strict and numerator(E).rem(F).is_zero,n,E,strict)
    return 1

def rational_copy():
    # Use rational bisection followed by a square root rounded down on a grid.
    left,right=lo,hi
    for _ in range(172):
        mid=(left+right)/2
        if value(root,mid)>1:left=mid
        else:right=mid
    m=10**42
    rows=[[0]*3 for _ in range(n)]
    for a,order in enumerate(orders[n]):
        for i,label in enumerate(order):
            v=value(axes[a][i],left)*m*m
            rows[label][a]=isqrt(v.numerator//v.denominator)
    out=str(m)+'\n'+''.join(' '.join(map(str,row))+'\n' for row in rows)
    file=Path(f'witnesses/N{n:03d}.txt')
    if sys.argv[1:]==['--write']:file.write_text(out)
    check(out==file.read_text(),file)
    check(left*10**45//1==right*10**45//1,n,"uncertain root digits")
    print('rational copy',n,'root floor times 10^45',left*10**45//1)

stream=iter(Path('primal.txt').read_text().splitlines())
for n in sorted(orders):
    lo,hi=targets[n],upper[n]
    root=Counter()
    for h,s in factors(n):
        check(base(h,s,hi)>0)
        root[h,s]+=1-2*s
    check(value(root,lo)>1>value(root,hi))
    F=numerator(root).clear_denoms(convert=True)[1].primitive()[1]
    if F.LC()<0:F=-F
    check(F.is_irreducible,n,F)
    if n in (11,12,13):
        t=n*D
        check(F.monic()==sp.Poly(2*t**3-9*t**2+{11:192,12:187,13:259}[n]*t-{11:293,12:294,13:420}[n],D).monic())
    print('N',n,'minimal polynomial',F.as_expr(),'interval',lo,hi,flush=True)
    check(int(next(stream))==n)
    axes=[]
    for order in orders[n]:
        check(sorted(order)==list(range(n)))
        axis=[]
        for i in range(n):
            q,*a=map(int,next(stream).split())
            check(q in (1,2) and len(a)%3==0,n,q)
            E=Counter()
            for j in range(0,len(a),3):
                h,s,w=a[j:j+3]
                check(s in (0,1,2) and 0<=h<=n and (s!=2 or h==0) and base(h,s,hi)>0)
                E[h,s]+=w*(2//q)
            axis.append(E)
        axis.append(Counter())
        for i in range(n):
            positive(combine((axis[i+1],1),(axis[i],-1)),strict=True)
        axes.append(axis)
    check(len(axes)==3)
    exact=[0,0]
    for idx in product(range(n+1),repeat=3):
        E=combine(*[(a[i],1) for a,i in zip(axes,idx)])
        for s in [0,1]:
            h=len(set.intersection(*(set(a[:i+1-s]) for a,i in zip(orders[n],idx))))
            if s==0 and Q(h,n)<=lo:continue
            check(base(h,s,hi)>0)
            direction=1-2*s
            exact[s]+=positive(combine((E,direction),({(h,s):2},-direction)))
    print('strict interior grid passed',n,(n+1)**3,'closed/open identities',*exact,flush=True)
    if n>=11:rational_copy()
check(next(stream,None) is None)
