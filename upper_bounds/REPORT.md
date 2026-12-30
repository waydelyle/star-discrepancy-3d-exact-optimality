# Verified Exact-Rational Upper Bounds and Fixed-Order Optima for 3D Star Discrepancy (14 Selected Sizes, N = 8 to 100)

## 1. Summary of Verified Upper Bounds

This directory archives exact-rational three-dimensional point sets for 14 selected sizes `N in {8, 9, 10, 11, 12, 13, 16, 20, 25, 32, 40, 50, 64, 100}`. Every point set lies strictly inside `(0, 1)^3` and has its exact star discrepancy recomputed over the full critical grid `(N + 1)^3` (including zero and 1 faces) by `../verifier/verify_discrepancy.py`. Full verification records appear in `witnesses/verification_log.json`.

**Important precision notes:**
1. The 12-decimal values below are rounded displays for readability, not conservative numerical upper caps (in particular, the 12-decimal displays at `N = 20` and `N = 100` round down; at `N = 32` the rational witness rounds to `0.062826283650` while its exact fixed-order optimum rounds to `0.062826283649`). Exact rational fractions are tabulated in Section 2.
2. **Exact rational vs. algebraic attainment:** All 14 archived rational sets give certified exact upper bounds on `D*_N(3)`. Four (`N = 8, 9, 10, 25`) attain the exact optimum of their coordinate rank order (`gap = 0`). For the remaining ten (`N = 11, 12, 13, 16, 20, 32, 40, 50, 64, 100`), the rational sets over denominator `10^13` lie strictly within `10^-13` of the certified fixed-order optimum, and separate exact algebraic interior coordinates bundled in `witnesses/algebraic_optimizers/` attain each fixed-order optimum exactly.

| N | Rounded D(P) | Published 3D Baseline (as of 30 Dec 2026) | Source | Reduction | Fixed-Order / Global Status |
|---:|---:|---:|:---|---:|:---|
| 8 | `0.187500000000` | `0.1875` | CDKP (arXiv:2311.17463, Table 5) | Control | Exact rational global optimum (`3/16`) |
| 9 | `0.172839506173` | `0.1758` | OpenEvolve README (commit `2d584ac`) | `1.68%` | Exact rational global optimum (`14/81`) |
| 10 | `0.160000000000` | `0.1637` | OpenEvolve README (commit `2d584ac`) | `2.26%` | Exact rational global optimum (`4/25`) |
| 11 | `0.145784453406` | `0.1529` | OpenEvolve README (commit `2d584ac`) | `4.65%` | Within `10^-13` of exact global optimum (algebraic opt bundled) |
| 12 | `0.137964682461` | `0.1440` | OpenEvolve README (commit `2d584ac`) | `4.19%` | Within `10^-13` of exact global optimum (algebraic opt bundled) |
| 13 | `0.129480712165` | `0.1335` | OpenEvolve README (commit `2d584ac`) | `3.01%` | Within `10^-13` of exact global optimum (algebraic opt bundled) |
| 16 | `0.109736954929` | `0.1207` | OpenEvolve README (commit `2d584ac`) | `9.08%` | Within `10^-13` of certified fixed-order opt (algebraic opt bundled) |
| 20 | `0.091868032158` | `0.1202` | Kronecker 2026 T1 / CDP 2022 T11 | `23.57%` | Within `10^-13` of certified fixed-order opt (algebraic opt bundled) |
| 25 | `0.076595744681` | `0.08335` | PNAS 2025 Table 2 | `8.10%` | Exact rational fixed-order optimum (`18/235`) |
| 32 | `0.062826283650` | `0.07085` | PNAS 2025 Table 2 | `11.32%` | Within `10^-13` of certified fixed-order opt (algebraic opt bundled) |
| 40 | `0.052721524921` | `0.05988` | PNAS 2025 Table 2 | `11.95%` | Within `10^-13` of certified fixed-order opt (algebraic opt bundled) |
| 50 | `0.044157699193` | `0.04979` | PNAS 2025 Table 2 | `11.31%` | Within `10^-13` of certified fixed-order opt (algebraic opt bundled) |
| 64 | `0.036077186988` | None located | No published 3D benchmark table value | n/a | Within `10^-13` of certified fixed-order opt (algebraic opt bundled) |
| 100 | `0.025321386762` | `0.03740` | Table 4 of arXiv:2511.10496 / Kronecker 2026 T1 | `32.30%` | Within `10^-13` of certified fixed-order opt (algebraic opt bundled) |

