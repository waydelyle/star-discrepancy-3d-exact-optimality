# Exact Unconditional 3D Star Discrepancy Optima (N = 9 to 13), Proof of the d = 3 CDKP Conjecture (N >= 8), and Exact-Rational Upper Bounds (N = 16 to 100)

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

This repository contains the complete proofs, replayable branch-and-bound Farkas certificates, deterministic certificate generator/verifiers, exact-rational 3D point sets, fixed-order Farkas optimality certificates, and exact algebraic interior optimizers for three results on three-dimensional `L_infinity` star discrepancy:

1. **Exact Unconditional Global Optima for `d = 3, N = 1..13`:** Advancing five steps past the previously solved `N = 8` barrier of Clement, Doerr, Klamroth, and Paquete (CDKP [1]), with closed-form algebraic defining equations and replayable certificates for the CDKP `N = 1..8` values and **new exact global optima for `N = 9, 10, 11, 12, 13`** (no general-position, grid, or symmetry assumption on `P subset [0, 1)^3`).
2. **Proof of the Unconditional `d = 3` CDKP Conjecture (`N >= 8`):** Proving `D*_N(3) >= 3 / (2N)` for every integer `N >= 8` (removing the mutual non-domination hypothesis of CDKP [1, Section 2]), with **exact sharp threshold `N = 8`** (`D*_8(3) = 3/16`) and an explicit rational counterexample at `N = 7` (`D(P_7) = 2377149/11200000 < 3/14`).
3. **Hardened Exact-Rational Upper Bounds and Fixed-Order Certificates (`14` Selected Sizes, `N = 8..100`):** Verified strictly interior exact-rational 3D point sets improving upon published 3D benchmark tables as of 30 December 2026 at every size with a published 3D benchmark (`N = 9, 10, 11, 12, 13, 16, 20, 25, 32, 40, 50, 100`), plus a verified exact-rational witness at `N = 64` (where no published 3D table value was located).

![Four-panel overview of exact 3D star discrepancy optima, verified upper bounds, certification runtime, and the tight boxes of an optimal 9-point set](figures/star_discrepancy_breakthrough.png)

---

## 1. Exact Unconditional Global Optima (`N = 1..13`)

Write `C_h = h/N - D`, `O_h = h/N + D`, and `t = N D`. Optimal values for `N = 1..8` were first established numerically by CDKP [1, Table 5]; here we supply closed forms and replayable certificates for `N = 1..8` and establish the new exact global minima for `N = 9..13`.

| N | Exact Value or Defining Equation | Cubic in `t = N D` (`N = 11..13`) | Rounded `D*_N(3)` | Provenance & Verification |
|---:|:---|:---|---:|:---|
| 1 | `C_1 = O_0^3` | - | `0.682327803828` | CDKP [1] value; closed form & cert (deg 3) |
| 2 | `C_1 = O_0^3` | - | `0.423853799070` | CDKP [1] value; closed form & cert (deg 3) |
| 3 | `C_2 C_3 = O_1^4` | - | `0.344535336936` | CDKP [1] value; closed form & cert (deg 4) |
| 4 | `C_2 C_4 = O_1^3 O_2` | - | `0.303839467694` | CDKP [1] value; closed form & cert (deg 4) |
| 5 | `C_3^3 C_5 = O_1^3 O_2^3` | - | `0.261816550799` | CDKP [1] value; closed form & cert (deg 6) |
| 6 | `C_3^5 C_5^2 C_6 = O_1^3 O_2^9` | - | `0.232576142257` | CDKP [1] value; closed form & cert (deg 12) |
| 7 | `C_3^2 C_4^3 C_6^2 C_7 = O_2^7 O_3^5` | - | `0.208958479519` | CDKP [1] value; closed form & cert (deg 12) |
| 8 | **`3/16`** | - | `0.187500000000` | CDKP [1] value; sym + plain certs |
| 9 | **`14/81`** | - | `0.172839506173` | **New exact rational opt** (sym + plain) |
| 10 | **`4/25`** | - | `0.160000000000` | **New exact rational opt** (sym + plain) |
| 11 | **`C_7^3 = O_2 O_5^2`** | `2t^3 - 9t^2 + 192t - 293 = 0` | `0.145784453406` | **New exact cubic opt** (sym + plain) |
| 12 | **`C_6 C_7 C_8 = O_2 O_3 O_7`** | `2t^3 - 9t^2 + 187t - 294 = 0` | `0.137964682461` | **New exact cubic opt** (sym + plain) |
| 13 | **`C_7 C_8 C_9 = O_2 O_6 O_7`** | `2t^3 - 9t^2 + 259t - 420 = 0` | `0.129480712165` | **New exact cubic opt** (sym, `3.88e19` pairs) |

All 16 compact compressed certificates (`<= 22 MB` each, covering `N = 1..12` sym and `N = 8..11` plain) are stored in `exact_optima/proofs/`. The two large trees (`N12_plain`, 691 MB decoded, SHA-256 `25f5a44d...`; `N13_sym`, 215 MB decoded, SHA-256 `011189a0...`) are regenerated deterministically and verified synchronously via `./stream` with zero uncompressed disk footprint. Complete receipts for all 18 trees are recorded in `certificates/stream_receipts.json`.

