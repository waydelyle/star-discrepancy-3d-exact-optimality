"""Staged generation with synchronous exact replay on the producer thread."""
import os
import subprocess
import sys
import time

EXACT_DIR = os.path.dirname(os.path.abspath(__file__))
if EXACT_DIR not in sys.path:
    sys.path.insert(0, EXACT_DIR)
VERIFIER_DIR = os.path.join(os.path.dirname(EXACT_DIR), "verifier")
if VERIFIER_DIR not in sys.path:
    sys.path.insert(0, VERIFIER_DIR)

from release_integrity import atomic_write_file, require
from targets import args


def main(argv=None):
    cli = list(sys.argv[1:] if argv is None else argv)
    for name in cli:
        a, mode = name.split("_")
        require(a.startswith("N") and mode in ("sym", "plain"), f"Invalid target name: {name!r}")
        n = int(a[1:])
        path = os.path.join(EXACT_DIR, f"proofs/{name}.bin.gz")
        archive = name not in ("N12_plain", "N13_sym")
        tmp = os.path.join(EXACT_DIR, f"proofs/{name}.bin.part")
        logfile = os.path.join(EXACT_DIR, f"logs/{name}.txt")
        if os.path.exists(path) or os.path.exists(logfile):
            raise RuntimeError(f"{name} already exists")
        with open(os.path.join(EXACT_DIR, f"logs/{name}.engine"), "w", encoding="utf-8", newline="\n") as err:
            env = os.environ.copy()
            if not archive:
                env["CPU_LIMIT"] = "119" if n == 12 else "80"
            start = time.monotonic()
            result = subprocess.run(
                [os.path.join(EXACT_DIR, "stream"), *args(n, mode, tmp if archive else "-")],
                env=env,
                stderr=err,
                stdout=subprocess.PIPE,
            )
            print("elapsed", round(time.monotonic() - start, 3), file=err)
        result.check_returncode()
        if archive:
            if n == 12 and os.path.getsize(tmp) >= 30000000:
                os.unlink(tmp)
            else:
                os.replace(tmp, path)
        atomic_write_file(logfile, result.stdout)
        print(result.stdout.decode("utf-8").strip(), flush=True)


if __name__ == "__main__":
    main()
