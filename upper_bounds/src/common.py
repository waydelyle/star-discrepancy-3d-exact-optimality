"""Shared helpers for upper-bound search, certification, and reporting scripts."""
import os
import sys
from fractions import Fraction as Fr
from itertools import permutations
import numpy as np

BUNDLE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HERE = os.environ.get("GB_WORKDIR", BUNDLE)
ROOT = os.path.dirname(BUNDLE)
VERIFIER_DIR = os.path.join(ROOT, "verifier")
if VERIFIER_DIR not in sys.path:
    sys.path.insert(0, VERIFIER_DIR)

from release_integrity import (
    FROZEN_VERIFIER_SHA256,
    atomic_write_file,
    decode_strict_utf8_lf,
    dump_strict_json,
    load_points_from_bytes,
    parse_strict_json_bytes,
    python_subprocess_flags,
    read_regular_bytes,
    require,
    require_int,
    split_lf_lines,
)
from verify_discrepancy import exact_star_discrepancy, load_points

M = 10**13


def ranks_to_points(pts):
    """Axis-major list: for each axis the point labels sorted by coordinate (stable in label)."""
    n = len(pts)
    return [sorted(range(n), key=lambda p: (pts[p][d], p)) for d in range(3)]


def init_line(tag, pts):
    return tag + " " + " ".join(str(p) for ax in ranks_to_points(pts) for p in ax)


def read_out(path, n):
    require_int(n, "n", min_value=1)
    raw = read_regular_bytes(path)
    text = decode_strict_utf8_lf(raw, label=os.fspath(path), require_trailing_lf=False)
    out = []
    for line in split_lf_lines(text):
        if not line.strip():
            continue
        w = line.split()
        require(len(w) >= 4 + 6 * n, f"Malformed engine output line in {path!r}")
        D, D0, tag, seed = float(w[0]), float(w[1]), w[2], int(w[3])
        o = np.array(w[4 : 4 + 3 * n], int).reshape(3, n)
        x = np.array(w[4 + 3 * n : 4 + 6 * n], float).reshape(3, n)
        out.append((D, D0, tag, seed, o, x))
    return out


def to_ints(o, x, m=M):
    """Round to the grid, keep 0 < a < m."""
    require_int(m, "m", min_value=2)
    n = o.shape[1]
    P = [[0] * 3 for _ in range(n)]
    for d in range(3):
        for r in range(n):
            P[o[d, r]][d] = min(m - 1, max(1, round(float(x[d, r]) * m)))
    return P


def canon(pts):
    """Canonical rank order under relabelling and axis permutation (ties broken by label)."""
    n = len(pts)
    o = ranks_to_points(pts)
    rk = [[0] * n for _ in range(3)]
    for d in range(3):
        for r, p in enumerate(o[d]):
            rk[d][p] = r
    return min(
        tuple(v for p in o[a] for v in (rk[b][p], rk[c][p]))
        for a, b, c in permutations(range(3))
    )
