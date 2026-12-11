"""L1's front-panel labels, printed marks and LEDs (VysAAeSwqxRq7o61), placed on the panel's face from the front pose
(front_pose3.py's line fit), at Hb 258, 262 and 266 (front_hb.py's ambiguity). y is taken from the 8 panel screws'
center, the 19 in. panel's centerline, so the top face's W/Hb trade-off drops out of it.

The four yellow labels (a laser triangle over three rectangles) were found by color: each label's yellow field
(HSV hue 15-35, S >= 90, V >= 110), and from each side of that field, outward to where the panel's gray starts
(S <= 60 and V >= 105, 1.5 px of it in a row): the black border and cream margin, 6.8-12.2 px. A side that touches the
next label takes the label's own border from its free sides. The printed YLR-400-SM, the IPG LASER logo and the 3 LED
lenses were picked by hand on 6-8x crops (+-1 px). The LED lenses stand about 4 mm proud, so their rays meet x = -4.
Prints each feature's center (y, z), size (w, h) and the change over Hb 258-266.

    python recon/front_labels.py      (after front_pose3.py; the photo from fetch_sources.py in /tmp/lo-sources)
"""
import json
import pathlib
import sys

import numpy as np
from scipy.optimize import least_squares

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE / "tools"), str(HERE)]
import cam as CM  # noqa: E402

src = open(HERE / "front_pose3.py").read().split("sol = {}")[0]
exec(src)                                    # f, cx, cy, rvec, c0, res(p, Hb): the line fit of front_pose3.py

SCREWS = [(471, 387), (688, 367), (883, 350), (1036, 338), (493, 757), (676, 712), (840, 672), (976, 637)]
# outer quads (px): from the color segmentation described above
LABELS = {"triangle": [[538.4, 469.5], [583.7, 533.5], [496.2, 547.6]],
          "warning 1": [[499.1, 546.2], [584.8, 533.4], [584.8, 574.5], [497.2, 589.9]],
          "warning 2": [[502.8, 588.0], [585.2, 572.8], [585.2, 612.6], [502.8, 627.8]],
          "warning 3": [[505.0, 628.4], [587.7, 612.1], [586.0, 648.5], [506.6, 664.6]]}
MARKS = {"YLR-400-SM": [[954.0, 379.5], [1021.7, 374.7], [1020.3, 385.0], [955.5, 391.0]],
         "IPG LASER": [[480.6, 440.6], [546.3, 425.0], [564.5, 437.0], [538.1, 442.3], [481.3, 441.5]]}
LEDS = {"LASER READY": (735.6, 470.0), "EMISSION": (733.1, 493.1), "FAULT": (731.9, 514.4)}


def on_panel(cam, uv, x=0.0):
    X, _ = CM.hit_plane(cam, uv, np.array([1.0, 0, 0]), x)
    return X[1], X[2]


def measure(Hb):
    r = least_squares(lambda p: res(p, Hb), np.r_[c0["t"], 448.0])
    cam = dict(f=f, cx=cx, cy=cy, rvec=rvec, t=r.x[:3])
    yc = np.mean([on_panel(cam, uv)[0] for uv in SCREWS])
    out = {}
    for k, P in list(LABELS.items()) + list(MARKS.items()):
        Q = np.array([on_panel(cam, uv) for uv in P]) - [yc, 0.0]
        lo, hi = Q.min(0), Q.max(0)
        out[k] = dict(y=(lo[0] + hi[0]) / 2, z=(lo[1] + hi[1]) / 2, w=hi[0] - lo[0], h=hi[1] - lo[1])
    for k, uv in LEDS.items():
        y, z = on_panel(cam, uv, -4.0)
        y2, z2 = on_panel(cam, uv, -2.0)
        out[k] = dict(y=y - yc, z=z, dy_2mm=y2 - y, dz_2mm=z2 - z)
    # +-1 px on a label's corner, in mm, at the stack: the local scale
    u0 = LABELS["warning 1"][0]
    a, b = np.array(on_panel(cam, u0)), np.array(on_panel(cam, (u0[0] + 1, u0[1] + 1)))
    return out, float(np.linalg.norm(b - a) / np.sqrt(2)), float(r.x[3])


def main():
    runs = {Hb: measure(Hb) for Hb in (258.0, 262.0, 266.0)}
    base, mm_px, W = runs[266.0]
    print(f"Hb 266 (W {W:.1f}): {mm_px:.2f} mm per px at the warning stack")
    res_out = {}
    for k, v in base.items():
        spread = {q: max(abs(runs[h][0][k][q] - v[q]) for h in runs) for q in ("y", "z")}
        line = f"{k:12s} y {v['y']:7.1f}  z {v['z']:6.1f}"
        if "w" in v:
            line += f"  w {v['w']:5.1f}  h {v['h']:5.1f}"
        line += f"   (Hb 258-266 moves it y {spread['y']:.1f}, z {spread['z']:.1f})"
        print(line)
        res_out[k] = {q: round(float(x), 1) for q, x in v.items()} | {"hb_spread": {q: round(float(x), 1)
                                                                                    for q, x in spread.items()}}
    (pathlib.Path("/tmp/recon/work") / "front_labels.json").write_text(json.dumps(dict(mm_per_px=round(mm_px, 2),
                                                                                       features=res_out), indent=1))


if __name__ == "__main__":
    main()
