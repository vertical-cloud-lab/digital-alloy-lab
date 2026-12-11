"""Collimator and cable on the L1 front photo, with the camera of front_pose3.py: a cylinder (d, L, yaw, position on the
top face) fitted to SAM 2's mask by IoU; the cable's width from the mask's distance transform along its skeleton."""
import pathlib
import sys, json, numpy as np, cv2
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent / "tools"))
import cam as CM, silfit as SF
from scipy.optimize import minimize
from scipy.optimize import least_squares
c = json.load(open("/tmp/recon/work/front_cam3.json"))
M = np.load("/tmp/recon/masks_front_collimator.npy")
roi = (slice(200, 340), slice(470, 630))
def camera(Hb):
    """Re-solve t (and W) for a top-face height Hb (front_pose3's lines)."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("fp3", pathlib.Path(__file__).resolve().parent / "front_pose3.py")
    return None
def fit(cam, Hb):
    ys, xs = np.nonzero(M)
    P0, _ = CM.hit_plane(cam, (xs.mean(), ys.mean()), np.array([0, 0, 1.0]), Hb + 13.5)
    def model(p):
        x, y, yaw, d, L = p
        a = np.array([np.cos(yaw), np.sin(yaw), 0.0])
        c0 = np.array([x, y, Hb + d / 2]) - a * L / 2
        return SF.sil_mask(cam, [SF.cyl_points(c0, a, d / 2, L)], M.shape)
    def loss(p):
        return 1 - SF.iou(model(p)[roi], M[roi])
    best = None
    for yaw0 in np.radians(np.arange(-180, 180, 30)):
        for L0 in (60.0, 110.0):
            r = minimize(loss, [P0[0], P0[1], yaw0, 27.0, L0], method="Powell", options=dict(xtol=0.02, ftol=1e-5, maxfev=4000))
            if best is None or r.fun < best.fun:
                best = r
    return best, model(best.x), P0
cam = dict(f=c["f"], cx=c["cx"], cy=c["cy"], rvec=np.array(c["rvec"]), t=np.array(c["t"]))
best, m, P0 = fit(cam, 266.0)
x, y, yaw, d, L = best.x
print("Hb 266: centroid on plane", np.round(P0, 1), "-> fit x %.1f y %.1f yaw %.1f d %.2f L %.1f IoU %.3f" % (x, y, np.degrees(yaw) % 360, d, L, 1 - best.fun))
json.dump(dict(x=x, y=y, yaw=yaw, d=d, L=L, iou=1 - best.fun), open("/tmp/recon/work/front_coll2.json", "w"))
vis = cv2.imread("/tmp/lo-sources/L1_VysAAeSwqxRq7o61.jpg")
for mm, col in ((m, (0, 0, 255)), (M, (0, 255, 0))):
    cs, _ = cv2.findContours(mm.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    cv2.drawContours(vis, cs, -1, col, 1)
cv2.imwrite("/tmp/recon/grid/front_coll_fit.png", cv2.resize(vis[215:315, 500:600], None, fx=6, fy=6, interpolation=cv2.INTER_NEAREST))
