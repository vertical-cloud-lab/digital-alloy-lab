"""Strip features of L1 (qrAAAeSwI8hq7o64) on the strip pose: SAM 2 masks for the two fuse holders, then every
feature's base center (the ray through its mask centroid met at half its protrusion, x = h/2, then dropped onto the
panel), in chassis heights above the bottom edge and offsets along the strip from the DE-9's center line."""
import pathlib
import sys, json, numpy as np, cv2
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent / "tools"))
import cam as CM
from sam import Seg, overlay
IMG = "/tmp/lo-sources/L1_qrAAAeSwI8hq7o64.jpg"
s = Seg(IMG)
for k, pos in (("fuse_l", (690, 611)), ("fuse_r", (738, 603))):
    m, sc = s.mask(pos=[pos], box=(pos[0] - 22, pos[1] - 22, pos[0] + 22, pos[1] + 22))
    np.save(f"/tmp/recon/masks_strip_{k}.npy", m); ys, xs = np.nonzero(m)
    print(k, "score %.3f" % sc, "bbox", xs.min(), ys.min(), xs.max(), ys.max())
cam = json.load(open("/tmp/recon/work/strip_cam2.json")); cam["rvec"] = np.array(cam["rvec"]); cam["t"] = np.array(cam["t"])
zb = json.load(open("/tmp/recon/work/strip_heights.json"))["z_bot"]
H = dict(m12_interlock=14.0, m12_reset=14.0, bnc=15.0, de9=6.5, da15=6.5, fuse_l=14.0, fuse_r=14.0, iec=3.0)
out = {}
for k, h in H.items():
    m = np.load(f"/tmp/recon/masks_strip_{k}.npy"); ys, xs = np.nonzero(m)
    rows = []
    for hh in (0.0, h / 2, h):                                      # the protrusion's bounds and its middle
        P, _ = CM.hit_plane(cam, (xs.mean(), ys.mean()), np.array([1.0, 0, 0]), hh)
        rows.append((P[1], P[2] - zb))
    y, z = rows[1]
    out[k] = dict(y=round(y, 1), z=round(z, 1), dy=round(abs(rows[2][0] - rows[0][0]) / 2, 1), dz=round(abs(rows[2][1] - rows[0][1]) / 2, 1))
    print("%-14s y %6.1f +- %.1f   z %6.1f +- %.1f" % (k, y, out[k]["dy"], z, out[k]["dz"]))
json.dump(out, open("/tmp/recon/work/strip_features.json", "w"), indent=1)
overlay(IMG, [np.load(f"/tmp/recon/masks_strip_{k}.npy") for k in ("fuse_l", "fuse_r")], "/tmp/recon/grid/strip_fuses.png")
