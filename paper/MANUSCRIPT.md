# Exact Unconditional 3D Star Discrepancy Optima (N = 9 to 13), Proof of the d = 3 CDKP Conjecture (N >= 8), and Exact-Rational Upper Bounds (N = 16 to 100)

**Author:** Wayde Lyle (Independent, Isle of Man; ORCID: `0009-0002-3379-4540`)
**Date:** 30 December 2026

## Abstract

We determine the exact unconditional global minimum of the three-dimensional `L_infinity` star discrepancy

    D*_N(3) = inf_{P subset [0, 1)^3, |P| = N} sup_{q in [0, 1]^3} | |P cap [0, q)| / N - vol([0, q)) |

for every point count `N = 1` through `13`, advancing five steps beyond the previously solved `N = 8` barrier of Clement, Doerr, Klamroth, and Paquete (CDKP [1]). For `N = 1..8`, we provide closed-form algebraic defining equations and independently replayable certificates reproducing the CDKP Table 5 optimal values; for `N = 9..13`, we establish the new exact global optima: `14/81` (`N = 9`), `4/25` (`N = 10`), and the unique real roots of explicit cubics in `t = N D` for `N = 11` (`0.145784453406...`), `N = 12` (`0.137964682461...`), and `N = 13` (`0.129480712165...`). No general-position, grid, or symmetry hypothesis is assumed on `P`.

Second, we prove the unconditional `d = 3` case of the CDKP lower-bound conjecture [1, Section 2]: `D*_N(3) >= 3 / (2N)` for every integer `N >= 8`, with exact sharp threshold `N = 8` (`D*_8(3) = 3/16`) and an explicit rational counterexample at `N = 7` (`D(P_7) = 2377149/11200000 < 3/14`). The proof combines an elementary rank-space peeling argument for all `N >= 10` with exact integer Farkas peeling certificates closing `N = 8` (16,384 words) and `N = 9` (65,536 words).

Third, for 14 selected sizes `N in {8, 9, 10, 11, 12, 13, 16, 20, 25, 32, 40, 50, 64, 100}`, we construct strictly interior exact-rational 3D point sets accompanied by exact fixed-order Farkas optimality certificates. These sets strictly improve upon published 3D benchmark tables as of 30 December 2026 at every size with a published 3D benchmark (`N = 9, 10, 11, 12, 13, 16, 20, 25, 32, 40, 50, 100`), with reductions from `1.68%` up to `32.30%`, and provide a new exact-rational witness at `N = 64` (`0.036077186988`). Four rational sets (`N = 8, 9, 10, 25`) attain their exact fixed-order optima; for the remaining ten, the archived `10^13`-denominator rational sets sit strictly within `10^-13` of the certified fixed-order optimum, and separate exact algebraic interior coordinates attaining each fixed-order optimum are bundled and independently verified.

---

## 1. Introduction and Prior Art

The anchored star discrepancy `D*(P)` measures the worst-case integration error of an `N`-point set `P subset [0, 1)^d` over axis-aligned boxes `[0, q)` anchored at the origin. Computing exact global minima `D*_N(d)` is challenging even in small dimensions because the objective is nonconvex and piecewise multilinear across `(N!)^(d-1)` combinatorial coordinate rank orders.

In dimension `d = 2`, classical results go back to White [9] and have been extended via exact combinatorial solvers in CDKP [1]. In dimension `d = 3`, CDKP [1, Table 5] computed optimal sets up to `N = 8`, requiring `1,569,728` seconds (18.2 days) at `N = 8` without a general-position assumption (and `518.98` seconds under general position). Beyond `N = 8`, published 3D point sets have been upper bounds obtained by evolutionary search (OpenEvolve [3]), permutation search (PNAS 2025 [2]), subset selection (CDP [6]), Kronecker constructions [4], and projected gradient descent [5].

