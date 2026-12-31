#!/usr/bin/env python3
"""
Independent standard-library verifier for the 10 bundled exact algebraic interior
fixed-order optimizers (N in {11, 12, 13, 16, 20, 32, 40, 50, 64, 100}).

For each N, checks:
1. The defining multiplicative relation from fixed_order_certificates.json has opposite
   strict signs at L and U, proving a unique root D* in (L, U).
2. Every coordinate in interior_N.json is strictly inside (0, 1) and strictly increasing
   along each axis up to the sentinel 1 (using exact integer root enclosure at scale 10^21).
3. Every (N+1)^3 anchored corner satisfies the closed and open star discrepancy bounds
   at D* either by strict directed integer enclosure or by exact formal multiplicative
   identity modulo the defining relation.
"""
from fractions import Fraction as Q
import copy
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_DEFAULT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
VERIFIER_DIR = os.path.join(REPO_DEFAULT, "verifier")
if VERIFIER_DIR not in sys.path:
    sys.path.insert(0, VERIFIER_DIR)
from release_integrity import (
    load_cached_json,
    require,
    require_int,
    resolve_repo_root,
    verify_sha256sums,
)

S = 10**21
ALGEBRAIC_NS = (11, 12, 13, 16, 20, 32, 40, 50, 64, 100)


def plus(f, g, k=Q(1)):
    r = f.copy()
    for x, y in g.items():
        r[x] = r.get(x, Q(0)) + k * y
        if not r[x]:
            del r[x]
    return r


def enclose(f, boxes):
    q = math.lcm(*(w.denominator for w in f.values()))
    low = high = Q(S**q)
    for key, w in f.items():
        require((w * q).denominator == 1, f"Non-integral scaled exponent for {key}")
        k = int(w * q)
        x, y = boxes[key]
        require(0 < x <= y, f"Invalid enclosure interval for {key}: {(x, y)}")
        low *= min(x**k, y**k)
        high *= max(x**k, y**k)

    def root(v):
        a, b = 0, S + 1
        if not (b**q > v):
            raise ValueError(f"Root upper bound exceeded for q={q}")
        while b - a > 1:
            m = (a + b) // 2
            if m**q <= v:
                a = m
            else:
                b = m
        return a

    return root(low), root(high) + 1


def verify_one_data(n, c, doc):
    require_int(n, "N", min_value=1)
    require(isinstance(doc, dict) and isinstance(c, dict), f"Invalid JSON document for N={n}")
    require_int(doc["N"], f"interior_{n}.N")
    require(doc["N"] == n and doc["order"] == c["order"], f"N or order mismatch for N={n}")
    L, U = Q(doc["L"]), Q(doc["U"])
    require(L == Q(c["certified_lower"]) and U > L, f"Invalid root bracket for N={n}")

    relation = {}
    boxes = {}
    for t in c["terms"]:
        kind = t["kind"]
        require(kind in ("closed", "open"), f"Invalid term kind {kind!r} for N={n}")
        s = 1 if kind == "open" else 0
        h = require_int(t["count"], f"term.count N={n}", min_value=0, max_value=n)
        w = require_int(t["weight"], f"term.weight N={n}", min_value=1)
        key = ("O" if s else "C") + str(h)
        relation[key] = relation.get(key, Q(0)) + (-Q(w) if s else Q(w))
        boxes[key] = (Q(h, n) + L, Q(h, n) + U) if s else (Q(h, n) - U, Q(h, n) - L)

    def prod_diff(D):
        P = Q(1)
        R = Q(1)
        for key, exp in relation.items():
            s = 1 if key[0] == "O" else 0
            h = int(key[1:])
            v = Q(h, n) + D if s else Q(h, n) - D
            require(v > 0, f"Non-positive factor for {key} at N={n}")
            if exp > 0:
                P *= v ** int(exp)
            else:
                R *= v ** int(-exp)
        return P - R

    require(prod_diff(L) > 0 and prod_diff(U) < 0, f"Root not bracketed for N={n}")
    require(bool(relation), f"Empty defining relation for N={n}")

    pivot = next(iter(relation))

    def reduce_expr(f):
        if pivot not in f:
            return f
        return plus(f, relation, -f[pivot] / relation[pivot])

    coords = {}
    monomials = doc["monomials_by_axis_and_rank"]
    require(isinstance(monomials, list) and len(monomials) == 3, f"Invalid monomials for N={n}")
    for a in range(3):
        require(len(monomials[a]) == n, f"Axis {a} rank count mismatch for N={n}")
        for r, pairs in enumerate(monomials[a], 1):
            f = {}
            for base, exp in pairs:
                w = Q(exp)
                if base[0] in ("C", "O"):
                    if base not in boxes:
                        s = 1 if base[0] == "O" else 0
                        h = int(base[1:])
                        boxes[base] = (
                            (Q(h, n) + L, Q(h, n) + U)
                            if s
                            else (Q(h, n) - U, Q(h, n) - L)
                        )
                else:
                    val = Q(base)
                    require(0 < val < 1, f"Constant base out of (0,1) for N={n}: {base}")
                    boxes[base] = (val, val)
                f[base] = f.get(base, Q(0)) + w
                if not f[base]:
                    del f[base]
            coords[(a, r)] = f
        coords[(a, n + 1)] = {}

    order = doc["order"]
    require(isinstance(order, list) and len(order) == 3, f"Invalid order for N={n}")
    tables = []
    for a, row in enumerate(order):
        require(
            isinstance(row, list)
            and all(type(v) is int for v in row)
            and sorted(row) == list(range(n)),
            f"Invalid permutation on axis {a} for N={n}",
        )
        prev = 0
        mask = 0
        tab = []
        for r, i in enumerate(row + [None], 1):
            f = coords[(a, r)]
            lo, hi = enclose(f, boxes) if f else (S, S)
            require(
                lo > prev and lo > 0 and hi <= S,
                f"Strict ordering failed N={n} a={a} r={r}",
            )
            prev = hi
            new_mask = mask if i is None else mask | (1 << i)
            tab.append((r, lo, hi, new_mask, mask))
            mask = new_mask
        tables.append(tab)

    bounds_cl = [math.ceil((Q(h, n) - L) * S**3) for h in range(n + 1)]
    bounds_op = [math.floor((Q(h, n) + L) * S**3) for h in range(n + 1)]
    eq_cl = eq_op = 0

    for i, x, y, cl, op in tables[0]:
        for j, X, Y, C, O in tables[1]:
            v = x * X
            u = y * Y
            cc = cl & C
            oo = op & O
            for k, Z, W, A, B in tables[2]:
                hc = (cc & A).bit_count()
                ho = (oo & B).bit_count()
                if v * Z <= bounds_cl[hc]:
                    expr = reduce_expr(
                        plus(plus(coords[(0, i)], coords[(1, j)]), coords[(2, k)])
                    )
                    target = reduce_expr({f"C{hc}": Q(1)})
                    require(expr == target, f"Closed corner failed N={n} {(i, j, k)}")
                    eq_cl += 1
                if u * W >= bounds_op[ho]:
                    expr = reduce_expr(
                        plus(plus(coords[(0, i)], coords[(1, j)]), coords[(2, k)])
                    )
                    target = reduce_expr({f"O{ho}": Q(1)})
                    require(expr == target, f"Open corner failed N={n} {(i, j, k)}")
                    eq_op += 1

    require(eq_cl > 0 and eq_op > 0, f"No tight identities verified for N={n}")
    return eq_cl, eq_op


