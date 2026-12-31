"""Short low-temperature searches from alternative members of a seed population, imported as roots.
usage: SEED_POPULATION=path/to/population.json basins.py N:count:seconds:T0 ..."""
import hashlib
import os
import sys
import time

SRC_DIR = os.path.dirname(os.path.abspath(__file__))
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)
from drive import (
    BUNDLE,
    Ledger,
    canon,
    parse_strict_json_bytes,
    read_regular_bytes,
    require,
    search,
)


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    f = os.environ.get("SEED_POPULATION", os.path.join(BUNDLE, "population.json"))
    raw = read_regular_bytes(f)
    sha = hashlib.sha256(raw).hexdigest()
    R = parse_strict_json_bytes(raw, label=f, require_trailing_lf=False)["populations"]
    t0 = time.time()
    for a in args:
        n_s, k_s, sec_s, t0_s = a.split(":")
        n = int(n_s)
        k_lim = int(k_s)
        sec = float(sec_s)
        T0 = float(t0_s)
        L = Ledger()
        have = {e["order_key"] for e in L.ev if e["N"] == n}
        done = 0
        members = R[str(n)]["members"]
        items = (
            sorted(members.items(), key=lambda kv: kv[1]["D"])
            if isinstance(members, dict)
            else [(m["event_id"], m) for m in sorted(members, key=lambda x: x["D"])]
        )
        for q, m in items:
            if done == k_lim:
                break
            pts = m["points"]
            ok = hashlib.sha256(repr(canon(pts)).encode("utf-8")).hexdigest()[:16]
            if ok in have:
                continue
            have.add(ok)
            done += 1
            p = L.add(
                n,
                "root_imported_witness",
                pts,
                None,
                None,
                {},
                origin=dict(
                    file=os.path.basename(f),
                    member=q,
                    sha256=sha,
                    note="earlier ancestry is not carried over",
                ),
                m=m["denominator"],
            )
            require(
                p["D_exact"] == m["D_exact"],
                f"Imported witness discrepancy mismatch for N={n}, member={q}",
            )
            b0 = min(e["D"] for e in L.ev if e["N"] == n)
            try:
                e = search(L, p, 1000 + done, sec, T0, min(T0, 0.0005))
            except RuntimeError as x:
                print("REJECTED", n, q, x, flush=True)
                continue
            tag = "*** NEW BEST" if e["D"] < b0 - 1e-10 else ""
            print(
                f"{time.time() - t0:6.0f}s N={n:3d} basin {q} {p['D']:.10f} -> "
                f"{e['D']:.10f} best={b0:.10f} {e['event_id']} {tag}",
                flush=True,
            )


if __name__ == "__main__":
    main()
