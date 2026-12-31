import math, sys
import numpy as np
sys.path.insert(0, "/tmp/photoE_fit/scripts")
import fit as F

OBS = dict(seam=(1343.0, 3450.0), tip_top=(1608.0, 3428.0), tip_x_low=1610.0)


def silhouette_x(cam, xc, r, z, f):
    """Image x of a vertical cylinder's right silhouette (axis at (xc, 0)), at height z, for camera params cam."""
    c = cam[:3]
    # tangent point: on the circle, where (P - C) . n = 0, n the radial normal; pick the rightmost in the image
    best = None
    for a in np.linspace(-math.pi, math.pi, 3601):
        P = np.array([xc + r * math.cos(a), r * math.sin(a), z])
        if P[0] < xc - 1e-6:
            continue
        uv, _ = F.project(cam, P[None, :], f)
        if best is None or uv[0, 0] > best[0]:
            best = (uv[0, 0], uv[0, 1], a)
    return best


def run(tag, cam, f):
    print(f"--- camera {tag}: {np.round(cam[:3]).tolist()}")
    for ztop in (1130.0, 1070.0):
        for name, xc in (("refined (tip 62)", -58.0), ("PR scene3d (tip 182)", 62.0)):
            seam, _ = F.project(cam, np.array([[xc, -120.0, ztop]]), f)
            sx = silhouette_x(cam, xc, 120.0, ztop, f)
            sx_low = silhouette_x(cam, xc, 120.0, ztop - 300.0, f)
            print(f"  z_top {ztop:.0f}  {name:22s} seam ({seam[0,0]:7.1f}, {seam[0,1]:7.1f})  right silhouette at top "
                  f"({sx[0]:7.1f}, {sx[1]:7.1f}); 300 lower x {sx_low[0]:7.1f}")
    print(f"  observed: seam {OBS['seam']}, right silhouette at top {OBS['tip_top']}, lower x {OBS['tip_x_low']}")


if __name__ == "__main__":
    for tag, ff in (("fixed", 3000.0), ("free", None)):
        cam = np.load(f"/tmp/photoE_fit/cam2_{tag}.npy")
        f = ff if ff else cam[6]
        run(tag, cam, ff)
