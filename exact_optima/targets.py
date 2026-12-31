"""Exact input parameters common to the independent checks."""
from fractions import Fraction as Q
import os
import sys

EXACT_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_REPO = os.path.dirname(EXACT_DIR)
VERIFIER_DIR = os.path.join(DEFAULT_REPO, "verifier")
if VERIFIER_DIR not in sys.path:
    sys.path.insert(0, VERIFIER_DIR)

from release_integrity import (
    decode_strict_utf8_lf,
    read_cached_bytes,
    require,
    resolve_repo_root,
    split_lf_lines,
)

equations = {
    1: "C1,O0,O0,O0",
    2: "C1,O0,O0,O0",
    3: "C2,C3,O1,O1,O1,O1",
    4: "C2,C4,O1,O1,O1,O2",
    5: "C3,C3,C3,C5,O1,O1,O1,O2,O2,O2",
    6: ",".join(["C3"] * 5 + ["C5"] * 2 + ["C6"] + ["O1"] * 3 + ["O2"] * 9),
    7: ",".join(["C3"] * 2 + ["C4"] * 3 + ["C6"] * 2 + ["C7"] + ["O2"] * 7 + ["O3"] * 5),
    11: "C7,C7,C7,O2,O5,O5",
    12: "C6,C7,C8,O2,O3,O7",
    13: "C7,C8,C9,O2,O6,O7",
}


def load_controls(repo_root=None, bytes_cache=None):
    root = resolve_repo_root(repo_root)
    rel = "exact_optima/orders/controls.txt"
    raw = read_cached_bytes(root, rel, bytes_cache)
    text = decode_strict_utf8_lf(raw, label=rel, require_trailing_lf=True)
    t_map = {8: Q(3, 16), 9: Q(14, 81), 10: Q(4, 25)}
    u_map = {}
    o_map = {}
    for line in split_lf_lines(text):
        n, lo_v, hi_v, *a = map(int, line.split())
        require(
            n not in t_map and hi_v == lo_v + 1 and len(a) == 3 * n,
            "controls",
        )
        t_map[n] = Q(lo_v, 10**10)
        u_map[n] = Q(hi_v, 10**10)
        o_map[n] = [a[i : i + n] for i in range(0, len(a), n)]
    require(set(o_map) == set(equations), "missing orders")
    return t_map, u_map, o_map


targets, upper, orders = load_controls()


def args(n, mode, path, *, targets_map=None, upper_map=None):
    t_map = targets if targets_map is None else targets_map
    u_map = upper if upper_map is None else upper_map
    v = [str(n), str(t_map[n]), str(int(n in equations)), str(int(mode == "sym")), str(path)]
    if n in equations:
        v.extend((str(u_map[n]), equations[n]))
    return v


def factors(n):
    return [(int(t[1:]), int(t[0] == "O")) for t in equations[n].split(",")]
