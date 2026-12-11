"""Which body height Hb makes the front photo consistent: for each Hb, the front pose (front_pose3.py's line fit), the
top face's width W, and the 8 front-panel screws' center (they sit symmetric about the 19 in. panel's center line)."""
import pathlib
import sys, json, numpy as np, cv2
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent / "tools")); sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import cam as CM
from scipy.optimize import least_squares
src = open(pathlib.Path(__file__).resolve().parent / "front_pose3.py").read().split("sol = {}")[0]
exec(src)
scr = [(471, 387), (688, 367), (883, 350), (1036, 338), (493, 757), (676, 712), (840, 672), (976, 637)]
rows = []
for Hb in (254.0, 256.0, 258.0, 260.0, 262.0, 264.0, 266.0):
    r = least_squares(lambda p: res(p, Hb), np.r_[c0["t"], 448.0])
    t, W = r.x[:3], r.x[3]
    cam = dict(f=f, cx=cx, cy=cy, rvec=rvec, t=t)
    ys = [CM.hit_plane(cam, uv, np.array([1.0, 0, 0]), 0.0)[0][1] for uv in scr]
    c = np.mean(ys)
    rows.append((Hb, W, c, np.sqrt(np.mean(r.fun ** 2))))
    print("Hb %.0f: W %.1f, screws' center %.1f mm off the top face's center (panel center), rms %.2f px; screws %s" %
          (Hb, W, c, rows[-1][3], np.round(np.array(ys) - c, 1).tolist()))