Regarding universal lower bounds, CDKP [1, Theorem 2.1] proved `D*_N(d) >= 1/N` for `d >= 3, N >= 3` and showed in [1, Section 2] that any `N`-point set in dimension `d` containing `d` mutually non-dominated points satisfies `D*(P) >= d / (2N)`, conjecturing that `d / (2N)` holds for all sets once `N` is sufficiently large. Asymptotically in `d = 3`, Theorem 1.5(i) of [8] establishes `N D*_N(3) >= c (log N)^(3/2)` for all `N >= 2` (extending Roth, Bilyk-Lacey, and Puchhammer [9]), but its constant `c` is not explicitly computed ([8, Remark 7.17]) and therefore does not supersede `3 / (2N)` at finite `N`.

### Summary of Contributions

1. **Unconditional Exact Global Optima (`N = 9..13`) and Replayable Certificates (`N = 1..13`):**
   We introduce a descending-layer restricted-growth branch-and-bound formulation in log-coordinates that emits self-contained integer Farkas product certificates in binary format SD3P v1 (`exact_optima/FORMAT.md`). Without imposing general-position or grid restrictions, we prove exact global optimality for all `N = 1..13`, settling `N = 9, 10, 11, 12, 13` for the first time and supplying exact algebraic defining equations and replayable certificates for the CDKP `N = 1..8` values.
2. **Proof of the `d = 3` CDKP Conjecture (`N >= 8`) with Sharp Threshold:**
   We remove the mutual non-domination hypothesis of CDKP [1, Section 2] for `d = 3`, proving `D*_N(3) >= 3 / (2N)` for all `N >= 8` (`paper/theorem3_proof.md`), with exact sharpness at `N = 8` and an explicit counterexample at `N = 7`.
3. **Hardened Exact-Rational 3D Upper Bounds and Fixed-Order Certificates (`N = 8..100`):**
   We construct exact-rational point sets for 14 selected sizes up to `N = 100`, strictly improving all verified published 3D benchmarks at `N = 9..13, 16, 20, 25, 32, 40, 50, 100`, adding a verified exact-rational witness at `N = 64`, and certifying exact fixed-order optimality for all 14 rank orders via standard-library Farkas certificates and exact algebraic interior optimizers.

---

## 2. Rank-Space Formulation and Unconditional Validity

Let `P = {p_1, ..., p_N} subset [0, 1)^3` be any finite multiset of `N` points, allowing arbitrary coordinate ties, repeated points, and zero coordinates. Let `H(q) = |P cap [0, q)| / N` and `K(q) = |P cap [0, q]| / N`.

**Lemma 1 (Closed/Open Supremum Equivalence).** For any finite `P subset [0, 1)^3`,

    D*(P) = sup_{q in [0, 1]^3} max(K(q) - vol([0, q)), vol([0, q)) - H(q)).

*Proof sketch.* Increasing every side `q_i < 1` by a sufficiently small `epsilon > 0` while holding any `q_i = 1` fixed (valid since no point has coordinate `1`) yields a half-open box containing `P cap [0, q]` with volume arbitrarily close to `vol([0, q))`. Conversely, for `q in (0, 1]^3`, decreasing all sides slightly yields a closed box containing `P cap [0, q)`; if any `q_i = 0`, `vol([0, q)) = H(q) = 0`. Both suprema therefore coincide.

**Lemma 2 (Tie-Dominance Rank Relaxation).** Refine each coordinate ordering weakly ascending by point label, adjoining a sentinel rank `N + 1` at coordinate value `1`. At any rank triple `(r_1, r_2, r_3) in {1, ..., N+1}^3`, let `V` be the product of the three coordinate values, `a` the number of labels weakly below all three ranks, and `b` the number strictly below all three ranks. Then `a/N <= K(q)` and `H(q) <= b/N`, hence

    a/N - D*(P) <= V <= b/N + D*(P).

No perturbation of `P` is assumed: ties and zero coordinates are covered directly.

**Lemma 3 (Multiplicative Farkas Lower Bound).** Let a leaf specify positive integer weights `w_m` on closed rank triples (with count `a_m`) and open rank triples (with count `b_m`). On each axis, let `e_r` be the total closed weight minus open weight at ordinary rank `r in {1, ..., N}`, and let `E_r = sum_{j=1}^r e_j`. If `E_r >= 0` for all `r = 1, ..., N` on all three axes, then for any weakly increasing coordinates in `[0, 1]`,

    prod_{closed} V_m^{w_m} <= prod_{open} V_m^{w_m}.

