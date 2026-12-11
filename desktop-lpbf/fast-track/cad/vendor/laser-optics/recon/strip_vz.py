"""Vertical vanishing point of the L1 strip photo (qrAAAeSwI8hq7o64) from LSD segments 75-105 deg, length >= 40 px,
over the strip and the block's face; least squares on the homogeneous lines, with a 3 px outlier cut."""
import json, numpy as np, cv2
g = cv2.imread("/tmp/lo-sources/L1_qrAAAeSwI8hq7o64.jpg", cv2.IMREAD_GRAYSCALE)
lsd = cv2.createLineSegmentDetector(cv2.LSD_REFINE_ADV)
S = np.asarray(lsd.detect(g)[0]).reshape(-1, 4)
L = np.hypot(S[:, 2] - S[:, 0], S[:, 3] - S[:, 1]); ang = np.degrees(np.arctan2(S[:, 3] - S[:, 1], S[:, 2] - S[:, 0])) % 180
cxm = (S[:, 0] + S[:, 2]) / 2
sel = (L >= 40) & (ang > 75) & (ang < 105) & (cxm > 560)      # the chassis only (the forklift is left of x 560)
V = S[sel]
def lines(V):
    a = np.c_[V[:, :2], np.ones(len(V))]; b = np.c_[V[:, 2:], np.ones(len(V))]
    l = np.cross(a, b); return l / np.linalg.norm(l[:, :2], axis=1)[:, None]
def vp(V, w):
    l = lines(V) * w[:, None]
    _, _, vt = np.linalg.svd(l); p = vt[-1]; return p[:2] / p[2]
def dist(V, p):   # distance of each segment's far end from the line joining its midpoint and p
    m = (V[:, :2] + V[:, 2:]) / 2; d = p - m; d /= np.linalg.norm(d, axis=1)[:, None]
    e = V[:, 2:] - m; return np.abs(e[:, 0] * d[:, 1] - e[:, 1] * d[:, 0])
w = np.hypot(V[:, 2] - V[:, 0], V[:, 3] - V[:, 1])
p = vp(V, w)
for it in range(4):
    r = dist(V, p); keep = r < 1.5
    p = vp(V[keep], w[keep])
print("segments", len(V), "kept", keep.sum(), "Vz", np.round(p, 1))
r = dist(V, p)
for v, rr in zip(V, r):
    print(np.round(v, 1).tolist(), "res %.2f" % rr, "*" if rr < 1.5 else "")
# leave-one-side-out: strip only (x < 800) and block only
for nm, m in (("strip x<800", ((V[:, 0] + V[:, 2]) / 2 < 800) & keep), ("block x>=800", ((V[:, 0] + V[:, 2]) / 2 >= 800) & keep)):
    if m.sum() >= 2:
        print(nm, m.sum(), np.round(vp(V[m], w[m]), 0))
json.dump(dict(Vz=p.tolist()), open("/tmp/recon/work/strip_vz.json", "w"))
