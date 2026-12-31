#!/usr/bin/env python3
"""Four-panel diagnostic figure. All plotted values come from witnesses/verification_log.json,
the optimal values listed in EXACT, the verified 3D published table SRC and the timings in TIME.
usage:
  figure.py [--repo-root PATH | REPO_ROOT] [--output-dir PATH | -o PATH] [--check-only] [--selftest]
  figure.py <log.json> <out.png>
"""
from fractions import Fraction as Fr
import hashlib
import os
import re
import shutil
import stat
import sys
import tempfile
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from PIL import Image

SRC_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_REPO = os.path.dirname(os.path.dirname(SRC_DIR))
VERIFIER_DIR = os.path.join(DEFAULT_REPO, "verifier")
if VERIFIER_DIR not in sys.path:
    sys.path.insert(0, VERIFIER_DIR)

from release_integrity import (
    CANONICAL_FIGURE_REL,
    CANONICAL_FIGURE_SHA256,
    atomic_publish_bytes,
    bind_output_target,
    decode_strict_utf8_lf,
    load_cached_json,
    load_points_from_bytes,
    parse_strict_json_bytes,
    paths_alias,
    read_cached_bytes,
    read_regular_bytes,
    require,
    require_int,
    resolve_repo_root,
    resolve_safe_path,
    split_lf_lines,
    validate_png_bytes,
    verify_sha256sums,
)

MAX_PNG_BYTES = 150 * 1024
CANONICAL_LOG_REL = "upper_bounds/witnesses/verification_log.json"
CANONICAL_N9_REL = "upper_bounds/witnesses/N009.json"


