"""Standard-library check of witnesses/fixed_order_certificates.json against the witness files.
For the stated rank order every point set has D >= certified_lower.  The witness must realise that order."""
import json, os, sys
from fractions import Fraction as Fr
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '../verifier'))
from verify_discrepancy import load_points
C = json.load(open(H + '/witnesses/fixed_order_certificates.json')); W = json.load(open(H + '/witnesses/verification_log.json'))['results']; bad = 0
def need(c, m):
    if not c: raise ValueError(m)
def check(n, c):
    """raise ValueError unless every point set with this rank order has D >= certified_lower"""
    o = c['order']; low = Fr(c['certified_lower']); need(low > 0, 'bound'); need(len(o) == 3 and all(sorted(a) == list(range(n)) for a in o), 'order')
    pre = [[0] * n for _ in range(3)]; P = Q = Fr(1); closed = 0; need(c['terms'], 'empty')
    for t in c['terms']:
        s = {'closed': 1, 'open': -1}[t['kind']]; w = t['weight']; r = t['counts_prefix']; need(type(w) is int and w > 0, 'weight'); need(len(r) == 3, 'rank')
        for d in range(3):
            q = r[d] - 1 if s == 1 else r[d]; need(type(q) is int and 0 <= q < n + (s == -1), 'rank')
            if q < n: pre[d][q] += s * w
        h = len(set(o[0][:r[0]]) & set(o[1][:r[1]]) & set(o[2][:r[2]])); need(h == t['count'], 'count'); v = Fr(h, n) - s * low; need(v > 0, 'factor')
        if s == 1: P *= v**w; closed += 1
        else: Q *= v**w
    need(closed, 'no closed term')
    for a in pre:
        t = 0
        for x in a: t += x; need(t >= 0, 'prefix sum')
    need(P >= Q, 'product'); return low
if '--controls' in sys.argv:
    import copy
    def m(f):
        c = copy.deepcopy(C['16']); f(c); return c
    T = {'empty': lambda c: c.update(terms=[]), 'raised bound': lambda c: c.update(certified_lower=str(Fr(c['certified_lower']) + Fr(1, 10**20))), 'zero weight': lambda c: c['terms'][0].update(weight=0), 'negative weight': lambda c: c['terms'][0].update(weight=-1),
         'dropped term': lambda c: c['terms'].pop(), 'wrong count': lambda c: c['terms'][0].update(count=c['terms'][0]['count'] + 1), 'kind flipped': lambda c: c['terms'][0].update(kind='open' if c['terms'][0]['kind'] == 'closed' else 'closed'), 'repeated label': lambda c: c['order'][0].__setitem__(7, c['order'][0][8]), 'reversed axis': lambda c: c['order'][0].reverse(), 'only open terms': lambda c: c.update(terms=[t for t in c['terms'] if t['kind'] == 'open'])}
    check(16, C['16']); miss = 0
    for name, f in T.items():
        try: check(16, m(f)); miss += 1; print('control', name, 'MISSED')
        except ValueError as e: print('control', name, 'rejected:', e)
    sys.exit(bool(miss))
for k, c in C.items():
    n = int(k); o = c['order']; _, _, _, pts = load_points(os.path.join(H, W[k]['file']))
    try:
        low = check(n, c); need(len(pts) == n and all(pts[a[i]][d] <= pts[a[i + 1]][d] for d, a in enumerate(o) for i in range(n - 1)), 'witness order')
        D = Fr(W[k]['verifier_output']['exact_D']); need(D >= low, 'witness below bound'); need(D - low < Fr(1, 10**12), 'gap')
        print(f"N={n:3d} lower {float(low):.15f} witness {float(D):.15f} gap {float(D - low):.2e} {'EXACT' if D == low else ''} terms {len(c['terms'])}")
    except (ValueError, KeyError, IndexError) as e: bad += 1; print('N', n, 'REJECTED', e)
print('PASS' if not bad and len(C) == 14 else 'FAIL'); sys.exit(bool(bad) or len(C) != 14)
