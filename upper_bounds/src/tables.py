"""Print the report tables from witnesses/verification_log.json, the certificates and the population."""
from fractions import Fraction as Fr
import os
import sys

SRC_DIR = os.path.dirname(os.path.abspath(__file__))
VERIFIER_DIR = os.path.join(os.path.dirname(os.path.dirname(SRC_DIR)), "verifier")
if VERIFIER_DIR not in sys.path:
    sys.path.insert(0, VERIFIER_DIR)
from release_integrity import (
    load_cached_json,
    require,
    resolve_repo_root,
    verify_sha256sums,
)


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    repo_root_arg = None
    i = 0
    while i < len(args):
        arg = args[i]
        if arg == "--repo-root":
            require(i + 1 < len(args), "--repo-root requires a path")
            repo_root_arg = args[i + 1]
            i += 2
        else:
            raise ValueError(f"Unknown argument: {arg!r}")

    repo_root = resolve_repo_root(repo_root_arg)
    bytes_cache = {}
    L = load_cached_json(
        repo_root, "upper_bounds/witnesses/verification_log.json", bytes_cache
    )["results"]
    C = load_cached_json(
        repo_root, "upper_bounds/witnesses/fixed_order_certificates.json", bytes_cache
    )
    P = load_cached_json(repo_root, "upper_bounds/population.json", bytes_cache)

    print("| N | verified D (rounded) | published 3D baseline | reduction |")
    print("|---:|---:|:---|---:|")
    for k, r in L.items():
        n = int(k)
        D = Fr(r["verifier_output"]["exact_D"])
        if r["baseline"] is None:
            print(f"| {n} | {float(D):.12f} | none located | n/a |")
        elif n == 8:
            print(f"| {n} | {float(D):.12f} | {r['baseline']} ({r['baseline_source']}) | control |")
        else:
            print(
                f"| {n} | {float(D):.12f} | {r['baseline']} ({r['baseline_source']}) "
                f"| {r['reduction_percent']:.2f}% |"
            )

    print("\n| N | exact verified discrepancy | witness |")
    print("|---:|:---|:---|")
    for k, r in L.items():
        print(f"| {k} | `{r['verifier_output']['exact_D']}` | `{r['file']}` |")

    print("\n| N | defining equation at the fixed-order optimum | certified lower value | witness minus lower |")
    print("|---:|:---|---:|---:|")
    for k, c in C.items():
        e = " ".join(w[:-2] if w.endswith("^1") else w for w in c["equation"].split())
        lo = c["rational_root"] or c["lower_decimal"]
        g = L[k]["gap_to_fixed_order_lower"]
        print(f"| {k} | `{e}` | {lo} | {'0 (exact)' if float(g) == 0 else g} |")

    print("\n| N | operator | events | best D |")
    print("|---:|:---|---:|---:|")
    for k, s in P["ledger_statistics"].items():
        for o, v in s.items():
            print(f"| {k} | {o} | {v['events']} | {v['best']:.10f} |")

    print(
        "\nretained",
        {k: len(v["members"]) for k, v in P["populations"].items()},
        "ledger",
        P["ledger_events"],
    )
    verify_sha256sums(repo_root, bytes_cache=bytes_cache)


if __name__ == "__main__":
    main()
