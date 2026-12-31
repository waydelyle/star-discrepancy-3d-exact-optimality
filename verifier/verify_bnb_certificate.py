#!/usr/bin/env python3
"""
Independent Branch-and-Bound, Symmetry-Reduction, and LP-Dual Certificate
Verifier for Unconditional 3D Star Discrepancy Lower Bounds.

Checks:
1. Tie-Dominance & Log-LP Farkas Dual Certificates (exact integer/rational
   arithmetic + optional flint.arb rigorous interval verification).
2. Exact Symmetry Group Audit: ONLY point relabeling S_N and axis permutations
   S_3 (order 6) are permitted. Coordinate reflections are strictly forbidden
   for origin-anchored star discrepancy D*_N on [0, 1)^3.
3. Full Permutation-Tree / Partial-Order Coverage Audit: verifies that the
   union of pruned branches covers 100% of canonical S_3-orbits of (S_N)^2
   (equivalently, total weighted orbit count == (N!)^2).
"""
from fractions import Fraction
from itertools import permutations
from math import factorial, lcm
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from release_integrity import (
    dump_strict_json,
    load_strict_json_file,
    parse_strict_json_bytes,
    require,
    require_int,
)

try:
    import flint
    HAS_FLINT = True
except Exception:
    HAS_FLINT = False


def compose(p, q):
    """Composition (p o q)(i) = p[q[i]] for 0-indexed permutations."""
    return tuple(p[q[i]] for i in range(len(p)))


def invert(p):
    inv = [0] * len(p)
    for i, v in enumerate(p):
        inv[v] = i
    return tuple(inv)


def s3_orbit_of_pair(pi_y, pi_z):
    """
    Exact S_3 axis-permutation orbit of (pi_y, pi_z) in (S_N)^2, where
    points are indexed 0..N-1 in increasing x-order:
      point i has ranks (x=i, y=pi_y[i], z=pi_z[i]).
    Permuting axes (x, y, z) -> (a, b, c) and re-sorting by the new first axis
    produces the exact 6 elements of the S_3 orbit (NO reflections!).
    """
    n = len(pi_y)
    id_p = tuple(range(n))
    triples = [id_p, tuple(pi_y), tuple(pi_z)]
    orbit = set()
    for a, b, c in permutations((0, 1, 2)):
        inv_a = invert(triples[a])
        new_y = compose(triples[b], inv_a)
        new_z = compose(triples[c], inv_a)
        orbit.add((new_y, new_z))
    return orbit


def canonical_s3_pair(pi_y, pi_z):
    return min(s3_orbit_of_pair(pi_y, pi_z))


def _parse_exact_rational(value, label):
    require(not isinstance(value, bool), f"{label}: boolean rejected")
    require(isinstance(value, (int, str)), f"{label}: expected int or string rational")
    try:
        return Fraction(str(value))
    except (ValueError, ZeroDivisionError) as exc:
        raise ValueError(f"{label}: invalid rational {value!r}") from exc


