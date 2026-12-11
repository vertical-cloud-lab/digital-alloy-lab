"""L1 strip photo (qrAAAeSwI8hq7o64): pose of the chassis' rear face (the strip, x = D) from
 - the vertical vanishing point Vz (strip_vz.py, 25 segments) as a direction constraint on the chassis' z axis, and
 - the four D-sub jackscrew standoffs (DE-9 24.99 apart, DA-15 33.32 apart: D-sub standard), their tops h_s = 5 mm
   off the panel, the DA-15 a distance dz below the DE-9 on the same vertical (both centered on the strip);
with the front photo's intrinsics (f 787.2, pp (606.4, 458.6), same seller and camera, 1200 x 900).
Local frame: origin at the DE-9's center on the panel face; x out of the panel (chassis +x), y along the strip (chassis
+y), z up."""
import pathlib
import sys, json, numpy as np, cv2
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent / "tools"))
import cam as CM
from scipy.optimize import least_squares
f, cx, cy = 787.2, 606.4, 458.6
Vz = np.array(json.load(open("/tmp/recon/work/strip_vz.json"))["Vz"])
uv = np.array([(699.7, 467.5), (754.7, 458.3), (687.2, 533.3), (759.3, 516.7)])   # DE-9 L, R; DA-15 L, R (clicked, +-1.5 px)
def model(dz, hs=5.0):
    return np.array([(hs, -12.495, 0), (hs, 12.495, 0), (hs, -16.66, -dz), (hs, 16.66, -dz)])
def vz_dir(rvec):
    R, _ = cv2.Rodrigues(rvec); return R[:, 2]          # chassis +z in the camera frame
dz_img = np.linalg.solve(CM.K_of(f, cx, cy), np.r_[Vz, 1.0]); dz_img /= np.linalg.norm(dz_img)
up_cam = -dz_img if dz_img[1] > 0 else dz_img          # Vz below the image: +z (up) points away from it
def res(p, hs=5.0, w=400.0, fx=f):
    rvec, t, dz = p[:3], p[3:6], p[6]
    pr, _ = CM.project(fx, rvec, t, model(dz, hs), cx, cy)
    return np.r_[(pr - uv).ravel(), w * (vz_dir(rvec) - up_cam)]
def solve(hs=5.0, fx=f, uvj=None):
    global uv
    uv0 = uv.copy()
    if uvj is not None: uv = uvj
    K = CM.K_of(fx, cx, cy)
    ok, rv, tv = cv2.solvePnP(model(24.0, hs).astype(float), uv, K, None, flags=cv2.SOLVEPNP_IPPE)
    best = None
    for yaw in np.radians([-60, -40, -20, 0, 20, 40, 60]):
        for p0 in (np.r_[rv.ravel(), tv.ravel(), 24.0],):
            r = least_squares(lambda p: res(p, hs, fx=fx), p0, x_scale="jac")
            if best is None or r.cost < best.cost: best = r
    uv = uv0
    return best
r = solve()
rvec, t, dz = r.x[:3], r.x[3:6], r.x[6]
R, _ = cv2.Rodrigues(rvec)
rep = r.fun[:8].reshape(4, 2)
print("reprojection rms %.2f px (max %.2f); DA-15 %.1f mm below the DE-9; up-direction error %.2f deg" %
      (np.sqrt(np.mean(rep ** 2)), np.abs(rep).max(), dz, np.degrees(np.arccos(np.clip(vz_dir(rvec) @ up_cam, -1, 1)))))
C = -R.T @ t
print("camera center in the local frame (mm): x %.0f (out of the panel), y %.0f, z %.0f; distance %.0f" % (*C, np.linalg.norm(C)))
print("chassis axes in the camera frame: x", np.round(R[:, 0], 3), "y", np.round(R[:, 1], 3), "z", np.round(R[:, 2], 3))
# yaw of the strip to the optical axis
n = R[:, 0]; print("angle between the strip's normal and the view ray to the DE-9: %.1f deg" % np.degrees(np.arccos(abs(n @ (t / np.linalg.norm(t))))))
json.dump(dict(f=f, cx=cx, cy=cy, rvec=rvec.tolist(), t=t.tolist(), dz=dz), open("/tmp/recon/work/strip_cam2.json", "w"))
# sensitivity: h_s 3.5 / 6.5, f +-10, clicks +-1.5 px (Monte Carlo 200)
rng = np.random.default_rng(0)
for lab, kw in (("hs 3.5", dict(hs=3.5)), ("hs 6.5", dict(hs=6.5)), ("f 777", dict(fx=777.2)), ("f 797", dict(fx=797.2))):
    rr = solve(**kw); RR, _ = cv2.Rodrigues(rr.x[:3]); print(lab, "distance %.0f, dz %.1f" % (np.linalg.norm(rr.x[3:6]), rr.x[6]))
