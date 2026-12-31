"""Exact optimality certificate for one rank order, and an interior optimal point set for it.
Notation: C_h = h/N - D, O_h = h/N + D. The simplex basis is only a proposal; everything below is recomputed.
Lower side (integers only): positive weights with nonnegative prefix sums give prod C^w <= prod O^w for every
point set with this order, so D is at least the root of the defining equation.
Attainment: the basic solution at the root is checked on every grid corner in ball arithmetic; a corner that
the balls cannot separate must agree with the bound as a formal product identity modulo the defining equation."""
from collections import Counter
from math import gcd, lcm
import os
import subprocess
import sys
import tempfile
import flint
from flint import arb, fmpq, fmpz, fmpz_mat, fmpz_poly
import numpy as np

SRC_DIR = os.path.dirname(os.path.abspath(__file__))
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)
from common import (
    Fr,
    HERE,
    M,
    atomic_write_file,
    decode_strict_utf8_lf,
    read_out,
    read_regular_bytes,
    require,
    require_int,
    split_lf_lines,
    to_ints,
)


def basis(n, order, tag="x"):
    require_int(n, "n", min_value=1)
    with tempfile.TemporaryDirectory(dir=os.path.join(HERE, "runs")) as d:
        atomic_write_file(
            d + "/i",
            (tag + " " + " ".join(str(p) for a in order for p in a) + "\n").encode("utf-8"),
        )
        p = subprocess.run(
            [
                "nice",
                "-n",
                "15",
                os.path.join(HERE, "src/ordls"),
                str(n),
                "1",
                "0",
                "0",
                "0",
                "1",
                d + "/o",
                d + "/i",
                d + "/b",
            ],
            stderr=subprocess.PIPE,
            text=True,
        )
        if p.returncode:
            raise RuntimeError(p.stderr)
        b_raw = read_regular_bytes(d + "/b")
        b_lines = split_lf_lines(
            decode_strict_utf8_lf(b_raw, label=d + "/b", require_trailing_lf=False)
        )
        rows = [
            [int(v) for v in line.split()[:8]] + [float(line.split()[8])]
            for line in b_lines
            if line.strip()
        ]
        return read_out(d + "/o", n)[0], rows


def counts(n, order):
    require_int(n, "n", min_value=1)
    rk = np.empty((3, n), int)
    for d in range(3):
        rk[d, order[d]] = np.arange(n)
    c = np.zeros((n + 1,) * 3, np.int64)
    c[tuple(rk + 1)] = 1
    for a in range(3):
        c = c.cumsum(a)
    return c