def check_dual_certificate_for_counts(
    n, d_bound, closed_terms, open_terms, get_closed_min, get_open_max
):
    """
    Independently verify a Farkas/monomial dual certificate proving that NO
    point set consistent with the branch constraints can achieve D*_N <= d_bound.

    closed_terms: list of {"ranks": [i, j, k], "weight": int_or_str}
                  ranks in {1..N+1}, where N+1 represents coordinate 1 (log = 0).
    open_terms:   list of {"ranks": [i, j, k], "weight": int_or_str}
    get_closed_min(i, j, k) -> guaranteed lower bound a_min on closed count a(i,j,k)
    get_open_max(i, j, k)   -> guaranteed upper bound b_max on open count b(i,j,k)
    """
    require_int(n, "N", min_value=1)
    D = d_bound if isinstance(d_bound, Fraction) else _parse_exact_rational(d_bound, "D_bound")
    require(0 < D < 1, f"Invalid D bound: {D}")
    require(isinstance(closed_terms, list) and isinstance(open_terms, list), "Dual terms must be lists")
    require(bool(closed_terms) or bool(open_terms), "Empty dual certificate")

    c_parsed = []
    o_parsed = []
    den_lcm = 1
    for term in closed_terms:
        require(isinstance(term, dict), "Closed term must be object")
        raw_ranks = term["ranks"]
        require(isinstance(raw_ranks, list) and len(raw_ranks) == 3, f"Invalid closed box ranks: {raw_ranks!r}")
        ranks = tuple(require_int(r, "closed rank", min_value=1, max_value=n + 1) for r in raw_ranks)
        w = _parse_exact_rational(term["weight"], "closed weight")
        require(w > 0, f"Non-positive dual weight: {w}")
        den_lcm = lcm(den_lcm, w.denominator)
        c_parsed.append((ranks, w))

    for term in open_terms:
        require(isinstance(term, dict), "Open term must be object")
        raw_ranks = term["ranks"]
        require(isinstance(raw_ranks, list) and len(raw_ranks) == 3, f"Invalid open box ranks: {raw_ranks!r}")
        ranks = tuple(require_int(r, "open rank", min_value=1, max_value=n + 1) for r in raw_ranks)
        w = _parse_exact_rational(term["weight"], "open weight")
        require(w > 0, f"Non-positive dual weight: {w}")
        den_lcm = lcm(den_lcm, w.denominator)
        o_parsed.append((ranks, w))

    # 1. Dual monotonicity feasibility along each axis (x=0, y=1, z=2)
    for axis in range(3):
        P = [Fraction(0)] * (n + 1)
        Q = [Fraction(0)] * (n + 1)
        for ranks, w in c_parsed:
            r = ranks[axis]
            if r <= n:
                P[r] += w
        for ranks, w in o_parsed:
            r = ranks[axis]
            if r <= n:
                Q[r] += w
        prefix = Fraction(0)
        for t in range(1, n + 1):
            prefix += P[t] - Q[t]
            require(
                prefix >= 0,
                f"Dual monotonicity violated on axis {axis} at prefix rank {t}: sum={prefix} < 0",
            )

    # 2. Independently compute guaranteed counts and check strict product inequality
    total_int_exp = sum(int(w * den_lcm) for _, w in c_parsed) + sum(
        int(w * den_lcm) for _, w in o_parsed
    )
    c_bases = []
    for ranks, w in c_parsed:
        a_min = get_closed_min(*ranks)
        base = Fraction(a_min, n) - D
        require(base > 0, f"Closed base non-positive at {ranks}: a_min={a_min}, D={D}, base={base}")
        c_bases.append((base, w))

    o_bases = []
    for ranks, w in o_parsed:
        b_max = get_open_max(*ranks)
        base = Fraction(b_max, n) + D
        require(base >= 0, f"Open base negative at {ranks}: b_max={b_max}, D={D}")
        o_bases.append((base, w))

    if total_int_exp <= 500:
        lhs = Fraction(1)
        for base, w in c_bases:
            lhs *= base ** int(w * den_lcm)
        rhs = Fraction(1)
        for base, w in o_bases:
            rhs *= base ** int(w * den_lcm)
        require(lhs > rhs, f"Dual inequality failed: LHS={lhs} <= RHS={rhs}")
        return {"method": "exact_rational", "lhs_gt_rhs": True}

    if not HAS_FLINT:
        raise RuntimeError("Large rational exponents require python-flint arb")
    flint.ctx.dps = 80
    lhs = flint.arb(0)
    for base, w in c_bases:
        b_arb = flint.arb(base.numerator) / flint.arb(base.denominator)
        w_arb = flint.arb(w.numerator) / flint.arb(w.denominator)
        lhs += w_arb * b_arb.log()
    rhs = flint.arb(0)
    for base, w in o_bases:
        if base == 0:
            return {"method": "flint_arb", "lhs_gt_rhs": True}
        b_arb = flint.arb(base.numerator) / flint.arb(base.denominator)
        w_arb = flint.arb(w.numerator) / flint.arb(w.denominator)
        rhs += w_arb * b_arb.log()
    diff = lhs - rhs
    require(bool(diff > 0), f"flint.arb dual inequality not strictly positive: diff={diff}")
    return {"method": "flint_arb_80dps", "lhs_gt_rhs": True}


