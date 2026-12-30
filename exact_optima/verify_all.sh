#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export TMPDIR="$PWD" OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
unset CPU_LIMIT
if [[ $# -gt 0 && ( $# -ne 1 || $1 != --stored ) ]]; then exit 2; fi
py=${PYTHON:-python3}
bash build.sh bnb_3d primal stream verify_cert
nice -n 15 "$py" test_negative_controls.py
nice -n 15 "$py" verify_peel.py
nice -n 15 "$py" check_witnesses.py
nice -n 15 ./primal < orders/controls.txt | cmp - primal.txt
nice -n 15 "$py" algebraic.py
nice -n 15 "$py" replay_all.py "$@"
if [[ $# -eq 0 ]]; then echo 'All required checks passed.'; else echo 'Stored checks passed. Stream regeneration omitted.'; fi