def _render_figure_bytes(log_results, n9_m, n9_pts):
    BLUE, ORANGE, AQUA, INK, SEC, GRID, AXIS = (
        "#257de0",
        "#f47230",
        "#00b894",
        "#191919",
        "#666666",
        "#e7e7e7",
        "#c2c2c2",
    )
    plt.rcParams.update(
        {
            "font.family": "sans-serif",
            "font.sans-serif": ["Helvetica Neue", "Arial", "DejaVu Sans"],
            "font.size": 10,
            "axes.edgecolor": AXIS,
            "axes.labelcolor": SEC,
            "xtick.color": SEC,
            "ytick.color": SEC,
            "text.color": INK,
            "axes.linewidth": 0.8,
            "mathtext.fontset": "dejavusans",
            "axes.unicode_minus": False,
        }
    )

    fig, ax = plt.subplots(2, 2, figsize=(14.4, 11.4))
    fig.subplots_adjust(left=0.06, right=0.975, top=0.90, bottom=0.065, wspace=0.17, hspace=0.36)
    LX = {"C": -0.122}

    def prep(a, tag, title, sub):
        a.set_axisbelow(True)
        a.grid(True, color=GRID, lw=0.8)
        for s in ("top", "right"):
            a.spines[s].set_visible(False)
        a.tick_params(length=0, pad=5)
        a.text(
            LX.get(tag, 0),
            1.095,
            f"{tag}   {title}",
            transform=a.transAxes,
            fontsize=13,
            fontweight="bold",
            va="bottom",
        )
        a.text(
            LX.get(tag, 0),
            1.03,
            sub,
            transform=a.transAxes,
            fontsize=9.8,
            color=SEC,
            va="bottom",
        )

    ring = dict(mec="white", mew=1.5)
    fig.text(
        0.06,
        0.967,
        "Star discrepancy of N points in three dimensions: exact optima and verified upper bounds",
        fontsize=16.5,
        fontweight="bold",
    )

    # Panel A: Exact optimal values N = 1..13 + CDKP d = 3 conjecture lower bound
    a = ax[0, 0]
    prep(
        a,
        "A",
        "Exact optimal values, N = 1 to 13",
        "Optimal discrepancy times N. Values for N = 9 to 13 rest on exhaustive certificates over all rank orders.",
    )
    EXACT = {
        1: 0.6823278038280193,
        2: 0.4238537990697833,
        3: 0.3445353369364909,
        4: 0.3038394676937450,
        5: 0.2618165507992751,
        6: 0.2325761422574625,
        7: 0.2089584795188048,
        8: 3 / 16,
        9: 14 / 81,
        10: 0.16,
        11: 0.145784453406385,
        12: 0.137964682460683,
        13: 0.129480712164598,
    }
    x = np.array(list(EXACT))
    y = x * np.array(list(EXACT.values()))
    a.plot(x, y, color=AXIS, lw=1.5, zorder=2)
    a.plot(x[:8], y[:8], "o", ms=9, color=BLUE, **ring, zorder=4, label="CDKP (Table 5), N = 1 to 8")
    a.plot(x[8:], y[8:], "D", ms=9, color=ORANGE, **ring, zorder=4, label="New exact optima, N = 9 to 13")
    a.plot([8, 13.6], [1.5, 1.5], color=SEC, lw=1.5, ls=(0, (6, 4)), zorder=3)
    a.text(13.65, 1.462, "CDKP proved (N >= 8):  N D* >= 3/2", ha="right", va="top", color=SEC, fontsize=9.2)
    a.annotate(
        "N = 7: 1.4627,\nbelow 3/2",
        (7, y[6]),
        (5.6, 1.63),
        ha="center",
        color=INK,
        fontsize=9.3,
        arrowprops=dict(arrowstyle="-", color=SEC, lw=0.8, shrinkB=6),
    )
    a.annotate(
        "N = 8: exactly 3/2\nD* = 3/16",
        (8, 1.5),
        (6.55, 1.18),
        ha="center",
        fontsize=9.3,
        arrowprops=dict(arrowstyle="-", color=SEC, lw=0.8, shrinkB=6),
    )
    for n_val, t, dx, dy in (
        (9, "14/81", -0.12, 0.07),
        (10, "4/25", -0.1, 0.07),
        (11, "0.145784...", 0.08, -0.062),
        (12, "0.137965...", -0.35, 0.065),
        (13, "0.129481...", 0.02, 0.065),
    ):
        a.text(n_val + dx, EXACT[n_val] * n_val + dy, t, ha="center", va="center", fontsize=9.2)
    a.set_xlim(0.4, 13.8)
    a.set_ylim(0.6, 1.85)
    a.set_xticks(range(1, 14))
    a.set_xlabel("Number of points N")
    a.set_ylabel("N times optimal discrepancy")
    a.legend(loc="lower right", frameon=False, fontsize=9.5, bbox_to_anchor=(1, 0.02))

    # Panel B: Verified upper bounds N = 9..100 against verified 3D published tables
    b = ax[0, 1]
    prep(
        b,
        "B",
        "Verified upper bounds, N = 9 to 100",
        "Discrepancy times N for exact rational sets. Labels: reduction vs. published 3D table.",
    )
    ns = [9, 10, 11, 12, 13, 16, 20, 25, 32, 40, 50, 64, 100]
    mine = {n_val: float(Fr(log_results[str(n_val)]["verifier_output"]["exact_D"])) for n_val in ns}
    SRC = {
        "OpenEvolve README (3D)": ("s", {9: 0.1758, 10: 0.1637, 11: 0.1529, 12: 0.1440, 13: 0.1335, 16: 0.1207}),
        "PNAS 2025, Table 2": ("^", {25: 0.08335, 32: 0.07085, 40: 0.05988, 50: 0.04979}),
        "Kronecker 2026, Table 1": ("v", {20: 0.1202}),
        "arXiv:2511.10496, Table 4": ("P", {100: 0.03740}),
    }
    base = {n_val: v for _, d_map in SRC.values() for n_val, v in d_map.items()}
    for n_val in ns:
        if n_val in base:
            b.plot([n_val, n_val], [n_val * mine[n_val], n_val * base[n_val]], color=AXIS, lw=1.2, zorder=2)
    for k, (m_sym, d_map) in SRC.items():
        b.plot(
            list(d_map),
            [n_val * v for n_val, v in d_map.items()],
            m_sym,
            ms=9.5,
            color=ORANGE,
            **ring,
            ls="none",
            zorder=4,
            label=k,
        )
    b.plot(
        ns,
        [n_val * mine[n_val] for n_val in ns],
        "o-",
        lw=2,
        ms=8.5,
        color=BLUE,
        mec="white",
        mew=1.5,
        zorder=5,
        label="This work (exact, verified)",
    )
    for n_val in (20, 25, 32, 40, 50, 100):
        b.text(
            n_val,
            n_val * mine[n_val] - 0.10,
            f"-{100 * (1 - mine[n_val] / base[n_val]):.1f}%",
            ha="center",
            va="top",
            fontsize=9.2,
        )
    b.text(
        64,
        64 * mine[64] - 0.10,
        "no 3D\ntable",
        ha="center",
        va="top",
        fontsize=8.5,
        color=SEC,
        linespacing=1.15,
    )
    b.set_xscale("log")
    b.set_xlim(8.3, 114)
    b.set_ylim(1.4, 3.95)
    b.set_xticks([9, 10, 12, 16, 20, 25, 32, 40, 50, 64, 100])
    b.set_xticklabels(["9", "10", "12", "16", "20", "25", "32", "40", "50", "64", "100"])
    b.minorticks_off()
    b.set_xlabel("Number of points N (log scale)")
    b.set_ylabel("N times discrepancy")
    h, l = b.get_legend_handles_labels()
    b.legend(
        h[-1:] + h[:-1],
        l[-1:] + ["Published: " + q for q in l[:-1]],
        loc="upper left",
        frameon=False,
        fontsize=9.2,
    )

    # Panel C: Runtime comparison
    c = ax[1, 0]
    prep(
        c,
        "C",
        "Time to settle one size",
        "Single-thread CPU seconds to generate a full lower-bound certificate, against the published solver time.",
    )
    TIME = [
        ("N = 8, published", 1569728.0, 0),
        ("N = 8, published,\ngeneral position", 518.98, 0),
        ("N = 8", 0.0005, 1),
        ("N = 9", 0.079, 1),
        ("N = 10", 0.89, 1),
        ("N = 11", 0.6549, 1),
        ("N = 12", 14.7742, 1),
        ("N = 13", 36.6065, 1),
    ]
    txt = ["1,569,728 s (18.2 days)", "519 s", "0.0005 s", "0.079 s", "0.89 s", "0.65 s", "14.8 s", "36.6 s"]
    for i, ((lab, v, w), t) in enumerate(zip(TIME, txt)):
        y0 = len(TIME) - i - (w * 0.6)
        c.plot([1e-4, v], [y0, y0], color=BLUE if w else ORANGE, lw=9, solid_capstyle="butt", zorder=3)
        c.text(
            v * 1.7 if v < 1e6 else v / 1.7,
            y0 + (0 if v < 1e6 else 0.5),
            t,
            va="center",
            ha="left" if v < 1e6 else "right",
            fontsize=9.3,
        )
    ys = [len(TIME) - i - (t[2] * 0.6) for i, t in enumerate(TIME)]
    c.set_yticks(ys)
    c.set_yticklabels([t[0] for t in TIME])
    c.set_xscale("log")
    c.set_xlim(1e-4, 1e7)
    c.set_ylim(-0.35, 8.9)
    c.grid(False, axis="y")
    c.set_xlabel("Seconds (log scale, bars start at 0.0001)")
    c.set_xticks([10.0**k for k in range(-4, 8, 2)])
    c.set_xticklabels(["0.0001", "0.01", "1", "100", "10,000", "1,000,000"])
    c.minorticks_off()
    yy = ys[2]
    c.annotate("", (1569728 / 1.02, yy), (0.0005 * 90, yy), arrowprops=dict(arrowstyle="<->", color=SEC, lw=1))
    c.text(0.05 * 8000, yy + 0.22, "factor of about 3 x 10$^9$ at N = 8", ha="center", va="bottom", fontsize=9.8, fontweight="bold")
    c.legend(
        handles=[
            Line2D([], [], color=BLUE, lw=7, label="Layered branch and bound"),
            Line2D([], [], color=ORANGE, lw=7, label="CDKP (reported)"),
        ],
        loc="lower right",
        frameon=False,
        fontsize=9.5,
        bbox_to_anchor=(1, 0.0),
    )
    c.text(
        0.985,
        0.43,
        "Different hardware and tasks.\nThe published run also finds the optimum;\nthe new runs certify a given value.\nReplay time is not included.",
        transform=c.transAxes,
        ha="right",
        va="top",
        fontsize=8.9,
        color=SEC,
        linespacing=1.4,
        bbox=dict(fc="white", ec="none", pad=2),
    )
    bx = c.get_position()
    c.set_position([bx.x0 + 0.045, bx.y0, bx.width - 0.045, bx.height])
    for q in c.texts[-1:]:
        q.set_zorder(5)

    # Panel D: Four tight boxes of optimal N = 9 set (D* = 14/81)
    d = ax[1, 1]
    m = n9_m
    p = n9_pts
    P = np.array([[v / m for v in q] for q in p])
    G = [[0, *sorted(P[:, k])] for k in range(3)]
    x6, x8, y7, y8, z8 = G[0][6], G[0][8], G[1][7], G[1][8], G[2][8]
    T = Fr(14, 81)
    X = [sorted({0, m, *q}) for q in zip(*p)]
    for r, s, h in (((6, 8, 8), 1, 6), ((8, 7, 8), 1, 6), ((6, 7, 8), 0, 2), ((8, 8, 8), 0, 4)):
        q = [X[k][r[k]] for k in range(3)]
        vol = Fr(q[0] * q[1] * q[2], m**3)
        cnt = sum(all(t[k] <= q[k] if s else t[k] < q[k] for k in range(3)) for t in p)
        require(
            cnt == h and (Fr(cnt, 9) - vol if s else vol - Fr(cnt, 9)) == T,
            f"Panel D tight box verification failed for {r}: cnt={cnt}, expected={h}",
        )
    prep(
        d,
        "D",
        "Four tight boxes of an optimal 9-point set, D* = 14/81",
        f"Projection on the first two axes. All four boxes share the third side {z8:.4f}; one point lies above it.",
    )
    d.add_patch(plt.Rectangle((0, 0), x8, y8, fc=BLUE, alpha=0.05, lw=0))
    d.add_patch(plt.Rectangle((0, 0), x6, y7, fc=BLUE, alpha=0.07, lw=0))
    for w, h_box, col, ls in (
        (x6, y8, ORANGE, "-"),
        (x8, y7, ORANGE, "-"),
        (x6, y7, BLUE, (0, (5, 3))),
        (x8, y8, BLUE, (0, (5, 3))),
    ):
        o = 0.0045 if col == ORANGE else -0.0045
        d.plot([0, w + o, w + o], [h_box + o, h_box + o, 0], color=col, lw=2, ls=ls, zorder=3)
    inb = P[:, 2] <= z8 + 1e-12
    d.scatter(P[inb, 0], P[inb, 1], s=85, color=INK, ec="white", lw=1.5, zorder=6)
    d.scatter(P[~inb, 0], P[~inb, 1], s=75, fc="white", ec=INK, lw=1.6, zorder=6)
    for px, py, pz in P:
        left = px > 0.9
        d.annotate(
            f"{pz:.4f}" if pz < 0.01 else f"{pz:.3f}",
            (px, py),
            (0 if left else 8, 5 if py < 0.05 else -18 if left else -11),
            textcoords="offset points",
            fontsize=8.5,
            color=SEC,
            ha="center" if left else "left",
            zorder=7,
            bbox=dict(fc="white", ec="none", pad=0.6, alpha=0.75),
        )
    bb = dict(fc="white", ec="none", pad=1.5, alpha=0.9)
    for (cx, cy), t, off, ha in (
        ((x6, y8), "closed, holds 6", (-8, 11), "right"),
        ((x8, y7), "closed,\nholds 6", (6, 11), "left"),
        ((x6, y7), "open, holds 2", (-9, -16), "right"),
        ((x8, y8), "open, holds 4", (8, 11), "center"),
    ):
        d.annotate(t, (cx, cy), off, textcoords="offset points", fontsize=9.3, ha=ha, zorder=8, bbox=bb)
    d.set_xlim(-0.015, 1.03)
    d.set_ylim(-0.015, 1.03)
    d.set_xticks(np.arange(0, 1.01, 0.2))
    d.set_yticks(np.arange(0, 1.01, 0.2))
    d.set_xlabel("First coordinate")
    d.set_ylabel("Second coordinate")
    d.legend(
        handles=[
            Line2D([], [], color=ORANGE, lw=2, label="Closed box, too many points"),
            Line2D([], [], color=BLUE, lw=2, ls=(0, (5, 3)), label="Open box, too few points"),
            Line2D([], [], marker="o", ls="none", color=INK, ms=8, label="Point (label: third coordinate)"),
            Line2D([], [], marker="o", ls="none", mfc="white", mec=INK, ms=8, label="Point above the shared side"),
        ],
        loc="upper left",
        frameon=False,
        fontsize=9.2,
        bbox_to_anchor=(1.01, 1.0),
    )
    d.text(
        1.03,
        0.50,
        "The volumes multiply in pairs:\n$V_{68}\\,V_{87} = V_{67}\\,V_{88}$, so\n$(6/9 - D)^2$\n$= (2/9 + D)(4/9 + D)$,\nwhich gives D = 14/81.",
        transform=d.transAxes,
        fontsize=10.2,
        va="top",
        linespacing=1.6,
    )
    bx = d.get_position()
    d.set_position([bx.x0, bx.y0, bx.width * 0.66, bx.height])

    for t_obj in fig.findobj(matplotlib.text.Text):
        bad_chars = {"\u2013", "\u2014", "\u2212"} & set(t_obj.get_text())
        require(not bad_chars, f"Forbidden dash/minus glyph in figure text: {t_obj.get_text()!r}")

    with tempfile.TemporaryDirectory(prefix="sd3_fig_") as tmp_dir:
        raw_png = os.path.join(tmp_dir, "raw.png")
        quant_png = os.path.join(tmp_dir, "quant.png")
        fig.savefig(raw_png, format="png", dpi=170, facecolor="white")
        plt.close(fig)
        with Image.open(raw_png) as im:
            rgb = im.convert("RGB")
            q = rgb.quantize(colors=256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
            q.save(quant_png, format="PNG", optimize=True, compress_level=9)
        png_bytes = read_regular_bytes(quant_png)

    return png_bytes


_STRICT_RAT_RE = re.compile(r"^[0-9]+(?:/[1-9][0-9]*)?$", flags=re.ASCII)
_STRICT_SHA_RE = re.compile(r"^[0-9a-f]{64}$", flags=re.ASCII)
_PLOT_NS = (9, 10, 11, 12, 13, 16, 20, 25, 32, 40, 50, 64, 100)


def _require_strict_rat_str(val, label, *, strictly_positive=False, strictly_lt_one=False):
    require(isinstance(val, str) and _STRICT_RAT_RE.fullmatch(val) is not None, f"{label}: expected ASCII rational string, got {val!r}")
    frac = Fr(val)
    if strictly_positive:
        require(frac > 0, f"{label}: rational must be > 0, got {val!r}")
    if strictly_lt_one:
        require(frac < 1, f"{label}: rational must be < 1, got {val!r}")
    return frac


def _validate_verification_log_doc(log_doc):
    require(isinstance(log_doc, dict), "Verification log root must be a JSON object")
    require(isinstance(log_doc.get("verifier"), str) and len(log_doc["verifier"]) > 0, "Verification log missing verifier string")
    require(
        isinstance(log_doc.get("verifier_sha256"), str)
        and _STRICT_SHA_RE.fullmatch(log_doc["verifier_sha256"]) is not None,
        "Verification log missing valid verifier_sha256",
    )
    results = log_doc.get("results")
    require(isinstance(results, dict) and len(results) > 0, "Verification log results must be a non-empty object")

    for k, entry in results.items():
        require(isinstance(k, str) and k.isascii() and k.isdigit(), f"Invalid results key: {k!r}")
        n_key = int(k)
        require(n_key >= 1, f"Invalid results N key: {k!r}")
        require(isinstance(entry, dict), f"Result entry for N={n_key} must be an object")
        require(isinstance(entry.get("file"), str) and len(entry["file"]) > 0, f"N={n_key}: missing file string")
        require(
            isinstance(entry.get("file_sha256"), str) and _STRICT_SHA_RE.fullmatch(entry["file_sha256"]) is not None,
            f"N={n_key}: invalid file_sha256",
        )
        require_int(entry.get("exit_code"), f"N={n_key}.exit_code", min_value=0, max_value=0)
        vo = entry.get("verifier_output")
        require(isinstance(vo, dict), f"N={n_key}: verifier_output must be an object")
        require_int(vo.get("N"), f"N={n_key}.verifier_output.N", min_value=n_key, max_value=n_key)
        require_int(vo.get("d"), f"N={n_key}.verifier_output.d", min_value=3, max_value=3)
        require_int(vo.get("denominator"), f"N={n_key}.verifier_output.denominator", min_value=1)
        require_int(vo.get("grid_corners"), f"N={n_key}.verifier_output.grid_corners", min_value=1)
        _require_strict_rat_str(
            vo.get("exact_D"),
            f"N={n_key}.verifier_output.exact_D",
            strictly_positive=True,
            strictly_lt_one=True,
        )
        require(type(vo.get("accepted")) is bool and vo["accepted"] is True, f"N={n_key}: accepted must be True")
        if "strict" in vo:
            require(type(vo["strict"]) is bool, f"N={n_key}: strict must be a boolean")
        mults = vo.get("multiplicities")
        require(isinstance(mults, list) and len(mults) == 2, f"N={n_key}: multiplicities must be 2-element list")
        for idx, m_val in enumerate(mults):
            require_int(m_val, f"N={n_key}.multiplicities[{idx}]", min_value=1)
        for box_key, pop_key in (("open_max", "population_open"), ("closed_max", "population_closed")):
            box = vo.get(box_key)
            require(isinstance(box, dict), f"N={n_key}: {box_key} must be an object")
            require_int(box.get(pop_key), f"N={n_key}.{box_key}.{pop_key}", min_value=0, max_value=n_key)
            _require_strict_rat_str(box.get("gap"), f"N={n_key}.{box_key}.gap", strictly_positive=True, strictly_lt_one=True)

    for n_req in _PLOT_NS:
        require(str(n_req) in results, f"Verification log missing required N={n_req} entry")
    return results


def run_figure(
    *,
    repo_root_arg=None,
    output_dir_arg=None,
    log_path_arg=None,
    out_file_arg=None,
    check_only=False,
):
    repo_root = resolve_repo_root(repo_root_arg)

    # Determine destination path and bind output directory BEFORE preflight
    binding = None
    if not check_only:
        if output_dir_arg is not None:
            require(out_file_arg is None, "Cannot specify both --output-dir and positional output file")
            resolved_dir, _, dir_missing = resolve_safe_path(
                output_dir_arg, allow_nonexistent_tail=True
            )
            if not dir_missing:
                st_d = os.lstat(resolved_dir)
                require(stat.S_ISDIR(st_d.st_mode), f"--output-dir is not a directory: {output_dir_arg!r}")
            raw_out = os.path.join(output_dir_arg, os.path.basename(CANONICAL_FIGURE_REL))
        elif out_file_arg is not None:
            raw_out = out_file_arg
        else:
            raw_out = os.path.join(repo_root, CANONICAL_FIGURE_REL)
        binding = bind_output_target(raw_out, repo_root, allow_canonical_figure=True)

    try:
        # Full repository preflight BEFORE any rendering or output writing
        bytes_cache = {}
        canonical_log_path = os.path.join(repo_root, CANONICAL_LOG_REL)
        if log_path_arg is not None:
            resolved_log, _, _ = resolve_safe_path(log_path_arg, allow_nonexistent_tail=False)
            raw_log = read_regular_bytes(resolved_log)
            is_canonical_log = paths_alias(resolved_log, canonical_log_path)
            if is_canonical_log:
                bytes_cache[CANONICAL_LOG_REL] = raw_log
            elif binding is not None and binding["is_canonical"]:
                raise ValueError("Refusing to write canonical figure from non-canonical log")
            log_doc = parse_strict_json_bytes(
                raw_log, label=log_path_arg, require_trailing_lf=is_canonical_log
            )
        else:
            log_doc = load_cached_json(repo_root, CANONICAL_LOG_REL, bytes_cache)

        log_results = _validate_verification_log_doc(log_doc)
        raw_n9 = read_cached_bytes(repo_root, CANONICAL_N9_REL, bytes_cache)
        n9_n, n9_d, n9_m, n9_pts = load_points_from_bytes(raw_n9, label=CANONICAL_N9_REL)
        require(n9_n == 9 and n9_d == 3, f"Invalid N=9 witness dimensions: {(n9_n, n9_d)}")

        # Preflight full repository integrity (after loading target data into single-read cache)
        allow_missing_canon = bool(binding is not None and binding["is_canonical"] and not check_only)
        verify_sha256sums(
            repo_root,
            bytes_cache=bytes_cache,
            allow_missing_canonical_figure=allow_missing_canon,
        )

        # Render in isolated temporary directory
        png_bytes = _render_figure_bytes(log_results, n9_m, n9_pts)

        # Complete PNG validation (magic, IHDR, PLTE, CRCs, IDAT zlib, filters, IEND, Pillow, <= 150 KB)
        png_info = validate_png_bytes(png_bytes, max_bytes=MAX_PNG_BYTES)

        if check_only:
            shipped_bytes = read_cached_bytes(repo_root, CANONICAL_FIGURE_REL, bytes_cache)
            validate_png_bytes(shipped_bytes, max_bytes=MAX_PNG_BYTES)
            require(
                png_info["sha256"] == CANONICAL_FIGURE_SHA256,
                f"Rendered figure SHA-256 mismatch: {png_info['sha256']} != {CANONICAL_FIGURE_SHA256}",
            )
            require(
                png_bytes == shipped_bytes,
                "Rendered figure bytes differ from shipped canonical figure",
            )
            print(
                f"figure check-only PASS: {CANONICAL_FIGURE_REL} "
                f"({len(png_bytes)} bytes, sha256={png_info['sha256']})"
            )
            return png_info

        if binding["is_canonical"]:
            require(
                png_info["sha256"] == CANONICAL_FIGURE_SHA256,
                f"Canonical PNG SHA-256 mismatch: {png_info['sha256']} != {CANONICAL_FIGURE_SHA256}",
            )

        atomic_publish_bytes(binding, png_bytes)
        print(binding["resolved_out"], len(png_bytes))
        return png_info
    finally:
        if binding is not None:
            os.close(binding["ancestor_fd"])


def _expect_fail(label, fn):
    try:
        fn()
    except (ValueError, OSError):
        print(f"selftest control {label}: rejected")
        return
    raise ValueError(f"selftest control {label}: MISSED")


def run_selftest(repo_root_arg=None):
    repo_root = resolve_repo_root(repo_root_arg)

    # 1. Positive baseline: --check-only
    info = run_figure(repo_root_arg=repo_root, check_only=True)
    require(info["sha256"] == CANONICAL_FIGURE_SHA256, "Canonical figure hash mismatch")

    with tempfile.TemporaryDirectory(prefix="sd3_fig_selftest_") as tmp:
        # 2. Positive output write into a new nested --output-dir
        out_dir = os.path.join(tmp, "nested", "out")
        out_info = run_figure(repo_root_arg=repo_root, output_dir_arg=out_dir)
        out_png = os.path.join(out_dir, os.path.basename(CANONICAL_FIGURE_REL))
        require(os.path.isfile(out_png), "Rendered PNG missing in output-dir")
        require(out_info["sha256"] == CANONICAL_FIGURE_SHA256, "Output-dir PNG hash mismatch")

        # 3. Symlink traversal sym/../repo rejected at sym BEFORE collapsing
        sym_link = os.path.join(tmp, "sym")
        os.symlink(repo_root, sym_link)
        _expect_fail(
            "sym-dotdot-repo",
            lambda: run_figure(repo_root_arg=os.path.join(sym_link, "..", os.path.basename(repo_root)), check_only=True),
        )

        # 4. Symlink output file rejected
        sym_out = os.path.join(tmp, "sym_out.png")
        os.symlink(out_png, sym_out)
        _expect_fail(
            "output-symlink",
            lambda: run_figure(
                repo_root_arg=repo_root,
                log_path_arg=os.path.join(repo_root, CANONICAL_LOG_REL),
                out_file_arg=sym_out,
            ),
        )

        # 5. Directory output target rejected
        dir_out = os.path.join(tmp, "dir_target")
        os.mkdir(dir_out)
        _expect_fail(
            "output-directory",
            lambda: run_figure(
                repo_root_arg=repo_root,
                log_path_arg=os.path.join(repo_root, CANONICAL_LOG_REL),
                out_file_arg=dir_out,
            ),
        )

        # 6. FIFO output target rejected
        fifo_out = os.path.join(tmp, "pipe.png")
        os.mkfifo(fifo_out)
        _expect_fail(
            "output-fifo",
            lambda: run_figure(
                repo_root_arg=repo_root,
                log_path_arg=os.path.join(repo_root, CANONICAL_LOG_REL),
                out_file_arg=fifo_out,
            ),
        )

        # 7. .git path rejected
        _expect_fail(
            "output-dotgit",
            lambda: run_figure(
                repo_root_arg=repo_root,
                output_dir_arg=os.path.join(repo_root, ".git"),
            ),
        )

        # 8. Protected repository file & case-insensitive alias rejected
        _expect_fail(
            "protected-readme",
            lambda: run_figure(
                repo_root_arg=repo_root,
                log_path_arg=os.path.join(repo_root, CANONICAL_LOG_REL),
                out_file_arg=os.path.join(repo_root, "README.MD"),
            ),
        )

        # 9. Surplus file inside repository rejected
        _expect_fail(
            "surplus-in-repo",
            lambda: run_figure(
                repo_root_arg=repo_root,
                log_path_arg=os.path.join(repo_root, CANONICAL_LOG_REL),
                out_file_arg=os.path.join(repo_root, "figures", "surplus.png"),
            ),
        )

        # 10. Hardlink alias to protected repository file rejected
        hl_out = os.path.join(tmp, "hl_readme.png")
        try:
            os.link(os.path.join(repo_root, "README.md"), hl_out)
        except OSError:
            hl_out = None
        if hl_out is not None:
            _expect_fail(
                "hardlink-protected",
                lambda: run_figure(
                    repo_root_arg=repo_root,
                    log_path_arg=os.path.join(repo_root, CANONICAL_LOG_REL),
                    out_file_arg=hl_out,
                ),
            )

        # 11. Preflight runs BEFORE creating missing output-dir on tampered copy with refreshed SHA256SUMS
        bad_repo = os.path.join(tmp, "bad_repo")
        shutil.copytree(
            repo_root,
            bad_repo,
            symlinks=False,
            ignore=shutil.ignore_patterns(".git", "__pycache__"),
        )
        readme_p = os.path.join(bad_repo, "README.md")
        tampered = read_regular_bytes(readme_p) + b"tampered\n"
        with open(readme_p, "wb") as fh:
            fh.write(tampered)
        new_sha = hashlib.sha256(tampered).hexdigest()
        sums_p = os.path.join(bad_repo, "SHA256SUMS")
        orig_sums = decode_strict_utf8_lf(read_regular_bytes(sums_p), label="SHA256SUMS")
        refreshed = [
            f"{new_sha}  README.md" if line.endswith("  README.md") else line
            for line in split_lf_lines(orig_sums)
        ]
        with open(sums_p, "wb") as fh:
            fh.write(("\n".join(refreshed) + "\n").encode("utf-8"))
        uncreated_dir = os.path.join(tmp, "must_not_exist")
        _expect_fail(
            "preflight-before-mkdir",
            lambda: run_figure(repo_root_arg=bad_repo, output_dir_arg=uncreated_dir),
        )
        require(not os.path.exists(uncreated_dir), "Output directory was created despite failed preflight")

    print("figure.py selftest: PASS")


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    repo_root_arg = None
    output_dir_arg = None
    check_only = False
    selftest = False
    positionals = []

    i = 0
    while i < len(args):
        arg = args[i]
        if arg == "--repo-root":
            require(i + 1 < len(args), "--repo-root requires a path")
            repo_root_arg = args[i + 1]
            i += 2
        elif arg in ("--output-dir", "-o"):
            require(i + 1 < len(args), f"{arg} requires a path")
            output_dir_arg = args[i + 1]
            i += 2
        elif arg == "--check-only":
            check_only = True
            i += 1
        elif arg == "--selftest":
            selftest = True
            i += 1
        elif arg.startswith("-"):
            raise ValueError(f"Unknown option: {arg!r}")
        else:
            positionals.append(arg)
            i += 1

    log_path_arg = None
    out_file_arg = None
    if len(positionals) == 1:
        if repo_root_arg is None and not positionals[0].endswith(".json"):
            repo_root_arg = positionals[0]
        else:
            log_path_arg = positionals[0]
    elif len(positionals) == 2:
        log_path_arg, out_file_arg = positionals
    elif len(positionals) > 2:
        raise ValueError(f"Too many positional arguments: {positionals!r}")

    if selftest:
        run_selftest(repo_root_arg)
        return

    run_figure(
        repo_root_arg=repo_root_arg,
        output_dir_arg=output_dir_arg,
        log_path_arg=log_path_arg,
        out_file_arg=out_file_arg,
        check_only=check_only,
    )


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        sys.exit(1)
