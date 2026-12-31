"""Replay type certificates using partial orders and literal expansion of all words."""
from collections import Counter
from fractions import Fraction as Q
from itertools import permutations, product
import copy
import os
import sys

EXACT_DIR = os.path.dirname(os.path.abspath(__file__))
VERIFIER_DIR = os.path.join(os.path.dirname(EXACT_DIR), "verifier")
if VERIFIER_DIR not in sys.path:
    sys.path.insert(0, VERIFIER_DIR)

from release_integrity import (
    load_cached_json,
    require,
    require_int,
    resolve_repo_root,
    verify_sha256sums,
)

ALPHABET = ("xyz", "xy", "xz", "yz")


def check(value, msg="Invalid peeling certificate"):
    require(bool(value), msg)


def closure(word, c):
    # Build constraints on points, then transitive closure. Point 0 is the
    # sentinel. A non-record is smaller than the previous record on that axis.
    n = len(word)
    below = {p: set() for p in range(n + 1)}
    below[0].update(range(1, n + 1))
    records = [p for p, s in enumerate(word, 1) if c in s]
    for p in range(2, n + 1):
        if p in records:
            below[p].update(range(1, p))
        else:
            below[max(r for r in records if r < p)].add(p)
    for mid in below:
        for j in below:
            if mid in below[j]:
                below[j] |= below[mid]
    check(all(p not in a for p, a in below.items()), "Cycle in partial order")
    return below, records


def verify_peel_doc(N, doc):
    require_int(N, "N", min_value=8, max_value=9)
    require(isinstance(doc, dict), "Peel document must be object")
    require_int(doc["N"], "doc.N")
    require_int(doc["open_leaves"], "doc.open_leaves")
    require_int(doc["certified_leaves"], "doc.certified_leaves")
    require_int(doc["nodes"], "doc.nodes")
    check(doc["N"] == N and doc["t"] == "3/2" and doc["open_leaves"] == 0, "Header mismatch")
    leaves = doc["leaves"]
    require(isinstance(leaves, list), "leaves must be list")
    check(len(leaves) == doc["certified_leaves"] == (66 if N == 8 else 18), "Leaf count mismatch")
    expanded = set()
    nodes = set()
    terms = equal = 0
    for leaf in leaves:
        word = tuple(leaf["types"])
        I = len(word)
        check(I > 0 and word[0] == "xyz" and set(word) <= set(ALPHABET) and I <= N, "Invalid type word")
        nodes.update(word[:i] for i in range(1, I + 1))
        for perm in permutations("xyz"):
            mp = dict(zip("xyz", perm))
            expanded.add(tuple("".join(sorted(mp[c] for c in s)) for s in word))
        axes = [closure(word, c) for c in "xyz"]
        L = R = Q(1)
        check(bool(leaf["terms"]), "Empty leaf terms")
        for kind, box, h, w in leaf["terms"]:
            check(kind in ("closed", "open") and len(box) == 3 and type(w) is int and w > 0, "Invalid term")
            check(type(h) is int and all(type(j) is int for j in box), "Non-integer box or count")
            check(all(j == 0 or j in a[1] for j, a in zip(box, axes)), "Box index not a record")
            if kind == "closed":
                forced = set(range(1, I + 1))
                for j, (lt, rec) in zip(box, axes):
                    forced &= lt[j] | {j}
                check(2 <= h <= len(forced), "Invalid closed count")
                L *= Q(2 * h - 3, 2 * N) ** w
            else:
                allowed = set(range(1, I + 1))
                for j, (lt, rec) in zip(box, axes):
                    allowed &= {p for p in allowed if p != j and j not in lt[p]}
                check(len(allowed) + (N - I if box.count(0) > 1 else 0) <= h <= N, "Invalid open count")
                R *= Q(2 * h + 3, 2 * N) ** w
            terms += 1
        check(L > R, "Peel dual inequality failed")
        equal += L == R
        for axis, (_, records) in enumerate(axes):
            for top in records:
                check(
                    sum((1 if k == "closed" else -1) * w for k, b, h, w in leaf["terms"] if 0 < b[axis] <= top) >= 0,
                    "Peel prefix sum negative",
                )
    check(len(nodes) == doc["nodes"], "Node count mismatch")
    seen = Counter()
    for suffix in product(ALPHABET, repeat=N - 1):
        word = ("xyz",) + suffix
        matches = [word[:k] for k in range(1, N + 1) if word[:k] in expanded]
        check(len(matches) == 1, "Peel prefix partition coverage failed")
        seen[matches[0]] += 1
    check(set(seen) == expanded, "Unused expanded peel prefix")
    return {
        "N": N,
        "nodes": len(nodes),
        "leaves": len(leaves),
        "expanded": len(expanded),
        "full_words": sum(seen.values()),
        "terms": terms,
        "equalities": equal,
        "depths": dict(Counter(len(l["types"]) for l in leaves)),
    }


def run_selftest(repo_root, bytes_cache):
    doc8 = copy.deepcopy(load_cached_json(repo_root, "exact_optima/proofs/peel_8.json", bytes_cache))
    verify_peel_doc(8, doc8)

    def _expect_fail(name, mut):
        d = copy.deepcopy(doc8)
        mut(d)
        try:
            verify_peel_doc(8, d)
        except ValueError:
            print(f"selftest control {name}: rejected")
            return
        raise ValueError(f"selftest control {name}: MISSED")

    _expect_fail("dropped-leaf", lambda d: d["leaves"].pop())
    _expect_fail("bool-weight", lambda d: d["leaves"][0]["terms"][0].__setitem__(3, True))
    _expect_fail("wrong-t", lambda d: d.update(t="7/4"))
    _expect_fail("open-leaves-nonzero", lambda d: d.update(open_leaves=1))
    print("verify_peel selftest: PASS")


def main(argv=None):
    cli = list(sys.argv[1:] if argv is None else argv)
    selftest = False
    repo_root_arg = None
    i = 0
    while i < len(cli):
        arg = cli[i]
        if arg == "--selftest":
            selftest = True
            i += 1
        elif arg == "--repo-root":
            require(i + 1 < len(cli), "--repo-root requires a path")
            repo_root_arg = cli[i + 1]
            i += 2
        else:
            raise ValueError(f"Unknown argument: {arg!r}")

    repo_root = resolve_repo_root(repo_root_arg)
    bytes_cache = {}

    for i_val in range(3, 7):
        lhs = 10 * (i_val - Q(3, 2)) ** 2
        rhs = (i_val - Q(1, 2)) ** 2 * (i_val + Q(1, 2))
        check(lhs >= rhs, f"Base inequality failed for i={i_val}")
        print(i_val, lhs, rhs)
    limit = Q(2, 3) * Q(91, 18) ** 3
    print("N squared below", limit, float(limit))
    check(81 < limit == Q(753571, 8748) < 100, "Peel asymptotic bound failed")

    if selftest:
        run_selftest(repo_root, bytes_cache)
    else:
        for N in (8, 9):
            doc = load_cached_json(repo_root, f"exact_optima/proofs/peel_{N}.json", bytes_cache)
            res = verify_peel_doc(N, doc)
            print(
                "PASS",
                res["N"],
                "nodes",
                res["nodes"],
                "leaves",
                res["leaves"],
                "expanded prefixes",
                res["expanded"],
                "full words",
                res["full_words"],
                "terms",
                res["terms"],
                "equalities",
                res["equalities"],
                "depths",
                res["depths"],
            )

    verify_sha256sums(repo_root, bytes_cache=bytes_cache)


if __name__ == "__main__":
    main()
