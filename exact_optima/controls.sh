#!/bin/bash
set -euo pipefail
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 TMPDIR=$PWD
nice -n 15 clang++ -std=c++20 -O2 -fsanitize=undefined -fno-sanitize-recover=all -isystem /opt/homebrew/include -L/opt/homebrew/lib bnb_3d.cpp -lgmpxx -lgmp -o ubsan
trap 'rm -f ubsan' EXIT
nice -n 15 ./ubsan 10 4/25 0 1 >/dev/null
for n in 11 12 13 14; do
 nice -n 15 ./ubsan "$n" 1/100 1 0 >/dev/null
done