def verify_one(n, repo_root, certs, bytes_cache):
    c = certs[str(n)]
    rel = f"upper_bounds/witnesses/algebraic_optimizers/interior_{n}.json"
    doc = load_cached_json(repo_root, rel, bytes_cache)
    eq_cl, eq_op = verify_one_data(n, c, doc)
    print(
        f"N={n:3d} PASS strict-interior=True corners={(n + 1) ** 3} "
        f"closed_id={eq_cl} open_id={eq_op}"
    )


def run_selftest(repo_root, certs, bytes_cache):
    base_c = copy.deepcopy(certs["11"])
    base_doc = copy.deepcopy(
        load_cached_json(
            repo_root,
            "upper_bounds/witnesses/algebraic_optimizers/interior_11.json",
            bytes_cache,
        )
    )
    # Pre-validate baseline before negative mutations
    verify_one_data(11, base_c, base_doc)

    def _expect_fail(name, mut_c, mut_d):
        try:
            verify_one_data(11, mut_c, mut_d)
        except ValueError:
            print(f"selftest control {name}: rejected")
            return
        raise ValueError(f"selftest control {name}: MISSED")

    # 1. Invalid upper bracket (U <= L)
    d1 = copy.deepcopy(base_doc)
    d1["U"] = d1["L"]
    _expect_fail("collapsed-bracket", copy.deepcopy(base_c), d1)

    # 2. Swapped order in interior doc
    d2 = copy.deepcopy(base_doc)
    d2["order"][0][0], d2["order"][0][1] = d2["order"][0][1], d2["order"][0][0]
    _expect_fail("order-mismatch", copy.deepcopy(base_c), d2)

    # 3. Corrupted monomial exponent breaking tight corner identity
    d3 = copy.deepcopy(base_doc)
    d3["monomials_by_axis_and_rank"][0][0][0][1] = "99"
    _expect_fail("corrupted-monomial", copy.deepcopy(base_c), d3)

    # 4. Non-root bracket (U below root)
    d4 = copy.deepcopy(base_doc)
    d4["U"] = str(Q(d4["L"]) + Q(1, 10**60))
    _expect_fail("unbracketed-root", copy.deepcopy(base_c), d4)

    print("verify_algebraic_optimizers selftest: PASS")


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    selftest = False
    repo_root_arg = None
    i = 0
    while i < len(args):
        arg = args[i]
        if arg == "--selftest":
            selftest = True
            i += 1
        elif arg == "--repo-root":
            require(i + 1 < len(args), "--repo-root requires a path")
            repo_root_arg = args[i + 1]
            i += 2
        else:
            raise ValueError(f"Unknown argument: {arg!r}")

    repo_root = resolve_repo_root(repo_root_arg)
    bytes_cache = {}
    certs = load_cached_json(
        repo_root, "upper_bounds/witnesses/fixed_order_certificates.json", bytes_cache
    )
    if selftest:
        run_selftest(repo_root, certs, bytes_cache)
    else:
        for n in ALGEBRAIC_NS:
            verify_one(n, repo_root, certs, bytes_cache)
        print(f"ALL {len(ALGEBRAIC_NS)} EXACT ALGEBRAIC FIXED-ORDER OPTIMIZERS VERIFIED!")

    verify_sha256sums(repo_root, bytes_cache=bytes_cache)


if __name__ == "__main__":
    try:
        main()
    except ValueError as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        sys.exit(1)
