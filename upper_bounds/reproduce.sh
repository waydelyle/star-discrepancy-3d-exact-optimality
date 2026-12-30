#!/bin/bash
# Rechecks every archived upper-bound result with one thread at reduced priority.
# usage: ./reproduce.sh [path to a Python with numpy and matplotlib]
set -euo pipefail
cd "$(dirname "$0")"
PY=${1:-${PYTHON:-python3}}
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
for f in witnesses/N*; do
  n=$((10#$(basename "$f" | cut -c2-4)))
  nice -n 15 "$PY" ../verifier/verify_discrepancy.py "$f" "$n" 3 > "$T/$n.json"
done
nice -n 15 "$PY" - "$T" <<'P'
import json, sys
L = json.load(open('witnesses/verification_log.json'))['results']; assert len(L) == 14
for n, r in L.items(): assert json.load(open(f'{sys.argv[1]}/{n}.json'))['exact_D'] == r['verifier_output']['exact_D'], n
print('verifier: 14 of 14 witnesses reproduce the logged exact values')
P
nice -n 15 "$PY" check_lineage.py
nice -n 15 "$PY" check_lineage.py --controls
nice -n 15 "$PY" check_fixed_order.py
nice -n 15 "$PY" check_fixed_order.py --controls
nice -n 15 "$PY" witnesses/algebraic_optimizers/verify_algebraic_optimizers.py
nice -n 15 "$PY" src/figure.py witnesses/verification_log.json "$T/figure.png"
for p in ordls anneal; do clang++ -std=c++20 -O3 -mcpu=native -ffast-math -o "$T/$p" "src/$p.cpp"; done; echo "engines build"
echo "All checks passed."
