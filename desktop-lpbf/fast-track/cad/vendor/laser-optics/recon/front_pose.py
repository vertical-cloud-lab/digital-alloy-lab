"""L1 front photo: rotation from the three vanishing points, translation (and W, Hb) by least squares from the panel's
corners and the top face's edges; then the camera dict for silhouette fits."""
import pathlib
import sys, json, numpy as np, cv2
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent / "tools"))
import cam as CM
from scipy.optimize import least_squares
vp = json.load(open("/tmp/recon/work/front_vp.json"))
f, (cx, cy) = 787.2, vp["pp"]
K = CM.K_of(f, cx, cy); Ki = np.linalg.inv(K)
def dirn(v):
    d = Ki @ np.array([v[0], v[1], 1.0]); return d / np.linalg.norm(d)
# model axes in camera coordinates: +x (rearward) recedes toward Vx (the VP is where +x goes: the box's far end is
# toward Vx, up-left); +y (chassis left, image left): Vy is at the right, so +y points away from Vy; +z (up): Vz is
# below the image, so +z points away from Vz.
ax = dirn(vp["Vx"]); ay = -dirn(vp["Vy"]); az = -dirn(vp["Vz"])
R0 = np.stack([ax, ay, az], 1)           # columns: model axes in the camera frame
U, _, Vt = np.linalg.svd(R0); R = U @ Vt  # nearest rotation
if np.linalg.det(R) < 0: print("left-handed! check signs")
print("orthogonality of the VP axes (deg):", [round(np.degrees(np.arccos(np.clip(a @ b, -1, 1))), 2) for a, b in ((ax, ay), (ay, az), (az, ax))])
rvec = cv2.Rodrigues(R)[0].ravel()
pts = [((0, 241.3, 265.9), (380.0, 370.0)), ((0, 241.3, 0.0), (427.0, 812.0)),
       ((0, -241.3, 265.9), (1071.0, 318.0)), ((0, -241.3, 0.0), (1052.0, 652.0))]
X = np.array([p[0] for p in pts]); u = np.array([p[1] for p in pts])
def res(t):
    pr, _ = CM.project(f, rvec, t, X, cx, cy); return (pr - u).ravel()
r = least_squares(res, np.array([0, 0, 800.0]))
t = r.x
print("t", np.round(t, 1), "corner residuals", np.round(r.fun.reshape(-1, 2), 1).tolist())
cam = dict(f=f, rvec=rvec, t=t, cx=cx, cy=cy)
C, _ = CM.ray(cam, (cx, cy)); print("camera center (chassis frame)", np.round(C, 1))
# the top face edges: y = +W/2 and -W/2 at z = Hb -> back-project their image points onto z = Hb, read y
for Hb in (264.0, 266.0, 268.0):
    yl = [CM.hit_plane(cam, q, np.array([0, 0, 1.0]), Hb)[0] for q in [(360.1, 266.5), (387.6, 316.2), (415.1, 365.9)]]
    yr = [CM.hit_plane(cam, q, np.array([0, 0, 1.0]), Hb)[0] for q in [(1038.0, 313.7), (929.7, 290.4), (791.6, 260.8), (744.3, 251.2)]]
    print("Hb %.0f: left edge pts" % Hb, np.round(yl, 1).tolist(), "\n   right edge pts", np.round(yr, 1).tolist())
json.dump(dict(f=f, cx=cx, cy=cy, rvec=rvec.tolist(), t=t.tolist()), open("/tmp/recon/work/front_cam.json", "w"))
