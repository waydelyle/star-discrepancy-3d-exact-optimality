#!/usr/bin/env python3
"""
Standalone Verification Suite: Positive Controls + Hostile Negative Controls.
Verifies exact star discrepancy evaluation, branch-and-bound Farkas dual
checking, and release-inventory integrity.
"""
from fractions import Fraction
import copy
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from release_integrity import (
    decode_strict_utf8_lf,
    dump_strict_json,
    load_points_from_bytes,
    read_cached_bytes,
    require,
    resolve_repo_root,
    split_lf_lines,
    verify_sha256sums,
)
from verify_discrepancy import exact_star_discrepancy, verify_file
from verify_bnb_certificate import (
    check_dual_certificate_for_counts,
    verify_permutation_tree_certificate,
)


def _base_n1_cert():
    return {
        "N": 1,
        "d": 3,
        "D_bound": "6823/10000",
        "symmetry_group": "S3_axis_only",
        "root": {
            "type": "branch",
            "axis": "y",
            "point": 0,
            "children": {
                "0": {
                    "type": "branch",
                    "axis": "z",
                    "point": 0,
                    "children": {
                        "0": {
                            "type": "dual_prune",
                            "closed": [{"ranks": [1, 1, 1], "weight": 1}],
                            "open": [
                                {"ranks": [1, 2, 2], "weight": 1},
                                {"ranks": [2, 1, 2], "weight": 1},
                                {"ranks": [2, 2, 1], "weight": 1},
                            ],
                        }
                    },
                }
            },
        },
    }


def _write_temp_json(obj):
    with tempfile.NamedTemporaryFile("wb", suffix=".json", delete=False) as tf:
        tf.write((dump_strict_json(obj) + "\n").encode("utf-8"))
        return tf.name


def _verify_cached_witness(repo_root, rel_path, bytes_cache, expected_n, expected_d, upper_cap, strict=False):
    raw = read_cached_bytes(repo_root, rel_path, bytes_cache)
    n, d, m, pts_int = load_points_from_bytes(raw, label=rel_path)
    require(n == expected_n, f"{rel_path}: N mismatch expected {expected_n}, got {n}")
    require(d == expected_d, f"{rel_path}: d mismatch expected {expected_d}, got {d}")
    res = exact_star_discrepancy(pts_int, m, require_distinct=True, include_boundary_one=True)
    exact_val = Fraction(res["exact_D"])
    cap_f = Fraction(str(upper_cap))
    res["cap"] = str(cap_f)
    res["strict"] = strict
    res["accepted"] = (exact_val < cap_f) if strict else (exact_val <= cap_f)
    return res