def exact_counts_for_partial_order(n, partial_y, partial_z):
    """
    Given partial rank assignments for points 0..N-1 (sorted by x = 0..N-1):
      partial_y[m] is either an int rank in 0..N-1 or None.
      partial_z[m] is either an int rank in 0..N-1 or None.
    Returns (get_closed_min, get_open_max) for 1-indexed grid corners (i, j, k) in {1..N+1}^3.
    """
    require_int(n, "N", min_value=1)
    require(len(partial_y) == n and len(partial_z) == n, "Partial rank length mismatch")
    used_y = set()
    for v in partial_y:
        if v is not None:
            require_int(v, "partial_y", min_value=0, max_value=n - 1)
            require(v not in used_y, "Duplicate y-rank in partial assignment")
            used_y.add(v)
    used_z = set()
    for v in partial_z:
        if v is not None:
            require_int(v, "partial_z", min_value=0, max_value=n - 1)
            require(v not in used_z, "Duplicate z-rank in partial assignment")
            used_z.add(v)
    rem_y = sorted(set(range(n)) - used_y)
    rem_z = sorted(set(range(n)) - used_z)

    def get_closed_min(i, j, k):
        x_lim = min(i, n)
        y_lim = min(j, n)
        z_lim = min(k, n)

        fixed_in = 0
        known_y_in_unk_z = 0
        known_z_in_unk_y = 0
        both_unk_x_in = 0
        for m in range(x_lim):
            ym = partial_y[m]
            zm = partial_z[m]
            if ym is not None and zm is not None:
                if ym < y_lim and zm < z_lim:
                    fixed_in += 1
            elif ym is not None and zm is None:
                if ym < y_lim:
                    known_y_in_unk_z += 1
            elif ym is None and zm is not None:
                if zm < z_lim:
                    known_z_in_unk_y += 1
            else:
                both_unk_x_in += 1

        rem_z_out = sum(1 for r in rem_z if r >= z_lim)
        rem_y_out = sum(1 for r in rem_y if r >= y_lim)
        forced_from_y_known = max(0, known_y_in_unk_z - rem_z_out)
        forced_from_z_known = max(0, known_z_in_unk_y - rem_y_out)
        cand_total = known_y_in_unk_z + known_z_in_unk_y + both_unk_x_in
        max_fail_y = min(known_z_in_unk_y + both_unk_x_in, rem_y_out)
        max_fail_z = min(known_y_in_unk_z + both_unk_x_in, rem_z_out)
        forced_extra = max(0, cand_total - max_fail_y - max_fail_z)
        return fixed_in + max(forced_from_y_known, forced_from_z_known, forced_extra)

    def get_open_max(i, j, k):
        x_lim = i - 1
        y_lim = j - 1
        z_lim = k - 1
        if x_lim <= 0 or y_lim <= 0 or z_lim <= 0:
            return 0
        fixed_in = 0
        known_y_in_unk_z = 0
        known_z_in_unk_y = 0
        both_unk_x_in = 0
        for m in range(x_lim):
            ym = partial_y[m]
            zm = partial_z[m]
            if ym is not None and zm is not None:
                if ym < y_lim and zm < z_lim:
                    fixed_in += 1
            elif ym is not None and zm is None:
                if ym < y_lim:
                    known_y_in_unk_z += 1
            elif ym is None and zm is not None:
                if zm < z_lim:
                    known_z_in_unk_y += 1
            else:
                both_unk_x_in += 1

        rem_y_in = sum(1 for r in rem_y if r < y_lim)
        rem_z_in = sum(1 for r in rem_z if r < z_lim)
        best_extra = 0
        c_max = min(both_unk_x_in, rem_y_in, rem_z_in)
        for c in range(c_max + 1):
            a = min(known_y_in_unk_z, rem_z_in - c)
            b = min(known_z_in_unk_y, rem_y_in - c)
            if a + b + c > best_extra:
                best_extra = a + b + c
        return fixed_in + best_extra

    return get_closed_min, get_open_max


