#!/bin/bash
set -euo pipefail
export TMPDIR=$PWD OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
for src in "$@"; do
 files=("$src.cpp")
 if [[ $src == stream ]]; then files=(-DSTREAM bnb_3d.cpp verify_cert.cpp); fi
 nice -n 15 clang++ -std=c++20 -O3 -Wall -isystem /opt/homebrew/include -L/opt/homebrew/lib "${files[@]}" -lgmpxx -lgmp -lz -lcrypto -o "$src"
done
