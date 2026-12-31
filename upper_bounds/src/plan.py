"""Fixed list of long runs, logged in the same ledger.
usage: plan.py N:start:seconds:T0:T1 ...   start: algebraic, random or elite"""
import os
import sys
import time
import numpy as np

SRC_DIR = os.path.dirname(os.path.abspath(__file__))
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)
from drive import Ledger, M, OP1, algebraic, require, search


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    t0 = time.time()
    for a in args:
        n_s, kind, sec_s, t0_s, t1_s = a.split(":")
        n = int(n_s)
        require(kind in ("elite", "random", "algebraic"), f"Unknown start kind: {kind!r}")
        L = Ledger()
        b0 = L.elite(n)[0]["D"]
        rng = np.random.default_rng([len(L.ev), int(time.time())])
        seed = int(rng.integers(1 << 31))
        if kind == "elite":
            p = L.elite(n)[0]
        elif kind == "random":
            g = np.random.default_rng(seed)
            pts = [
                [int(v) for v in q]
                for q in np.stack([g.permutation(n) for _ in range(3)], 1) * (M // n)
                + M // (2 * n)
            ]
            p = L.add(n, "root_random_order", pts, None, seed, {})
        else:
            tag, P = algebraic(n, seed, 40)
            p = L.add(
                n,
                OP1,
                [[int(round(v * M)) for v in q] for q in P],
                None,
                seed,
                dict(family=tag, tries=40, jitter=0.15),
            )
        try:
            e = search(L, p, seed, float(sec_s), float(t0_s), float(t1_s))
        except RuntimeError as x:
            print("REJECTED", a, x, flush=True)
            continue
        mark = "*** NEW BEST" if e["D"] < b0 - 1e-10 else ""
        print(
            f"{time.time() - t0:6.0f}s N={n:3d} plan {a} -> {e['D']:.10f} "
            f"best={b0:.10f} {e['event_id']} g{e['generation']} {mark}",
            flush=True,
        )


if __name__ == "__main__":
    main()
