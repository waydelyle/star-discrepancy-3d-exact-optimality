# Exact Three-Dimensional Star Discrepancy Optima for N = 1 through 13

## 1. Summary of Exact Global Optima

The unconditional global minimum of the three-dimensional L-infinity star discrepancy

    D*_N(3) = inf_{P subset [0, 1)^3, |P| = N} sup_{q in [0, 1]^3} | |P cap [0, q)| / N - vol([0, q)) |

is attained for every point count N = 1 through 13. Optimal numerical values for N = 1 through 8 were first computed by Clement, Doerr, Klamroth, and Paquete (CDKP, arXiv:2311.17463, Table 5; Proc. Amer. Math. Soc., Series B, 2025). Here we provide exact algebraic closed forms and replayable certificates for N = 1 through 8, and establish the new exact global optima for N = 9, 10, 11, 12, and 13.

No general-position, grid, or symmetry hypothesis is imposed on P subset [0, 1)^3: tied coordinates, repeated points, and zero coordinates are covered rigorously via arbitrary tie-breaking rank refinements. Only valid symmetries (simultaneous point relabeling S_N and the 6 axis permutations S_3) are used; coordinate reflections are excluded because they do not preserve origin-anchored star discrepancy in d >= 2. For N = 8, 9, 10, 11, and 12, independent certificates are also verified with S_3 axis pruning completely disabled.

Write C_h = h/N - D, O_h = h/N + D, and t = N D. For each algebraic row, D*_N(3) is the unique real root of the displayed equation strictly between L / 10^10 and (L + 1) / 10^10 (all listed factors are positive on that interval).

| N | Exact Value or Defining Equation | L (scale 10^10) | Approximate D*_N(3) | Status |
|---:|:---|---:|---:|:---|
| 1 | `C_1 = O_0^3` | 6823278038 | `0.682327803828` | Value: CDKP Table 5; closed form & certificate here (deg 3) |
| 2 | `C_1 = O_0^3` | 4238537990 | `0.423853799070` | Value: CDKP Table 5; closed form & certificate here (deg 3) |
| 3 | `C_2 C_3 = O_1^4` | 3445353369 | `0.344535336936` | Value: CDKP Table 5; closed form & certificate here (deg 4) |
| 4 | `C_2 C_4 = O_1^3 O_2` | 3038394676 | `0.303839467694` | Value: CDKP Table 5; closed form & certificate here (deg 4) |
| 5 | `C_3^3 C_5 = O_1^3 O_2^3` | 2618165507 | `0.261816550799` | Value: CDKP Table 5; closed form & certificate here (deg 6) |
| 6 | `C_3^5 C_5^2 C_6 = O_1^3 O_2^9` | 2325761422 | `0.232576142257` | Value: CDKP Table 5; closed form & certificate here (deg 12) |
| 7 | `C_3^2 C_4^3 C_6^2 C_7 = O_2^7 O_3^5` | 2089584795 | `0.208958479519` | Value: CDKP Table 5; closed form & certificate here (deg 12) |
| 8 | `3/16` | - | `0.187500000000` | Value: CDKP Table 5; rational witness & sym/plain certificates |
| 9 | `14/81` | - | `0.172839506173` | New exact rational global optimum (sym + plain) |
| 10 | `4/25` | - | `0.160000000000` | New exact rational global optimum (sym + plain) |
| 11 | `C_7^3 = O_2 O_5^2` | 1457844534 | `0.145784453406` | New exact cubic global optimum (sym + plain) |
| 12 | `C_6 C_7 C_8 = O_2 O_3 O_7` | 1379646824 | `0.137964682461` | New exact cubic global optimum (sym + plain) |
| 13 | `C_7 C_8 C_9 = O_2 O_6 O_7` | 1294807121 | `0.129480712165` | New exact cubic global optimum (sym, all 3.88e19 rank pairs) |

In terms of t = N D, the defining equations for N = 11, 12, and 13 reduce to strictly increasing cubics over the reals:

    N = 11:  2 t^3 - 9 t^2 + 192 t - 293 = 0,
    N = 12:  2 t^3 - 9 t^2 + 187 t - 294 = 0,
    N = 13:  2 t^3 - 9 t^2 + 259 t - 420 = 0.

All primitive minimal polynomials in D and full checking counts are recorded in `logs/algebraic.txt`. The proof of the unconditional d = 3 CDKP conjecture (`D*_N(3) >= 3 / (2N)` for all `N >= 8`) is given in `../paper/theorem3_proof.md` and `theorem3_bundle.md`.

## 2. Exhaustive Branch-and-Bound Lower Bounds

For any point set P with discrepancy d, let each axis be ordered weakly ascending by coordinate value, breaking ties by point label, with sentinel rank N + 1 at coordinate value 1. At any rank triple, the product V of its three coordinates satisfies `a/N - d <= V <= b/N + d`, where a and b are the weak and strict rank counts.

Rank triples are enumerated in descending layers (x, y, z from rank N down to 1), normalizing point labels by first appearance. Every triple of linear orders up to simultaneous relabeling S_N has a unique restricted-growth representation, giving `(N!)^2` full words. At a complete layer, any lexicographically smaller normalized image under an S_3 axis permutation stays smaller for every completion, so pruning nonminimal prefixes retains the lexicographically least representative of every S_3 orbit.

