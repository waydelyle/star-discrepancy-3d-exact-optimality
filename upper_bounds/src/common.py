import sys, json, os
from fractions import Fraction as Fr
import numpy as np

BUNDLE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HERE = os.environ.get('GB_WORKDIR', BUNDLE)      # alternative output directory for dry runs
ROOT = os.path.dirname(BUNDLE)
sys.path.insert(0, os.path.join(ROOT, 'verifier'))
from verify_discrepancy import load_points, exact_star_discrepancy

M = 10**13

def ranks_to_points(pts):
    """axis-major list: for each axis the point labels sorted by coordinate (stable in label)"""
    n = len(pts); return [sorted(range(n), key=lambda p: (pts[p][d], p)) for d in range(3)]

def init_line(tag, pts):
    return tag + ' ' + ' '.join(str(p) for ax in ranks_to_points(pts) for p in ax)

def read_out(path, n):
    out = []
    for l in open(path):
        w = l.split(); D, D0, tag, seed = float(w[0]), float(w[1]), w[2], int(w[3])
        o = np.array(w[4:4 + 3 * n], int).reshape(3, n); x = np.array(w[4 + 3 * n:4 + 6 * n], float).reshape(3, n)
        out.append((D, D0, tag, seed, o, x))
    return out

def to_ints(o, x, m=M):
    """round to the grid, keep 0 < a < m"""
    n = o.shape[1]; P = [[0] * 3 for _ in range(n)]
    for d in range(3):
        for r in range(n): P[o[d, r]][d] = min(m - 1, max(1, round(float(x[d, r]) * m)))
    return P

def canon(pts):
    """canonical rank order under relabelling and axis permutation (ties broken by label)"""
    from itertools import permutations
    n = len(pts); o = ranks_to_points(pts); rk = [[0] * n for _ in range(3)]
    for d in range(3):
        for r, p in enumerate(o[d]): rk[d][p] = r
    return min(tuple(v for p in o[a] for v in (rk[b][p], rk[c][p])) for a, b, c in permutations(range(3)))
