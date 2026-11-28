"""Overlay the generated values on Figure 6b of the article PDF.

Left: the figure as published. Right: the same crop with
  - a red ring around every point that replay.py reproduces (the "Raw Phase" dots, and the
    vertices of the "Processed Phase" line),
  - a black + at the generated value (phase = -3.6 + 7.2 u or -0.1 + 0.25 u), at the point's own
    package index and the generated value's position on the phase axis,
  - a grey ring around every extracted point that is not reproduced,
  - a label per reproduced group with its draws and constants.
Writes overlays/figure_6_overlay.png. Needs PyMuPDF, NumPy and matplotlib. Run extract_figure_points.py
and replay.py first (they write the points CSV, axis_calibration.txt and compare.csv).
"""
import csv
from pathlib import Path

import fitz
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.3390--s20144025.pdf"
POINTS = HERE / (HERE.name + ".csv")
OUT = HERE / "overlays"
ZOOM = 6          # render scale, pixels per pt
TOL = 0.004       # rad, as in replay.py
PAGE = 7          # 0-based: page 8
CLIP = fitz.Rect(277, 100, 508, 258)

cal = dict(line.split() for line in (HERE / "axis_calibration.txt").read_text().splitlines())
rad_per_pt, rad_at_0 = float(cal["y_rad_per_pt"]), float(cal["y_rad_at_0pt"])
pt_of_rad = lambda v: (v - rad_at_0) / rad_per_pt     # inverse of the axis calibration

gen = {r["point"]: r for r in csv.DictReader(open(HERE / "compare.csv"))}
pts = []
for r in csv.DictReader(open(POINTS)):
    g = gen[r["point"]]
    d = float(g["published"]) - float(g["generated"])
    pts.append({"x": float(r["x_pt"]), "y": float(r["y_pt"]), "series": r["series"],
                "ok": abs(d) <= TOL and r["point"] != "1", "d": d,
                "y_gen": pt_of_rad(float(g["generated"]))})
ok = [p for p in pts if p["ok"]]
bad = [p for p in pts if not p["ok"]]

pix = fitz.open(PDF)[PAGE].get_pixmap(matrix=fitz.Matrix(ZOOM, ZOOM), clip=CLIP)
img = np.frombuffer(pix.samples, np.uint8).reshape(pix.h, pix.w, pix.n)[..., :3]
ext = [CLIP.x0, CLIP.x1, CLIP.y1, CLIP.y0]

OUT.mkdir(exist_ok=True)
w_in, h_in = 6.6, 6.6 * CLIP.height / CLIP.width + 1.1
fig, axes = plt.subplots(1, 2, figsize=(2 * w_in, h_in), dpi=170)
for ax in axes:
    ax.imshow(img, extent=ext, interpolation="lanczos")
    ax.set_xlim(CLIP.x0, CLIP.x1)
    ax.set_ylim(CLIP.y1, CLIP.y0)
    ax.axis("off")
axes[0].set_title("Figure 6 (panel b) as published", fontsize=11)
n_raw = sum(p["series"].startswith("raw") for p in ok)
n_raw_all = sum(p["series"].startswith("raw") for p in pts)
axes[1].set_title(f"Figure 6b: {len(ok)} of {len(pts)} points reproduced by MATLAB rand, rng('default')",
                  fontsize=10)
ax = axes[1]
xy = lambda rows, k="y": ([p["x"] for p in rows], [p[k] for p in rows])
ax.scatter(*xy(bad), s=34, facecolors="none", edgecolors="0.5", linewidths=0.7, zorder=3)
ax.scatter(*xy(ok), s=30, facecolors="none", edgecolors="#d62728", linewidths=0.5, zorder=3)
ax.scatter(*xy(ok, "y_gen"), s=9, marker="+", color="black", linewidths=0.5, zorder=4)
box = dict(boxstyle="round,pad=0.2", fc="white", ec="#d62728", lw=0.5, alpha=0.95)
ax.annotate("Raw Phase: 4 series x 99 dots, draws 5646-6041\n-3.6 + 7.2 u", (345, 106.5), ha="center", va="center",
            fontsize=6.5, color="#d62728", bbox=box)
ax.annotate("Processed Phase: draws 6042-6140\n-0.1 + 0.25 u", (460, 106.5), ha="center", va="center",
            fontsize=6.5, color="#d62728", bbox=box)
handles = [
    Line2D([], [], ls="", marker="o", mfc="none", mec="#d62728", label="published point, reproduced"),
    Line2D([], [], ls="", marker="+", color="black", label="generated value"),
    Line2D([], [], ls="", marker="o", mfc="none", mec="0.5", label="extracted point, not reproduced"),
]
fig.legend(handles=handles, loc="lower center", ncol=3, fontsize=8, frameon=False)
fig.text(0.5, 0.045, f"largest |published - generated| in this figure: {max(abs(p['d']) for p in ok):.4f} rad",
         ha="center", fontsize=7.5, color="0.3")
fig.subplots_adjust(left=0.01, right=0.99, top=0.92, bottom=0.1, wspace=0.03)
fig.savefig(OUT / "figure_6_overlay.png")
plt.close(fig)
print("wrote overlays/figure_6_overlay.png:", len(ok), "of", len(pts), "points reproduced")