def certify(n, order, primal=True, prec=700):
    require_int(n, "n", min_value=1)
    flint.ctx.prec = prec
    (D, _, _, _, _, xf), B = basis(n, order)
    c = counts(n, order)
    nv = 3 * n
    dim = nv + 1
    A = [[0] * dim for _ in range(dim)]
    key = []
    for i, (s, a, b, d, p, q, r, h, w) in enumerate(B):
        if s == 0:
            A[i][a] = -1
            if b >= 0:
                A[i][b] = 1
            key.append(None)
        else:
            require(s in (1, -1), f"Invalid basis sign {s}")
            require(h == c[p, q, r], f"Basis count mismatch at {(p, q, r)}: {h} != {c[p, q, r]}")
            for v in (a, b, d):
                if v >= 0:
                    A[i][v] = s
            A[i][nv] = -1
            key.append(("C" if s == 1 else "O", h))
    F = fmpz_mat(A)
    inv = F.inv()
    y = [-inv[nv, i] for i in range(dim)]
    den = 1
    for v in y:
        den = lcm(den, int(v.q))
    W = [int(v.p) * (den // int(v.q)) for v in y]
    require(all(w >= 0 for w in W), "dual sign")
    terms = [
        (B[i][0], [B[i][4], B[i][5], B[i][6]], B[i][7], W[i])
        for i in range(dim)
        if key[i] and W[i]
    ]
    g = 0
    for t in terms:
        g = gcd(g, t[3])
    require(g > 0, "Zero gcd in dual weights")
    terms = [(s, r, h, w // g) for s, r, h, w in terms]
    eq = Counter()
    for s, r, h, w in terms:
        eq["C" if s == 1 else "O", h] += w
    check_lower(n, order, terms, None)

    def cmp(q):
        L = R = Fr(1)
        for (k, h), w in eq.items():
            v = Fr(h, n) + (q if k == "O" else -q)
            require(v > 0, f"Non-positive factor for {(k, h)} at q={q}")
            if k == "C":
                L *= v**w
            else:
                R *= v**w
        return (L > R) - (L < R)

    lo = Fr(round(D * 10**9) - 20, 10**9)
    hi = Fr(round(D * 10**9) + 20, 10**9)
    require(cmp(lo) > 0 > cmp(hi), f"Root not bracketed in [{lo}, {hi}]")
    P = Fr(D).limit_denominator(20000)
    rational = None
    if lo < P < hi and cmp(P) == 0:
        rational = P
    scale = 10**30
    if rational is None:
        a, b = int(lo * scale), int(hi * scale)
        while b - a > 1:
            m = (a + b) // 2
            if cmp(Fr(m, scale)) > 0:
                a = m
            else:
                b = m
        L = Fr(a, scale)
        U = Fr(b, scale)
    else:
        L = U = rational
    out = dict(
        N=n,
        order=[list(map(int, a)) for a in order],
        terms=[
            dict(
                kind="closed" if s == 1 else "open",
                counts_prefix=list(r),
                count=h,
                weight=w,
            )
            for s, r, h, w in terms
        ],
        equation=" ".join(f"{k}_{h}^{w}" for (k, h), w in sorted(eq.items()) if k == "C")
        + " = "
        + " ".join(f"{k}_{h}^{w}" for (k, h), w in sorted(eq.items()) if k == "O"),
        certified_lower=str(L),
        lower_decimal=f"{float(L):.15f}",
        rational_root=str(rational) if rational else None,
    )
    wc = sum(w for (k, h), w in eq.items() if k == "C")
    wo = sum(w for (k, h), w in eq.items() if k == "O")
    if max(wc, wo) <= 60:
        p_poly, q_poly = fmpz_poly([1]), fmpz_poly([1])
        for (k, h), w in eq.items():
            if k == "C":
                p_poly *= fmpz_poly([h, -1]) ** w
            else:
                q_poly *= fmpz_poly([h, 1]) ** w
        poly = p_poly * fmpz(n) ** wo - q_poly * fmpz(n) ** wc
        for fac, _ in poly.factor()[1]:
            z = lambda t: sum(Fr(int(cf)) * t**i for i, cf in enumerate(fac.coeffs()))
            if (rational is not None and z(rational * n) == 0) or (
                rational is None and z(L * n) * z(U * n) < 0
            ):
                out["factor_in_t_eq_ND"] = [int(v) for v in fac.coeffs()]
    if not primal:
        return out, None, None

    if rational is None:
        a, b = L, U
        for _ in range(8):
            m = arb(fmpq(a.numerator, a.denominator))
            g0 = arb(0)
            g1 = arb(0)
            for (k, h), w in eq.items():
                v = arb(fmpq(h, n)) + (m if k == "O" else -m)
                sg = 1 if k == "C" else -1
                g0 += sg * w * v.log()
                g1 += -w / v
            st = (m - g0 / g1).mid()
            scaled = st * arb(2) ** 640
            uf = scaled.unique_fmpz()
            a = Fr(
                int(uf if uf is not None else scaled.floor().mid().unique_fmpz()),
                2**640,
            )
        eps = Fr(1, 2**560)
        require(cmp(a - eps) > 0 > cmp(a + eps), "Refined root bracket failed")
        Db = arb(fmpq(a.numerator, a.denominator), arb(2) ** -560)
    else:
        Db = arb(fmpq(rational.numerator, rational.denominator))

    lg = {}

    def LG(k, h):
        if (k, h) not in lg:
            lg[k, h] = (arb(fmpq(h, n)) + (Db if k == "O" else -Db)).log()
        return lg[k, h]

    bi = [i for i in range(dim) if key[i]]
    X = []
    for v in range(nv):
        e = Counter()
        val = arb(0)
        for i in bi:
            m_val = inv[v, i]
            if m_val != 0:
                sg = -1 if key[i][0] == "C" else 1
                e[key[i]] += fmpq(m_val) * sg
                val += arb(m_val) * sg * LG(*key[i])
        X.append((-val, {k: -q for k, q in e.items() if q != 0}))

    rel = {k: fmpq(w if k[0] == "C" else -w) for k, w in eq.items()}
    k0 = next(iter(rel))

    def zero(e):
        e = {k: q for k, q in e.items() if q != 0}
        if not e:
            return True
        if rational is not None:
            m_lcm = 1
            for q in e.values():
                m_lcm = lcm(m_lcm, int(q.q))
            v = Fr(1)
            for (k, h), q in e.items():
                v *= (Fr(h, n) + (rational if k == "O" else -rational)) ** int(q * m_lcm)
            return v == 1
        r = e.get(k0, fmpq(0)) / rel[k0]
        return all(
            e.get(k, fmpq(0)) == r * rel.get(k, fmpq(0)) for k in set(e) | set(rel)
        )

    def comb(es):
        t = Counter()
        for sg, e in es:
            for k, q in e.items():
                t[k] = t.get(k, fmpq(0)) + sg * q
        return t

    tie = one = eqc = eqo = 0
    for d in range(3):
        for r in range(n):
            up = X[d * n + r + 1] if r + 1 < n else (arb(0), {})
            gap = up[0] - X[d * n + r][0]
            if not gap > 0:
                require(zero(comb([(1, up[1]), (-1, X[d * n + r][1])])), "order")
                if r + 1 < n:
                    tie += 1
                else:
                    one += 1

    fx = np.array([float(v[0]) for v in X]).reshape(3, n)
    fx1 = np.hstack([fx, np.zeros((3, 1))])
    Df = float(Db.mid())
    S = fx1[0][:, None, None] + fx1[1][None, :, None] + fx1[2][None, None, :]
    with np.errstate(divide="ignore", invalid="ignore"):
        lc = np.log(np.maximum(c[1:, 1:, 1:] / n - Df, 1e-300))
        lo_ = np.log(c / n + Df)
    near = [(1, *v) for v in np.argwhere(S[:n, :n, :n] - lc < 1e-9)] + [
        (-1, *v) for v in np.argwhere(lo_ - S < 1e-9)
    ]
    for s, i, j, k in near:
        i, j, k = int(i), int(j), int(k)
        h = int(c[i + 1, j + 1, k + 1] if s == 1 else c[i, j, k])
        parts = [X[a * n + r] for a, r in enumerate((i, j, k)) if r < n]
        if s == 1 and Fr(h, n) <= L:
            continue
        kk = ("C" if s == 1 else "O", h)
        t_val = sum((p[0] for p in parts), arb(0)) - LG(*kk)
        t_val = t_val if s == 1 else -t_val
        if t_val > 0:
            continue
        require(
            zero(comb([(1, p[1]) for p in parts] + [(-1, {kk: fmpq(1)})])),
            f"corner {(s, i, j, k)}",
        )
        if s == 1:
            eqc += 1
        else:
            eqo += 1
    out["attainment"] = dict(
        fixed_order_optimum_attained_in_closure=True,
        corners=int((n + 1) ** 3),
        equal_closed=eqc,
        equal_open=eqo,
        tied_neighbour_pairs=tie,
        coordinates_equal_one=one,
    )
    return out, X, Df


def check_lower(n, order, terms, L):
    """Integer check of a dual certificate. L None: structure only."""
    require_int(n, "n", min_value=1)
    c = counts(n, order)
    pre = [[0] * (n + 2) for _ in range(3)]
    require(bool(terms), "empty certificate")
    for s, r, h, w in terms:
        require_int(w, "weight", min_value=1)
        require(s in (1, -1), f"Invalid sign {s}")
        require_int(h, "count")
        require(h == c[tuple(r)], f"Count mismatch at {r}: {h} != {c[tuple(r)]}")
        for d in range(3):
            q = r[d] - 1 if s == 1 else r[d]
            require(0 <= q <= n and (s == -1 or q < n), f"Rank out of bounds: {q}")
            pre[d][q] += w if s == 1 else -w
    for d in range(3):
        t = 0
        for r in range(n):
            t += pre[d][r]
            require(t >= 0, "prefix sum")
    if L is None:
        return True
    P = Q = Fr(1)
    for s, r, h, w in terms:
        v = Fr(h, n) - s * L
        require(v > 0, f"Non-positive factor {v}")
        if s == 1:
            P *= v**w
        else:
            Q *= v**w
    require(any(t[0] == 1 for t in terms), "no closed term")
    return P >= Q


def interior(n, order, X, Df, m=M, box=0.25):
    """Largest uniform slack point of the optimal face, projected back onto the tight rows, rounded to the grid."""
    from scipy.optimize import linprog
    import scipy.sparse as sp

    box = min(box, 0.45 / n)
    c = counts(n, order)
    u0 = np.array([float(v[0]) for v in X]).reshape(3, n)
    ux = np.hstack([u0, np.zeros((3, 1))])
    S = ux[0][:, None, None] + ux[1][None, :, None] + ux[2][None, None, :]
    a = c[1:, 1:, 1:] / n - Df
    mrg = 1.5 / n
    vol = np.exp(S)
    I = np.argwhere((a > 1e-9) & (vol[:n, :n, :n] - a < mrg))
    J = np.argwhere(c / n + Df - vol < mrg)
    K = np.vstack([I, J])
    s = np.r_[np.ones(len(I)), -np.ones(len(J))]
    v = np.r_[a[tuple(I.T)], (c / n + Df)[tuple(J.T)]]
    b = s * np.log(v)
    nb = len(b)
    r, d = np.nonzero(K < n)
    A = sp.csr_matrix((s[r], (r, K[r, d] + n * d)), (nb, 3 * n))
    O = sp.diags([1.0, -1.0], [0, 1], (3 * n, 3 * n)).tolil()
    for d_ax in range(2):
        O[d_ax * n + n - 1, d_ax * n + n] = 0
    A = sp.vstack([A, -O.tocsr()]).tocsr()
    b = np.r_[b, np.zeros(3 * n)]
    wt = np.r_[1 / (n * v), np.full(3 * n, 0.2 / n)]
    tight = np.zeros(len(b), bool)
    for _ in range(60):
        f = np.flatnonzero(~tight)
        t = np.flatnonzero(tight)
        o = linprog(
            np.r_[np.zeros(3 * n), -1.0],
            sp.hstack([-A[f], sp.csr_matrix(wt[f][:, None])]),
            -b[f],
            sp.hstack([A[t], sp.csr_matrix((len(t), 1))]) if len(t) else None,
            b[t] if len(t) else None,
            bounds=[(x - box, min(0, x + box)) for x in u0.ravel()] + [(None, 1)],
            method="highs",
            options=dict(primal_feasibility_tolerance=1e-10, dual_feasibility_tolerance=1e-10),
        )
        if o.x is None:
            raise RuntimeError(o.message)
        if o.x[-1] > 1e-5:
            break
        new = f[-o.ineqlin.marginals > 1e-7]
        if not len(new):
            return None
        tight[new] = True
    x = o.x[:-1]
    At = A[t].toarray()
    for _ in range(3):
        x = x + np.linalg.lstsq(At, b[t] - At @ x, rcond=None)[0]
    z = np.exp(x.reshape(3, n))
    pts = to_ints(np.array(order), z, m)
    return pts, dict(uniform_slack=float(o.x[-1]), forced_rows=int(tight.sum()))
