"""Regenerate the plotted points of Figure 6b with NumPy and compare them with the PDF.

Seeds RandomState(5489) once (MATLAB's default stream; random_sample == rand), then:
  * raw phase, series 1-4, package index 10, 20, ..., 990: draws 5646-6041, in column order:
        phase = -3.6 + 7.2 * u
  * processed phase, package index 10, ..., 990: draws 6042-6140:
        phase = -0.1 + 0.25 * u
The published values are the dot / line-vertex positions read from the article PDF
(extract_figure_points.py) and converted to radians with the axis ticks. The PDF stores
coordinates in steps of 0.06 pt, so a point is "reproduced" when it lies within 0.004 rad
(0.057 pt) of the generated value. Point 1 (a second dot at package index 10) is listed in
compare.csv but is not claimed.
Writes compare.csv; exits non-zero unless every claimed point is reproduced.
"""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
POINTS = HERE / (HERE.name + ".csv")
TOL = 0.004                # rad
NOT_CLAIMED = {1}          # point numbers listed but not claimed (see README, "Not explained")
START = 5646               # first draw of raw phase, series 1
N_PER_SERIES = 99

u = np.random.RandomState(5489).random_sample(START + 4 * N_PER_SERIES + N_PER_SERIES)


def generate(series, package_index):
    j = package_index // 10 - 1
    if series.startswith("raw_phase_"):
        s = int(series.rsplit("_", 1)[1])
        k = START + N_PER_SERIES * (s - 1) + j
        return k, -3.6 + 7.2 * u[k]
    k = START + 4 * N_PER_SERIES + j
    return k, -0.1 + 0.25 * u[k]


rows = list(csv.DictReader(open(POINTS)))
out, bad, n_ok, n_claimed, worst = [], [], 0, 0, 0.0
for r in rows:
    pt, idx = int(r["point"]), int(r["package_index"])
    pub = float(r["phase_rad"])
    k, gen = generate(r["series"], idx)
    d = pub - gen
    claimed = pt not in NOT_CLAIMED
    if claimed:
        n_claimed += 1
        worst = max(worst, abs(d))
        if abs(d) <= TOL:
            n_ok += 1
        else:
            bad.append(pt)
    out.append([pt, r["series"], idx, k, repr(pub), repr(float(gen)), f"{d:.2e}"])

with open(HERE / "compare.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["point", "series", "package_index", "draw", "published", "generated", "diff"])
    w.writerows(out)

print(f"{len(rows) - n_claimed} point(s) listed but not claimed (point {sorted(NOT_CLAIMED)})")
print(f"largest |published - generated| among claimed points: {worst:.4f} rad (tolerance {TOL} rad)")
print(f"{n_ok} of {n_claimed} claimed points reproduced within {TOL} rad by RandomState(5489) draws 5646-6140")
sys.exit(0 if n_ok == n_claimed else 1)
