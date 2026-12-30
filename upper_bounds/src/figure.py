"""Four-panel diagnostic figure. All plotted values come from witnesses/verification_log.json,
the optimal values listed in EXACT, the verified 3D published table SRC and the timings in TIME.
usage: figure.py [log.json out.png]"""
import io, json, os, sys
from fractions import Fraction as Fr
import numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(H)
sys.path.insert(0, os.path.join(REPO, 'verifier'))
from verify_discrepancy import load_points

log = json.load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(H, 'witnesses/verification_log.json')))['results']
out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(REPO, 'figures/star_discrepancy_breakthrough.png')

BLUE, ORANGE, AQUA, INK, SEC, GRID, AXIS = '#257de0', '#f47230', '#00b894', '#191919', '#666666', '#e7e7e7', '#c2c2c2'
plt.rcParams.update({
    'font.family': 'sans-serif',
    'font.sans-serif': ['Helvetica Neue', 'Arial', 'DejaVu Sans'],
    'font.size': 10,
    'axes.edgecolor': AXIS,
    'axes.labelcolor': SEC,
    'xtick.color': SEC,
    'ytick.color': SEC,
    'text.color': INK,
    'axes.linewidth': .8,
    'mathtext.fontset': 'dejavusans',
    'axes.unicode_minus': False,
})

fig, ax = plt.subplots(2, 2, figsize=(14.4, 11.4))
fig.subplots_adjust(left=.06, right=.975, top=.90, bottom=.065, wspace=.17, hspace=.36)
LX = {'C': -.122}

def prep(a, tag, title, sub):
    a.set_axisbelow(True); a.grid(True, color=GRID, lw=.8)
    for s in ('top', 'right'): a.spines[s].set_visible(False)
    a.tick_params(length=0, pad=5)
    a.text(LX.get(tag, 0), 1.095, f'{tag}   {title}', transform=a.transAxes, fontsize=13, fontweight='bold', va='bottom')
    a.text(LX.get(tag, 0), 1.03, sub, transform=a.transAxes, fontsize=9.8, color=SEC, va='bottom')

ring = dict(mec='white', mew=1.5)
fig.text(.06, .967, 'Star discrepancy of N points in three dimensions: exact optima and verified upper bounds', fontsize=16.5, fontweight='bold')

# Panel A: Exact optimal values N = 1..13 + CDKP d = 3 conjecture lower bound
a = ax[0, 0]
prep(a, 'A', 'Exact optimal values, N = 1 to 13', 'Optimal discrepancy times N. Values for N = 9 to 13 rest on exhaustive certificates over all rank orders.')
EXACT = {
    1: .6823278038280193, 2: .4238537990697833, 3: .3445353369364909, 4: .3038394676937450,
    5: .2618165507992751, 6: .2325761422574625, 7: .2089584795188048, 8: 3 / 16,
    9: 14 / 81, 10: .16, 11: .145784453406385, 12: .137964682460683, 13: .129480712164598,
}
x = np.array(list(EXACT)); y = x * np.array(list(EXACT.values()))
a.plot(x, y, color=AXIS, lw=1.5, zorder=2)
a.plot(x[:8], y[:8], 'o', ms=9, color=BLUE, **ring, zorder=4, label='CDKP (Table 5), N = 1 to 8')
a.plot(x[8:], y[8:], 'D', ms=9, color=ORANGE, **ring, zorder=4, label='New exact optima, N = 9 to 13')
a.plot([8, 13.6], [1.5, 1.5], color=SEC, lw=1.5, ls=(0, (6, 4)), zorder=3)
a.text(13.65, 1.462, 'CDKP proved (N >= 8):  N D* >= 3/2', ha='right', va='top', color=SEC, fontsize=9.2)
a.annotate('N = 7: 1.4627,\nbelow 3/2', (7, y[6]), (5.6, 1.63), ha='center', color=INK, fontsize=9.3, arrowprops=dict(arrowstyle='-', color=SEC, lw=.8, shrinkB=6))
a.annotate('N = 8: exactly 3/2\nD* = 3/16', (8, 1.5), (6.55, 1.18), ha='center', fontsize=9.3, arrowprops=dict(arrowstyle='-', color=SEC, lw=.8, shrinkB=6))
for n, t, dx, dy in (
    (9, '14/81', -.12, .07),
    (10, '4/25', -.1, .07),
    (11, '0.145784...', .08, -.062),
    (12, '0.137965...', -.35, .065),
    (13, '0.129481...', .02, .065),
):
    a.text(n + dx, EXACT[n] * n + dy, t, ha='center', va='center', fontsize=9.2)
