"""Operator algebraic_lattice_halton_sobol_korobov_perturbation: random member of an algebraic family,
random shift, and small coordinate jitter.  The best of `tries` candidates by float discrepancy is returned."""
import numpy as np
from math import gcd
from scipy.stats import qmc
def nd(P):
    """float discrepancy times N on the full grid (selection only)"""
    n = len(P); o = np.argsort(np.argsort(P, axis=0, kind='stable'), axis=0); c = np.zeros((n + 1,) * 3, np.int32); c[tuple(o.T + 1)] = 1
    for a in range(3): c = c.cumsum(a)
    x = np.vstack([np.zeros(3), np.sort(P, axis=0), np.ones(3)]).T; a, b = x[:, :-1], x[:, 1:]
    v = n * np.einsum('i,j,k->ijk', *a); w = n * np.einsum('i,j,k->ijk', *b); return max((c - v).max(), (w - c).max())
def vdc(n, b, s):
    r = np.zeros(n)
    for i in range(n):
        f, k = 1., i + s
        while k: f /= b; r[i] += f * (k % b); k //= b
    return r
def make(N, rng):
    i = np.arange(N); s = rng.random(3); f = rng.integers(5); j = (i + .5) / N
    if f == 0:
        g = [a for a in range(2, N) if gcd(a, N) == 1]; a, b = rng.choice(g, 2, replace=False) if len(g) > 1 else (1, 1); tag = f'korobov:{a},{b}'; P = np.c_[j, i * a / N + s[1], i * b / N + s[2]]
    elif f == 1:
        k = rng.integers(4); r = [1.32471795724474602596, 1.8392867552141612, 1.2207440846057596, None][k]
        a, b = (1 / r, 1 / r**2) if r else (2 * np.cos(2 * np.pi / 7), 2 * np.cos(4 * np.pi / 7)); tag = f'kronecker:cubic{k}'; P = np.c_[j, i * a + s[1], i * b + s[2]]
    elif f == 2: a, b = rng.random(2); tag = f'kronecker:{a:.6f},{b:.6f}'; P = np.c_[j, i * a + s[1], i * b + s[2]]
    elif f == 3:
        o = int(rng.integers(0, 400)); tag = f'halton:{o}'; P = np.c_[vdc(N, 2, o) if rng.random() < .5 else j, vdc(N, 3, o), vdc(N, 5, o) if rng.random() < .5 else vdc(N, 2, o)] + s * [0, 1, 1]
    else:
        m = int(np.ceil(np.log2(N))) + 1; k = int(rng.integers(0, N)); tag = f'sobol:{k}'; X = qmc.Sobol(3, scramble=False).random(2**m)[k:k + N]; P = ((X * 2**30).astype(np.int64) ^ (s * 2**30).astype(np.int64)) / 2**30
    return tag, P % 1.
def algebraic(N, seed, tries=40, jitter=.15):
    rng = np.random.default_rng(seed); best = None
    for _ in range(tries):
        tag, P = make(N, rng); P = np.clip(P + rng.normal(0, jitter / N, P.shape), 1e-6, 1 - 1e-6); e = nd(P)
        if best is None or e < best[0]: best = (e, tag, P)
    return best[1], best[2]
