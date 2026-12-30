"""Single-thread search driver with an append-only event ledger (runs/ledger.jsonl).
usage: drive.py wall_seconds N:weight ...
Each ledger line is one operator application. Event ids are never reused and events are never rewritten.
A child stores a snapshot of its parent taken before the operator ran."""
import sys, os, json, time, subprocess, hashlib, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *; from algebraic import algebraic

OP1, OP2, OP3 = 'algebraic_lattice_halton_sobol_korobov_perturbation', 'nonlocal_rank_order_swap_and_cycle', 'log_lp_minimax_polish'
LED = os.path.join(HERE, 'runs/ledger.jsonl'); SRC = os.path.join(HERE, 'src')
SEC = {11: 3, 12: 4, 13: 5, 16: 6, 20: 14, 25: 26, 32: 50, 40: 80, 50: 110, 64: 160, 100: 280}
CUT = {13: 1.55, 16: 1.61, 20: 1.70, 25: 1.79, 32: 1.88, 40: 1.98, 50: 2.07, 64: 2.18, 100: 2.40}
STEPS = {13: 1e6, 16: 1.5e6, 20: 2e6, 25: 3e6, 32: 5e6, 40: 6e6, 50: 6e6, 64: 6e6, 100: 6e6}

def fexact(pts, m=M):
    """exact discrepancy with a float shortlist (1e-7 count units); final members are re-scored by the frozen verifier"""
    a = np.array(pts, dtype=np.int64); n = len(a); g = [np.unique(np.r_[0, a[:, c], m]) for c in range(3)]; cnt = np.zeros(tuple(map(len, g)), np.int64)
    np.add.at(cnt, tuple(np.searchsorted(g[c], a[:, c]) for c in range(3)), 1)
    for c in range(3): cnt = cnt.cumsum(c)
    f = [x / m for x in g]; v = np.einsum('i,j,k->ijk', *f) * n; cl = cnt - v; op = v[1:, 1:, 1:] - cnt[:-1, :-1, :-1]; t = max(cl.max(), op.max()) - 1e-7; b = Fr(-1); G = [[int(q) for q in x] for x in g]
    for i, j, k in np.argwhere(cl > t): b = max(b, Fr(int(cnt[i, j, k]), n) - Fr(G[0][i] * G[1][j] * G[2][k], m**3))
    for i, j, k in np.argwhere(op > t): b = max(b, Fr(G[0][i + 1] * G[1][j + 1] * G[2][k + 1], m**3) - Fr(int(cnt[i, j, k]), n))
    return b

class Ledger:
    def __init__(s):
        s.ev = [json.loads(l) for l in open(LED)] if os.path.exists(LED) else []; s.by = {e['event_id']: e for e in s.ev}; assert len(s.by) == len(s.ev); s.f = open(LED, 'a')
    def add(s, N, op, pts, parent, seed, settings, origin=None, order=None, m=M, D=None):
        D = D or fexact(pts, m); snap = None
        if parent: snap = {k: parent[k] for k in ('event_id', 'generation', 'operator', 'D_exact', 'order_key', 'points_sha256')}
        e = dict(event_id=f'evt_{len(s.ev) + 1:04d}', N=N, operator=op, generation=parent['generation'] + 1 if parent else 0, parent_event_id=parent['event_id'] if parent else None, parent_snapshot=snap,
                 rng_seed=seed, settings=settings, origin=origin, D=float(D), D_exact=str(D), denominator=m, order_key=hashlib.sha256(repr(canon(pts)).encode()).hexdigest()[:16],
                 points_sha256=hashlib.sha256(json.dumps(pts).encode()).hexdigest(), order=order or ranks_to_points(pts), points=pts)
        assert e['event_id'] not in s.by; s.ev.append(e); s.by[e['event_id']] = e; s.f.write(json.dumps(e) + '\n'); s.f.flush(); return e
    def elite(s, N):
        """distinct canonical orders, best first (canonical under relabelling and axis permutation)"""
        d = {}
        for e in s.ev:
            if e['N'] == N and (e['order_key'] not in d or e['D'] < d[e['order_key']]['D']): d[e['order_key']] = e
        return sorted(d.values(), key=lambda e: e['D'])

def engine(cmd, expect, out):
    """run one engine; any nonzero status or wrong record count discards the output"""
    if os.path.exists(out): os.remove(out)
    p = subprocess.run(['nice', '-n', '15'] + [str(c) for c in cmd], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True, env=dict(os.environ, OMP_NUM_THREADS='1'))
    if p.returncode: raise RuntimeError(f'exit {p.returncode}: {p.stderr[-200:]}')
    r = read_out(out, int(cmd[1]))
    if len(r) != expect: raise RuntimeError(f'expected {expect} records, got {len(r)}')
    return r[0], p.stderr

def wr(e, coords=True):
    o = e['order']; n = e['N']; w = [e['event_id']] + [str(p) for a in o for p in a]
    if coords: w += [repr(e['points'][p][d] / e['denominator']) for d in range(3) for p in o[d]]
    open(os.path.join(HERE, 'runs/job.init'), 'w').write(' '.join(w) + '\n')

def search(L, par, seed, sec, T0, T1):
    n = par['N']; wr(par, False); o = os.path.join(HERE, 'runs/job.out')
    (D, D0, tag, sd, od, x), err = engine([SRC + '/ordls', n, seed, sec, T0, T1, 1, o, os.path.join(HERE, 'runs/job.init')], 1, o)
    return L.add(n, OP2, to_ints(od, x), par, seed, dict(engine='ordls', score='exact fixed-order minimax value of every candidate order', cpu_seconds=sec, T0=T0, T1=T1), order=od.tolist())