Notes on baselines:
- For `N = 9..13, 16`, the OpenEvolve repository README (commit `2d584ac`) lists stronger 3D values than Table 4 of the corresponding ICLR 2026 paper (`arXiv:2510.03650`: `0.1758, 0.1652, 0.1551, 0.1483, 0.1402, 0.1207`); we compare against the stronger README values.
- For `N = 20`, the published 3D baseline is `0.1202` (Table 1 of `arXiv:2604.00786` and Table 11 of `arXiv:2101.07881`), giving a `23.57%` reduction.
- For `N = 64`, no published 3D benchmark table value was located; as context, `0.036077` is below published 3D values at `N = 60` (`0.05799`), `N = 80` (`0.04709`), and `N = 100` (`0.03740`), and below plain 3D Sobol' at `N = 64` (`0.0745` to `0.0787`).
- Global optimality for `N >= 16` remains open.

## 2. Exact Rational Discrepancies

| N | Exact Verified D(P) | Witness File |
|---:|:---|:---|
| 8 | `3/16` | `witnesses/N008.json` |
| 9 | `14/81` | `witnesses/N009.json` |
| 10 | `4/25` | `witnesses/N010.json` |
| 11 | `100226811716924349681063206328203704773/687500000000000000000000000000000000000` | `witnesses/N011.txt` |
| 12 | `82778809476429553086100426835472862103/600000000000000000000000000000000000000` | `witnesses/N012.txt` |
| 13 | `420812314535027311189422012519715913367/3250000000000000000000000000000000000000` | `witnesses/N013.txt` |
| 16 | `137171193660953355450101713798988999/1250000000000000000000000000000000000` | `witnesses/N016.txt` |
| 20 | `367472128632491829383374443233904687/4000000000000000000000000000000000000` | `witnesses/N020.txt` |
| 25 | `18/235` | `witnesses/N025.json` |
| 32 | `628262836495285033520433394039179409/10000000000000000000000000000000000000` | `witnesses/N032.txt` |
| 40 | `329509530754398278075750785450905749/6250000000000000000000000000000000000` | `witnesses/N040.txt` |
| 50 | `1103942479826037607083440534212754501/25000000000000000000000000000000000000` | `witnesses/N050.txt` |
| 64 | `4509648373525639956348871099561678609/125000000000000000000000000000000000000` | `witnesses/N064.txt` |
| 100 | `63303466906218985869582442368157209/2500000000000000000000000000000000000` | `witnesses/N100.txt` |

For `N = 11, 12, 13`, higher-precision `10^42`-denominator rational copies within `3 * 10^-42` of the global cubic roots are also archived in `../exact_optima/witnesses/`.

## 3. Exact Fixed-Order Farkas Certificates and Algebraic Interior Optimizers

Write `C_h = h/N - D` and `O_h = h/N + D`. For each of the 14 rank orders, `witnesses/fixed_order_certificates.json` supplies positive integer Farkas weights on closed and open boxes proving that every point set realizing that rank order has star discrepancy at least the unique root of the defining multiplicative equation.

