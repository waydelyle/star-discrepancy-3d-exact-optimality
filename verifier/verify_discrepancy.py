#!/usr/bin/env python3
"""
SHA-256-frozen Independent Exact Rational Star Discrepancy Verifier.
Computes exact D*_N(P) on [0, 1)^d over the FULL critical grid
Gamma(P) = prod_{c=1}^d (X_c union {0, 1}) using ONLY arbitrary-precision
integer and fractions.Fraction arithmetic (ZERO floating-point in proof path).

Supported input formats:
1) Common-denominator text file:
   Line 1: positive integer M
   Lines 2..N+1: d space-separated integers a_1 ... a_d with 0 <= a_c < M
2) Rational text/JSON file (.json):
   {"d": 3, "N": 9, "points": [["p1/q1", "p2/q2", "p3/q3"], ...]}
   with 0 <= p/q < 1 for every coordinate.
"""
from fractions import Fraction
from itertools import product
from math import gcd, lcm, prod
import json
import sys


def load_points(path):
    if path.endswith(".json"):
        data = json.load(open(path))
        pts_frac = []
        for row in data["points"]:
            pts_frac.append(tuple(Fraction(str(v)) for v in row))
        d = int(data.get("d", len(pts_frac[0])))
        n = int(data.get("N", len(pts_frac)))
        if len(pts_frac) != n:
            raise ValueError(f"Expected {n} points, got {len(pts_frac)}")
        if any(len(p) != d for p in pts_frac):
            raise ValueError("Dimension mismatch")
        if any(x < 0 or x >= 1 for p in pts_frac for x in p):
            raise ValueError("Coordinate out of [0, 1)")
        # Convert to exact common denominator M per axis or globally
        den = 1
        for p in pts_frac:
            for x in p:
                den = lcm(den, x.denominator)
        pts_int = [tuple(int(x * den) for x in p) for p in pts_frac]
        return n, d, den, pts_int
    else:
        raw = [line.strip() for line in open(path).read().splitlines() if line.strip() and not line.strip().startswith("#")]
        m = int(raw[0])
        if m <= 0:
            raise ValueError("Denominator M must be positive")
        pts_int = [tuple(map(int, r.split())) for r in raw[1:]]
        n = len(pts_int)
        if n == 0:
            raise ValueError("Empty point set")
        d = len(pts_int[0])
        if any(len(row) != d for row in pts_int):
            raise ValueError("Inconsistent point dimension")
        if any(x < 0 or x >= m for row in pts_int for x in row):
            raise ValueError("Coordinate out of [0, M)")
        return n, d, m, pts_int


