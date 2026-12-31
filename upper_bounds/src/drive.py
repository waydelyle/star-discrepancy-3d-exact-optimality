"""Single-thread search driver with an append-only event ledger (runs/ledger.jsonl).
usage: drive.py wall_seconds N:weight ...
Each ledger line is one operator application. Event ids are never reused and events are never rewritten.
A child stores a snapshot of its parent taken before the operator ran."""
import hashlib
import os
import subprocess
import sys
import time
import numpy as np

SRC_DIR = os.path.dirname(os.path.abspath(__file__))
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)
from common import (
    BUNDLE,
    FROZEN_VERIFIER_SHA256,
    Fr,
    HERE,
    M,
    ROOT,
    atomic_write_file,
    canon,
    decode_strict_utf8_lf,
    dump_strict_json,
    exact_star_discrepancy,
    load_points,
    load_points_from_bytes,
    parse_strict_json_bytes,
    python_subprocess_flags,
    ranks_to_points,
    read_out,
    read_regular_bytes,
    require,
    require_int,
    split_lf_lines,
    to_ints,
)
from algebraic import algebraic

OP1 = "algebraic_lattice_halton_sobol_korobov_perturbation"
OP2 = "nonlocal_rank_order_swap_and_cycle"
OP3 = "log_lp_minimax_polish"
LED = os.path.join(HERE, "runs/ledger.jsonl")
SRC = os.path.join(HERE, "src")
SEC = {11: 3, 12: 4, 13: 5, 16: 6, 20: 14, 25: 26, 32: 50, 40: 80, 50: 110, 64: 160, 100: 280}
CUT = {13: 1.55, 16: 1.61, 20: 1.70, 25: 1.79, 32: 1.88, 40: 1.98, 50: 2.07, 64: 2.18, 100: 2.40}
STEPS = {13: 1e6, 16: 1.5e6, 20: 2e6, 25: 3e6, 32: 5e6, 40: 6e6, 50: 6e6, 64: 6e6, 100: 6e6}


def fexact(pts, m=M):
    """Exact discrepancy with a float shortlist (1e-7 count units); final members are re-scored by the frozen verifier."""
    a = np.array(pts, dtype=np.int64)
    n = len(a)
    g = [np.unique(np.r_[0, a[:, c], m]) for c in range(3)]
    cnt = np.zeros(tuple(map(len, g)), np.int64)
    np.add.at(cnt, tuple(np.searchsorted(g[c], a[:, c]) for c in range(3)), 1)
    for c in range(3):
        cnt = cnt.cumsum(c)
    f = [x / m for x in g]
    v = np.einsum("i,j,k->ijk", *f) * n
    cl = cnt - v
    op = v[1:, 1:, 1:] - cnt[:-1, :-1, :-1]
    t = max(cl.max(), op.max()) - 1e-7
    b = Fr(-1)
    G = [[int(q) for q in x] for x in g]
    for i, j, k in np.argwhere(cl > t):
        b = max(b, Fr(int(cnt[i, j, k]), n) - Fr(G[0][i] * G[1][j] * G[2][k], m**3))
    for i, j, k in np.argwhere(op > t):
        b = max(
            b,
            Fr(G[0][i + 1] * G[1][j + 1] * G[2][k + 1], m**3) - Fr(int(cnt[i, j, k]), n),
        )
    return b


class Ledger:
    def __init__(self):
        if os.path.exists(LED):
            raw = read_regular_bytes(LED)
            text = decode_strict_utf8_lf(raw, label=LED, require_trailing_lf=False, allow_empty=True)
            self.ev = [
                parse_strict_json_bytes(
                    (line + "\n").encode("utf-8"), label=f"{LED}:{idx}", require_trailing_lf=True
                )
                for idx, line in enumerate(split_lf_lines(text), 1)
                if line.strip()
            ]
        else:
            self.ev = []
        self.by = {e["event_id"]: e for e in self.ev}
        require(len(self.by) == len(self.ev), "Duplicate event_id found in ledger")
        self.f = open(LED, "a", encoding="utf-8", newline="\n")

    def add(self, N, op, pts, parent, seed, settings, origin=None, order=None, m=M, D=None):
        require_int(N, "N", min_value=1)
        require_int(m, "m", min_value=1)
        D = D or fexact(pts, m)
        snap = None
        if parent:
            snap = {
                k: parent[k]
                for k in (
                    "event_id",
                    "generation",
                    "operator",
                    "D_exact",
                    "order_key",
                    "points_sha256",
                )
            }
        e = dict(
            event_id=f"evt_{len(self.ev) + 1:04d}",
            N=N,
            operator=op,
            generation=parent["generation"] + 1 if parent else 0,
            parent_event_id=parent["event_id"] if parent else None,
            parent_snapshot=snap,
            rng_seed=seed,
            settings=settings,
            origin=origin,
            D=float(D),
            D_exact=str(D),
            denominator=m,
            order_key=hashlib.sha256(repr(canon(pts)).encode("utf-8")).hexdigest()[:16],
            points_sha256=hashlib.sha256(dump_strict_json(pts).encode("utf-8")).hexdigest(),
            order=order or ranks_to_points(pts),
            points=pts,
        )
        require(e["event_id"] not in self.by, f"Duplicate event_id {e['event_id']}")
        self.ev.append(e)
        self.by[e["event_id"]] = e
        self.f.write(dump_strict_json(e) + "\n")
        self.f.flush()
        return e

    def elite(self, N):
        """Distinct canonical orders, best first (canonical under relabelling and axis permutation)."""
        d = {}
        for e in self.ev:
            if e["N"] == N and (e["order_key"] not in d or e["D"] < d[e["order_key"]]["D"]):
                d[e["order_key"]] = e
        return sorted(d.values(), key=lambda e: e["D"])


