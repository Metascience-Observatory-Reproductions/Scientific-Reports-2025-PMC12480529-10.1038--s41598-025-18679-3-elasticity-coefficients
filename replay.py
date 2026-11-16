"""Regenerate the values of Table 2 ("Elasticity and coefficients for each time") of Choi, Im, Lee, Chung
& Lee, "Operating strategy for load service entities using flexible real-time pricing through
stochastic dual dynamic programming", Scientific Reports 15, 33576 (2025),
https://doi.org/10.1038/s41598-025-18679-3, from MATLAB's default random stream.

One stream of standard normal draws, z = randn(92, 1) after rng('default') (the Mersenne Twister seeded
with 5489, MATLAB's ziggurat transform for randn), is read in order.  Table 2 has five rows of 24
hourly values; the first four rows (alpha_t,t, alpha_t,t-1, alpha_t,t-2, alpha_t,0) take hours 1-23 from
four consecutive runs of 23 draws (stream positions 0-22, 23-45, 46-68, 69-91), each printed as
round(a + b*z, 2).  Hour 24 of each row and the whole fifth row (alpha_t) are not from the stream.

BLOCKS lists, per block: row label, first and last hour, stream position of hour 1 of that row, a, b.
The (a, b) pairs are the roundest ones (3 decimals) that reproduce every cell of the block within half
the printed step; they are fitted to the published values, not taken from the paper.  SWAPPED_HOURS
lists two cells that equal the neighbouring draw (hours 17 and 18 of alpha_t,0 swapped).  UNCLAIMED
lists the cells inside the four rows that do not reproduce.

MATLAB's randn has no public specification, so it is re-implemented below on the raw 32-bit outputs of
the Mersenne Twister (NumPy's legacy RandomState with seed 5489 supplies those); this reproduces
MATLAB's randn to about 1e-14.  replay.m uses MATLAB's own randn (or, in Octave, the same
re-implementation).

Run:  python replay.py     (needs only numpy; exits non-zero unless every claimed cell reproduces)
Writes compare.csv (every claimed cell) and not_reproduced.csv (the other cells of Table 2).
"""

import csv
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE / "table2.csv"
N_DRAWS = 92

# ---------------------------------------------------------------- MATLAB randn (ziggurat on MT19937)
# ---------------------------------------------------------------- MATLAB randn (ziggurat on MT19937)
R_TAIL = 3.6541528853610088        # start of the tail (Marsaglia & Tsang, 256 layers)


def _ziggurat_tables():
    M = 2.0 ** 52
    v = R_TAIL * math.exp(-R_TAIL ** 2 / 2) + math.sqrt(math.pi / 2) * math.erfc(R_TAIL / math.sqrt(2))
    w, k, f = [0.0] * 256, [0.0] * 256, [0.0] * 256
    x1 = R_TAIL
    w[255], f[255] = x1 / M, math.exp(-0.5 * x1 * x1)
    k[0], w[0], f[0] = int(x1 * f[255] / v * M), v / f[255] / M, 1.0
    for i in range(254, 0, -1):
        x = math.sqrt(-2 * math.log(v / x1 + f[i + 1]))
        k[i + 1], w[i], f[i] = int(x / x1 * M), x / M, math.exp(-0.5 * x * x)
        x1 = x
    k[1] = 0.0
    return w, k, f


def matlab_randn(n, seed=5489):
    """n draws of MATLAB's randn after rng('default') (seed 5489).  Per draw: two 32-bit words a, b;
    layer = (b >> 24) + 1 mod 256; mantissa = ((a >> 3) << 24 | b & 0xFFFFFF) - 2**52 (53 bits,
    signed); accepted when below the layer's bound, else a wedge test with one 53-bit uniform
    (two words) or, in the base layer, the tail algorithm (two uniforms per try)."""
    w, k, f = _ziggurat_tables()
    words = np.random.RandomState(seed).randint(0, 2 ** 32, size=int(n * 2.4) + 400, dtype=np.uint32)
    words = [int(x) for x in words]
    pos = 0

    def nxt():
        nonlocal pos
        pos += 1
        return words[pos - 1]

    def u53():
        a, b = nxt() >> 5, nxt() >> 6
        return (a * 67108864.0 + b) / 9007199254740992.0

    out = np.empty(n)
    for j in range(n):
        while True:
            a, b = nxt(), nxt()
            layer = ((b >> 24) + 1) & 255
            q = (((a >> 3) << 24) | (b & 0xFFFFFF)) - 2 ** 52
            x = q * w[layer]
            if abs(q) < k[layer]:
                break
            if layer == 0:                                   # tail
                while True:
                    xx, yy = -math.log(u53()) / R_TAIL, -math.log(u53())
                    if yy + yy >= xx * xx:
                        break
                x = (R_TAIL + xx) if q > 0 else -(R_TAIL + xx)
                break
            if f[layer] + u53() * (f[layer - 1] - f[layer]) < math.exp(-0.5 * x * x):
                break
        out[j] = x
    return out