For strictly positive coordinates, the ratio of the two sides equals `prod_{axis} prod_{r=1}^N (x_r / x_{r+1})^{E_r} <= 1` (with `x_{N+1} = 1`). When zero coordinates occur, replacing each `x_r` by `max(x_r, epsilon)` and taking `epsilon -> 0+` in the undivided inequality preserves the bound. Consequently, if `prod_{closed} (a_m/N - D)^{w_m} >= prod_{open} (b_m/N + D)^{w_m}` with all closed factors positive, then no point set with that rank prefix can satisfy `D*(P) < D` (and strict inequality rules out `D*(P) <= D`).

---

## 3. Theorem A: Exact Global Optima for `N = 1` through `13`

Write `C_h = h/N - D`, `O_h = h/N + D`, and `t = N D`.

| N | Exact Value or Defining Equation | Cubic in `t = N D` (`N = 11..13`) | Rounded `D*_N(3)` | Provenance & Status |
|---:|:---|:---|---:|:---|
| 1 | `C_1 = O_0^3` | - | `0.682327803828` | Value: CDKP Table 5 [1]; exact form & cert here (deg 3) |
| 2 | `C_1 = O_0^3` | - | `0.423853799070` | Value: CDKP Table 5 [1]; exact form & cert here (deg 3) |
| 3 | `C_2 C_3 = O_1^4` | - | `0.344535336936` | Value: CDKP Table 5 [1]; exact form & cert here (deg 4) |
| 4 | `C_2 C_4 = O_1^3 O_2` | - | `0.303839467694` | Value: CDKP Table 5 [1]; exact form & cert here (deg 4) |
| 5 | `C_3^3 C_5 = O_1^3 O_2^3` | - | `0.261816550799` | Value: CDKP Table 5 [1]; exact form & cert here (deg 6) |
| 6 | `C_3^5 C_5^2 C_6 = O_1^3 O_2^9` | - | `0.232576142257` | Value: CDKP Table 5 [1]; exact form & cert here (deg 12) |
| 7 | `C_3^2 C_4^3 C_6^2 C_7 = O_2^7 O_3^5` | - | `0.208958479519` | Value: CDKP Table 5 [1]; exact form & cert here (deg 12) |
| 8 | `3/16` | - | `0.187500000000` | Value: CDKP Table 5 [1]; sym + plain certs here |
| 9 | `14/81` | - | `0.172839506173` | **New exact rational global optimum** (sym + plain) |
| 10 | `4/25` | - | `0.160000000000` | **New exact rational global optimum** (sym + plain) |
| 11 | `C_7^3 = O_2 O_5^2` | `2t^3 - 9t^2 + 192t - 293 = 0` | `0.145784453406` | **New exact cubic global optimum** (sym + plain) |
| 12 | `C_6 C_7 C_8 = O_2 O_3 O_7` | `2t^3 - 9t^2 + 187t - 294 = 0` | `0.137964682461` | **New exact cubic global optimum** (sym + plain) |
| 13 | `C_7 C_8 C_9 = O_2 O_6 O_7` | `2t^3 - 9t^2 + 259t - 420 = 0` | `0.129480712165` | **New exact cubic global optimum** (sym, all `3.88e19` pairs) |

### Branch-and-Bound Enumeration and Exact Replay

Our producer (`exact_optima/bnb_3d.cpp`) traverses restricted-growth words in descending layers `(x, y, z)` from rank `N` down to `1`, normalizing labels by first appearance so all `(N!)^2` relabeling classes are partitioned disjointly. At complete layers, `S_3` axis-permutation pruning discards prefixes strictly larger than a renamed axis-permuted image; reflections are strictly excluded. For `N = 8..12`, full plain certificates with `S_3` pruning disabled are also verified.