def exact_star_discrepancy(pts_int, m, require_distinct=True, include_boundary_one=True):
    """
    Exact critical-grid evaluation of D*_N(P).
    include_boundary_one MUST be True for a valid proof; False is exposed ONLY
    for hostile negative-control testing.
    """
    n = len(pts_int)
    d = len(pts_int[0])
    if require_distinct and len(set(pts_int)) != n:
        raise ValueError("Duplicate points detected")
    if any(x < 0 or x >= m for p in pts_int for x in p):
        raise ValueError("Coordinate out of [0, M)")
    if not include_boundary_one:
        raise ValueError("Boundary grid coordinate 1 is mandatory for exact D*_N evaluation")

    axes = []
    for col in zip(*pts_int):
        vals = sorted({0, m, *col})
        axis_entries = []
        for t in vals:
            lt_mask = 0
            le_mask = 0
            for idx, x in enumerate(col):
                bit = 1 << idx
                if x < t:
                    lt_mask |= bit
                if x <= t:
                    le_mask |= bit
            axis_entries.append((t, lt_mask, le_mask))
        axes.append(axis_entries)

    scale = m ** d
    all_mask = (1 << n) - 1
    best_open = -1
    best_closed = -1
    open_cert = None
    closed_cert = None
    open_mult = 0
    closed_mult = 0

    if d == 3:
        ax0, ax1, ax2 = axes
        for x0, lt0, le0 in ax0:
            for x1, lt1, le1 in ax1:
                v01 = x0 * x1
                lt01 = lt0 & lt1
                le01 = le0 & le1
                for x2, lt2, le2 in ax2:
                    vol = v01 * x2
                    u = (lt01 & lt2).bit_count()
                    w = (le01 & le2).bit_count()
                    gap_open = n * vol - scale * u
                    gap_closed = scale * w - n * vol
                    if gap_open > best_open:
                        best_open = gap_open
                        open_mult = 1
                        open_cert = {
                            "corner": [str(Fraction(x0, m)), str(Fraction(x1, m)), str(Fraction(x2, m))],
                            "population_open": u,
                            "gap": str(Fraction(gap_open, n * scale)),
                        }
                    elif gap_open == best_open:
                        open_mult += 1
                    if gap_closed > best_closed:
                        best_closed = gap_closed
                        closed_mult = 1
                        closed_cert = {
                            "corner": [str(Fraction(x0, m)), str(Fraction(x1, m)), str(Fraction(x2, m))],
                            "population_closed": w,
                            "gap": str(Fraction(gap_closed, n * scale)),
                        }
                    elif gap_closed == best_closed:
                        closed_mult += 1
    else:
        for corner in product(*axes):
            lt_m = all_mask
            le_m = all_mask
            vol = 1
            for x, lt, le in corner:
                vol *= x
                lt_m &= lt
                le_m &= le
            u = lt_m.bit_count()
            w = le_m.bit_count()
            gap_open = n * vol - scale * u
            gap_closed = scale * w - n * vol
            if gap_open > best_open:
                best_open = gap_open
                open_mult = 1
                open_cert = {
                    "corner": [str(Fraction(v[0], m)) for v in corner],
                    "population_open": u,
                    "gap": str(Fraction(gap_open, n * scale)),
                }
            elif gap_open == best_open:
                open_mult += 1
            if gap_closed > best_closed:
                best_closed = gap_closed
                closed_mult = 1
                closed_cert = {
                    "corner": [str(Fraction(v[0], m)) for v in corner],
                    "population_closed": w,
                    "gap": str(Fraction(gap_closed, n * scale)),
                }
            elif gap_closed == best_closed:
                closed_mult += 1

    exact_val = Fraction(max(best_open, best_closed), n * scale)
    return {
        "N": n,
        "d": d,
        "denominator": m,
        "grid_corners": prod(len(a) for a in axes),
        "exact_D": str(exact_val),
        "decimal_D": f"{float(exact_val):.15f}",
        "open_max": open_cert,
        "closed_max": closed_cert,
        "multiplicities": [open_mult, closed_mult],
    }


def verify_file(path, expected_n=None, expected_d=None, upper_cap=None, strict=False):
    n, d, m, pts_int = load_points(path)
    if expected_n is not None and n != expected_n:
        raise ValueError(f"N mismatch: expected {expected_n}, got {n}")
    if expected_d is not None and d != expected_d:
        raise ValueError(f"d mismatch: expected {expected_d}, got {d}")
    res = exact_star_discrepancy(pts_int, m, require_distinct=True, include_boundary_one=True)
    exact_val = Fraction(res["exact_D"])
    if upper_cap is not None:
        cap_f = Fraction(str(upper_cap))
        res["cap"] = str(cap_f)
        res["strict"] = strict
        res["accepted"] = (exact_val < cap_f) if strict else (exact_val <= cap_f)
    else:
        res["accepted"] = True
    return res


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: verify_discrepancy.py <file> [N] [d] [upper_cap] [--strict]", file=sys.stderr)
        sys.exit(2)
    args = [a for a in sys.argv[1:] if a != "--strict"]
    strict = "--strict" in sys.argv[1:]
    path = args[0]
    en = int(args[1]) if len(args) >= 2 else None
    ed = int(args[2]) if len(args) >= 3 else None
    cap = args[3] if len(args) >= 4 else None
    out = verify_file(path, en, ed, cap, strict=strict)
    print(json.dumps(out, indent=2))
    sys.exit(0 if out["accepted"] else 1)
