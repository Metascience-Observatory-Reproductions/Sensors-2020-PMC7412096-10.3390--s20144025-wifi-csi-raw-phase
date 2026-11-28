"""Consistency checks for the Figure 6b reproduction. Needs compare.csv (run replay.py first)
and, for check 6, sources/10.3390--s20144025.pdf."""
import csv
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
TOL = 0.004
rows = list(csv.DictReader(open(HERE / "compare.csv")))
pts = list(csv.DictReader(open(HERE / (HERE.name + ".csv"))))
pub = np.array([float(r["published"]) for r in rows])
gen = np.array([float(r["generated"]) for r in rows])
draw = np.array([int(r["draw"]) for r in rows])
ser = np.array([r["series"] for r in rows])
idx = np.array([int(r["package_index"]) for r in rows])
claimed = np.array([r["point"] != "1" for r in rows])
raw = np.array([s.startswith("raw") for s in ser])
S = np.random.RandomState(5489).random_sample(6141)

print("1. Reproduction within the PDF's coordinate resolution")
for name, m in [("raw phase", raw & claimed), ("processed phase", ~raw)]:
    d = pub[m] - gen[m]
    print(f"   {name}: {int((np.abs(d) <= TOL).sum())} of {int(m.sum())} within {TOL} rad; "
          f"mean offset {d.mean():+.4f} rad ({d.mean() / -0.07107:+.3f} pt), s.d. {d.std():.4f} rad, "
          f"largest {np.abs(d).max():.4f} rad")
print(f"   chance of one raw point inside the tolerance: {2 * TOL / 7.2:.1e}; "
      f"one processed point: {2 * TOL / 0.25:.1e}")

print("2. Constants recovered by a free fit (phase = a + b * u over the matched draws)")
for name, m in [("raw phase", raw & claimed), ("processed phase", ~raw)]:
    b, a = np.polyfit(S[draw[m]], pub[m], 1)
    print(f"   {name}: a = {a:+.4f}, b = {b:.4f}, so the range is [{a:+.4f}, {a + b:+.4f}]; "
          f"the generator constants are {'-3.6, 7.2' if name.startswith('raw') else '-0.1, 0.25'}")

print("3. Stream layout")
for s in ["raw_phase_1", "raw_phase_2", "raw_phase_3", "raw_phase_4", "processed_phase"]:
    m = (ser == s) & claimed
    print(f"   {s}: {int(m.sum())} points, package index {idx[m].min()}-{idx[m].max()}, "
          f"draws {draw[m].min()}-{draw[m].max()}, contiguous: {bool((np.diff(np.sort(draw[m])) == 1).all())}")
print("   draws 0-5645 are not used by any point of Figure 6b; the next draw after the last one used is 6141")

print("4. Range of the plotted raw phases versus the paper's '[0, 2*pi]'")
p = pub[raw & claimed]
print(f"   min {p.min():+.3f}, max {p.max():+.3f} rad, width {p.max() - p.min():.2f} rad (2*pi = {2 * np.pi:.2f}); "
      f"{(p < 0).mean() * 100:.0f}% of the dots are negative")

print("5. Control: best run of matches at any offset for other seeds (raw series 2, 99 dots, tolerance as above)")
target = pub[(ser == "raw_phase_2")]
best = {}
for seed in list(range(0, 40)) + [5489]:
    X = np.random.RandomState(seed).random_sample(12000)
    G = -3.6 + 7.2 * np.lib.stride_tricks.sliding_window_view(X, len(target))
    # allow the constant offset seen in check 1
    m = (np.abs(G - target - 0.0015) <= TOL).sum(axis=1)
    best[seed] = (int(m.max()), int(m.argmax()))
others = [v[0] for k, v in best.items() if k != 5489]
print(f"   seed 5489: {best[5489][0]} of {len(target)} at offset {best[5489][1]}; "
      f"40 other seeds (0-39): best {max(others)} of {len(target)}")

print("6. Panel (a), the polar plot: no direct match with the same stream")
pdf = HERE / "sources" / "10.3390--s20144025.pdf"
if pdf.exists():
    import fitz
    page = fitz.open(pdf)[7]
    dr = page.get_drawings()
    cx = cy = None
    for d in dr:
        f = d.get("fill")
        if f and abs(f[0] - 0.874) < 0.002 and len(d["items"]) == 222:
            cx, cy = (d["rect"].x0 + d["rect"].x1) / 2, (d["rect"].y0 + d["rect"].y1) / 2
    dots = []
    for d in dr:
        f = d.get("fill")
        if f and abs(f[0]) < 0.01 and abs(f[1] - 0.75) < 0.02 and abs(f[2] - 0.94) < 0.02 and d["rect"].x1 < 300:
            dots.append(((d["rect"].x0 + d["rect"].x1) / 2, (d["rect"].y0 + d["rect"].y1) / 2))
    dots = np.array(dots)
    theta = np.mod(np.arctan2(cy - dots[:, 1], dots[:, 0] - cx), 2 * np.pi)
    rho = np.hypot(dots[:, 0] - cx, dots[:, 1] - cy)
    X = np.random.RandomState(5489).random_sample(30000)
    L = 60
    W = np.lib.stride_tricks.sliding_window_view(X, L)
    Wz = (W - W.mean(1, keepdims=True)) / W.std(1, keepdims=True)
    top = 0.0
    for v in (theta, rho):
        for s0 in range(0, len(v) - L + 1, 20):
            z = (v[s0:s0 + L] - v[s0:s0 + L].mean()) / v[s0:s0 + L].std()
            top = max(top, float(np.abs(Wz @ z / L).max()))
    print(f"   {len(dots)} polar dots; largest |correlation| of any 60-dot stretch (angle or radius) with any 60 draws "
          f"of the first 30,000: {top:.2f} (a reproduced stretch would give about 1.00)")
else:
    print("   (sources/10.3390--s20144025.pdf not present: skipped)")
