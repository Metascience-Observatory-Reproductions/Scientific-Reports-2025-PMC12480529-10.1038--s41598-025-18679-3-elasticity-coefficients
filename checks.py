"""Consistency checks on Table 2 that need no random-number generator, plus the stream searches that
back the "not reproduced" statements.  Run:  python checks.py   (needs numpy and scipy).
Imports the MATLAB randn re-implementation from replay.py."""

import json
import math
import shutil
import subprocess
from pathlib import Path

import numpy as np
from scipy.optimize import linprog

import replay as R

HERE = Path(__file__).resolve().parent
TOL = 0.005
table = R.load_table()
T = {k: np.array([float(v) for v in table[k]]) for k in R.ROWS}
z = R.matlab_randn(2000)


def minimax(zz, y):
    """smallest t such that some a + b*zz is within t of y (linear programme); returns a, b, t"""
    A, ub = [], []
    for zi, yi in zip(zz, y):
        A.append([1, zi, -1]); ub.append(yi)
        A.append([-1, -zi, -1]); ub.append(-yi)
    r = linprog([0, 0, 1], A_ub=A, b_ub=ub, bounds=[(None, None), (None, None), (0, None)])
    return r.x


print("1. One (a, b) for a whole row of 23 hours? Smallest worst-case error (printed half-step is 0.005):")
for row in R.ROWS[:4]:
    off = R.ROW_OFFSET[row]
    hours = [h for h in range(1, 24) if (row, h) not in R.UNCLAIMED]
    zz = np.array([z[off + R.SWAPPED_HOURS.get((row, h), h) - 1] for h in hours])
    a, b, t = minimax(zz, T[row][[h - 1 for h in hours]])
    print(f"   {row:12s} {len(hours)} cells: best a={a:.4f} b={b:.4f}, worst error {t:.4f}"
          + ("  (within half a printed step)" if t <= TOL else "  (more than half a printed step: two blocks used)"))

print("2. Hours 17 and 18 of alpha_t,0 and the two near misses:")
a, b = R.BLOCKS[-1][3:]
off = R.ROW_OFFSET["alpha_t,0"]
for h in (1, 14, 17, 18):
    g = a + b * z[off + h - 1]
    print(f"   hour {h:2d}: published {T['alpha_t,0'][h - 1]:.2f}, draw at its own slot gives {g:.3f} (diff {T['alpha_t,0'][h - 1] - g:+.3f})")
for h, s in ((17, 18), (18, 17)):
    g = a + b * z[off + s - 1]
    print(f"   hour {h}: draw of slot {s} gives {g:.3f} (diff {T['alpha_t,0'][h - 1] - g:+.3f})")

print("3. Hour 24 of the four rows against the block intercepts (the value a draw of 0 would give):")
last = {}
for row, h0, h1, a, b in R.BLOCKS:
    last[row] = (a, b)
for row in R.ROWS[:4]:
    a, b = last[row]
    v = T[row][23]
    print(f"   {row:12s} hour 24 = {v:.2f}; last-block a = {a}; implied draw (v-a)/b = {(v - a) / b:+.4f}")
hits = {}
for pos in range(0, 2000):
    n_ok = sum(abs(T[row][23] - (last[row][0] + last[row][1] * z[pos])) <= TOL for row in R.ROWS[:4])
    if n_ok >= 2:
        hits[pos] = n_ok
print(f"   stream positions 0-1999 where at least 2 of the four hour-24 values equal a + b*z of their row: "
      f"{sorted(hits) if hits else 'none'}")
best = max(sum(abs(T[row][23] - (last[row][0] + last[row][1] * z[(pos + k * 23) % 2000])) <= TOL
               for k, row in enumerate(R.ROWS[:4])) for pos in range(0, 1900))
print(f"   same, with the four values taken 23 draws apart (a 24th row of a 24x4 matrix): best count {best} of 4")

print("4. The alpha_t row (hours 1-24) against the stream and against the other rows:")
y = T["alpha_t"]
best = 0
for off in range(0, 2000 - 24):
    r = abs(np.corrcoef(y, z[off:off + 24])[0, 1])
    best = max(best, r)
