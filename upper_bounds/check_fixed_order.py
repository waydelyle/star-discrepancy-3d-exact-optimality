"""Standard-library check of witnesses/fixed_order_certificates.json against the witness files.
For the stated rank order every point set has D >= certified_lower. The witness must realise that order.
usage: check_fixed_order.py [--controls] [--selftest] [--repo-root PATH]"""
import copy
import os
import sys
from fractions import Fraction as Fr

H = os.path.dirname(os.path.abspath(__file__))
V = os.path.join(H, "../verifier")
if V not in sys.path:
    sys.path.insert(0, V)
from release_integrity import (
    load_cached_json,
    load_points_from_bytes,
    read_cached_bytes,
    require,
    require_int,
    resolve_repo_root,
    verify_sha256sums,
)


def check(n, c):
    """Raise ValueError unless every point set with this rank order has D >= certified_lower."""
    require_int(n, "N", min_value=1)
    require(isinstance(c, dict), "certificate must be object")
    o = c["order"]
    low = Fr(c["certified_lower"])
    require(low > 0, "bound")
    require(
        isinstance(o, list)
        and len(o) == 3
        and all(
            isinstance(a, list)
            and all(type(v) is int for v in a)
            and sorted(a) == list(range(n))
            for a in o
        ),
        "order",
    )
    pre = [[0] * n for _ in range(3)]
    P = Q = Fr(1)
    closed = 0
    terms = c["terms"]
    require(isinstance(terms, list) and len(terms) > 0, "empty")
    for t in terms:
        require(isinstance(t, dict), "term")
        kind = t["kind"]
        require(kind in ("closed", "open"), "kind")
        s = 1 if kind == "closed" else -1
        w = t["weight"]
        r = t["counts_prefix"]
        require(type(w) is int and w > 0, "weight")
        require(isinstance(r, list) and len(r) == 3, "rank")
        for d in range(3):
            require(type(r[d]) is int, "rank")
            q = r[d] - 1 if s == 1 else r[d]
            require(type(q) is int and 0 <= q < n + (s == -1), "rank")
            if q < n:
                pre[d][q] += s * w
        h = len(set(o[0][: r[0]]) & set(o[1][: r[1]]) & set(o[2][: r[2]]))
        require(type(t["count"]) is int and h == t["count"], "count")
        v = Fr(h, n) - s * low
        require(v > 0, "factor")
        if s == 1:
            P *= v**w
            closed += 1
        else:
            Q *= v**w
    require(closed > 0, "no closed term")
    for a in pre:
        acc = 0
        for x in a:
            acc += x
            require(acc >= 0, "prefix sum")
    require(P >= Q, "product")
    return low


def run_controls(certs):
    base16 = copy.deepcopy(certs["16"])
    check(16, base16)

    def mutated(fn):
        c = copy.deepcopy(base16)
        fn(c)
        return c

    tests = {
        "empty": lambda c: c.update(terms=[]),
        "raised bound": lambda c: c.update(
            certified_lower=str(Fr(c["certified_lower"]) + Fr(1, 10**20))
        ),
        "zero weight": lambda c: c["terms"][0].update(weight=0),
        "negative weight": lambda c: c["terms"][0].update(weight=-1),
        "dropped term": lambda c: c["terms"].pop(),
        "wrong count": lambda c: c["terms"][0].update(count=c["terms"][0]["count"] + 1),
        "kind flipped": lambda c: c["terms"][0].update(
            kind="open" if c["terms"][0]["kind"] == "closed" else "closed"
        ),
        "repeated label": lambda c: c["order"][0].__setitem__(7, c["order"][0][8]),
        "reversed axis": lambda c: c["order"][0].reverse(),
        "only open terms": lambda c: c.update(
            terms=[t for t in c["terms"] if t["kind"] == "open"]
        ),
    }
    miss = 0
    for name, fn in tests.items():
        try:
            check(16, mutated(fn))
            miss += 1
            print("control", name, "MISSED")
        except ValueError as e:
            print("control", name, "rejected:", e)
    require(miss == 0, f"{miss} fixed-order negative controls missed")


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    controls = False
    repo_root_arg = None
    i = 0
    while i < len(args):
        arg = args[i]
        if arg in ("--controls", "--selftest"):
            controls = True
            i += 1
        elif arg == "--repo-root":
            require(i + 1 < len(args), "--repo-root requires a path")
            repo_root_arg = args[i + 1]
            i += 2
        else:
            raise ValueError(f"Unknown argument: {arg!r}")

    repo_root = resolve_repo_root(repo_root_arg)
    bytes_cache = {}
    certs = load_cached_json(
        repo_root, "upper_bounds/witnesses/fixed_order_certificates.json", bytes_cache
    )
    log_doc = load_cached_json(
        repo_root, "upper_bounds/witnesses/verification_log.json", bytes_cache
    )
    results = log_doc["results"]

    if controls:
        run_controls(certs)
    else:
        bad = 0
        for k, c in certs.items():
            n = int(k)
            o = c["order"]
            rel_w = "upper_bounds/" + results[k]["file"]
            raw_w = read_cached_bytes(repo_root, rel_w, bytes_cache)
            _, _, _, pts = load_points_from_bytes(raw_w, label=rel_w)
            try:
                low = check(n, c)
                require(
                    len(pts) == n
                    and all(
                        pts[a[i]][d] <= pts[a[i + 1]][d]
                        for d, a in enumerate(o)
                        for i in range(n - 1)
                    ),
                    "witness order",
                )
                D = Fr(results[k]["verifier_output"]["exact_D"])
                require(D >= low, "witness below bound")
                require(D - low < Fr(1, 10**12), "gap")
                print(
                    f"N={n:3d} lower {float(low):.15f} witness {float(D):.15f} "
                    f"gap {float(D - low):.2e} {'EXACT' if D == low else ''} terms {len(c['terms'])}"
                )
            except (ValueError, KeyError, IndexError) as e:
                bad += 1
                print("N", n, "REJECTED", e)
        ok = (bad == 0) and (len(certs) == 14)
        print("PASS" if ok else "FAIL")
        require(ok, f"Fixed-order verification failed: bad={bad}, count={len(certs)}")

    verify_sha256sums(repo_root, bytes_cache=bytes_cache)


if __name__ == "__main__":
    try:
        main()
    except ValueError as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        sys.exit(1)