def verify_permutation_tree_data(data):
    """
    Verify a parsed permutation-tree lower-bound certificate dictionary.
    """
    require(isinstance(data, dict), "Certificate top-level must be JSON object")
    n = require_int(data["N"], "N", min_value=1)
    d = require_int(data["d"], "d")
    require(d == 3, "Only d=3 supported")
    sym = data.get("symmetry_group", "")
    require(
        sym in ("none", "S3_axis_only"),
        f"Illegal symmetry_group '{sym}': reflections are forbidden for D*_N!",
    )
    d_bound = _parse_exact_rational(data["D_bound"], "D_bound")
    root = data["root"]
    require(isinstance(root, dict), "Certificate root must be object")

    stats = {"nodes": 0, "dual_pruned": 0, "sym_pruned": 0, "leaves_covered": 0}
    total_space = factorial(n) ** 2

    def check_node(node, py, pz):
        require(isinstance(node, dict), "Tree node must be object")
        stats["nodes"] += 1
        ntype = node["type"]
        rem_y = sorted(set(range(n)) - {v for v in py if v is not None})
        rem_z = sorted(set(range(n)) - {v for v in pz if v is not None})
        sub_leaves = factorial(len(rem_y)) * factorial(len(rem_z))

        if ntype == "dual_prune":
            get_c, get_o = exact_counts_for_partial_order(n, py, pz)
            check_dual_certificate_for_counts(
                n, d_bound, node["closed"], node["open"], get_c, get_o
            )
            stats["dual_pruned"] += 1
            stats["leaves_covered"] += sub_leaves
        elif ntype == "branch":
            axis = node["axis"]
            pt = require_int(node["point"], "branch point", min_value=0, max_value=n - 1)
            if axis == "y":
                require(py[pt] is None, f"Point {pt} already has y-rank")
                expected_ranks = rem_y
            elif axis == "z":
                require(pz[pt] is None, f"Point {pt} already has z-rank")
                expected_ranks = rem_z
            else:
                raise ValueError(f"Invalid axis {axis}")
            children = node["children"]
            require(isinstance(children, dict), "Branch children must be object")
            got_ranks = []
            for k in children.keys():
                require(isinstance(k, str) and k.isascii() and k.isdigit(), f"Invalid child rank key: {k!r}")
                got_ranks.append(int(k))
            got_ranks.sort()
            require(
                got_ranks == expected_ranks,
                f"Incomplete branch on axis={axis}, pt={pt}: expected {expected_ranks}, got {got_ranks}",
            )
            for r in expected_ranks:
                ny = list(py)
                nz = list(pz)
                if axis == "y":
                    ny[pt] = r
                else:
                    nz[pt] = r
                check_node(children[str(r)], ny, nz)
        elif ntype == "s3_yz_swap_prune":
            require(sym == "S3_axis_only", "s3_yz_swap_prune requires symmetry_group='S3_axis_only'")
            strictly_gt = False
            for m in range(n):
                if py[m] is None or pz[m] is None:
                    break
                if py[m] > pz[m]:
                    strictly_gt = True
                    break
                if py[m] < pz[m]:
                    raise ValueError("Invalid s3_yz_swap_prune: py < pz is canonical!")
            require(strictly_gt, "Invalid s3_yz_swap_prune: cannot prove py > pz for all completions")
            stats["sym_pruned"] += 1
            stats["leaves_covered"] += sub_leaves
        else:
            raise ValueError(f"Unknown node type: {ntype}")

    check_node(root, [None] * n, [None] * n)
    require(
        stats["leaves_covered"] == total_space,
        f"Coverage mismatch: covered {stats['leaves_covered']} != (N!)^2 = {total_space}",
    )

    return {
        "N": n,
        "d": d,
        "D_bound": str(d_bound),
        "symmetry_group": sym,
        "total_space": total_space,
        "verified": True,
        **stats,
    }


def verify_permutation_tree_certificate(cert_path):
    """Verify a permutation-tree certificate loaded strictly from cert_path."""
    data = load_strict_json_file(cert_path, require_trailing_lf=False)
    return verify_permutation_tree_data(data)


def verify_permutation_tree_bytes(raw_bytes, *, label="certificate.json"):
    data = parse_strict_json_bytes(raw_bytes, label=label, require_trailing_lf=False)
    return verify_permutation_tree_data(data)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: verify_bnb_certificate.py <certificate.json>", file=sys.stderr)
        sys.exit(2)
    res = verify_permutation_tree_certificate(sys.argv[1])
    print(dump_strict_json(res, indent=2))