| N | Axis Cuts | Nodes | Dual Leaves | Cuts | Equal / Crossing | Rank Pairs Covered | Decoded SHA-256 (prefix) |
|---:|:---|---:|---:|---:|---:|---:|:---|
| 8 | yes | 401 | 234 | 10 | 3 | `1,625,702,400` | stored (`N8_sym.bin.gz`) |
| 8 | no | 2,234 | 1,424 | 0 | 11 | `1,625,702,400` | stored (`N8_plain.bin.gz`) |
| 9 | yes | 71,770 | 47,980 | 838 | 119 | `131,681,894,400` | stored (`N9_sym.bin.gz`) |
| 9 | no | 483,720 | 330,567 | 0 | 761 | `131,681,894,400` | stored (`N9_plain.bin.gz`) |
| 10 | yes | 642,692 | 442,422 | 1,853 | 1,769 | `13,168,189,440,000` | stored (`N10_sym.bin.gz`) |
| 10 | no | 4,167,156 | 2,893,233 | 0 | 10,387 | `13,168,189,440,000` | stored (`N10_plain.bin.gz`) |
| 11 | yes | 334,141 | 237,371 | 1,908 | 2 | `1,593,350,922,240,000` | stored (`N11_sym.bin.gz`) |
| 11 | no | 2,178,275 | 1,564,830 | 0 | 8 | `1,593,350,922,240,000` | stored (`N11_plain.bin.gz`) |
| 12 | yes | 5,787,829 | 4,297,746 | 4,917 | 669 | `229,442,532,802,560,000` | stored (`N12_sym.bin.gz`, 22 MB) |
| 12 | no | 37,184,914 | 27,705,883 | 0 | 4,787 | `229,442,532,802,560,000` | `25f5a44dc737e469...` (streamed) |
| 13 | yes | 11,284,744 | 8,579,029 | 8,469 | 1,969 | `38,775,788,043,632,640,000` | `011189a009623a98...` (streamed) |

All 18 complete tree receipts (including `N = 1..7` and full SHA-256 digests) are archived in `certificates/stream_receipts.json`. Exact interior algebraic attainment for all ten irrational optima (`N = 1..7, 11..13`) is proved over every `(N+1)^3` grid corner by `exact_optima/algebraic.py`, with high-precision `10^42`-denominator rational witnesses archived for `N = 11, 12, 13` (each strictly within `3 * 10^-42` above the exact cubic root).

*Runtime comparison caveat.* In Figure Panel C, single-thread certificate generation times (`0.0005` s at `N = 8` up to `36.6` s at `N = 13`) are plotted alongside the CDKP reported `N = 8` solver times (`1,569,728` s unconstrained and `518.98` s under general position [1]). These compare different hardware and distinct tasks: CDKP simultaneously searched for and proved the unknown optimal value, whereas the layered branch-and-bound timings measure certifying a known target value and exclude independent replay time.

---

## 4. Theorem B (Theorem 3): Proof of the Unconditional `d = 3` CDKP Conjecture (`N >= 8`)

In Section 2 of [1], CDKP proved that any `N`-point set in `[0, 1)^d` containing `d` mutually non-dominated points satisfies `D*(P) >= d / (2N)`, and conjectured that `d / (2N)` holds unconditionally for all `N`-point sets once `N` is large enough.

**Theorem 3.** For every integer `N >= 8` and every `N`-point set `P subset [0, 1)^3`,

    D*_N(3) >= 3 / (2N).

Equality holds at `N = 8` (`D*_8(3) = 3/16`), and the inequality fails at `N = 7`, as certified by `exact_optima/witnesses/counter7.txt` (denominator 200, exact discrepancy `D(P_7) = 2377149/11200000 = 0.2122454464... < 3/14 = 0.2142857142...`, strictly above the true 7-point minimum `D*_7(3) ~ 0.208958479519`).

