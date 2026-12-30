# Theorem 3: Proof of the Unconditional d = 3 CDKP Conjecture (N >= 8)

For the full self-contained proof and literature context, see [../paper/theorem3_proof.md](../paper/theorem3_proof.md).

## Summary

Clement, Doerr, Klamroth, and Paquete (CDKP, arXiv:2311.17463, Section 2) proved that any N-point set in dimension d containing d mutually non-dominated points has star discrepancy at least d/(2N), and conjectured that d/(2N) holds for all point sets once N is sufficiently large.

**Theorem 3.** For every integer N >= 8 and every N-point set P subset [0, 1)^3,

    D*_N(3) >= 3 / (2N).

Equality holds at N = 8 (`witnesses/N008.txt`, exact discrepancy 3/16), and the bound fails at N = 7 (`witnesses/counter7.txt`, denominator 200, exact discrepancy D(P_7) = 2377149/11200000 < 3/14; note that D(P_7) certifies D*_7(3) < 3/14 and is strictly above the true optimum D*_7(3) ~ 0.208958479519). For large N, Theorem 1.5(i) of arXiv:2611.24934 proves N D*_N(3) >= c (log N)^(3/2) with an uncomputed constant (Remark 7.17), which does not supersede 3/(2N) at finite N.

## Finite-Case Peeling Verification (N = 8, 9)

For N >= 10, the analytic rank-space peeling proof in [../paper/theorem3_proof.md](../paper/theorem3_proof.md) closes all sets directly via N^2 < 753571/8748 < 100. For N = 8 and N = 9, `proofs/peel_8.json`, `proofs/peel_9.json`, and `verify_peel.py` close all 4^(N-1) peeling words in exact standard-library integer arithmetic:

| N | Nodes | Leaves | Expanded prefixes | Full words | Terms | Min closed/open ratio |
|---:|---:|---:|---:|---:|---:|---:|
| 8 | 95 | 66 | 340 | 16,384 | 421 | 6400/6237 |
| 9 | 28 | 18 | 76 | 65,536 | 99 | 8748/8575 |

Run `python3 verify_peel.py` inside `exact_optima/` to verify both trees from scratch, and `python3 check_witnesses.py` to verify both `witnesses/N008.txt` and `witnesses/counter7.txt`.
