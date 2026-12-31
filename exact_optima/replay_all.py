"""Run separate CLI readers serially. Compare every counter and decoded digest."""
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
    python_subprocess_flags,
    read_cached_bytes,
    require,
    resolve_repo_root,
)
from targets import args, load_controls


def main(argv=None):
    cli = list(sys.argv[1:] if argv is None else argv)
    stored_only = False
    repo_root_arg = None
    i = 0
    while i < len(cli):
        arg = cli[i]
        if arg == "--stored":
            stored_only = True
            i += 1
        elif arg == "--repo-root":
            require(i + 1 < len(cli), "--repo-root requires a path")
            repo_root_arg = cli[i + 1]
            i += 2
        else:
            raise ValueError(f"Unknown argument: {arg!r}")

    repo_root = resolve_repo_root(repo_root_arg)
    exact_root = os.path.join(repo_root, "exact_optima")
    bytes_cache = {}
    t_map, u_map, _ = load_controls(repo_root, bytes_cache)
    verify_cert_py = os.path.join(exact_root, "verify_cert.py")

    for n in range(1, 14):
        for mode in (["sym", "plain"] if 8 <= n <= 12 else ["sym"]):
            name = f"N{n}_{mode}"
            proof_path = os.path.join(exact_root, "proofs", name + ".bin.gz")
            streamed = name in ("N12_plain", "N13_sym")
            expected = read_cached_bytes(repo_root, f"exact_optima/logs/{name}.txt", bytes_cache)
            require(
                expected.startswith(b"ACCEPT ") and expected.count(b"\n") == 1,
                f"Malformed expected log for {name}",
            )
            if streamed:
                if stored_only:
                    print("Stored-only run excludes", name, flush=True)
                    continue
                programs = [[os.path.join(exact_root, "stream")]]
            else:
                programs = [[os.path.join(exact_root, "verify_cert")]]
                if n <= 10:
                    programs.append([sys.executable, *python_subprocess_flags(), verify_cert_py])
            for cmd in programs:
                data = subprocess.check_output(
                    cmd
                    + args(
                        n,
                        mode,
                        "-" if streamed else proof_path,
                        targets_map=t_map,
                        upper_map=u_map,
                    )
                )
                require(data == expected, f"Replay mismatch for {name} with {cmd}")
                print(os.path.basename(cmd[-1]), name, data.decode("utf-8").strip(), flush=True)


if __name__ == "__main__":
    main()
