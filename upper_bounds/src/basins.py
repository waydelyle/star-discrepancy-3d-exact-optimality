"""Short low-temperature searches from alternative members of a seed population, imported as roots.
usage: SEED_POPULATION=path/to/population.json basins.py N:count:seconds:T0 ..."""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drive import *

f = os.environ.get('SEED_POPULATION', os.path.join(BUNDLE, 'population.json'))
sha = hashlib.sha256(open(f, 'rb').read()).hexdigest()
R = json.load(open(f))['populations']
t0 = time.time()
for a in sys.argv[1:]:
    n, k, sec, T0 = a.split(':'); n = int(n); L = Ledger(); have = {e['order_key'] for e in L.ev if e['N'] == n}; done = 0
    members = R[str(n)]['members']
    items = sorted(members.items(), key=lambda kv: kv[1]['D']) if isinstance(members, dict) else [(m['event_id'], m) for m in sorted(members, key=lambda x: x['D'])]
    for q, m in items:
        if done == int(k): break
        pts = m['points']; ok = hashlib.sha256(repr(canon(pts)).encode()).hexdigest()[:16]
        if ok in have: continue
        have.add(ok); done += 1
        p = L.add(n, 'root_imported_witness', pts, None, None, {}, origin=dict(file=os.path.basename(f), member=q, sha256=sha, note='earlier ancestry is not carried over'), m=m['denominator'])
        assert p['D_exact'] == m['D_exact']; b0 = min(e['D'] for e in L.ev if e['N'] == n)
        try: e = search(L, p, 1000 + done, float(sec), float(T0), min(float(T0), .0005))
        except RuntimeError as x: print('REJECTED', n, q, x, flush=True); continue
        print(f"{time.time() - t0:6.0f}s N={n:3d} basin {q} {p['D']:.10f} -> {e['D']:.10f} best={b0:.10f} {e['event_id']} {'*** NEW BEST' if e['D'] < b0 - 1e-10 else ''}", flush=True)
