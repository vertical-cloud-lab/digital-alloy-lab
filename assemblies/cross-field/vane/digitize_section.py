"""Digitize the W501FC row-1 vane's mean section from EPRI report 1011622, Fig. 2-5 (CFD mesh at the mean section).

    python digitize_section.py [--pdf /tmp/e2src/epri_1011622.pdf]

The report is EPRI's free public download (https://restservice.epri.com/publicdownload/000000000001011622/0/Product);
it is read from /tmp and never committed. The airfoil is the hole in the left panel's C-grid. Its scale comes two
independent ways, both stated in the same report:

1. the pitch: 32 single-vane segments (sec. 1) on the stated stage-1 nozzle mean diameter ((66.61 + 79.70) / 2 in,
   Table 2-1), against the C-grid's periodic width at the inlet (one pitch, measured in pixels);
2. the surface lengths: Fig. 2-7 plots the film coefficient against distance along the airfoil at the mean diameter,
   from -9.8 in (pressure side) to +11.8 in (suction side), so the perimeter is 21.6 in.

Writes ``psm-gtop7-abd900-am-row1-vane/section_mean.csv`` (x axial, y tangential, mm, leading edge at the origin) and
``section_mean.json`` (scales, their agreement, chord, axial chord, angles).
"""
import argparse
import json
import math
import os
import subprocess
import tempfile

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "psm-gtop7-abd900-am-row1-vane")
URL = "https://restservice.epri.com/publicdownload/000000000001011622/0/Product"
HUB_D_IN, TIP_D_IN, N_VANES = 66.61, 79.70, 32
PS_IN, SS_IN = 9.8, 11.8          # Fig. 2-7 axis ends (read off the plot, +-0.2 in)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pdf", default="/tmp/e2src/epri_1011622.pdf")
    a = ap.parse_args()
    if not os.path.exists(a.pdf):
        os.makedirs(os.path.dirname(a.pdf), exist_ok=True)
        subprocess.run(["curl", "-fsSL", "-A", "Mozilla/5.0", "-o", a.pdf, URL], check=True)
    tmp = tempfile.mkdtemp()
    subprocess.run(["pdfimages", "-f", "33", "-l", "33", "-png", a.pdf, os.path.join(tmp, "fig")], check=True)
    im = np.asarray(Image.open(os.path.join(tmp, "fig-000.png")).convert("RGB")).astype(int)
    left = im[:, : im.shape[1] // 2]
    r, g, b = left[..., 0], left[..., 1], left[..., 2]
    red = (r > 150) & (g < 140) & (b < 140)
    red[:12] = False                                   # the viewer's title bar
    lab, n = ndimage.label(~red)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])))
    sizes = ndimage.sum(~red, lab, range(1, n + 1))
    k = max((s, i + 1) for i, s in enumerate(sizes) if (i + 1) not in border)[1]
    hole = (lab == k).astype(float)
    # pitch in pixels: the C-grid's vertical extent in the upstream block (median over its first 30 columns)
    cols = np.nonzero(red.any(axis=0))[0]
    ext = []
    for x in range(cols.min() + 8, cols.min() + 38):
        yy = np.nonzero(red[:, x])[0]
        if len(yy):
            ext.append(yy.max() - yy.min())
    pitch_px = float(np.median(ext))
    # smooth outline of the hole
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    up = ndimage.gaussian_filter(ndimage.zoom(hole, 8, order=1), 6)
    seg = max(plt.contour(up, levels=[0.5]).allsegs[0], key=len)
    pts = np.array(seg) / 8.0
    d = np.diff(np.vstack([pts, pts[:1]]), axis=0)
    per_px = float(np.sum(np.hypot(d[:, 0], d[:, 1])))
    pitch_in = math.pi * (HUB_D_IN + TIP_D_IN) / 2 / N_VANES
    s_pitch = pitch_px / pitch_in
    s_per = per_px / (PS_IN + SS_IN)
    s = (s_pitch + s_per) / 2
    mm_px = 25.4 / s
    te = pts[np.argmax(pts[:, 1])]
    le = pts[np.argmax(np.hypot(pts[:, 0] - te[0], pts[:, 1] - te[1]))]
    xy = np.column_stack([(pts[:, 0] - le[0]) * mm_px, -(pts[:, 1] - le[1]) * mm_px])
    # resample to 240 points evenly by arc length, counter-clockwise
    if np.sum(xy[:-1, 0] * xy[1:, 1] - xy[1:, 0] * xy[:-1, 1]) < 0:
        xy = xy[::-1]
    seglen = np.hypot(*np.diff(np.vstack([xy, xy[:1]]), axis=0).T)
    cum = np.concatenate([[0], np.cumsum(seglen)])
    tt = np.linspace(0, cum[-1], 241)[:-1]
    loop = np.vstack([xy, xy[:1]])
    res = np.column_stack([np.interp(tt, cum, loop[:, 0]), np.interp(tt, cum, loop[:, 1])])
    tex, tey = (te[0] - le[0]) * mm_px, -(te[1] - le[1]) * mm_px
    chord = math.hypot(tex, tey)
    stagger = math.degrees(math.atan2(-tey, tex))
    os.makedirs(OUT, exist_ok=True)
    np.savetxt(os.path.join(OUT, "section_mean.csv"), res, delimiter=",", fmt="%.3f",
               header="x_axial_mm,y_tangential_mm (EPRI 1011622 Fig. 2-5, mean section, leading edge at 0,0)",
               comments="")
    info = dict(source="EPRI 1011622 (2005) Fig. 2-5 left panel, page 33", pitch_px=pitch_px, perimeter_px=per_px,
                pitch_in=pitch_in, scale_from_pitch_px_per_in=s_pitch, scale_from_perimeter_px_per_in=s_per,
                scales_agree_pct=abs(s_pitch - s_per) / s * 100, mm_per_px=mm_px, chord_mm=chord,
                axial_chord_mm=float(res[:, 0].max() - res[:, 0].min()),
                tangential_extent_mm=float(res[:, 1].max() - res[:, 1].min()), stagger_deg=stagger,
                perimeter_mm=float(cum[-1]), te_mm=[tex, tey])
    json.dump(info, open(os.path.join(OUT, "section_mean.json"), "w"), indent=1)
    print(json.dumps(info, indent=1))


if __name__ == "__main__":
    main()