---

## 2. Proof of the Unconditional `d = 3` CDKP Conjecture (`N >= 8`)

In Section 2 of [1], CDKP proved `D*(P) >= d / (2N)` for any set containing `d` mutually non-dominated points and conjectured it holds unconditionally for sufficiently large `N`.

**Theorem 3 (`paper/theorem3_proof.md`).** For every integer `N >= 8` and every `N`-point set `P subset [0, 1)^3`, `D*_N(3) >= 3 / (2N)`.
- **Sharpness at `N = 8`:** `D*_8(3) = 3/16` (`exact_optima/witnesses/N008.txt`).
- **Counterexample at `N = 7`:** `exact_optima/witnesses/counter7.txt` (denominator 200) certifies `D(P_7) = 2377149/11200000 < 3/14` (strictly above the true 7-point minimum `D*_7(3) ~ 0.208958479519`).
- **Proof structure:** Elementary rank-space peeling closes all `N >= 10` (`N^2 < 753571/8748 < 100`); exact standard-library Farkas peeling certificates (`exact_optima/proofs/peel_8.json`, `peel_9.json`) close all `16,384` words at `N = 8` (66 leaves) and all `65,536` words at `N = 9` (18 leaves).
- **Asymptotic context:** Theorem 1.5(i) of [8] proves `N D*_N(3) >= c (log N)^(3/2)` for all `N >= 2`, but its uncomputed constant ([8, Remark 7.17]) does not supersede `3 / (2N)` at finite `N`.

---

## 3. Verified Exact-Rational Upper Bounds (`14` Selected Sizes, `N = 8..100`)

All 14 archived rational point sets (`upper_bounds/witnesses/`) give certified exact upper bounds on `D*_N(3)`. Four (`N = 8, 9, 10, 25`) attain the exact optimum of their coordinate rank order (`gap = 0`). For the remaining ten (`N = 11, 12, 13, 16, 20, 32, 40, 50, 64, 100`), the rational sets over denominator `10^13` lie strictly within `10^-13` of the certified fixed-order optimum, and separate exact algebraic interior coordinates attaining each fixed-order optimum are bundled in `upper_bounds/witnesses/algebraic_optimizers/`. Twelve-decimal values below are rounded displays (see `upper_bounds/REPORT.md` and `paper/MANUSCRIPT.md` for exact rational fractions).

| N | Rounded `D(P)` | Published 3D Baseline | Source | Reduction | Status |
|---:|---:|---:|:---|---:|:---|
| 8 | `0.187500000000` | `0.1875` | CDKP [1, Table 5] | Control | Exact rational global optimum (`3/16`) |
| 9 | `0.172839506173` | `0.1758` | OpenEvolve README [3] | `1.68%` | Exact rational global optimum (`14/81`) |
| 10 | `0.160000000000` | `0.1637` | OpenEvolve README [3] | `2.26%` | Exact rational global optimum (`4/25`) |
| 11 | `0.145784453406` | `0.1529` | OpenEvolve README [3] | `4.65%` | Within `10^-13` of exact global opt |
| 12 | `0.137964682461` | `0.1440` | OpenEvolve README [3] | `4.19%` | Within `10^-13` of exact global opt |
| 13 | `0.129480712165` | `0.1335` | OpenEvolve README [3] | `3.01%` | Within `10^-13` of exact global opt |
| 16 | `0.109736954929` | `0.1207` | OpenEvolve README [3] | `9.08%` | Within `10^-13` of fixed-order opt |
| 20 | `0.091868032158` | `0.1202` | Kronecker [4, T1] / CDP [6, T11] | `23.57%` | Within `10^-13` of fixed-order opt |
| 25 | `0.076595744681` | `0.08335` | PNAS 2025 [2, Table 2] | `8.10%` | Exact rational fixed-order optimum (`18/235`) |
| 32 | `0.062826283650` | `0.07085` | PNAS 2025 [2, Table 2] | `11.32%` | Within `10^-13` of fixed-order opt |
| 40 | `0.052721524921` | `0.05988` | PNAS 2025 [2, Table 2] | `11.95%` | Within `10^-13` of fixed-order opt |
| 50 | `0.044157699193` | `0.04979` | PNAS 2025 [2, Table 2] | `11.31%` | Within `10^-13` of fixed-order opt |
| 64 | `0.036077186988` | None located | No published 3D table value | n/a | Within `10^-13` of fixed-order opt |
| 100 | `0.025321386762` | `0.03740` | PGD [5, Table 4] / Kronecker [4, T1] | `32.30%` | Within `10^-13` of fixed-order opt |

---

## 4. Repository Layout

