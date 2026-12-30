"""Self-contained audit of population.json. Exit status 0 only if every check passes.
usage: check_lineage.py [--controls]   (controls: injected defects must all be detected)"""
import copy, hashlib, json, os, sys
from fractions import Fraction as Fr
from itertools import permutations
H = os.path.dirname(os.path.abspath(__file__)); V = os.path.join(H, '../verifier'); sys.path.insert(0, V)
from verify_discrepancy import exact_star_discrepancy
FROZEN = '61bb15f68e2cb4198527cd9481459452754eaa1dbc4a8b737e630b6d1d160dea'
OPS = {'algebraic_lattice_halton_sobol_korobov_perturbation', 'nonlocal_rank_order_swap_and_cycle', 'log_lp_minimax_polish'}; ROOTS = {'root_imported_witness', 'root_random_order', 'algebraic_lattice_halton_sobol_korobov_perturbation'}
def key(o):
    n = len(o[0]); rk = [[0] * n for _ in o]
    for d in range(3):
        for r, p in enumerate(o[d]): rk[d][p] = r
    return min(tuple(v for p in o[a] for v in (rk[b][p], rk[c][p])) for a, b, c in permutations(range(3)))
def audit(doc, rescore=True):
    bad = dict.fromkeys(['duplicate_ids', 'missing_parents', 'self_references', 'generation_mismatches', 'snapshot_mismatches', 'order_violations', 'operator_errors', 'missing_seeds', 'point_hash_mismatches', 'score_mismatches', 'winner_errors'], 0)
    ev = [e for p in doc['populations'].values() for e in p['members']]; by = {}; seen = set()
    for e in ev:
        bad['duplicate_ids'] += e['event_id'] in by; by[e['event_id']] = e
    for e in ev:
        n, pts, m, par = e['N'], e['points'], e['denominator'], e['parent_event_id']; op = e['operator']; seen.add(op)
        if par is None: bad['generation_mismatches'] += e['generation'] != 0; bad['operator_errors'] += op not in ROOTS; bad['snapshot_mismatches'] += e['parent_snapshot'] is not None
        else:
            bad['operator_errors'] += op not in OPS; bad['self_references'] += par == e['event_id']
            if par not in by: bad['missing_parents'] += 1
            else:
                p, s = by[par], e['parent_snapshot']; bad['generation_mismatches'] += not (e['generation'] == p['generation'] + 1 == s['generation'] + 1)
                bad['snapshot_mismatches'] += any(s[k] != p[k] for k in ('event_id', 'generation', 'operator', 'D_exact', 'order_key', 'points_sha256')) or p['N'] != n or int(par[4:]) >= int(e['event_id'][4:])
        bad['missing_seeds'] += e['rng_seed'] is None and op not in ('root_imported_witness', 'log_lp_minimax_polish')
        ok = len(pts) == n and all(sorted(o) == list(range(n)) and all(pts[o[i]][d] <= pts[o[i + 1]][d] for i in range(n - 1)) for d, o in enumerate(e['order'])); bad['order_violations'] += not ok
        st = [sorted(range(n), key=lambda p: (pts[p][d], p)) for d in range(3)]; bad['order_violations'] += hashlib.sha256(repr(key(st)).encode()).hexdigest()[:16] != e['order_key']
        bad['point_hash_mismatches'] += hashlib.sha256(json.dumps(pts).encode()).hexdigest() != e['points_sha256']
        if rescore: x = Fr(exact_star_discrepancy([tuple(p) for p in pts], m)['exact_D']); bad['score_mismatches'] += x != Fr(e['D_exact']) or float(x) != e['D']
    for p in doc['populations'].values(): bad['winner_errors'] += p['winner'] not in by or float(Fr(by[p['winner']]['D_exact'])) > min(e['D'] for e in p['members']) + 1e-12
    bad['operator_errors'] += len(OPS - seen); return len(ev), bad
if __name__ == '__main__':
    assert hashlib.sha256(open(os.path.join(V, 'verify_discrepancy.py'), 'rb').read()).hexdigest() == FROZEN, 'verifier changed'
    doc = json.load(open(os.path.join(H, 'population.json')))
    if '--controls' in sys.argv:
        small = {k: v for k, v in doc['populations'].items() if int(k) in (16, 20)}; doc = dict(populations=small); assert not any(audit(doc)[1].values()), 'base'; fails = 0
        def first(d): return next(e for e in d['populations']['16']['members'] if e['parent_event_id'])
        def c1(d): e = first(d); d['populations']['16']['members'] = [x for x in d['populations']['16']['members'] if x['event_id'] != e['parent_event_id']]
        def c2(d): e = first(d); e['parent_event_id'] = e['event_id']
        def c3(d): first(d)['generation'] += 1
        def c4(d): e = first(d); e['D_exact'] = str(Fr(e['D_exact']) - Fr(1, 10**15))
        def c5(d): first(d)['parent_snapshot']['D_exact'] = '1/9'
        def c6(d): m = d['populations']['16']['members']; m.append(copy.deepcopy(m[0]))
        def c7(d): first(d)['operator'] = 'unknown'
        def c8(d): first(d)['rng_seed'] = None; first(d)['points'][0][0] += 1
        for f, k in ((c1, 'missing_parents'), (c2, 'self_references'), (c3, 'generation_mismatches'), (c4, 'score_mismatches'), (c5, 'snapshot_mismatches'), (c6, 'duplicate_ids'), (c7, 'operator_errors'), (c8, 'point_hash_mismatches')):
            d = copy.deepcopy(doc); f(d); r = audit(d)[1]; ok = r[k] > 0; fails += not ok; print('control', k, 'detected' if ok else 'MISSED')
        sys.exit(1 if fails else 0)
    n, bad = audit(doc); print('members', n)
    for k, v in bad.items(): print(f'{k}: {v}')
    print(f"score agreement with frozen verifier: {100 * (n - bad['score_mismatches']) / n:.1f}%"); r = not any(bad.values()); print('PASS' if r else 'FAIL'); sys.exit(0 if r else 1)
