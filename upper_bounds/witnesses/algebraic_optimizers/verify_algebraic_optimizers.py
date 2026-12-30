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
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
WITNESSES = os.path.dirname(HERE)
CERTS = json.load(open(os.path.join(WITNESSES, "fixed_order_certificates.json")))
S = 10**21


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
        assert (w * q).denominator == 1
        k = int(w * q)
        x, y = boxes[key]
        assert 0 < x <= y
        low *= min(x**k, y**k)
        high *= max(x**k, y**k)

    def root(v):
        a, b = 0, S + 1
        assert b**q > v
        while b - a > 1:
            m = (a + b) // 2
            if m**q <= v:
                a = m
            else:
                b = m
        return a

    return root(low), root(high) + 1


def verify_one(n):
    c = CERTS[str(n)]
    doc = json.load(open(os.path.join(HERE, f"interior_{n}.json")))
    assert doc["N"] == n and doc["order"] == c["order"]
    L, U = Q(doc["L"]), Q(doc["U"])
    assert L == Q(c["certified_lower"]) and U > L

    relation = {}
    boxes = {}
    for t in c["terms"]:
        s = int(t["kind"] == "open")
        h = t["count"]
        w = t["weight"]
        key = ("O" if s else "C") + str(h)
        relation[key] = relation.get(key, Q(0)) + (-Q(w) if s else Q(w))
        boxes[key] = (Q(h, n) + L, Q(h, n) + U) if s else (Q(h, n) - U, Q(h, n) - L)

    # Check opposite signs of defining relation at L and U
    def prod_diff(D):
        P = Q(1)
        R = Q(1)
        for key, exp in relation.items():
            s = 1 if key[0] == "O" else 0
            h = int(key[1:])
            v = Q(h, n) + D if s else Q(h, n) - D
            assert v > 0
            if exp > 0:
                P *= v ** int(exp)
            else:
                R *= v ** int(-exp)
        return P - R

    assert prod_diff(L) > 0 and prod_diff(U) < 0, f"Root not bracketed for N={n}"

    pivot = next(iter(relation))

    def reduce_expr(f):
        if pivot not in f:
            return f
        return plus(f, relation, -f[pivot] / relation[pivot])

    coords = {}
    for a in range(3):
        for r, pairs in enumerate(doc["monomials_by_axis_and_rank"][a], 1):
            f = {}
            for base, exp in pairs:
                w = Q(exp)
                if base[0] in ("C", "O"):
                    if base not in boxes:
                        s = 1 if base[0] == "O" else 0
                        h = int(base[1:])
                        boxes[base] = (Q(h, n) + L, Q(h, n) + U) if s else (Q(h, n) - U, Q(h, n) - L)
                else:
                    val = Q(base)
                    assert 0 < val < 1
                    boxes[base] = (val, val)
                f[base] = f.get(base, Q(0)) + w
                if not f[base]:
                    del f[base]
            coords[(a, r)] = f
        coords[(a, n + 1)] = {}

    order = doc["order"]
    tables = []
    for a, row in enumerate(order):
        prev = 0
        mask = 0
        tab = []
        for r, i in enumerate(row + [None], 1):
            f = coords[(a, r)]
            lo, hi = enclose(f, boxes) if f else (S, S)
            assert lo > prev and lo > 0 and hi <= S, f"Strict ordering failed N={n} a={a} r={r}"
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
                    expr = reduce_expr(plus(plus(coords[(0, i)], coords[(1, j)]), coords[(2, k)]))
                    target = reduce_expr({f"C{hc}": Q(1)})
                    assert expr == target, f"Closed corner failed N={n} {(i, j, k)}"
                    eq_cl += 1
                if u * W >= bounds_op[ho]:
                    expr = reduce_expr(plus(plus(coords[(0, i)], coords[(1, j)]), coords[(2, k)]))
                    target = reduce_expr({f"O{ho}": Q(1)})
                    assert expr == target, f"Open corner failed N={n} {(i, j, k)}"
                    eq_op += 1

    assert eq_cl > 0 and eq_op > 0
    print(f"N={n:3d} PASS strict-interior=True corners={(n+1)**3} closed_id={eq_cl} open_id={eq_op}")


def main():
    ns = [11, 12, 13, 16, 20, 32, 40, 50, 64, 100]
    for n in ns:
        verify_one(n)
    print(f"ALL {len(ns)} EXACT ALGEBRAIC FIXED-ORDER OPTIMIZERS VERIFIED!")


if __name__ == "__main__":
    main()
