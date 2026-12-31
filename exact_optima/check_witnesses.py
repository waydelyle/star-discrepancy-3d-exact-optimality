"""Check full rational grids under frozen code. Compare entire JSON outputs."""
from fractions import Fraction as Q
import os
import subprocess
import sys

EXACT_DIR = os.path.dirname(os.path.abspath(__file__))
if EXACT_DIR not in sys.path:
    sys.path.insert(0, EXACT_DIR)
VERIFIER_DIR = os.path.join(os.path.dirname(EXACT_DIR), "verifier")
if VERIFIER_DIR not in sys.path:
    sys.path.insert(0, VERIFIER_DIR)

from release_integrity import (
    atomic_write_file,
    parse_strict_json_bytes,
    python_subprocess_flags,
    read_cached_bytes,
    require,
    resolve_repo_root,
    verify_sha256sums,
)
from targets import load_controls


def main(argv=None):
    cli = list(sys.argv[1:] if argv is None else argv)
    write_mode = False
    repo_root_arg = None
    i = 0
    while i < len(cli):
        arg = cli[i]
        if arg == "--write":
            write_mode = True
            i += 1
        elif arg == "--repo-root":
            require(i + 1 < len(cli), "--repo-root requires a path")
            repo_root_arg = cli[i + 1]
            i += 2
        else:
            raise ValueError(f"Unknown argument: {arg!r}")

    repo_root = resolve_repo_root(repo_root_arg)
    bytes_cache = {}
    t_map, u_map, _ = load_controls(repo_root, bytes_cache)
    ver_rel = "verifier/verify_discrepancy.py"
    read_cached_bytes(repo_root, ver_rel, bytes_cache)
    ver_path = os.path.join(repo_root, ver_rel)

    for n in range(7, 14):
        name = "counter7" if n == 7 else f"N{n:03d}"
        w_rel = f"exact_optima/witnesses/{name}.txt"
        read_cached_bytes(repo_root, w_rel, bytes_cache)
        w_path = os.path.join(repo_root, w_rel)
        cap = Q(3, 14) if n == 7 else u_map[n] if n > 10 else t_map[n]
        flags = ["--strict"] if n == 7 or n > 10 else []
        data = subprocess.check_output(
            [
                sys.executable,
                *python_subprocess_flags(),
                ver_path,
                w_path,
                str(n),
                "3",
                str(cap),
                *flags,
            ]
        )
        result = parse_strict_json_bytes(data, label=f"verifier({name})", require_trailing_lf=True)
        exact = Q(result["exact_D"])
        require(
            result["accepted"]
            and not (n == 7 and exact != Q(2377149, 11200000))
            and not (8 <= n <= 10 and exact != t_map[n]),
            f"Witness verification failed for {name}",
        )
        if n >= 11:
            def cubic(d_val):
                t = d_val * n
                return (
                    2 * t**3
                    - 9 * t**2
                    + {11: 192, 12: 187, 13: 259}[n] * t
                    - {11: 293, 12: 294, 13: 420}[n]
                )

            require(
                cubic(exact - Q(3, 10**42)) < 0 < cubic(exact) and t_map[n] < exact < u_map[n],
                f"Cubic bracket failed for {name}",
            )
        log_rel = f"exact_optima/logs/upper{n}.json"
        if write_mode:
            atomic_write_file(os.path.join(repo_root, log_rel), data)
            bytes_cache[log_rel] = data
        log_bytes = read_cached_bytes(repo_root, log_rel, bytes_cache)
        require(log_bytes == data, f"Log mismatch for {log_rel}")
        print(name, result["grid_corners"], result["decimal_D"], exact)

    verify_sha256sums(repo_root, bytes_cache=bytes_cache)


if __name__ == "__main__":
    main()