a.set_xlim(.4, 13.8); a.set_ylim(.6, 1.85); a.set_xticks(range(1, 14))
a.set_xlabel('Number of points N'); a.set_ylabel('N times optimal discrepancy')
a.legend(loc='lower right', frameon=False, fontsize=9.5, bbox_to_anchor=(1, .02))

# Panel B: Verified upper bounds N = 9..100 against verified 3D published tables
b = ax[0, 1]
prep(b, 'B', 'Verified upper bounds, N = 9 to 100', 'Discrepancy times N for exact rational sets. Labels: reduction vs. published 3D table.')
ns = [9, 10, 11, 12, 13, 16, 20, 25, 32, 40, 50, 64, 100]
mine = {n: float(Fr(log[str(n)]['verifier_output']['exact_D'])) for n in ns}
SRC = {
    'OpenEvolve README (3D)': ('s', {9: .1758, 10: .1637, 11: .1529, 12: .1440, 13: .1335, 16: .1207}),
    'PNAS 2025, Table 2': ('^', {25: .08335, 32: .07085, 40: .05988, 50: .04979}),
    'Kronecker 2026, Table 1': ('v', {20: .1202}),
    'arXiv:2511.10496, Table 4': ('P', {100: .03740}),
}
base = {n: v for _, d in SRC.values() for n, v in d.items()}
for n in ns:
    if n in base:
        b.plot([n, n], [n * mine[n], n * base[n]], color=AXIS, lw=1.2, zorder=2)
for k, (m, d) in SRC.items():
    b.plot(list(d), [n * v for n, v in d.items()], m, ms=9.5, color=ORANGE, **ring, ls='none', zorder=4, label=k)
b.plot(ns, [n * mine[n] for n in ns], 'o-', lw=2, ms=8.5, color=BLUE, mec='white', mew=1.5, zorder=5, label='This work (exact, verified)')
for n in (20, 25, 32, 40, 50, 100):
    b.text(n, n * mine[n] - .10, f'-{100 * (1 - mine[n] / base[n]):.1f}%', ha='center', va='top', fontsize=9.2)
b.text(64, 64 * mine[64] - .10, 'no 3D\ntable', ha='center', va='top', fontsize=8.5, color=SEC, linespacing=1.15)
b.set_xscale('log'); b.set_xlim(8.3, 114); b.set_ylim(1.4, 3.95)
b.set_xticks([9, 10, 12, 16, 20, 25, 32, 40, 50, 64, 100])
b.set_xticklabels(['9', '10', '12', '16', '20', '25', '32', '40', '50', '64', '100'])
b.minorticks_off(); b.set_xlabel('Number of points N (log scale)'); b.set_ylabel('N times discrepancy')
h, l = b.get_legend_handles_labels()
b.legend(h[-1:] + h[:-1], l[-1:] + ['Published: ' + q for q in l[:-1]], loc='upper left', frameon=False, fontsize=9.2)

