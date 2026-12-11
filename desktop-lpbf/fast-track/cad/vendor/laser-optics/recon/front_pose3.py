"""L1 front photo: R, f from the vanishing points. Translation and the body width W from the panel's outer top and
bottom edges (x = 0; z = 265.9 and 0: the 6U panel height, EIA-310) and the top face's side edges (y = +-W/2, z = Hb,
Hb = 266 +- 1: flush with the panel's top)."""
import pathlib
import sys, json, numpy as np, cv2
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent / "tools"))
import cam as CM
from scipy.optimize import least_squares
c0 = json.load(open("/tmp/recon/work/front_cam.json"))
f, cx, cy, rvec = c0["f"], c0["cx"], c0["cy"], np.array(c0["rvec"])
left = [(360.1, 266.5), (387.6, 316.2), (415.1, 365.9)]
right = [(1038.0, 313.7), (1004.7, 306.6), (939.3, 292.4), (929.7, 290.4), (860.6, 275.6), (791.6, 260.8), (744.3, 251.2)]
ptop = [(418.1, 365.6), (613.0, 349.5), (808.0, 333.3)]
pbot = [(461.3, 776.9), (663.5, 726.0), (865.8, 675.0)]
def line_res(t, A, B, obs, f=f, rvec=rvec):
    (a, b), _ = CM.project(f, rvec, t, np.array([A, B], float), cx, cy)
    d = b - a; n = np.array([-d[1], d[0]]) / np.linalg.norm(d)
    return [(np.array(o) - a) @ n for o in obs]
def res(p, Hb, f=f, rvec=rvec):
    t, W = p[:3], p[3]
    return np.array(line_res(t, (0, W / 2, Hb), (600, W / 2, Hb), left, f, rvec) + line_res(t, (0, -W / 2, Hb), (600, -W / 2, Hb), right, f, rvec)
                    + line_res(t, (0, 241.3, 265.9), (0, -241.3, 265.9), ptop, f, rvec) + line_res(t, (0, 241.3, 0), (0, -241.3, 0), pbot, f, rvec))
sol = {}
for Hb in (265.0, 266.0, 267.0):
    r = least_squares(lambda p: res(p, Hb), np.r_[c0["t"], 448.0])
    sol[Hb] = r
    print("Hb %.0f: t %s W %.1f rms %.2f px" % (Hb, np.round(r.x[:3], 1), r.x[3], np.sqrt(np.mean(r.fun ** 2))))
r = sol[266.0]
J = r.jac; s2 = np.sum(r.fun ** 2) / (len(r.fun) - 4); cov = np.linalg.pinv(J.T @ J) * max(s2, 0.25)
print("sd (t, W):", np.round(np.sqrt(np.diag(cov)), 2))
# f uncertainty: redo at f +- 10
for df in (-10, 10):
    rr = least_squares(lambda p: res(p, 266.0, f + df), np.r_[r.x])
    print("f %+d: W %.1f t %s" % (df, rr.x[3], np.round(rr.x[:3], 1)))
t, W = r.x[:3], r.x[3]
cam = dict(f=f, cx=cx, cy=cy, rvec=rvec.tolist(), t=t.tolist(), Hb=266.0, W=float(W), rms_px=float(np.sqrt(np.mean(r.fun ** 2))))
C, _ = CM.ray(dict(cam, rvec=rvec, t=t), (cx, cy)); print("camera center", np.round(C, 1)); cam["C"] = C.tolist()
json.dump(cam, open("/tmp/recon/work/front_cam3.json", "w"))