Each dual leaf carries positive integer Farkas multipliers on closed and open boxes whose required top segments have already been revealed. Nonnegative cumulative closed-minus-open weights along every axis imply that the weighted product of closed box volumes is at most the weighted product of open box volumes (including zero coordinates via positive-epsilon continuity in the undivided inequality). Comparing integer bound products directly certifies `d >= D` (or `d > D` when strict). For algebraic targets, every leaf either strictly dominates at the upper endpoint `(L+1)/10^10` or carries the exact factor multiset of the defining equation with opposite strict signs at the bracket endpoints, certifying the exact algebraic root with no floating-point tolerance. See `FORMAT.md` for the full SD3P v1 specification.

## 3. Exact Interior Algebraic Attainment

For N = 8, 9, and 10, exact rational witnesses (`witnesses/N008.txt`, `N009.txt`, `N010.txt`) are verified directly over the full critical grid by `../verifier/verify_discrepancy.py`.

For all 10 algebraic optima (N = 1..7 and N = 11..13), `orders/controls.txt` records the optimal rank order and isolating bracket on the `10^10` grid, and `primal.txt` gives exact multiplicative coordinate expressions in `C_h`, `O_h`, and the strict-separation factor `999999/1000000`. `algebraic.py` squares each coordinate to obtain rational functions of D, proves strict monotonicity through the sentinel on all three axes, and checks every `(N+1)^3` nonzero corner via exact rational interval arithmetic plus exact polynomial divisibility modulo the irreducible primitive minimal polynomial. All coordinates lie strictly in `(0, 1)`.

| N | Nonzero corners | Closed exact identities | Open exact identities | Full grid including zero |
|---:|---:|---:|---:|---:|
| 11 | 1,728 | 5 | 30 | 2,197 |
| 12 | 2,197 | 5 | 32 | 2,744 |
| 13 | 2,744 | 3 | 37 | 3,375 |

Additionally, `witnesses/N011.txt`, `N012.txt`, and `N013.txt` provide high-precision rational copies over denominator `10^42`, verified over the full grid including zero faces to lie strictly within `3 * 10^-42` above the exact cubic roots.

## 4. Enumeration Metrics

Every row below covers exactly `(N!)^2` rank pairs. Full receipts including decoded SHA-256 digests and exact CLI commands are also archived in `../certificates/stream_receipts.json`.

| N | Axis cuts | Nodes | Dual leaves | Axis cuts taken | Equal / crossing leaves | Storage |
|---:|:---|---:|---:|---:|---:|:---|
| 8 | yes | 401 | 234 | 10 | 3 | `proofs/N8_sym.bin.gz` (975 B) |
| 8 | no | 2,234 | 1,424 | 0 | 11 | `proofs/N8_plain.bin.gz` (4.9 KB) |
| 9 | yes | 71,770 | 47,980 | 838 | 119 | `proofs/N9_sym.bin.gz` (188 KB) |
| 9 | no | 483,720 | 330,567 | 0 | 761 | `proofs/N9_plain.bin.gz` (1.2 MB) |
| 10 | yes | 642,692 | 442,422 | 1,853 | 1,769 | `proofs/N10_sym.bin.gz` (1.8 MB) |
| 10 | no | 4,167,156 | 2,893,233 | 0 | 10,387 | `proofs/N10_plain.bin.gz` (12 MB) |
| 11 | yes | 334,141 | 237,371 | 1,908 | 2 | `proofs/N11_sym.bin.gz` (1.2 MB) |
| 11 | no | 2,178,275 | 1,564,830 | 0 | 8 | `proofs/N11_plain.bin.gz` (7.7 MB) |
| 12 | yes | 5,787,829 | 4,297,746 | 4,917 | 669 | `proofs/N12_sym.bin.gz` (22 MB) |
| 12 | no | 37,184,914 | 27,705,883 | 0 | 4,787 | Streamed via `./stream` (691 MB decoded) |
| 13 | yes | 11,284,744 | 8,579,029 | 8,469 | 1,969 | Streamed via `./stream` (215 MB decoded) |

- `N = 12` (plain, no axis symmetry cuts): covers all `229,442,532,802,560,000 = (12!)^2` rank pairs; 691,463,659 decoded bytes with SHA-256 `25f5a44dc737e469d5a14897889e7985958b30eda188207698fde703f82c48bc`.
- `N = 13` (`S_3` axis symmetry): covers all `38,775,788,043,632,640,000 = (13!)^2` rank pairs; 215,687,428 decoded bytes with SHA-256 `011189a009623a98854fa12253decfa82e48c4338da9ff50b87a03164fe5946a`; all 1,969 crossing leaves carry the exact defining equation `C_7 C_8 C_9 = O_2 O_6 O_7`.

## 5. Independent Verification and Negative Controls

Run `./verify_all.sh` inside `exact_optima/` (or `./verify_all.sh --stored` to check all 16 stored certificates without regenerating the two large streams). Requires C++20 (`clang++`), GMP, zlib, OpenSSL, and Python 3 with SymPy (for `algebraic.py`).

- `verify_cert.py` (standard library only) and `verify_cert.cpp` (iterative C++20/GMP/OpenSSL) independently replay every stored certificate and reproduce all recorded counts and decoded SHA-256 digests.
- `test_negative_controls.py` confirms that both readers accept the 2 valid controls and reject all 31 hostile malformed inputs (empty trees, target changes, nonpositive factors, invalid symmetry cuts, rank/sign faults, unfinished trees, trailing bytes), even under `python -OB`.
- `controls.sh` checks UBSan cleanliness through `N = 14`.
