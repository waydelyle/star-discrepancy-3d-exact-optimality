# Theorem 3: Proof of the Unconditional d = 3 CDKP Conjecture for All N >= 8

## Statement and Context

In Section 2 of Clement, Doerr, Klamroth, and Paquete (CDKP, arXiv:2311.17463; Proc. Amer. Math. Soc., Series B, 2025), immediately following Theorem 2.1, the authors proved that any N-point set in dimension d containing d mutually non-dominated points has anchored star discrepancy at least d/(2N), and conjectured that d/(2N) is an unconditional lower bound for all N-point sets once N is sufficiently large.

**Theorem 3 (Unconditional d = 3 CDKP Conjecture with Sharp Threshold).** For every integer N >= 8 and every N-point set P subset [0, 1)^3,

    D*_N(3) >= 3 / (2N).

Equality holds at N = 8, where D*_8(3) = 3/16 (matching CDKP Table 5). The bound fails at N = 7, as certified by an explicit rational 7-point set P_7 over denominator 200 with exact discrepancy D(P_7) = 2377149 / 11200000 = 0.212245446428... < 3/14 = 0.214285714285... (note that D(P_7) is an upper witness strictly above the true 7-point global minimum D*_7(3) ~ 0.208958479519).

*Asymptotic context.* For very large N, Theorem 1.5(i) of arXiv:2611.24934 proves the stronger asymptotic lower bound N D*_N(3) >= c (log N)^(3/2) for all N >= 2, building on Roth (1954), Bilyk and Lacey (2008), and Puchhammer (arXiv:1602.01307). Because its implicit constant c is not explicitly computed (Remark 7.17 of arXiv:2611.24934), it does not yield an explicit finite-N bound displacing 3/(2N) at concrete sizes N >= 8.

## 1. Rank Inequalities (No General-Position Assumption)

Write D = D(P) for the supremum over q in [0, 1]^3 of the absolute difference between |P cap [0, q)| / N and vol([0, q)). Break coordinate ties arbitrarily by point label to obtain three strict linear orders on the N labels, using ranks 1 through N plus a sentinel rank N+1 at value 1. Along each axis the coordinate values are weakly increasing.

At any triple of ranks let V be the product of their three coordinate values, a be the number of labels weakly below all three ranks, and b be the number strictly below all three ranks. Then

    a/N - D <= V <= b/N + D.

Indeed, the closed geometric anchored box contains every weakly included rank label, and approaching its finite sides from above (keeping sentinel sides fixed at 1, since every data coordinate lies strictly below 1) bounds its excess by D. Conversely, the open geometric anchored box contains only strictly included rank labels, bounding its deficit by D. Both inequalities hold unconditionally in the presence of tied coordinates, repeated points, and zero coordinates. All references to inclusion and maxima below refer to ranks.

Suppose for contradiction that N D < 3/2. At the join of any nonempty subset of labels, consider its three maximal ranks. Following the CDKP Section 2 non-domination argument, if these three maximal ranks belong to three distinct owners, then a - b = 3 in the full order (each owner lies in the closed rank box and no other label sits on a boundary rank), forcing 3 = a - b <= 2 N D, which contradicts N D < 3/2.

Therefore, at every nonempty subset, a unique label owns at least two of the three maximal ranks. Delete this label recursively, writing S_i for the remaining subset of size i and (X_i, Y_i, Z_i) for the coordinate values at its maximal ranks. Every deleted outside label exceeded the corresponding maxima of S_i on at least two axes (possibly different pairs for different deleted labels), so every pair of axes meets those two axes.

## 2. Analytic Proof for All N >= 10

For each remaining subset S_i (1 <= i <= N), the closed join contains exactly i labels, giving

    V_i = X_i Y_i Z_i > (i - 3/2) / N.                           (1)

An open pair box at two maximal ranks of S_i, with the third cutoff at the sentinel, contains no outside label and omits either the common owner of those two maxima or both distinct owners:

    X_i Y_i < (i + 1/2) / N   (common owner),
    X_i Y_i < (i - 1/2) / N   (distinct owners),                 (2)

and symmetrically for (Y_i, Z_i) and (X_i, Z_i).

For each i in {3, 4, 5, 6}, all three maxima of S_i must share a single common owner. Otherwise, since one label owns two maxima and a second owns the third, exactly two pairs have distinct owners and one pair shares an owner. Squaring (1) and multiplying the three pair inequalities (2) yields

    N (i - 3/2)^2 < (i - 1/2)^2 (i + 1/2).