| N | Defining Equation at Fixed-Order Optimum | Certified Lower Value | Rational Witness Minus Lower | Exact Attainment |
|---:|:---|---:|---:|:---|
| 8 | `C_5 = O_2` | `3/16` | `0` (exact) | `witnesses/N008.json` |
| 9 | `C_6^2 = O_2 O_4` | `14/81` | `0` (exact) | `witnesses/N009.json` |
| 10 | `C_4 C_7 = O_2^2` | `4/25` | `0` (exact) | `witnesses/N010.json` |
| 11 | `C_7^3 = O_2 O_5^2` | `0.145784453406385` | `5.014e-14` | `algebraic_optimizers/interior_11.json` |
| 12 | `C_6 C_7 C_8 = O_2 O_3 O_7` | `0.137964682460683` | `3.285e-14` | `algebraic_optimizers/interior_12.json` |
| 13 | `C_7 C_8 C_9 = O_2 O_6 O_7` | `0.129480712164598` | `2.543e-14` | `algebraic_optimizers/interior_13.json` |
| 16 | `C_8^2 C_11^2 = O_5 O_7^3 O_10` | `0.109736954928720` | `4.229e-14` | `algebraic_optimizers/interior_16.json` |
| 20 | `C_6 C_8 C_10 C_13 C_14^2 = O_4 O_6 O_7^2 O_8^2` | `0.091868032158027` | `9.613e-14` | `algebraic_optimizers/interior_20.json` |
| 25 | `C_10 C_18 = O_9 O_10` | `18/235` | `0` (exact) | `witnesses/N025.json` |
| 32 | `C_11 C_13 C_15 C_18 C_21 C_22^2 C_23 C_24 = O_11^2 O_12^2 O_14^2 O_16^2 O_24` | `0.062826283649464` | `6.401e-14` | `algebraic_optimizers/interior_32.json` |
| 40 | `C_10^2 C_12^3 C_14^2 C_16^2 C_22^3 C_23 C_24^3 C_27 C_29^3 = O_8^5 O_10 O_12^3 O_15^2 O_17^4 O_20^3 O_28^2` | `0.052721524920668` | `3.550e-14` | `algebraic_optimizers/interior_40.json` |
| 50 | `C_17 C_19^3 C_20 C_21 C_22^2 C_24^4 C_26 C_28 C_30^4 C_32 C_35 = O_8 O_14^3 O_15^2 O_16 O_17^3 O_18 O_22 O_23 O_24 O_25 O_29 O_32 O_34^3` | `0.044157699192989` | `5.236e-14` | `algebraic_optimizers/interior_50.json` |
| 64 | `C_17 C_19^2 C_21^11 C_23^2 C_24 C_25^2 C_27^5 C_28^6 C_35 C_38^4 C_39^4 C_49^6 C_54^7 = O_8 O_16^2 O_17^4 O_20^5 O_22^6 O_23^3 O_24^2 O_26^2 O_29 O_31^7 O_34^13 O_37^6` | `0.036077186988151` | `5.362e-14` | `algebraic_optimizers/interior_64.json` |
| 100 | 554 closed factors = 578 open factors (full term list in `fixed_order_certificates.json`) | `0.025321386762398` | `8.945e-14` | `algebraic_optimizers/interior_100.json` |

- `check_fixed_order.py` (standard library only) verifies all 14 Farkas lower bounds and rejects 10/10 injected negative controls.
- `witnesses/algebraic_optimizers/verify_algebraic_optimizers.py` (standard library only) independently verifies all 10 exact algebraic interior point sets (`interior_{11..100}.json`), proving strict interiority in `(0, 1)^3`, strict rank ordering, and exact attainment of the fixed-order optimum across all `(N+1)^3` corners.

## 4. Search Engines, Population, and Lineage

- `src/ordls.cpp`: warm-started dual simplex in log-coordinates priced over the full grid, combined with swaps, insertions, 3-cycles, two-axis swaps, and dual-weight-targeted moves.
- `src/anneal.cpp`: fourth-power excess simulated annealing over rank orders followed by fixed-order log-LP polish.
- `population.json` retains 137 verified population members (up to 12 distinct canonical rank orders per N, each winner, and all ancestors), backed by the 313-event append-only ledger `runs/ledger.jsonl`.
- `check_lineage.py` verifies all 137 members against `../verifier/verify_discrepancy.py` with 0 missing parents, 0 self-references, 0 generation/snapshot mismatches, 0 score mismatches, and 8/8 injected defect controls caught.

## 5. Reproduction

```bash
./reproduce.sh
```

Or invoke individual checks directly:

```bash
python3 check_fixed_order.py
python3 check_fixed_order.py --controls
python3 check_lineage.py
python3 check_lineage.py --controls
python3 witnesses/algebraic_optimizers/verify_algebraic_optimizers.py
```