*Proof overview (full proof in `paper/theorem3_proof.md`).* Suppose `N D < 3/2`. By the CDKP non-domination argument [1, Section 2], no nonempty subset can have three distinct owners for its three maximal ranks (which would force `3 = a - b <= 2 N D`). Thus a unique label owns at least two maxima and can be peeled recursively. For `N >= 10`, comparing closed join volumes `V_i > (i - 3/2)/N` against open pair boxes `X_i Y_i < (i +/- 1/2)/N` forces a single label to own all three maxima of `S_i` for `i in {3, 4, 5, 6}` (with positive margins `5/8, 59/8, 89/8, 47/8` at `N = 10`, increasing in `N`). Bounding the mixed box `(X_6, Y_3, 1)` gives `X_6 > 9/13` and `Y_3 < 91/(18N)`, and by symmetry `3/(2N) < X_3 Y_3 Z_3 < (91/(18N))^3`, forcing `N^2 < 753571/8748 = 86.142... < 100`, a contradiction. For `N = 8` and `N = 9`, exact integer Farkas peeling certificates (`exact_optima/proofs/peel_8.json`, `peel_9.json`, verified by `exact_optima/verify_peel.py`) cover all `4^(N-1)` peeling words (`16,384` words via 66 leaves at `N = 8`; `65,536` words via 18 leaves at `N = 9`).

*Asymptotic context.* While Theorem 1.5(i) of [8] proves `N D*_N(3) >= c (log N)^(3/2)` for all `N >= 2`, its constant `c` is uncomputed ([8, Remark 7.17]), leaving `3 / (2N)` as the sharpest explicit unconditional lower bound proved for all `N >= 8`.

---

## 5. Hardened Exact-Rational Upper Bounds for 14 Selected Sizes (`N = 8..100`)

All 14 archived rational point sets in `upper_bounds/witnesses/` give certified exact upper bounds on `D*_N(3)` evaluated over the full critical grid by `verifier/verify_discrepancy.py`. Four (`N = 8, 9, 10, 25`) attain the exact optimum of their rank order. For the remaining ten (`N = 11, 12, 13, 16, 20, 32, 40, 50, 64, 100`), the rational sets over denominator `10^13` lie strictly within `10^-13` of the certified fixed-order optimum, and separate exact algebraic interior coordinates bundled in `upper_bounds/witnesses/algebraic_optimizers/` attain each fixed-order optimum exactly.

All 12-place decimals in the table below are rounded displays (not conservative numerical caps; for exact bounds see Section 5.1).

| N | Rounded `D(P)` | Published 3D Baseline | Baseline Source | Reduction | Attainment Status |
|---:|---:|---:|:---|---:|:---|
| 8 | `0.187500000000` | `0.1875` | CDKP [1, Table 5] | Control | Exact rational global optimum (`3/16`) |
| 9 | `0.172839506173` | `0.1758` | OpenEvolve README [3] | `1.68%` | Exact rational global optimum (`14/81`) |
| 10 | `0.160000000000` | `0.1637` | OpenEvolve README [3] | `2.26%` | Exact rational global optimum (`4/25`) |
| 11 | `0.145784453406` | `0.1529` | OpenEvolve README [3] | `4.65%` | Within `10^-13` of global opt (algebraic opt bundled) |
| 12 | `0.137964682461` | `0.1440` | OpenEvolve README [3] | `4.19%` | Within `10^-13` of global opt (algebraic opt bundled) |
| 13 | `0.129480712165` | `0.1335` | OpenEvolve README [3] | `3.01%` | Within `10^-13` of global opt (algebraic opt bundled) |
| 16 | `0.109736954929` | `0.1207` | OpenEvolve README [3] | `9.08%` | Within `10^-13` of fixed-order opt (algebraic opt bundled) |
| 20 | `0.091868032158` | `0.1202` | Kronecker [4, T1] / CDP [6, T11] | `23.57%` | Within `10^-13` of fixed-order opt (algebraic opt bundled) |
| 25 | `0.076595744681` | `0.08335` | PNAS 2025 [2, Table 2] | `8.10%` | Exact rational fixed-order optimum (`18/235`) |
| 32 | `0.062826283650` | `0.07085` | PNAS 2025 [2, Table 2] | `11.32%` | Within `10^-13` of fixed-order opt (algebraic opt bundled) |
| 40 | `0.052721524921` | `0.05988` | PNAS 2025 [2, Table 2] | `11.95%` | Within `10^-13` of fixed-order opt (algebraic opt bundled) |
| 50 | `0.044157699193` | `0.04979` | PNAS 2025 [2, Table 2] | `11.31%` | Within `10^-13` of fixed-order opt (algebraic opt bundled) |
| 64 | `0.036077186988` | None located | No published 3D table value | n/a | Within `10^-13` of fixed-order opt (algebraic opt bundled) |
| 100 | `0.025321386762` | `0.03740` | PGD [5, Table 4] / Kronecker [4, T1] | `32.30%` | Within `10^-13` of fixed-order opt (algebraic opt bundled) |