# Panel C: Runtime comparison
c = ax[1, 0]
prep(c, 'C', 'Time to settle one size', 'Single-thread CPU seconds to generate a full lower-bound certificate, against the published solver time.')
TIME = [
    ('N = 8, published', 1569728., 0),
    ('N = 8, published,\ngeneral position', 518.98, 0),
    ('N = 8', .0005, 1), ('N = 9', .079, 1), ('N = 10', .89, 1),
    ('N = 11', .6549, 1), ('N = 12', 14.7742, 1), ('N = 13', 36.6065, 1),
]
txt = ['1,569,728 s (18.2 days)', '519 s', '0.0005 s', '0.079 s', '0.89 s', '0.65 s', '14.8 s', '36.6 s']
for i, ((lab, v, w), t) in enumerate(zip(TIME, txt)):
    y0 = len(TIME) - i - (w * .6)
    c.plot([1e-4, v], [y0, y0], color=BLUE if w else ORANGE, lw=9, solid_capstyle='butt', zorder=3)
    c.text(v * 1.7 if v < 1e6 else v / 1.7, y0 + (0 if v < 1e6 else .5), t, va='center', ha='left' if v < 1e6 else 'right', fontsize=9.3)
ys = [len(TIME) - i - (t[2] * .6) for i, t in enumerate(TIME)]
c.set_yticks(ys); c.set_yticklabels([t[0] for t in TIME]); c.set_xscale('log')
c.set_xlim(1e-4, 1e7); c.set_ylim(-.35, 8.9); c.grid(False, axis='y')
c.set_xlabel('Seconds (log scale, bars start at 0.0001)')
c.set_xticks([10.**k for k in range(-4, 8, 2)])
c.set_xticklabels(['0.0001', '0.01', '1', '100', '10,000', '1,000,000']); c.minorticks_off()
yy = ys[2]
c.annotate('', (1569728 / 1.02, yy), (.0005 * 90, yy), arrowprops=dict(arrowstyle='<->', color=SEC, lw=1))
c.text(.05 * 8000, yy + .22, 'factor of about 3 x 10$^9$ at N = 8', ha='center', va='bottom', fontsize=9.8, fontweight='bold')
c.legend(handles=[
    Line2D([], [], color=BLUE, lw=7, label='Layered branch and bound'),
    Line2D([], [], color=ORANGE, lw=7, label='CDKP (reported)'),
], loc='lower right', frameon=False, fontsize=9.5, bbox_to_anchor=(1, .0))
c.text(.985, .43, 'Different hardware and tasks.\nThe published run also finds the optimum;\nthe new runs certify a given value.\nReplay time is not included.', transform=c.transAxes, ha='right', va='top', fontsize=8.9, color=SEC, linespacing=1.4, bbox=dict(fc='white', ec='none', pad=2))
bx = c.get_position(); c.set_position([bx.x0 + .045, bx.y0, bx.width - .045, bx.height])
for q in c.texts[-1:]: q.set_zorder(5)

# Panel D: Four tight boxes of optimal N = 9 set (D* = 14/81)
d = ax[1, 1]
n, _, m, p = load_points(os.path.join(H, 'witnesses/N009.json') if os.path.exists(os.path.join(H, 'witnesses/N009.json')) else os.path.join(H, 'witnesses/N009.txt'))
P = np.array([[v / m for v in q] for q in p])
G = [[0, *sorted(P[:, k])] for k in range(3)]
x6, x8, y7, y8, z8 = G[0][6], G[0][8], G[1][7], G[1][8], G[2][8]; T = Fr(14, 81)
X = [sorted({0, m, *q}) for q in zip(*p)]
for r, s, h in (((6, 8, 8), 1, 6), ((8, 7, 8), 1, 6), ((6, 7, 8), 0, 2), ((8, 8, 8), 0, 4)):
    q = [X[k][r[k]] for k in range(3)]; vol = Fr(q[0] * q[1] * q[2], m**3)
    cnt = sum(all(t[k] <= q[k] if s else t[k] < q[k] for k in range(3)) for t in p)
    assert cnt == h and (Fr(cnt, 9) - vol if s else vol - Fr(cnt, 9)) == T, (r, cnt)