# ---------------------------------------------------------------- the blocks
ROWS = ["alpha_t,t", "alpha_t,t-1", "alpha_t,t-2", "alpha_t,0", "alpha_t"]
ROW_OFFSET = {"alpha_t,t": 0, "alpha_t,t-1": 23, "alpha_t,t-2": 46, "alpha_t,0": 69}   # stream position of hour 1
# (row, first hour, last hour, a, b)
BLOCKS = [
    ("alpha_t,t",   1, 12, 12.979, 2.235),
    ("alpha_t,t",  13, 23, 12.975, 2.236),
    ("alpha_t,t-1", 1, 12, 1.734, 0.892),
    ("alpha_t,t-1", 13, 23, 1.733, 0.894),
    ("alpha_t,t-2", 1, 23, -13.505, 2.236),
    ("alpha_t,0",   2, 23, 8.178, 1.732),
]
# alpha_t,0 hours 17 and 18 equal the draws of each other's slot: hour h uses stream position SWAPPED[h]
SWAPPED_HOURS = {("alpha_t,0", 17): 18, ("alpha_t,0", 18): 17}
# cells of the four rows that do not reproduce (see README, "Not explained")
UNCLAIMED = {("alpha_t,0", 1): "near miss: published value is outside half the printed step of the draw at its slot",
             ("alpha_t,0", 14): "near miss: published value is outside half the printed step of the draw at its slot"}


def load_table():
    with open(DATA, encoding="utf-8", newline="") as f:
        rd = csv.reader(f)
        header = next(rd)
        assert header[0] == "Time" and len(header) == 25
        return {r[0]: r[1:] for r in rd}


def main():
    z = matlab_randn(N_DRAWS)
    table = load_table()
    out, other = [], []
    claimed = {}
    for row, h0, h1, a, b in BLOCKS:
        for h in range(h0, h1 + 1):
            if (row, h) in UNCLAIMED:
                continue
            slot = SWAPPED_HOURS.get((row, h), h)
            pos = ROW_OFFSET[row] + slot - 1
            gen = a + b * z[pos]
            txt = table[row][h - 1]
            pub = float(txt)
            claimed[(row, h)] = (pos, pub, gen, txt)
    ok = n = 0
    for row in ROWS:
        for h in range(1, 25):
            txt = table[row][h - 1]
            pub = float(txt)
            if (row, h) in claimed:
                pos, pub, gen, txt = claimed[(row, h)]
                d = pub - gen
                n += 1
                good = abs(d) <= 0.005 + 1e-9
                ok += good
                out.append({"coefficient": row, "hour": h, "stream_position": pos, "published": txt,
                            "generated": repr(float(gen)), "diff": "0" if d == 0 else f"{d:.2e}"})
            else:
                reason = UNCLAIMED.get((row, h))
                gen = ""
                if row == "alpha_t,0" and h in (1, 14):
                    blk = BLOCKS[-1]
                    gen = repr(float(blk[3] + blk[4] * z[ROW_OFFSET[row] + h - 1]))
                    d = f"{pub - float(gen):.2e}"
                else:
                    d = ""
                    reason = ("hour 24: no stream position (see checks.py)" if h == 24 else
                              "row alpha_t: not from the stream (see checks.py)")
                other.append({"coefficient": row, "hour": h, "published": txt, "generated_at_slot": gen,
                              "diff": d, "reason": reason})
    with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, ["coefficient", "hour", "stream_position", "published", "generated", "diff"])
        w.writeheader()
        w.writerows(out)
    with open(HERE / "not_reproduced.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, ["coefficient", "hour", "published", "generated_at_slot", "diff", "reason"])
        w.writeheader()
        w.writerows(other)
    per_row = {}
    for r in out:
        per_row.setdefault(r["coefficient"], [0, 0])
        per_row[r["coefficient"]][1] += 1
        per_row[r["coefficient"]][0] += abs(float(r["published"]) - float(r["generated"])) <= 0.005 + 1e-9
    for row, (k, m) in per_row.items():
        print(f"{row}: {k} of {m} cells reproduced")
    print(f"{len(other)} of {len(ROWS) * 24} cells of Table 2 are not reproduced (not_reproduced.csv)")
    print(f"{ok} of {n} claimed cells reproduced.")
    return 0 if ok == n else 1


if __name__ == "__main__":
    sys.exit(main())