def soft(L, par, seed, cut, steps, T0, w0=.8):
    n = par['N']; wr(par); o = os.path.join(HERE, 'runs/job.out')
    (D, E, tag, sd, od, x), err = engine([SRC + '/anneal', n, seed, f'{cut:.4f}', 1, f'{steps:.0f}', T0, 1e-5, o, os.path.join(HERE, 'runs/job.init'), w0, .1], 1, o)
    return L.add(n, OP2, to_ints(od, x), par, seed, dict(engine='anneal', score='sum over grid of positive excess to the 4th power', cut=cut, steps=steps, T0=T0, T1=1e-5, w0=w0), order=od.tolist())

def lp(L, par):
    n = par['N']; wr(par, False); o = os.path.join(HERE, 'runs/job.out')
    (D, D0, tag, sd, od, x), err = engine([SRC + '/ordls', n, 1, 0, 0, 0, 1, o, os.path.join(HERE, 'runs/job.init')], 1, o)
    return L.add(n, OP3, to_ints(od, x), par, None, dict(engine='ordls', mode='fixed-order dual simplex, cold start, full-grid pricing'), order=od.tolist())

def imports(L):
    """Import archived witnesses from witnesses/ as generation-0 roots if the ledger is empty."""
    wdir = os.path.join(BUNDLE, 'witnesses')
    for fn in sorted(os.listdir(wdir)):
        if not fn.startswith('N') or not fn.endswith(('.txt', '.json')): continue
        n = int(fn[1:4]); q = os.path.join(wdir, fn)
        N, d, m, pts = load_points(q); assert N == n
        D = Fr(exact_star_discrepancy([tuple(x) for x in pts], m)['exact_D'])
        L.add(n, 'root_imported_witness', [list(x) for x in pts], None, None, {}, origin=dict(file='witnesses/' + fn, sha256=hashlib.sha256(open(q, 'rb').read()).hexdigest(), note='earlier ancestry is not carried over'), m=m, D=D)

if __name__ == '__main__':
    budget = float(sys.argv[1]); W = {int(a.split(':')[0]): float(a.split(':')[1]) for a in sys.argv[2:]}; L = Ledger(); t0 = time.time()
    if not L.ev: imports(L)
    rng = np.random.default_rng([len(L.ev), int(t0)]); used = {n: 0. for n in W}
    while time.time() - t0 < budget:
        n = min(W, key=lambda k: used[k] / W[k]); el = L.elite(n); b0 = el[0]['D']; r = rng.random(); seed = int(rng.integers(1 << 31)); s = SEC[n] * float(rng.choice([.5, 1, 1, 2])); c0 = time.process_time(); u0 = os.times().children_user
        try:
            def root():
                g = np.random.default_rng(seed)
                if g.random() < .5:
                    pts = [[int(v) for v in p] for p in np.stack([g.permutation(n) for _ in range(3)], 1) * (M // n) + M // (2 * n)]; return 'random', L.add(n, 'root_random_order', pts, None, seed, {})
                t = 40 if n < 64 else 15; tag, P = algebraic(n, seed, t); return 'algebraic', L.add(n, OP1, [[int(round(v * M)) for v in p] for p in P], None, seed, dict(family=tag, tries=t, jitter=.15))
            par = el[min(int(rng.exponential(4 if n < 40 else 1.5)), len(el) - 1)]; chain = .15 if n < 20 else .4 if n < 25 else .7 if n < 40 else .35
            if used[n] == 0: kind = 'descent'; e = search(L, el[0], seed, round(s * .6, 1), 0, 0)
            elif r < chain:
                q = rng.random(); cut = round(CUT[n] * (1 + rng.uniform(-.025, .015)), 4); st = STEPS[n] * float(rng.choice([1, 2, 5]))
                if q < .5: kind, e = root(); kind += '+soft'; e = soft(L, e, seed, cut, st, .1, 1.5)
                else: T = float(rng.choice([.05, .03, .015])); kind = f'elite+soft {T}'; e = soft(L, par, seed, cut, st, T)
                e = lp(L, e)
                if e['D'] < b0 * 1.02: e = search(L, e, seed, round(s * .4, 1), .015, .001); kind += '+min'
            elif n >= 40 and r > chain + (1 - chain) * .1: T = float(rng.choice([0, 0, 0, .001, .003, .01, .03])); kind = f'elite T0={T}'; e = search(L, par, seed, round(s * .5, 1), T, min(T, .0005))
            elif r < chain + (1 - chain) * .55: kind, e = root(); e = search(L, e, seed, s * (2 if n >= 20 else 1), .3, .003)
            else: T = float(np.exp(rng.uniform(np.log(.03), np.log(.25)))); kind = f'elite T0={T:.3f}'; e = search(L, par, seed, s, round(T, 4), .002)
        except RuntimeError as x: print('REJECTED', n, x, flush=True); used[n] += 5; continue
        cpu = os.times().children_user - u0; used[n] += cpu
        print(f"{time.time() - t0:6.0f}s N={n:3d} {kind:20s} cpu={cpu:5.1f} from={e['parent_snapshot']['D_exact'] and float(Fr(e['parent_snapshot']['D_exact'])):.7f} -> {e['D']:.10f} best={b0:.10f} {e['event_id']} g{e['generation']} {'*** NEW BEST' if e['D'] < b0 - 1e-10 else ''}", flush=True)