def engine(cmd, expect, out):
    """Run one engine; any nonzero status or wrong record count discards the output."""
    if os.path.exists(out):
        os.remove(out)
    p = subprocess.run(
        ["nice", "-n", "15"] + [str(c) for c in cmd],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        text=True,
        env=dict(os.environ, OMP_NUM_THREADS="1"),
    )
    if p.returncode:
        raise RuntimeError(f"exit {p.returncode}: {p.stderr[-200:]}")
    r = read_out(out, int(cmd[1]))
    if len(r) != expect:
        raise RuntimeError(f"expected {expect} records, got {len(r)}")
    return r[0], p.stderr


def wr(e, coords=True):
    o = e["order"]
    w = [e["event_id"]] + [str(p) for a in o for p in a]
    if coords:
        w += [repr(e["points"][p][d] / e["denominator"]) for d in range(3) for p in o[d]]
    atomic_write_file(
        os.path.join(HERE, "runs/job.init"), (" ".join(w) + "\n").encode("utf-8")
    )


def search(L, par, seed, sec, T0, T1):
    n = par["N"]
    wr(par, False)
    o = os.path.join(HERE, "runs/job.out")
    (D, D0, tag, sd, od, x), err = engine(
        [SRC + "/ordls", n, seed, sec, T0, T1, 1, o, os.path.join(HERE, "runs/job.init")],
        1,
        o,
    )
    return L.add(
        n,
        OP2,
        to_ints(od, x),
        par,
        seed,
        dict(
            engine="ordls",
            score="exact fixed-order minimax value of every candidate order",
            cpu_seconds=sec,
            T0=T0,
            T1=T1,
        ),
        order=od.tolist(),
    )


def soft(L, par, seed, cut, steps, T0, w0=0.8):
    n = par["N"]
    wr(par)
    o = os.path.join(HERE, "runs/job.out")
    (D, E, tag, sd, od, x), err = engine(
        [
            SRC + "/anneal",
            n,
            seed,
            f"{cut:.4f}",
            1,
            f"{steps:.0f}",
            T0,
            1e-5,
            o,
            os.path.join(HERE, "runs/job.init"),
            w0,
            0.1,
        ],
        1,
        o,
    )
    return L.add(
        n,
        OP2,
        to_ints(od, x),
        par,
        seed,
        dict(
            engine="anneal",
            score="sum over grid of positive excess to the 4th power",
            cut=cut,
            steps=steps,
            T0=T0,
            T1=1e-5,
            w0=w0,
        ),
        order=od.tolist(),
    )


def lp(L, par):
    n = par["N"]
    wr(par, False)
    o = os.path.join(HERE, "runs/job.out")
    (D, D0, tag, sd, od, x), err = engine(
        [SRC + "/ordls", n, 1, 0, 0, 0, 1, o, os.path.join(HERE, "runs/job.init")],
        1,
        o,
    )
    return L.add(
        n,
        OP3,
        to_ints(od, x),
        par,
        None,
        dict(engine="ordls", mode="fixed-order dual simplex, cold start, full-grid pricing"),
        order=od.tolist(),
    )


