"""Sensitivity of the collimator's fitted diameter: the top face's height Hb (258-267; t re-solved), the collimator
lying on the cable coil (+8 mm), f +- 10 px, and the mask eroded / dilated by 1 px."""
import pathlib
import sys, json, numpy as np, cv2
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent / "tools")); sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import cam as CM, silfit as SF
from scipy.optimize import minimize, least_squares
c = json.load(open("/tmp/recon/work/front_cam.json"))
f0, cx, cy, rvec = c["f"], c["cx"], c["cy"], np.array(c["rvec"])
left = [(360.1, 266.5), (387.6, 316.2), (415.1, 365.9)]
right = [(1038.0, 313.7), (1004.7, 306.6), (939.3, 292.4), (929.7, 290.4), (860.6, 275.6), (791.6, 260.8), (744.3, 251.2)]
ptop = [(418.1, 365.6), (613.0, 349.5), (808.0, 333.3)]
pbot = [(461.3, 776.9), (663.5, 726.0), (865.8, 675.0)]
def line_res(t, A, B, obs, f):
    (a, b), _ = CM.project(f, rvec, t, np.array([A, B], float), cx, cy)
    d = b - a; n = np.array([-d[1], d[0]]) / np.linalg.norm(d)
    return [(np.array(o) - a) @ n for o in obs]
def solve_t(Hb, f):
    def res(p):
        t, W = p[:3], p[3]
        return np.array(line_res(t, (0, W / 2, Hb), (600, W / 2, Hb), left, f) + line_res(t, (0, -W / 2, Hb), (600, -W / 2, Hb), right, f)
                        + line_res(t, (0, 241.3, 265.9), (0, -241.3, 265.9), ptop, f) + line_res(t, (0, 241.3, 0), (0, -241.3, 0), pbot, f))
    r = least_squares(res, np.r_[97.6, 176.0, 560.3, 430.0]); return r.x[:3], r.x[3]
M0 = np.load("/tmp/recon/masks_front_collimator.npy")
roi = (slice(200, 340), slice(470, 630))
prev = json.load(open("/tmp/recon/work/front_coll2.json"))
def fit(cam, zc, M, start):
    def model(p):
        x, y, yaw, d, L = p
        a = np.array([np.cos(yaw), np.sin(yaw), 0.0]); c0 = np.array([x, y, zc + d / 2]) - a * L / 2
        return SF.sil_mask(cam, [SF.cyl_points(c0, a, d / 2, L)], M.shape)
    loss = lambda p: 1 - SF.iou(model(p)[roi], M[roi])
    ys, xs = np.nonzero(M); P0, _ = CM.hit_plane(cam, (xs.mean(), ys.mean()), np.array([0, 0, 1.0]), zc + 13.5)
    best = None
    for yaw0 in (start[2], start[2] + 0.3, start[2] - 0.3):
        r = minimize(loss, [P0[0], P0[1], yaw0, 27.0, start[4]], method="Powell", options=dict(xtol=0.02, ftol=1e-5, maxfev=4000))
        if best is None or r.fun < best.fun: best = r
    return best
cases = []
k3 = np.ones((3, 3), np.uint8)
for name, Hb, dz, df, morph in [("base", 266, 0, 0, 0), ("Hb 258", 258, 0, 0, 0), ("Hb 262", 262, 0, 0, 0), ("Hb 267", 267, 0, 0, 0),
                                ("on the coil +8", 266, 8, 0, 0), ("f -10", 266, 0, -10, 0), ("f +10", 266, 0, 10, 0),
                                ("mask -1 px", 266, 0, 0, -1), ("mask +1 px", 266, 0, 0, 1)]:
    t, W = solve_t(Hb, f0 + df)
    cam = dict(f=f0 + df, cx=cx, cy=cy, rvec=rvec, t=t)
    M = M0 if morph == 0 else (cv2.erode(M0.astype(np.uint8), k3) if morph < 0 else cv2.dilate(M0.astype(np.uint8), k3)).astype(bool)
    b = fit(cam, Hb + dz, M, [0, 0, prev["yaw"], 27, prev["L"]])
    cases.append((name, float(W), float(b.x[3]), float(b.x[4]), float(1 - b.fun)))
    print("%-16s W %.1f  d %.2f  L %.1f  IoU %.3f" % cases[-1], flush=True)
json.dump(cases, open("/tmp/recon/work/front_coll_cases.json", "w"))
