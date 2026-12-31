"""Standard-library replay of a raw or gzip-compressed SD3P certificate."""
from collections import Counter
from fractions import Fraction as Q
from functools import cache
from itertools import permutations
from math import factorial
import hashlib
import os
import struct
import sys
import zlib

EXACT_DIR = os.path.dirname(os.path.abspath(__file__))
VERIFIER_DIR = os.path.join(os.path.dirname(EXACT_DIR), "verifier")
if VERIFIER_DIR not in sys.path:
    sys.path.insert(0, VERIFIER_DIR)

from release_integrity import read_regular_bytes, require

HEADER = struct.Struct("<4sBBQQBB")


def replay(data, n, T, strict, sym, hi=None, equation=None):
    require(
        type(n) is int
        and 1 <= n <= 14
        and 0 < T < 1
        and T.denominator <= 10**16
        and strict in (0, 1)
        and sym in (0, 1),
        "parameters",
    )
    require(len(data) >= HEADER.size, "truncated header")
    require(
        HEADER.unpack_from(data) == (b"SD3P", 1, n, T.numerator, T.denominator, strict, sym),
        "header mismatch",
    )

    def compare(powers, t):
        p, q = t.numerator, t.denominator
        left = right = 1
        for (h, s), w in powers.items():
            base = h * q + (p * n if s else -p * n)
            require(base > 0, "nonpositive factor")
            if s:
                right *= base**w
                left *= (q * n) ** w
            else:
                left *= base**w
                right *= (q * n) ** w
        return (left > right) - (left < right)

    if hi is not None:
        require(strict and T < hi < 1 and hi.denominator <= 10**16, "interval")
        root = Counter()
        for term in equation.split(","):
            require(term and term[0] in "CO" and 0 <= int(term[1:]) <= n, "factor")
            root[int(term[1:]), int(term[0] == "O")] += 1
        require(compare(root, T) > 0 > compare(root, hi), "root isolation")

    @cache
    def volume(depth, used):
        if depth == 3 * n:
            require(used == n, "terminal")
            return 1
        old = used - depth // 3
        return (old * volume(depth + 1, used) if old else 0) + (
            volume(depth + 1, used + 1) if used < n else 0
        )

    pos = HEADER.size
    rows = [[0], [0], [0]]
    seq = []
    nodes = duals = cuts = coverage = equal = crossings = maxweight = 0
    scale = T.denominator * n

    def walk(used):
        nonlocal pos, nodes, duals, cuts, coverage, equal, crossings, maxweight
        depth = len(seq)
        nodes += 1
        require(pos < len(data), "unexpected eof")
        k = data[pos]
        pos += 1
        if k == 254:
            require(depth < 3 * n, "terminal branch")
            row = rows[depth % 3]
            for j in range(min(used + 1, n)):
                if row[-1] >> j & 1:
                    continue
                row.append(row[-1] | (1 << j))
                seq.append(j)
                walk(max(used, j + 1))
                seq.pop()
                row.pop()
            return
        coverage += volume(depth, used)
        if k == 255:
            require(sym and depth % 3 == 0, "forbidden symmetry")
            for pi in permutations(range(3)):
                names = {}
                alt = [
                    names.setdefault(seq[j + d], len(names))
                    for j in range(0, depth, 3)
                    for d in pi
                ]
                if alt < seq:
                    cuts += 1
                    return
            raise ValueError("invalid symmetry")
        require(1 <= k <= 3 * n + 1, "term count")
        duals += 1
        x, y, z = rows
        a1, a2, a3 = [0] * (n + 2), [0] * (n + 2), [0] * (n + 2)
        left = right = 1
        if hi is not None:
            powers = Counter()
        require(pos + 3 * k <= len(data), "truncated dual terms")
        for _ in range(k):
            ab, sc, w = data[pos], data[pos + 1], data[pos + 2]
            pos += 3
            a, b, s, c = ab >> 4, ab & 15, sc >> 4, sc & 15
            if not (1 <= a <= n + 1 and 1 <= b <= n + 1 and 1 <= c <= n + 1 and s <= 1 and w):
                raise ValueError("rank, sense or weight")
            if w > maxweight:
                maxweight = w
            u = -w if s else w
            a1[a] += u
            a2[b] += u
            a3[c] += u
            h = n - (
                x[max(0, n + s - a)] | y[max(0, n + s - b)] | z[max(0, n + s - c)]
            ).bit_count()
            if hi is not None:
                powers[h, s] += w
            elif s:
                right *= (h * T.denominator + n * T.numerator) ** w
                left *= scale**w
            else:
                f = h * T.denominator - n * T.numerator
                require(f > 0, "nonpositive base")
                left *= f**w
                right *= scale**w
        for axis in (a1, a2, a3):
            run = 0
            for val in axis[1:-1]:
                run += val
                if run < 0:
                    raise ValueError("negative prefix")
        if hi is None:
            require(left > right or (not strict and left == right), "false product")
            equal += left == right
        elif compare(powers, hi) <= 0:
            require(powers == root, "unjustified crossing")
            crossings += 1

    walk(0)
    require(pos == len(data), "trailing bytes")
    require(coverage == factorial(n) ** 2, "coverage")
    require(hi is None or crossings, "missing crossing")
    return (
        f"ACCEPT N={n} T={T} strict={strict} sym={sym} nodes={nodes} dual={duals} cuts={cuts} "
        f"equal={equal} crossings={crossings} covered={coverage} maxweight={maxweight} "
        f"bytes={len(data)} sha256={hashlib.sha256(data).hexdigest()}"
    )


def main(v):
    require(len(v) in (5, 7), "N T strict sym file [hi factors]")
    n, t, strict, sym, path = v[:5]
    data = sys.stdin.buffer.read() if path == "-" else read_regular_bytes(path)
    if data.startswith(b"\x1f\x8b"):
        z = zlib.decompressobj(31)
        data = z.decompress(data) + z.flush()
        require(z.eof and not z.unused_data, "gzip framing")
    print(
        replay(
            data,
            int(n),
            Q(t),
            int(strict),
            int(sym),
            Q(v[5]) if len(v) > 5 else None,
            v[6] if len(v) > 5 else None,
        )
    )


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except Exception as e:
        sys.exit("REJECT " + str(e))