At `N = 64`, no published 3D benchmark table value was located; our exact-rational witness (`0.036077186988`) sits below published 3D benchmark values at `N = 60` (`0.05799`), `N = 80` (`0.04709`), and `N = 100` (`0.03740`). Global optimality for `N >= 16` remains open.

### 5.1 Exact Rational Discrepancy Fractions

| N | Exact Rational `D(P)` | Gap to Fixed-Order Opt |
|---:|:---|---:|
| 8 | `3/16` | `0` (exact) |
| 9 | `14/81` | `0` (exact) |
| 10 | `4/25` | `0` (exact) |
| 11 | `100226811716924349681063206328203704773/687500000000000000000000000000000000000` | `5.014e-14` |
| 12 | `82778809476429553086100426835472862103/600000000000000000000000000000000000000` | `3.285e-14` |
| 13 | `420812314535027311189422012519715913367/3250000000000000000000000000000000000000` | `2.543e-14` |
| 16 | `137171193660953355450101713798988999/1250000000000000000000000000000000000` | `4.229e-14` |
| 20 | `367472128632491829383374443233904687/4000000000000000000000000000000000000` | `9.613e-14` |
| 25 | `18/235` | `0` (exact) |
| 32 | `628262836495285033520433394039179409/10000000000000000000000000000000000000` | `6.401e-14` |
| 40 | `329509530754398278075750785450905749/6250000000000000000000000000000000000` | `3.550e-14` |
| 50 | `1103942479826037607083440534212754501/25000000000000000000000000000000000000` | `5.236e-14` |
| 64 | `4509648373525639956348871099561678609/125000000000000000000000000000000000000` | `5.362e-14` |
| 100 | `63303466906218985869582442368157209/2500000000000000000000000000000000000` | `8.945e-14` |

---

## 6. Verification Architecture and Reproducibility

Every claim in this repository is backed by independent exact-arithmetic checkers and hostile negative controls:

1. **Exact Star Discrepancy Evaluator (`verifier/verify_discrepancy.py`, SHA-256 `61bb15f6...`):** Integer-only exact critical-grid evaluation over all `(N+1)^3` corners (including zero and 1 faces), verified on all 21 archived rational witness files (7 in `exact_optima/witnesses/` and 14 in `upper_bounds/witnesses/`) plus positive and hostile negative controls (`verifier/run_controls.py`).
2. **Lower-Bound Certificate Replay (`exact_optima/verify_cert.cpp` and `exact_optima/verify_cert.py`):** Independent iterative C++20/GMP/OpenSSL and standard-library Python verifiers replaying all 16 stored certificates (`N = 1..12` sym and `N = 8..11` plain) and deterministically streaming `N = 12` plain and `N = 13` sym via `./stream`, plus 31 hostile negative controls (`exact_optima/test_negative_controls.py`).
3. **Theorem 3 Peeling Replay (`exact_optima/verify_peel.py`):** Standard-library verification of `peel_8.json` and `peel_9.json` across all 16,384 and 65,536 peeling words.
4. **Fixed-Order Farkas and Algebraic Attainment Verification (`upper_bounds/check_fixed_order.py`, `upper_bounds/witnesses/algebraic_optimizers/verify_algebraic_optimizers.py`, `exact_optima/algebraic.py`):** Exact standard-library verification of all 14 fixed-order Farkas certificates (plus 10 negative controls), all 10 bundled exact algebraic interior optimizers, and all 10 global algebraic optima (`N = 1..7, 11..13`).
5. **Lineage and Integrity (`upper_bounds/check_lineage.py` and root `SHA256SUMS`):** Full verification of all 137 population members and 313 append-only search events (plus 8 injected defect controls), and SHA-256 manifest verification across all repository files.

