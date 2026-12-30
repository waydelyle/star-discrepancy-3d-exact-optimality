"""Replay type certificates using partial orders and literal expansion of all words."""
from pathlib import Path
import json
from fractions import Fraction as Q
from itertools import product,permutations
from collections import Counter
O=Path('proofs')
def check(value):
    if not value:
        raise ValueError("Invalid peeling certificate")
for i in range(3,7):
    lhs=10*(i-Q(3,2))**2
    rhs=(i-Q(1,2))**2*(i+Q(1,2))
    check(lhs>=rhs)
    print(i,lhs,rhs)
limit=Q(2,3)*Q(91,18)**3
print('N squared below',limit,float(limit))
check(81<limit==Q(753571,8748)<100)
alphabet=('xyz','xy','xz','yz')
def closure(word,c):
    # Build constraints on points, then transitive closure. Point 0 is the
    # sentinel. A non-record is smaller than the previous record on that axis.
    n=len(word)
    below={p:set() for p in range(n+1)}
    below[0].update(range(1,n+1))
    records=[p for p,s in enumerate(word,1) if c in s]
    for p in range(2,n+1):
        if p in records:below[p].update(range(1,p))
        else:below[max(r for r in records if r<p)].add(p)
    for mid in below:
        for j in below:
            if mid in below[j]:below[j]|=below[mid]
    check(all(p not in a for p,a in below.items()))
    return below,records
for N in (8,9):
    doc=json.loads((O/f'peel_{N}.json').read_text())
    check(doc['N']==N and doc['t']=='3/2' and doc['open_leaves']==0)
    leaves=doc['leaves']
    check(len(leaves)==doc['certified_leaves']==(66 if N==8 else 18))
    expanded=set(); nodes=set(); terms=equal=0
    for leaf in leaves:
        word=tuple(leaf['types']);I=len(word)
        check(word[0]=='xyz' and set(word)<=set(alphabet) and I<=N)
        nodes.update(word[:i] for i in range(1,I+1))
        for perm in permutations('xyz'):
            mp=dict(zip('xyz',perm))
            expanded.add(tuple(''.join(sorted(mp[c] for c in s)) for s in word))
        axes=[closure(word,c) for c in 'xyz']
        L=R=Q(1)
        check(leaf['terms'])
        for kind,box,h,w in leaf['terms']:
            check(kind in ('closed','open') and len(box)==3 and type(w)==int and w>0)
            check(type(h)==int and all(type(j)==int for j in box))
            check(all(j==0 or j in a[1] for j,a in zip(box,axes)))
            # Earlier outside points are excluded from every two-sided box,
            # each being a record on two axes. Allow them all otherwise.
            if kind=='closed':
                forced=set(range(1,I+1))
                for j,(lt,rec) in zip(box,axes): forced&=lt[j]|{j}
                check(2<=h<=len(forced))
                L*=Q(2*h-3,2*N)**w
            else:
                allowed=set(range(1,I+1))
                for j,(lt,rec) in zip(box,axes):allowed&={p for p in allowed if p!=j and j not in lt[p]}
                check(len(allowed)+(N-I if box.count(0)>1 else 0)<=h<=N)
                R*=Q(2*h+3,2*N)**w
            terms+=1
        check(L>R)
        equal+=L==R
        for axis,(_,records) in enumerate(axes):
            for top in records:
                check(sum((1 if k=='closed' else -1)*w for k,b,h,w in leaf['terms'] if 0<b[axis]<=top)>=0)
    check(len(nodes)==doc['nodes'])
    seen=Counter()
    for suffix in product(alphabet,repeat=N-1):
        word=('xyz',)+suffix
        matches=[word[:k] for k in range(1,N+1) if word[:k] in expanded]
        check(len(matches)==1)
        seen[matches[0]]+=1
    check(set(seen)==expanded)
    print('PASS',N,'nodes',len(nodes),'leaves',len(leaves),'expanded prefixes',len(expanded),'full words',sum(seen.values()),'terms',terms,'equalities',equal,'depths',dict(Counter(len(l['types']) for l in leaves)))