def imports(L):
    """Import archived witnesses from witnesses/ as generation-0 roots if the ledger is empty."""
    wdir = os.path.join(BUNDLE, "witnesses")
    for fn in sorted(os.listdir(wdir)):
        if not fn.startswith("N") or not fn.endswith((".txt", ".json")):
            continue
        n = int(fn[1:4])
        q = os.path.join(wdir, fn)
        raw = read_regular_bytes(q)
        N, d, m, pts = load_points_from_bytes(raw, label="upper_bounds/witnesses/" + fn)
        require(N == n, f"Witness N mismatch for {fn}: expected {n}, got {N}")
        D = Fr(exact_star_discrepancy([tuple(x) for x in pts], m)["exact_D"])
        L.add(
            n,
            "root_imported_witness",
            [list(x) for x in pts],
            None,
            None,
            {},
            origin=dict(
                file="witnesses/" + fn,
                sha256=hashlib.sha256(raw).hexdigest(),
                note="earlier ancestry is not carried over",
            ),
            m=m,
            D=D,
        )


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    require(len(args) >= 2, "usage: drive.py wall_seconds N:weight ...")
    budget = float(args[0])
    W = {int(a.split(":")[0]): float(a.split(":")[1]) for a in args[1:]}
    L = Ledger()
    t0 = time.time()
    if not L.ev:
        imports(L)
    rng = np.random.default_rng([len(L.ev), int(t0)])
    used = {n: 0.0 for n in W}
    while time.time() - t0 < budget:
        n = min(W, key=lambda k: used[k] / W[k])
        el = L.elite(n)
        b0 = el[0]["D"]
        r = rng.random()
        seed = int(rng.integers(1 << 31))
        s = SEC[n] * float(rng.choice([0.5, 1, 1, 2]))
        u0 = os.times().children_user
        try:

            def root():
                g = np.random.default_rng(seed)
                if g.random() < 0.5:
                    pts = [
                        [int(v) for v in p]
                        for p in np.stack([g.permutation(n) for _ in range(3)], 1) * (M // n)
                        + M // (2 * n)
                    ]
                    return "random", L.add(n, "root_random_order", pts, None, seed, {})
                t = 40 if n < 64 else 15
                tag, P = algebraic(n, seed, t)
                return "algebraic", L.add(
                    n,
                    OP1,
                    [[int(round(v * M)) for v in p] for p in P],
                    None,
                    seed,
                    dict(family=tag, tries=t, jitter=0.15),
                )

            par = el[min(int(rng.exponential(4 if n < 40 else 1.5)), len(el) - 1)]
            chain = 0.15 if n < 20 else 0.4 if n < 25 else 0.7 if n < 40 else 0.35
            if used[n] == 0:
                kind = "descent"
                e = search(L, el[0], seed, round(s * 0.6, 1), 0, 0)
            elif r < chain:
                q = rng.random()
                cut = round(CUT[n] * (1 + rng.uniform(-0.025, 0.015)), 4)
                st = STEPS[n] * float(rng.choice([1, 2, 5]))
                if q < 0.5:
                    kind, e = root()
                    kind += "+soft"
                    e = soft(L, e, seed, cut, st, 0.1, 1.5)
                else:
                    T = float(rng.choice([0.05, 0.03, 0.015]))
                    kind = f"elite+soft {T}"
                    e = soft(L, par, seed, cut, st, T)
                e = lp(L, e)
                if e["D"] < b0 * 1.02:
                    e = search(L, e, seed, round(s * 0.4, 1), 0.015, 0.001)
                    kind += "+min"
            elif n >= 40 and r > chain + (1 - chain) * 0.1:
                T = float(rng.choice([0, 0, 0, 0.001, 0.003, 0.01, 0.03]))
                kind = f"elite T0={T}"
                e = search(L, par, seed, round(s * 0.5, 1), T, min(T, 0.0005))
            elif r < chain + (1 - chain) * 0.55:
                kind, e = root()
                e = search(L, e, seed, s * (2 if n >= 20 else 1), 0.3, 0.003)
            else:
                T = float(np.exp(rng.uniform(np.log(0.03), np.log(0.25))))
                kind = f"elite T0={T:.3f}"
                e = search(L, par, seed, s, round(T, 4), 0.002)
        except RuntimeError as x:
            print("REJECTED", n, x, flush=True)
            used[n] += 5
            continue
        cpu = os.times().children_user - u0
        used[n] += cpu
        mark = "*** NEW BEST" if e["D"] < b0 - 1e-10 else ""
        from_val = (
            e["parent_snapshot"]["D_exact"]
            and float(Fr(e["parent_snapshot"]["D_exact"]))
        )
        print(
            f"{time.time() - t0:6.0f}s N={n:3d} {kind:20s} cpu={cpu:5.1f} "
            f"from={from_val:.7f} -> {e['D']:.10f} best={b0:.10f} "
            f"{e['event_id']} g{e['generation']} {mark}",
            flush=True,
        )


if __name__ == "__main__":
    main()