---

## References

1. F. Clement, C. Doerr, K. Klamroth, and L. Paquete (CDKP), *Computing Optimal Point Sets for Star Discrepancy*, arXiv:2311.17463 (2023); *Proc. Amer. Math. Soc., Series B*, 12(7) (2025). Preprint: https://arxiv.org/abs/2311.17463 ; Journal: https://www.ams.org/journals/bproc/2025-12-07/S2330-1511-2025-00254-9/ ; Code: https://github.com/frclement/OptiSetsDiscrepancy
2. F. Clement, C. Doerr, K. Klamroth, and L. Paquete, *Constructing optimal L_infinity star discrepancy sets*, *Proc. Natl. Acad. Sci. USA* (PNAS, 2025), Table 2. DOI: https://doi.org/10.1073/pnas.2424464122 ; PMC: https://pmc.ncbi.nlm.nih.gov/articles/PMC12002279/ ; Preprint: https://arxiv.org/abs/2407.11533 ; Code: https://github.com/frclement/LowDiscPermu
3. OpenEvolve Star Discrepancy Repository README (commit `2d584ac`), https://github.com/hockeyguy123/openevolve-star-discrepancy . Note: the repository README lists stronger 3D benchmark values for `N = 9..13, 16` (`0.1758, 0.1637, 0.1529, 0.1440, 0.1335, 0.1207`) than Table 4 of the corresponding ICLR 2026 paper (`0.1758, 0.1652, 0.1551, 0.1483, 0.1402, 0.1207`): arXiv:2510.03650, https://arxiv.org/abs/2510.03650 ; ICLR 2026 proceedings: https://proceedings.iclr.cc/paper_files/paper/2026/file/af44ae58ccda8a964a4714c08750b203-Paper-Conference.pdf
4. Kronecker constructions for low-discrepancy point sets (2026), arXiv:2604.00786 (v1 and v2; Table 1 for 3D benchmarks at `N = 20` and `N = 100`). Preprint: https://arxiv.org/abs/2604.00786 ; Springer DOI: https://doi.org/10.1007/978-3-032-36214-8_34
5. Projected gradient descent for star discrepancy minimization (2025), arXiv:2511.10496 (Table 4 for 3D `N = 100` benchmark `0.03740`). Preprint: https://arxiv.org/abs/2511.10496
6. F. Clement, C. Doerr, and L. Paquete (CDP), *Star discrepancy subset selection: problem formulation and efficient approaches for low dimensions*, arXiv:2101.07881 (Table 11 for 3D `N = 20, 60, 80`), https://arxiv.org/abs/2101.07881 ; and arXiv:2306.15276, https://arxiv.org/abs/2306.15276
7. T. K. Rusch, N. Kirk, M. M. Bronstein, C. Lemieux, and D. Rus, *Message-Passing Monte Carlo: Generating low-discrepancy point sets via graph neural networks* (MPMC, 3D table for `N = 1..8`), arXiv:2405.15059, https://arxiv.org/abs/2405.15059
8. Asymptotic 3D star discrepancy lower bound `N D*_N(3) >= c (log N)^(3/2)` for all `N >= 2` (Theorem 1.5(i) and Remark 7.17 on the uncomputed constant), arXiv:2611.24934, https://arxiv.org/abs/2611.24934
9. Classical discrepancy lower bounds: K. F. Roth (1954), B. E. White (1977, cited via [1]), D. Bilyk and M. T. Lacey (2008), and F. Puchhammer, *On the star discrepancy of sequences in three dimensions*, arXiv:1602.01307, https://arxiv.org/abs/1602.01307