prep(d, 'D', 'Four tight boxes of an optimal 9-point set, D* = 14/81', f'Projection on the first two axes. All four boxes share the third side {z8:.4f}; one point lies above it.')
d.add_patch(plt.Rectangle((0, 0), x8, y8, fc=BLUE, alpha=.05, lw=0))
d.add_patch(plt.Rectangle((0, 0), x6, y7, fc=BLUE, alpha=.07, lw=0))
for w, h, col, ls in ((x6, y8, ORANGE, '-'), (x8, y7, ORANGE, '-'), (x6, y7, BLUE, (0, (5, 3))), (x8, y8, BLUE, (0, (5, 3)))):
    o = .0045 if col == ORANGE else -.0045
    d.plot([0, w + o, w + o], [h + o, h + o, 0], color=col, lw=2, ls=ls, zorder=3)
inb = P[:, 2] <= z8 + 1e-12
d.scatter(P[inb, 0], P[inb, 1], s=85, color=INK, ec='white', lw=1.5, zorder=6)
d.scatter(P[~inb, 0], P[~inb, 1], s=75, fc='white', ec=INK, lw=1.6, zorder=6)
for (px, py, pz) in P:
    left = px > .9
    d.annotate(f'{pz:.4f}' if pz < .01 else f'{pz:.3f}', (px, py), (0 if left else 8, 5 if py < .05 else -18 if left else -11),
               textcoords='offset points', fontsize=8.5, color=SEC, ha='center' if left else 'left', zorder=7, bbox=dict(fc='white', ec='none', pad=.6, alpha=.75))
bb = dict(fc='white', ec='none', pad=1.5, alpha=.9)
for (cx, cy), t, off, ha in (
    ((x6, y8), 'closed, holds 6', (-8, 11), 'right'),
    ((x8, y7), 'closed,\nholds 6', (6, 11), 'left'),
    ((x6, y7), 'open, holds 2', (-9, -16), 'right'),
    ((x8, y8), 'open, holds 4', (8, 11), 'center'),
):
    d.annotate(t, (cx, cy), off, textcoords='offset points', fontsize=9.3, ha=ha, zorder=8, bbox=bb)
d.set_xlim(-.015, 1.03); d.set_ylim(-.015, 1.03); d.set_xticks(np.arange(0, 1.01, .2)); d.set_yticks(np.arange(0, 1.01, .2))
d.set_xlabel('First coordinate'); d.set_ylabel('Second coordinate')
d.legend(handles=[
    Line2D([], [], color=ORANGE, lw=2, label='Closed box, too many points'),
    Line2D([], [], color=BLUE, lw=2, ls=(0, (5, 3)), label='Open box, too few points'),
    Line2D([], [], marker='o', ls='none', color=INK, ms=8, label='Point (label: third coordinate)'),
    Line2D([], [], marker='o', ls='none', mfc='white', mec=INK, ms=8, label='Point above the shared side'),
], loc='upper left', frameon=False, fontsize=9.2, bbox_to_anchor=(1.01, 1.0))
d.text(1.03, .50, 'The volumes multiply in pairs:\n$V_{68}\\,V_{87} = V_{67}\\,V_{88}$, so\n$(6/9 - D)^2$\n$= (2/9 + D)(4/9 + D)$,\nwhich gives D = 14/81.', transform=d.transAxes, fontsize=10.2, va='top', linespacing=1.6)
bx = d.get_position(); d.set_position([bx.x0, bx.y0, bx.width * .66, bx.height])

for t in fig.findobj(matplotlib.text.Text):
    assert not {'\u2013', '\u2014', '\u2212'} & set(t.get_text()), t.get_text()

os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
buf = io.BytesIO()
fig.savefig(buf, format='png', dpi=170, facecolor='white')
buf.seek(0)
try:
    from PIL import Image
    im = Image.open(buf).convert('RGB')
    q = im.quantize(colors=256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
    q.save(out, format='PNG', optimize=True, compress_level=9)
except ImportError:
    with open(out, 'wb') as f:
        f.write(buf.getvalue())
print(out, os.path.getsize(out))
