"""Fixed list of long runs, logged in the same ledger.  usage: plan.py N:start:seconds:T0:T1 ...   start: algebraic, random or elite"""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drive import *
t0 = time.time()
for a in sys.argv[1:]:
    n, kind, sec, T0, T1 = a.split(':'); n = int(n); L = Ledger(); b0 = L.elite(n)[0]['D']; rng = np.random.default_rng([len(L.ev), int(time.time())]); seed = int(rng.integers(1 << 31))
    if kind == 'elite': p = L.elite(n)[0]
    elif kind == 'random': g = np.random.default_rng(seed); p = L.add(n, 'root_random_order', [[int(v) for v in q] for q in np.stack([g.permutation(n) for _ in range(3)], 1) * (M // n) + M // (2 * n)], None, seed, {})
    else: tag, P = algebraic(n, seed, 40); p = L.add(n, OP1, [[int(round(v * M)) for v in q] for q in P], None, seed, dict(family=tag, tries=40, jitter=.15))
    try: e = search(L, p, seed, float(sec), float(T0), float(T1))
    except RuntimeError as x: print('REJECTED', a, x, flush=True); continue
    print(f"{time.time() - t0:6.0f}s N={n:3d} plan {a} -> {e['D']:.10f} best={b0:.10f} {e['event_id']} g{e['generation']} {'*** NEW BEST' if e['D'] < b0 - 1e-10 else ''}", flush=True)
