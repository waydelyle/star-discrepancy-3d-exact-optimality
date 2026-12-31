"""Exact point construction and verification. All comparisons use Q or Q[D]."""
from collections import Counter
from itertools import product
from math import isqrt, prod
import os
import sys
import sympy as sp

EXACT_DIR = os.path.dirname(os.path.abspath(__file__))
if EXACT_DIR not in sys.path:
    sys.path.insert(0, EXACT_DIR)
VERIFIER_DIR = os.path.join(os.path.dirname(EXACT_DIR), "verifier")
if VERIFIER_DIR not in sys.path:
    sys.path.insert(0, VERIFIER_DIR)

from release_integrity import (
    atomic_write_file,
    decode_strict_utf8_lf,
    read_cached_bytes,
    require,
    resolve_repo_root,
    split_lf_lines,
    verify_sha256sums,
)
from targets import Q, factors, load_controls

D = sp.Symbol("D")


def check(ok, *reason):
    if not ok:
        raise ValueError(reason)


def main(argv=None):
    cli = list(sys.argv[1:] if argv is None else argv)
    write_mode = False
    repo_root_arg = None
    i = 0
    while i < len(cli):
        arg = cli[i]
        if arg == "--write":
            write_mode = True
            i += 1
        elif arg == "--repo-root":
            require(i + 1 < len(cli), "--repo-root requires a path")
            repo_root_arg = cli[i + 1]
            i += 2
        else:
            raise ValueError(f"Unknown argument: {arg!r}")

    repo_root = resolve_repo_root(repo_root_arg)
    bytes_cache = {}
    t_map, u_map, o_map = load_controls(repo_root, bytes_cache)

    primal_rel = "exact_optima/primal.txt"
    primal_raw = read_cached_bytes(repo_root, primal_rel, bytes_cache)
    primal_lines = split_lf_lines(
        decode_strict_utf8_lf(primal_raw, label=primal_rel, require_trailing_lf=True)
    )
    stream = iter(primal_lines)

    for n in sorted(o_map):
        lo, hi = t_map[n], u_map[n]

        def base(h, s, d_val):
            if s == 2:
                return Q(999999, 1000000)
            return Q(h, n) + (d_val if s else -d_val)

        def value(E, d_val):
            return prod(base(h, s, d_val) ** w for (h, s), w in E.items() if w)

        def lower(E):
            return prod(
                base(h, s, lo if (w > 0) == bool(s) else hi) ** w
                for (h, s), w in E.items()
                if w
            )

        def numerator(E):
            a = b = sp.Integer(1)
            for (h, s), w in E.items():
                f = sp.sympify(base(h, s, D))
                if w > 0:
                    a *= f**w
                if w < 0:
                    b *= f ** (-w)
            return sp.Poly(a - b, D, domain=sp.QQ)

        def combine(*parts):
            E = Counter()
            for v, sign in parts:
                for key, e in v.items():
                    E[key] += sign * e
            return E

        def positive(E, F_poly, strict=False):
            if lower(E) > 1:
                return 0
            check(not strict and numerator(E).rem(F_poly).is_zero, n, E, strict)
            return 1

        root = Counter()
        for h, s in factors(n):
            check(base(h, s, hi) > 0)
            root[h, s] += 1 - 2 * s
        check(value(root, lo) > 1 > value(root, hi))
        F = numerator(root).clear_denoms(convert=True)[1].primitive()[1]
        if F.LC() < 0:
            F = -F
        check(F.is_irreducible, n, F)
        if n in (11, 12, 13):
            t = n * D
            check(
                F.monic()
                == sp.Poly(
                    2 * t**3
                    - 9 * t**2
                    + {11: 192, 12: 187, 13: 259}[n] * t
                    - {11: 293, 12: 294, 13: 420}[n],
                    D,
                ).monic()
            )
        print("N", n, "minimal polynomial", F.as_expr(), "interval", lo, hi, flush=True)
        check(int(next(stream)) == n)
        axes = []
        for order in o_map[n]:
            check(sorted(order) == list(range(n)))
            axis = []
            for _ in range(n):
                q, *a = map(int, next(stream).split())
                check(q in (1, 2) and len(a) % 3 == 0, n, q)
                E = Counter()
                for j in range(0, len(a), 3):
                    h, s, w = a[j : j + 3]
                    check(s in (0, 1, 2) and 0 <= h <= n and (s != 2 or h == 0) and base(h, s, hi) > 0)
                    E[h, s] += w * (2 // q)
                axis.append(E)
            axis.append(Counter())
            for idx_r in range(n):
                positive(combine((axis[idx_r + 1], 1), (axis[idx_r], -1)), F, strict=True)
            axes.append(axis)
        check(len(axes) == 3)
        exact = [0, 0]
        for idx in product(range(n + 1), repeat=3):
            E = combine(*[(a[idx_i], 1) for a, idx_i in zip(axes, idx)])
            for s in (0, 1):
                h = len(set.intersection(*(set(a[: idx_i + 1 - s]) for a, idx_i in zip(o_map[n], idx))))
                if s == 0 and Q(h, n) <= lo:
                    continue
                check(base(h, s, hi) > 0)
                direction = 1 - 2 * s
                exact[s] += positive(combine((E, direction), ({(h, s): 2}, -direction)), F)
        print("strict interior grid passed", n, (n + 1) ** 3, "closed/open identities", *exact, flush=True)

        if n >= 11:
            left, right = lo, hi
            for _ in range(172):
                mid = (left + right) / 2
                if value(root, mid) > 1:
                    left = mid
                else:
                    right = mid
            m = 10**42
            rows = [[0] * 3 for _ in range(n)]
            for a_idx, order in enumerate(o_map[n]):
                for r_idx, label in enumerate(order):
                    v = value(axes[a_idx][r_idx], left) * m * m
                    rows[label][a_idx] = isqrt(v.numerator // v.denominator)
            out_bytes = (
                str(m) + "\n" + "".join(" ".join(map(str, row)) + "\n" for row in rows)
            ).encode("utf-8")
            rel_w = f"exact_optima/witnesses/N{n:03d}.txt"
            if write_mode:
                atomic_write_file(os.path.join(repo_root, rel_w), out_bytes)
                bytes_cache[rel_w] = out_bytes
            disk_bytes = read_cached_bytes(repo_root, rel_w, bytes_cache)
            check(out_bytes == disk_bytes, rel_w)
            check(left * 10**45 // 1 == right * 10**45 // 1, n, "uncertain root digits")
            print("rational copy", n, "root floor times 10^45", left * 10**45 // 1)

    check(next(stream, None) is None)
    verify_sha256sums(repo_root, bytes_cache=bytes_cache)


if __name__ == "__main__":
    main()