def test_positive_controls(repo_root, bytes_cache):
    print("=== POSITIVE CONTROLS ===")

    # 1. Exact 2D N = 1, 2 controls (White 1977)
    r1 = exact_star_discrepancy([(618034, 618034)], 1000000)
    require(abs(float(Fraction(r1["exact_D"])) - 0.6180339887) < 1e-5, f"2D N=1 failed: {r1}")
    print(f"[PASS] 2D N=1 near-optimum = {r1['decimal_D']} (exact (sqrt(5)-1)/2)")

    r2 = exact_star_discrepancy([(366025, 366025), (866025, 866025)], 1000000)
    require(abs(float(Fraction(r2["exact_D"])) - 0.3660254) < 1e-5, f"2D N=2 failed: {r2}")
    print(f"[PASS] 2D N=2 near-optimum = {r2['decimal_D']} (exact (sqrt(3)-1)/2)")

    r3_1 = exact_star_discrepancy([(682328, 682328, 682328)], 1000000)
    require(abs(float(Fraction(r3_1["exact_D"])) - 0.6823278) < 1e-5, f"3D N=1 failed: {r3_1}")
    print(f"[PASS] 3D N=1 near-optimum = {r3_1['decimal_D']} (CDKP Table 5: 0.6823)")

    # 2. 3D N = 7 counterexample to 3/(2N) = 3/14
    rel_c7 = "exact_optima/witnesses/counter7.txt"
    r3_7 = _verify_cached_witness(
        repo_root,
        rel_c7,
        bytes_cache,
        expected_n=7,
        expected_d=3,
        upper_cap="3/14",
        strict=True,
    )
    require(
        r3_7["exact_D"] == "2377149/11200000" and r3_7["accepted"],
        f"3D N=7 counterexample failed: {r3_7}",
    )
    print(f"[PASS] 3D N=7 counterexample = {r3_7['exact_D']} < 3/14")

    # 3. 3D N = 8, 9, 10 exact rational optima
    for n, exact_str in ((8, "3/16"), (9, "14/81"), (10, "4/25")):
        rel_w = f"exact_optima/witnesses/N{n:03d}.txt"
        res = _verify_cached_witness(
            repo_root,
            rel_w,
            bytes_cache,
            expected_n=n,
            expected_d=3,
            upper_cap=exact_str,
        )
        require(res["exact_D"] == exact_str and res["accepted"], f"3D N={n} failed: {res}")
        print(f"[PASS] 3D N={n} exact rational optimum = {exact_str}")

    # 4. Legal tied / zero-coordinate boundary set control
    r_tied = exact_star_discrepancy([(0, 0, 3), (0, 4, 3), (7, 0, 0)], 8)
    require(r_tied["exact_D"] == "107/128", f"Tied boundary control failed: {r_tied}")
    print(f"[PASS] Legal tied boundary set exact D = {r_tied['exact_D']} (exceeds false cap 3/4)")

    # 5. Positive control for B&B certificate verifier: exact 3D N=1 proof that D*_1(3) > 6823/10000
    cert_n1 = copy.deepcopy(_base_n1_cert())
    tf_path = _write_temp_json(cert_n1)
    try:
        res_bnb = verify_permutation_tree_certificate(tf_path)
        require(
            res_bnb["verified"] and res_bnb["leaves_covered"] == 1,
            f"B&B N=1 positive control failed: {res_bnb}",
        )
        print("[PASS] B&B Farkas dual certificate for 3D N=1 (D*_1 > 0.6823) verified exactly")
    finally:
        os.unlink(tf_path)