At N = 10, the left-hand side minus the right-hand side equals 5/8 (i = 3), 59/8 (i = 4), 89/8 (i = 5), and 47/8 (i = 6), all strictly positive, and increasing N strictly increases the left-hand side. Hence for every N >= 10 and every i in {3, 4, 5, 6}, a single label owns all three maxima of S_i.

Now consider the mixed box with cutoffs at the x-maximum of S_6, the y-maximum of S_3, and the sentinel on z. The closed rank box contains exactly S_3: labels deleted at sizes 4, 5, 6 have larger y-ranks than S_3, and labels deleted before reaching S_6 exceed either the x-cutoff or y-cutoff of S_6 (hence exceed the mixed cutoff). The strict open box omits at least the y-maximum of S_3, giving at most 2 labels inside, so

    X_6 Y_3 < (2 + 3/2) / N = 7 / (2N).

On the other hand, by (1) and (2) at i = 6,

    X_6 = V_6 / (Y_6 Z_6) > ((6 - 3/2) / N) / ((6 + 1/2) / N) = 9 / 13,

with positive denominator. Hence Y_3 < (7 / (2N)) * (13 / 9) = 91 / (18 N). By axis symmetry, all three maxima X_3, Y_3, Z_3 are strictly below 91 / (18 N). Comparing their product against (1) at i = 3 gives

    3 / (2N) < X_3 Y_3 Z_3 < (91 / (18 N))^3,

which forces

    N^2 < (2/3) * (91/18)^3 = 753571 / 8748 = 86.14208962... < 100,

contradicting N >= 10.

## 3. Exhaustive Finite-Case Certificates for N = 8 and N = 9

Read the deletion order backwards, starting from the singleton S_1, and record at each step the set of axes on which the newly entering label sets a new maximum. The first symbol is `xyz`, and each subsequent symbol belongs to `{xyz, xy, xz, yz}`, yielding 4^(N-1) peeling words (16,384 words at N = 8 and 65,536 words at N = 9).

Each symbol imposes partial-order constraints on each axis: a record exceeds all earlier labels, while a non-record lies below the previous record on that axis. Taking transitive closures on all three axes produces certified lower estimates h for closed counts and certified upper estimates h for open counts (any subsequent label exceeds the prefix maxima on at least two axes and therefore cannot enter any box with at least two finite cutoffs; when fewer than two cutoffs are finite, all N - I subsequent labels are conservatively included in the open upper estimate).

Assuming N D < 3/2, each closed factor exceeds (2h - 3) / (2N) and each open factor is strictly below (2h + 3) / (2N). At every leaf of the peeling trees `exact_optima/proofs/peel_8.json` and `exact_optima/proofs/peel_9.json`, positive integer Farkas weights satisfy:
1. Nonnegative cumulative closed-minus-open weights along every axis of records, forcing the weighted closed coordinate product to be at most the weighted open coordinate product (with zero coordinates handled by replacing zeros with a common positive epsilon and taking the limit in the undivided inequality).
2. Strict dominance of the weighted product of closed lower bounds over the weighted product of open upper bounds, verified in exact integer arithmetic.

Expanding each tree under all 6 axis permutations and matching every full word directly confirms that every one of the 4^(N-1) words is covered uniquely:

| N | Tree Nodes | Dual Leaves | Expanded Prefixes | Full Peeling Words | Total Dual Terms | Minimum Closed/Open Ratio |
|---:|---:|---:|---:|---:|---:|---:|
| 8 | 95 | 66 | 340 | 16,384 | 421 | 6400 / 6237 |
| 9 | 28 | 18 | 76 | 65,536 | 99 | 8748 / 8575 |

Independent verification using only the Python standard library is implemented in `exact_optima/verify_peel.py`.

## 4. Sharpness at N = 8 and Counterexample at N = 7

- **N = 8 (equality):** `exact_optima/witnesses/N008.txt` (also `upper_bounds/witnesses/N008.json`) attains D(P_8) = 3/16 = 3/(2 * 8) exactly across all 1,000 grid corners (including zeros and 1).
- **N = 7 (failure below threshold):** `exact_optima/witnesses/counter7.txt` gives 7 integer triples over common denominator 200:

```
117 133 113
 45  15  79
149  34 145
190 126 191
  4 161 170
 82  94  23
175 175  44
```

Exact evaluation across all 729 grid corners (including zeros and 1) gives closed maximum 2377149 / 11200000 at (149, 133, 145)/200 (count 4) and open maximum 5923 / 28000 at (117, 200, 170)/200 (count 2), so D(P_7) = 2377149 / 11200000 < 3/14.
