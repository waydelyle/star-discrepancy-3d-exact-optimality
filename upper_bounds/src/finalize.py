"""Final stage: exact fixed-order certificates, interior polish, frozen verification, retained population.
usage: finalize.py [keep]"""
import collections
import hashlib
import os
import subprocess
import sys

SRC_DIR = os.path.dirname(os.path.abspath(__file__))
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)
from drive import (
    FROZEN_VERIFIER_SHA256,
    Fr,
    HERE,
    Ledger,
    M,
    OP1,
    OP2,
    OP3,
    ROOT,
    atomic_write_file,
    dump_strict_json,
    exact_star_discrepancy,
    lp,
    parse_strict_json_bytes,
    python_subprocess_flags,
    read_regular_bytes,
    require,
)
from fixed_order import certify, interior

NS = [8, 9, 10, 11, 12, 13, 16, 20, 25, 32, 40, 50, 64, 100]
BASE = {
    8: ("0.1875", "Clement et al. (CDKP, arXiv:2311.17463, Table 5)"),
    9: ("0.1758", "OpenEvolve repository README (commit 2d584ac)"),
    10: ("0.1637", "OpenEvolve repository README (commit 2d584ac)"),
    11: ("0.1529", "OpenEvolve repository README (commit 2d584ac)"),
    12: ("0.1440", "OpenEvolve repository README (commit 2d584ac)"),
    13: ("0.1335", "OpenEvolve repository README (commit 2d584ac)"),
    16: ("0.1207", "OpenEvolve repository README (commit 2d584ac)"),
    20: ("0.1202", "Kronecker 2026 Table 1 / CDP 2022 Table 11 (arXiv:2604.00786; arXiv:2101.07881)"),
    25: ("0.08335", "PNAS 2025 Table 2 (doi:10.1073/pnas.2424464122)"),
    32: ("0.07085", "PNAS 2025 Table 2 (doi:10.1073/pnas.2424464122)"),
    40: ("0.05988", "PNAS 2025 Table 2 (doi:10.1073/pnas.2424464122)"),
    50: ("0.04979", "PNAS 2025 Table 2 (doi:10.1073/pnas.2424464122)"),
    64: (None, "No published 3D benchmark table value located"),
    100: ("0.03740", "Table 4 of arXiv:2511.10496 / Kronecker 2026 Table 1"),
}


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    keep = int(args[0]) if len(args) > 0 else 12
    VER = os.path.join(ROOT, "verifier/verify_discrepancy.py")
    vsha = hashlib.sha256(read_regular_bytes(VER)).hexdigest()
    require(vsha == FROZEN_VERIFIER_SHA256, f"Frozen verifier SHA-256 mismatch: {vsha}")
    L = Ledger()
    certs = {}
    log = {}
    win = {}
    for n in NS:
        top = L.elite(n)
        e = (
            top[0]
            if n != 9
            else next(
                (q for q in L.ev if (q["origin"] or {}).get("file") == "earlier_seed/9.txt"),
                top[0],
            )
        )
        c, X, Df = certify(n, e["order"])
        certs[n] = c
        low = Fr(c["certified_lower"])
        exact = [
            q
            for q in L.ev
            if q["N"] == n and Fr(q["D_exact"]) == low and q["order_key"] == e["order_key"]
        ]
        if exact:
            w = exact[0]
        else:
            done = [
                q
                for q in L.ev
                if q["N"] == n
                and q["operator"] == OP3
                and q["order_key"] == e["order_key"]
                and q["settings"].get("mode", "").startswith("interior")
            ]
            if done:
                w = done[-1]
            else:
                r = interior(n, e["order"], X, Df)
                if r:
                    w = L.add(
                        n,
                        OP3,
                        r[0],
                        e,
                        None,
                        dict(
                            mode="interior point of the optimal face, projected on the forced rows, grid 10^13",
                            **r[1],
                        ),
                        order=c["order"],
                    )
                else:
                    w = lp(L, e)
            w = min(
                [w, e],
                key=lambda q: (Fr(q["D_exact"]) > low + Fr(1, 10**12), q is not w),
            )
        win[n] = w["event_id"]
        wdir = os.path.join(HERE, "witnesses")
        for_old = [f for f in os.listdir(wdir) if f.startswith(f"N{n:03d}.")]
        for f in for_old:
            os.remove(os.path.join(wdir, f))
        if w["denominator"] == M:
            p = f"witnesses/N{n:03d}.txt"
            payload = (
                f"{M}\n" + "".join(" ".join(map(str, q)) + "\n" for q in w["points"])
            ).encode("utf-8")
            atomic_write_file(os.path.join(HERE, p), payload)
        else:
            p = f"witnesses/N{n:03d}.json"
            payload = dump_strict_json(
                dict(
                    d=3,
                    N=n,
                    points=[
                        [str(Fr(v, w["denominator"])) for v in q] for q in w["points"]
                    ],
                ),
                indent=1,
            ).encode("utf-8")
            atomic_write_file(os.path.join(HERE, p), payload)
        cmd = [
            "nice",
            "-n",
            "15",
            sys.executable,
            *python_subprocess_flags(),
            VER,
            os.path.join(HERE, p),
            str(n),
            "3",
        ]
        if BASE[n][0] is not None:
            cmd.append(BASE[n][0])
            if n > 8:
                cmd.append("--strict")
        q = subprocess.run(cmd, capture_output=True)
        require(q.returncode == 0, f"Verifier failed for N={n}: {q.stderr.decode('utf-8', 'replace')}")
        r = parse_strict_json_bytes(q.stdout, label=f"verifier(N={n})", require_trailing_lf=True)
        require(r["exact_D"] == w["D_exact"], f"Exact discrepancy mismatch for N={n}")
        gap = Fr(r["exact_D"]) - low
        require(gap >= 0, f"Negative gap to fixed-order lower bound for N={n}: {gap}")
        red = float(100 * (1 - Fr(r["exact_D"]) / Fr(BASE[n][0]))) if BASE[n][0] is not None else None
        log[n] = dict(
            file=p,
            event_id=w["event_id"],
            file_sha256=hashlib.sha256(read_regular_bytes(os.path.join(HERE, p))).hexdigest(),
            exit_code=q.returncode,
            baseline=BASE[n][0],
            baseline_source=BASE[n][1],
            reduction_percent=red,
            fixed_order_lower=c["certified_lower"],
            gap_to_fixed_order_lower=f"{float(gap):.3e}",
            verifier_output=r,
        )
        print(
            n,
            w["event_id"],
            w["operator"],
            f"{float(Fr(r['exact_D'])):.13f}",
            "gap",
            log[n]["gap_to_fixed_order_lower"],
            c["equation"],
            c["rational_root"],
            c["attainment"],
            flush=True,
        )

    atomic_write_file(
        os.path.join(HERE, "witnesses/verification_log.json"),
        (
            dump_strict_json(
                dict(
                    verifier="verifier/verify_discrepancy.py",
                    verifier_sha256=vsha,
                    command="verify_discrepancy.py <file> N 3 [<baseline> --strict] (N = 8 non-strict; N = 64 no baseline cap)",
                    results=log,
                ),
                indent=1,
            )
            + "\n"
        ).encode("utf-8"),
    )
    atomic_write_file(
        os.path.join(HERE, "witnesses/fixed_order_certificates.json"),
        dump_strict_json(certs, indent=None, separators=(",", ":")).encode("utf-8"),
    )

    stat_map = collections.OrderedDict()
    pop = {}
    for n in NS:
        ids = {e["event_id"] for e in L.elite(n)[:keep]} | {win[n]}
        todo = list(ids)
        while todo:
            q_id = L.by[todo.pop()]["parent_event_id"]
            if q_id and q_id not in ids:
                ids.add(q_id)
                todo.append(q_id)
        mem = sorted((L.by[i] for i in ids), key=lambda e: int(e["event_id"][4:]))
        for e in mem:
            d_val = exact_star_discrepancy([tuple(q) for q in e["points"]], e["denominator"])["exact_D"]
            require(
                d_val == e["D_exact"],
                f"Retained member discrepancy mismatch: {e['event_id']} {d_val} != {e['D_exact']}",
            )
        pop[n] = dict(N=n, winner=win[n], members=mem)
        s = {}
        for e in L.ev:
            if e["N"] != n:
                continue
            k = e["operator"] + (":" + e["settings"]["engine"] if e["operator"] == OP2 else "")
            t = s.setdefault(k, dict(events=0, best=9.0))
            t["events"] += 1
            t["best"] = min(t["best"], e["D"])
        stat_map[n] = s

    atomic_write_file(
        os.path.join(HERE, "population.json"),
        dump_strict_json(
            dict(
                schema_version=3,
                d=3,
                operators={
                    OP1: "random member of a Korobov, Kronecker, Halton or Sobol family with random shift and jitter, best of several by discrepancy",
                    OP2: "search over rank orders by swaps, insertions, 3-cycles, dual-axis swaps and critical-box moves; settings.engine names the program",
                    OP3: "fixed-order log-linear minimax solve, or interior point of its optimal face",
                },
                root_kinds={
                    "root_imported_witness": "archived set, provenance in origin, earlier ancestry not carried over",
                    "root_random_order": "uniform random rank orders at centred ranks",
                },
                rules="event ids are immutable; every parent is retained; generation is 0 for roots and parent plus 1 otherwise; parent_snapshot was stored when the child was created",
                verifier_sha256=vsha,
                ledger_events=len(L.ev),
                ledger_statistics=stat_map,
                populations=pop,
            ),
            separators=(",", ":"),
        ).encode("utf-8"),
    )
    print("events", len(L.ev), "retained", sum(len(p["members"]) for p in pop.values()))


if __name__ == "__main__":
    main()