def test_hostile_negative_controls(repo_root, bytes_cache):
    print("\n=== HOSTILE NEGATIVE CONTROLS ===")

    # Pre-validate baseline N=1 certificate before mutating deep copies
    base_cert = _base_n1_cert()
    base_path = _write_temp_json(copy.deepcopy(base_cert))
    try:
        res_base = verify_permutation_tree_certificate(base_path)
        require(res_base["verified"], "Baseline N=1 certificate failed pre-validation")
    finally:
        os.unlink(base_path)

    # Negative Control A: Missing boundary grid points (x_i = 1) MUST be rejected
    try:
        exact_star_discrepancy([(1, 1, 1)], 2, include_boundary_one=False)
        raise RuntimeError("Negative Control A FAILED: allowed skipping boundary 1!")
    except ValueError as e:
        print(f"[PASS-REJECTED] Negative Control A (missing boundary x_i=1): {e}")

    # Negative Control B: Tampered tight coordinate increasing D*_N by ~1e-9 MUST be rejected
    rel_w9 = "exact_optima/witnesses/N009.txt"
    raw9_bytes = read_cached_bytes(repo_root, rel_w9, bytes_cache)
    raw9_lines = split_lf_lines(decode_strict_utf8_lf(raw9_bytes, label=rel_w9))
    m9 = int(raw9_lines[0])
    pts9 = [list(map(int, r.split())) for r in raw9_lines[1:]]
    tight_x = sorted(range(len(pts9)), key=lambda i: pts9[i][0])[5]
    pts9[tight_x][0] = max(0, pts9[tight_x][0] - max(1, m9 // 10**9))
    with tempfile.NamedTemporaryFile("wb", suffix=".txt", delete=False) as tf:
        body = str(m9) + "\n" + "".join(" ".join(map(str, r)) + "\n" for r in pts9)
        tf.write(body.encode("utf-8"))
        tf_path = tf.name
    try:
        res_t9 = verify_file(tf_path, expected_n=9, expected_d=3, upper_cap="14/81")
        require(not res_t9["accepted"], f"Negative Control B FAILED: accepted tampered N=9! {res_t9}")
        print(f"[PASS-REJECTED] Negative Control B (tampered N=9): D*={res_t9['decimal_D']} > 14/81")
    finally:
        os.unlink(tf_path)

    # Negative Control C1: False dual bound D = 0.7 for N = 1 MUST be rejected
    bad_dual_cert = copy.deepcopy(base_cert)
    bad_dual_cert["D_bound"] = "7/10"
    tf_path = _write_temp_json(bad_dual_cert)
    try:
        try:
            verify_permutation_tree_certificate(tf_path)
            raise RuntimeError("Negative Control C1 FAILED: accepted invalid dual bound!")
        except ValueError as e:
            print(f"[PASS-REJECTED] Negative Control C1 (false dual bound D=0.7 for N=1): {e}")
    finally:
        os.unlink(tf_path)

    # Negative Control C2: Monotonicity violation MUST be rejected
    try:
        check_dual_certificate_for_counts(
            n=2,
            d_bound="4/10",
            closed_terms=[{"ranks": [2, 2, 2], "weight": 1}],
            open_terms=[{"ranks": [1, 1, 1], "weight": 1}],
            get_closed_min=lambda i, j, k: 2,
            get_open_max=lambda i, j, k: 0,
        )
        raise RuntimeError("Negative Control C2 FAILED: accepted non-monotone dual!")
    except ValueError as e:
        print(f"[PASS-REJECTED] Negative Control C2 (non-dual-feasible monotonicity violation): {e}")

    # Negative Control D1: Forbidden reflection symmetry MUST be rejected
    bad_sym_cert = {
        "N": 2,
        "d": 3,
        "D_bound": "4/10",
        "symmetry_group": "S3_with_reflections",
        "root": {"type": "dual_prune", "closed": [], "open": []},
    }
    tf_path = _write_temp_json(bad_sym_cert)
    try:
        try:
            verify_permutation_tree_certificate(tf_path)
            raise RuntimeError("Negative Control D1 FAILED: accepted forbidden reflection symmetry!")
        except ValueError as e:
            print(f"[PASS-REJECTED] Negative Control D1 (illegal reflection symmetry): {e}")
    finally:
        os.unlink(tf_path)

    # Negative Control D2: Incomplete permutation tree MUST be rejected
    incomplete_cert = {
        "N": 2,
        "d": 3,
        "D_bound": "4/10",
        "symmetry_group": "S3_axis_only",
        "root": {
            "type": "branch",
            "axis": "y",
            "point": 0,
            "children": {
                "0": {"type": "dual_prune", "closed": [{"ranks": [1, 1, 1], "weight": 1}], "open": []}
            },
        },
    }
    tf_path = _write_temp_json(incomplete_cert)
    try:
        try:
            verify_permutation_tree_certificate(tf_path)
            raise RuntimeError("Negative Control D2 FAILED: accepted incomplete permutation tree!")
        except ValueError as e:
            print(f"[PASS-REJECTED] Negative Control D2 (omitted permutation class): {e}")
    finally:
        os.unlink(tf_path)

    print("\nALL POSITIVE AND HOSTILE NEGATIVE CONTROLS PASSED!")


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    repo_root_arg = None
    selftest = False
    i = 0
    while i < len(args):
        arg = args[i]
        if arg == "--repo-root":
            require(i + 1 < len(args), "--repo-root requires a path")
            repo_root_arg = args[i + 1]
            i += 2
        elif arg == "--selftest":
            selftest = True
            i += 1
        else:
            raise ValueError(f"Unknown argument: {arg!r}")
    repo_root = resolve_repo_root(repo_root_arg)
    bytes_cache = {}
    test_positive_controls(repo_root, bytes_cache)
    test_hostile_negative_controls(repo_root, bytes_cache)
    if selftest:
        from release_integrity import run_selftest
        run_selftest(repo_root)
    verify_sha256sums(repo_root, bytes_cache=bytes_cache)
    print("[PASS] Release inventory, .zenodo.json, and SHA256SUMS verified")


if __name__ == "__main__":
    main()
