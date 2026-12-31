"""Run each mutant through production CLI verifier paths including optimized Python."""
import gzip
import os
import struct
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
    verify_sha256sums,
)
from targets import args, load_controls


def main(argv=None):
    cli = list(sys.argv[1:] if argv is None else argv)
    repo_root_arg = None
    require_cpp = False
    i = 0
    while i < len(cli):
        arg = cli[i]
        if arg == "--repo-root":
            require(i + 1 < len(cli), "--repo-root requires a path")
            repo_root_arg = cli[i + 1]
            i += 2
        elif arg == "--require-cpp":
            require_cpp = True
            i += 1
        elif arg == "--selftest":
            i += 1
        else:
            raise ValueError(f"Unknown argument: {arg!r}")

    repo_root = resolve_repo_root(repo_root_arg)
    bytes_cache = {}
    t_map, u_map, _ = load_controls(repo_root, bytes_cache)

    exact_root = os.path.join(repo_root, "exact_optima")
    verify_cert_py = os.path.join(exact_root, "verify_cert.py")
    read_cached_bytes(repo_root, "exact_optima/verify_cert.py", bytes_cache)
    cmds = [[sys.executable, *python_subprocess_flags(), verify_cert_py]]

    cpp_bin = os.path.join(exact_root, "verify_cert")
    if os.path.isfile(cpp_bin):
        cmds.insert(0, [cpp_bin])
    elif require_cpp:
        raise ValueError(f"Missing compiled C++ verifier binary: {cpp_bin}")

    def check(name, data, parameters, accept=False):
        for cmd in cmds:
            r = subprocess.run(cmd + parameters, input=data, capture_output=True)
            ok = (
                (r.returncode == 0 and r.stdout.startswith(b"ACCEPT "))
                if accept
                else (
                    r.returncode > 0
                    and r.stderr.startswith(b"REJECT ")
                    and b"ACCEPT" not in r.stdout
                )
            )
            require(ok, f"Control {name!r} failed for {cmd}: rc={r.returncode}, out={r.stdout!r}, err={r.stderr!r}")
        print("accepted" if accept else "rejected", name)

    valid_gz = read_cached_bytes(repo_root, "exact_optima/proofs/N8_sym.bin.gz", bytes_cache)
    valid = gzip.decompress(valid_gz)
    v = args(8, "sym", "-", targets_map=t_map, upper_map=u_map)
    check("positive reference", valid, v, True)
    for idx_b, what in [
        (0, "magic"),
        (4, "version"),
        (5, "N"),
        (6, "numerator"),
        (14, "denominator"),
        (22, "strict"),
        (23, "symmetry permission"),
    ]:
        check(what, valid[:idx_b] + bytes([valid[idx_b] ^ 1]) + valid[idx_b + 1 :], v)
    head = valid[:24]
    for label, body in [
        ("empty stream", b""),
        ("empty list", b"\0"),
        ("invalid tag", b"\xfd"),
        ("rank zero", b"\1\x08\x08\1"),
        ("rank too high", b"\1\xa8\x08\1"),
        ("zero weight", b"\1\x88\x08\0"),
        ("sense out of range", b"\1\x88\x28\1"),
        ("unrevealed label", b"\1\x78\x08\1"),
        ("negative prefix", b"\xfe\1\x89\x19\1"),
        ("false one-term claim", b"\1\x88\x08\1"),
        ("canonical root cut", b"\xff"),
        ("partial layer cut", b"\xfe\xff"),
        ("incomplete coverage", valid[24:-1]),
        ("suffix", valid[24:] + b"\0"),
    ]:
        check(label, head + body, v)
    check("wrong external target", valid, ["8", "1/5", "0", "1", "-"])
    check(
        "false retargeted theorem",
        head[:6] + struct.pack("<QQ", 1, 5) + valid[22:],
        ["8", "1/5", "0", "1", "-"],
    )
    check(
        "weak equality used as strict",
        valid[:22] + b"\1" + valid[23:],
        ["8", "3/16", "1", "1", "-"],
    )
    check(
        "pruned tree as plain",
        valid[:23] + b"\0" + valid[24:],
        args(8, "plain", "-", targets_map=t_map, upper_map=u_map),
    )
    check("junk after gzip member", gzip.compress(valid) + b"\0", v)
    check("truncated gzip", gzip.compress(valid)[:-1], v)
    check("empty file", b"", v)
    check(
        "terminal branch",
        struct.pack("<4sBBQQBB", b"SD3P", 1, 1, 1, 2, 0, 0) + b"\xfe" * 4,
        ["1", "1/2", "0", "0", "-"],
    )
    check(
        "zero closed base",
        struct.pack("<4sBBQQBB", b"SD3P", 1, 2, 1, 2, 0, 0) + b"\xfe\1\x12\x02\1",
        ["2", "1/2", "0", "0", "-"],
    )
    one_gz = read_cached_bytes(repo_root, "exact_optima/proofs/N1_sym.bin.gz", bytes_cache)
    one = gzip.decompress(one_gz)
    params = args(1, "sym", "-", targets_map=t_map, upper_map=u_map)
    check("algebraic positive", one, params, True)
    check("wrong root", one, params[:-1] + ["C1,O0"])

    if not os.path.isfile(cpp_bin):
        verify_sha256sums(repo_root, bytes_cache=bytes_cache)


if __name__ == "__main__":
    main()
