"""One shared CPU budget for all N=13 lower probes and exact replay."""
from fractions import Fraction as Q
import os
import resource
import subprocess
import sys

EXACT_DIR = os.path.dirname(os.path.abspath(__file__))
VERIFIER_DIR = os.path.join(os.path.dirname(EXACT_DIR), "verifier")
if VERIFIER_DIR not in sys.path:
    sys.path.insert(0, VERIFIER_DIR)

from release_integrity import (
    atomic_write_file,
    decode_strict_utf8_lf,
    read_regular_bytes,
    split_lf_lines,
)


def cpu():
    r = resource.getrusage(resource.RUSAGE_CHILDREN)
    return r.ru_utime + r.ru_stime


def main(argv=None):
    cli = list(sys.argv[1:] if argv is None else argv)
    ledger_path = os.path.join(EXACT_DIR, "logs/probes13.txt")
    if os.path.exists(ledger_path):
        raw = read_regular_bytes(ledger_path)
        text = decode_strict_utf8_lf(raw, label=ledger_path, require_trailing_lf=False, allow_empty=True)
        used = sum(float(line.split()[1]) for line in split_lf_lines(text) if line.strip())
    else:
        used = 0.0

    for s in cli:
        t = Q(s)
        limit = 298 - used
        if limit < 0.1:
            break
        base_path = os.path.join(EXACT_DIR, "logs/N13_" + s)
        start = cpu()
        with open(base_path + ".engine", "x", encoding="utf-8", newline="\n") as f:
            p = subprocess.run(
                [os.path.join(EXACT_DIR, "stream"), "13", str(t), "1", "1", "-"],
                env=dict(os.environ, CPU_LIMIT=str(limit)),
                stdout=subprocess.PIPE,
                stderr=f,
            )
        delta = cpu() - start
        used += delta
        with open(ledger_path, "a", encoding="utf-8", newline="\n") as f:
            print(s, round(delta, 5), p.returncode, file=f)
        print(s, delta, used, p.returncode, flush=True)
        if p.returncode:
            sys.exit(p.returncode)
        atomic_write_file(base_path + ".txt", p.stdout)
        print(p.stdout.decode("utf-8"), flush=True)


if __name__ == "__main__":
    main()
