"""Read the plotted points of Figure 6b (page 8 of the article PDF) and write the points CSV.

Reads sources/10.3390--s20144025.pdf with PyMuPDF:
  * "Raw Phase": the cyan dots (fill 0, 0.75, 0.94) right of the polar plot, in the order the
    PDF draws them (four runs, left to right); the legend marker, drawn last, is left out;
  * "Processed Phase": the vertices of the red polyline;
  * axis calibration: the tick marks of the left axis (y: -4, -2, 0, 2, 4 rad) and the bottom
    axis (x: 0, 200, ..., 1000 package index). The tick labels are drawn as graphics, not text,
    so their values are entered below from the printed figure.
Output: Sensors-2020-PMC7412096-10.3390--s20144025-wifi-csi-raw-phase.csv
"""
import csv
import sys
from pathlib import Path

import fitz
import numpy as np

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.3390--s20144025.pdf"
OUT = HERE / (HERE.name + ".csv")
PAGE = 7                      # 0-based: page 8
Y_TICK_VALUES = [-4, -2, 0, 2, 4]
X_TICK_VALUES = [0, 200, 400, 600, 800, 1000]


def is_cyan(f):
    return f and abs(f[0]) < 0.01 and abs(f[1] - 0.75) < 0.02 and abs(f[2] - 0.94) < 0.02


def main():
    page = fitz.open(PDF)[PAGE]
    dr = page.get_drawings()
    # --- axis ticks of panel (b): left axis ticks are 1.98 pt wide, 0.3 pt high, at x0 ~ 312.75
    yt = sorted(((r.y0 + r.y1) / 2) for r in (d["rect"] for d in dr)
                if abs(r.x0 - 312.75) < 0.1 and abs(r.width - 1.98) < 0.05 and abs(r.height - 0.3) < 0.05)
    xt = sorted(((r.x0 + r.x1) / 2) for r in (d["rect"] for d in dr)
                if abs(r.y0 - 228.09) < 0.1 and abs(r.height - 1.98) < 0.05 and r.width < 0.35)
    yt = sorted(set(round(v, 3) for v in yt), reverse=True)   # page y, largest first = value -4
    xt = sorted(set(round(v, 3) for v in xt))
    assert len(yt) == 5 and len(xt) == 6, (yt, xt)
    # y: page y grows downward; value -4 is the largest y
    ycal = np.polyfit(yt, Y_TICK_VALUES, 1)             # rad = ycal[0] * y_pt + ycal[1]
    xcal = np.polyfit(xt, X_TICK_VALUES, 1)
    print("y ticks (pt, -4..4 rad order):", yt, "  rad per pt: %.5f" % ycal[0])
    print("x ticks (pt, 0..1000 order):", xt, "  index per pt: %.4f" % xcal[0])

    raw = []
    for d in dr:
        if is_cyan(d.get("fill")):
            r = d["rect"]
            cx, cy = (r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2
            if cx > 300:                                       # panel (b); panel (a) is the polar plot
                raw.append((cx, cy))
    # series: the PDF draws four runs, each left to right; a new run starts when x steps back
    series, s = [], 1
    for i, (cx, cy) in enumerate(raw):
        if i and cx < raw[i - 1][0] - 1:
            s += 1
        series.append(s)

    # the fifth run is a single dot: the "Raw Phase" legend marker, drawn after the four series
    assert series.count(5) == 1 and series[-1] == 5, "unexpected run structure"
    print("legend marker dropped at", raw[-1])
    raw, series = raw[:-1], series[:-1]
    print("raw dots:", len(raw))

    line = None
    for d in dr:
        c = d.get("color")
        if c and c[0] > 0.99 and c[1] < 0.01 and not d.get("fill") and len(d["items"]) == 98:
            pts = [d["items"][0][1]] + [it[2] for it in d["items"]]
            line = [(q.x, q.y) for q in pts]
    assert line and len(line) == 99
    rows = []
    for (cx, cy), s in zip(raw, series):
        rows.append((f"raw_phase_{s}", cx, cy))
    for cx, cy in line:
        rows.append(("processed_phase", cx, cy))
    with open(OUT, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["point", "series", "package_index", "x_pt", "y_pt", "phase_rad"])
        for i, (name, cx, cy) in enumerate(rows, 1):
            idx = float(np.polyval(xcal, cx))
            w.writerow([i, name, int(round(idx / 10.0)) * 10, f"{cx:.4f}", f"{cy:.4f}",
                        f"{float(np.polyval(ycal, cy)):.6f}"])
    print("wrote", OUT.name, len(rows), "points")
    # axis calibration for the other scripts
    (HERE / "axis_calibration.txt").write_text(
        "y_rad_per_pt %.8f\ny_rad_at_0pt %.8f\nx_index_per_pt %.8f\nx_index_at_0pt %.8f\n"
        % (ycal[0], ycal[1], xcal[0], xcal[1]))


if __name__ == "__main__":
    sys.exit(main())
