"""Print the report tables from witnesses/verification_log.json, the certificates and the population."""
import json, os
from fractions import Fraction as Fr

H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
L = json.load(open(H + '/witnesses/verification_log.json'))['results']
C = json.load(open(H + '/witnesses/fixed_order_certificates.json'))
P = json.load(open(H + '/population.json'))

print('| N | verified D (rounded) | published 3D baseline | reduction |')
print('|---:|---:|:---|---:|')
for k, r in L.items():
    n = int(k); D = Fr(r['verifier_output']['exact_D'])
    if r['baseline'] is None:
        print(f"| {n} | {float(D):.12f} | none located | n/a |")
    elif n == 8:
        print(f"| {n} | {float(D):.12f} | {r['baseline']} ({r['baseline_source']}) | control |")
    else:
        print(f"| {n} | {float(D):.12f} | {r['baseline']} ({r['baseline_source']}) | {r['reduction_percent']:.2f}% |")

print('\n| N | exact verified discrepancy | witness |')
print('|---:|:---|:---|')
for k, r in L.items():
    print(f"| {k} | `{r['verifier_output']['exact_D']}` | `{r['file']}` |")

print('\n| N | defining equation at the fixed-order optimum | certified lower value | witness minus lower |')
print('|---:|:---|---:|---:|')
for k, c in C.items():
    e = ' '.join(w[:-2] if w.endswith('^1') else w for w in c['equation'].split())
    lo = c['rational_root'] or c['lower_decimal']; g = L[k]['gap_to_fixed_order_lower']
    print(f"| {k} | `{e}` | {lo} | {'0 (exact)' if float(g) == 0 else g} |")

print('\n| N | operator | events | best D |')
print('|---:|:---|---:|---:|')
for k, s in P['ledger_statistics'].items():
    for o, v in s.items():
        print(f"| {k} | {o} | {v['events']} | {v['best']:.10f} |")

print('\nretained', {k: len(v['members']) for k, v in P['populations'].items()}, 'ledger', P['ledger_events'])
