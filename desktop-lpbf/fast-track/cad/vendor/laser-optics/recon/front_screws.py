"""Front-panel screws of L1 (VysAAeSwqxRq7o61) on the front camera (front_pose3.py), on the panel's face x = 0:
chassis y (+ toward the left side seen from the front) and z. Clicked centers, +-2 px."""
import pathlib
import sys, json, numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent / "tools"))
import cam as CM
cam = json.load(open("/tmp/recon/work/front_cam3.json")); cam["rvec"] = np.array(cam["rvec"]); cam["t"] = np.array(cam["t"])
pts = dict(top=[(471, 387), (688, 367), (883, 350), (1036, 338)], bottom=[(493, 757), (676, 712), (840, 672), (976, 637)])
out = {}
for row, P in pts.items():
    res = []
    for uv in P:
        X, _ = CM.hit_plane(cam, uv, np.array([1.0, 0, 0]), 0.0)
        res.append((round(X[1], 1), round(X[2], 1)))
    out[row] = res
    print(row, res)
json.dump(out, open("/tmp/recon/work/front_screws.json", "w"))