print(f"   largest |correlation| of alpha_t with any 24 consecutive draws of positions 0-1999: {best:.2f}")
ref = [abs(np.corrcoef(T[row][:23], z[R.ROW_OFFSET[row]:R.ROW_OFFSET[row] + 23])[0, 1]) for row in R.ROWS[:4]]
print(f"   the same correlation for the four reproduced rows at their positions: {[round(float(x), 4) for x in ref]}")
print(f"   lag-1 autocorrelation of alpha_t: {np.corrcoef(y[:-1], y[1:])[0, 1]:.2f};"
      f" of the four reproduced rows: {[round(float(np.corrcoef(T[r][:23][:-1], T[r][:23][1:])[0, 1]), 2) for r in R.ROWS[:4]]}")
others = np.array([T[r] for r in R.ROWS[:4]])
print(f"   correlation of alpha_t with the four other rows: {[round(float(np.corrcoef(y, o)[0, 1]), 2) for o in others]}")
scr = json.load(open(HERE / "screen" / "table2_columns.screen.json"))
print("   saved rngdetect screen of the five rows as columns (screen/table2_columns.csv; CPU, all indexed generators and seeds):")
for h in scr["hits"]:
    print(f"      hit: column {h['family']}: {h['generator']} seed {h['seed']} stream position {h['offset']}, {h['n']} values")
print(f"      -> {len(scr['hits'])} hits, none for column a_t (alpha_t); a_tt = alpha_t,t, a_tt1 = alpha_t,t-1, a_tt2 = alpha_t,t-2, a_t0 = alpha_t,0")

print("5. Signs and ranges:")
for row in R.ROWS:
    print(f"   {row:12s} min {T[row].min():7.2f} max {T[row].max():7.2f}  negatives {int((T[row] < 0).sum())} of 24")
a, b = R.BLOCKS[4][3:]
print(f"   alpha_t,t-2 ~ {a} + {b}*z: probability of a positive value {0.5 * math.erfc(-a / b / math.sqrt(2)) :.1e}")

print("6. Are the fitted scales round square roots?  Smallest worst-case error with b fixed:")
for row, h0, h1, nm, b0 in (("alpha_t,t-2", 1, 23, "sqrt(5)", math.sqrt(5)), ("alpha_t,0", 2, 23, "sqrt(3)", math.sqrt(3))):
    off = R.ROW_OFFSET[row]
    hours = [h for h in range(h0, h1 + 1) if (row, h) not in R.UNCLAIMED]
    zz = np.array([z[off + R.SWAPPED_HOURS.get((row, h), h) - 1] for h in hours])
    yy = T[row][[h - 1 for h in hours]]
    lo, hi = (yy - b0 * zz).max(), (yy - b0 * zz).min()
    print(f"   {row}: b = {nm} = {b0:.5f}: best a = {(lo + hi) / 2:.4f}, worst error {(lo - hi) / 2:.4f}")

print("7. Published text against the PDF's text layer (needs pdftotext and sources/*.pdf):")
pdf = next(iter(sorted((HERE / "sources").glob("*.pdf"))), None)
if pdf and shutil.which("pdftotext"):
    txt = subprocess.run(["pdftotext", "-layout", str(pdf), "-"], capture_output=True, text=True).stdout
    import re
    lines = [l for l in txt.splitlines() if re.match(r"\s*α", l)]
    vals = []
    for l in lines:
        cells = re.findall(r"(?:−\s*)?\d+\.\d+", l)
        if len(cells) == 12:
            vals.append([float(c.replace("−", "-").replace(" ", "")) for c in cells])
    pdf_rows = {}
    for i, v in enumerate(vals):
        pdf_rows.setdefault(i % 5, []).extend(v)
    same = sum(pdf_rows.get(k) == list(T[R.ROWS[k]]) for k in range(5))
    print(f"   {same} of 5 rows of Table 2 in the PDF equal table2.csv ({len(vals)} rows of 12 values found in the PDF)")
else:
    print("   skipped (no PDF in sources/ or no pdftotext)")

print("8. Statistics the paper reports that Table 2 could check: none.  Table 2's values are inputs to the"
      " simulations; the text's demand-price correlation (0.44) needs the market data, which is not in the repo.")