- `paper/MANUSCRIPT.md` and `paper/theorem3_proof.md`: Complete formal manuscript and self-contained Theorem 3 proof.
- `figures/star_discrepancy_breakthrough.png`: Four-panel diagnostic figure (regenerable via `upper_bounds/src/figure.py`).
- `certificates/stream_receipts.json`: Complete SHA-256 and combinatorial receipts for all 18 `N = 1..13` branch-and-bound proof trees.
- `verifier/`: Exact integer-arithmetic star discrepancy verifier (`verify_discrepancy.py`), B&B verifier (`verify_bnb_certificate.py`), and positive + hostile negative control suite (`run_controls.py`).
- `exact_optima/`: C++20 B&B generator (`bnb_3d.cpp`, `lp.hpp`), independent C++20/GMP and Python certificate verifiers (`verify_cert.cpp`, `verify_cert.py`), Theorem 3 peeling verifier (`verify_peel.py`), exact algebraic attainment checker (`algebraic.py`), 31 hostile negative controls (`test_negative_controls.py`), 16 stored `.bin.gz` proofs, peeling proofs, and exact rational witnesses (`counter7.txt`, `N008.txt..N013.txt`).
- `upper_bounds/`: 14 verified exact-rational witnesses, 14 fixed-order Farkas certificates (`fixed_order_certificates.json`), 10 exact algebraic interior optimizers (`witnesses/algebraic_optimizers/` + standalone verifier), lineage archive (`population.json`, `runs/ledger.jsonl`), and search/figure scripts.
- `SHA256SUMS`: Cryptographic manifest covering every non-manifest file in the repository.

---

## 5. Quick Verification

```bash
# 1. Verify file integrity
shasum -a 256 -c SHA256SUMS

# 2. Verify positive and hostile negative controls
python3 verifier/run_controls.py

# 3. Verify Theorem 3 peeling trees, all 16 stored B&B proofs (plus streamed N=12 plain & N=13 sym),
#    exact algebraic attainment for N=1..13, rational witnesses, and 31 negative controls:
(cd exact_optima && ./verify_all.sh)          # add --stored to skip streaming N12_plain & N13_sym

# 4. Verify all 14 upper-bound rational witnesses, 14 Farkas certificates, 10 algebraic interior
#    optimizers, 137-member lineage, negative controls, and figure regeneration:
(cd upper_bounds && ./reproduce.sh)
```

---

## References

1. F. Clement, C. Doerr, K. Klamroth, and L. Paquete (CDKP), *Computing Optimal Point Sets for Star Discrepancy*, arXiv:2311.17463 (2023); *Proc. Amer. Math. Soc., Series B*, 12(7) (2025). https://arxiv.org/abs/2311.17463 ; https://www.ams.org/journals/bproc/2025-12-07/S2330-1511-2025-00254-9/ ; https://github.com/frclement/OptiSetsDiscrepancy
2. F. Clement, C. Doerr, K. Klamroth, and L. Paquete, *Constructing optimal L_infinity star discrepancy sets*, *PNAS* (2025), Table 2. https://doi.org/10.1073/pnas.2424464122 ; https://pmc.ncbi.nlm.nih.gov/articles/PMC12002279/ ; https://arxiv.org/abs/2407.11533 ; https://github.com/frclement/LowDiscPermu
3. OpenEvolve Star Discrepancy Repository README (commit `2d584ac`), https://github.com/hockeyguy123/openevolve-star-discrepancy . The README lists stronger 3D values for `N = 9..13, 16` than Table 4 of the corresponding ICLR 2026 paper (`arXiv:2510.03650`, https://arxiv.org/abs/2510.03650 ; https://proceedings.iclr.cc/paper_files/paper/2026/file/af44ae58ccda8a964a4714c08750b203-Paper-Conference.pdf ).
4. Kronecker constructions in low dimensions (2026), arXiv:2604.00786 (Table 1 for 3D). https://arxiv.org/abs/2604.00786 ; https://doi.org/10.1007/978-3-032-36214-8_34
5. Projected gradient descent for star discrepancy (2025), arXiv:2511.10496 (Table 4 for 3D `N = 100`). https://arxiv.org/abs/2511.10496
6. F. Clement, C. Doerr, and L. Paquete (CDP), *Star discrepancy subset selection*, arXiv:2101.07881 (Table 11), https://arxiv.org/abs/2101.07881 ; and arXiv:2306.15276, https://arxiv.org/abs/2306.15276
7. Message-Passing Monte Carlo (MPMC, 3D table for `N = 1..8`), arXiv:2405.15059, https://arxiv.org/abs/2405.15059
8. Asymptotic 3D star discrepancy lower bound `N D*_N(3) >= c (log N)^(3/2)` (Theorem 1.5(i), Remark 7.17 on uncomputed constant), arXiv:2611.24934, https://arxiv.org/abs/2611.24934
9. Classical discrepancy lower bounds: K. F. Roth (1954), B. E. White (1977, cited via [1]), D. Bilyk and M. T. Lacey (2008), and F. Puchhammer, arXiv:1602.01307, https://arxiv.org/abs/1602.01307
