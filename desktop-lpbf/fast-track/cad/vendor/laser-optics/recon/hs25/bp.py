"""Back-projection: a pixel's ray from a calibrated camera, cut with a known plane of the stack. Measures the input
plate's port (a circle fitted to 8 rim points on the plate's outer face, at its fitted height and +-1.9 mm) and the
plate's holes (4 counterbored M4 into the block, 4 tapped holes round the port, 3 counterbored M4 into the rail) in
photo 08. Prints (a, c) on the face b = b1 + tp of the adopted fit (common.fitted(): stackfit3.py)."""
import sys

import cv2
import numpy as np

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from common import fitted  # noqa: E402
from tri import CAM, X0, YIN, ZIN  # noqa: E402


def ray(view, uv):
    P = CAM[view]
    f, cx, cy = P[:3]
    R, _ = cv2.Rodrigues(P[3:6])
    t = P[6:9]
    C = -R.T @ t
    d = R.T @ np.array([(uv[0] - cx) / f, (uv[1] - cy) / f, 1.0])
    return C, d / np.linalg.norm(d)


def on_plane_b(view, uv, b):
    C, d = ray(view, uv)
    z = ZIN + b
    s = (z - C[2]) / d[2]
    X = C + s * d
    return np.array([X0 - X[0], b, X[1] - YIN])   # (a, b, c)


def circle_fit(pts):
    A = np.c_[2 * pts[:, 0], 2 * pts[:, 1], np.ones(len(pts))]
    y = (pts ** 2).sum(1)
    (xc, yc, k), *_ = np.linalg.lstsq(A, y, rcond=None)
    r = np.sqrt(k + xc ** 2 + yc ** 2)
    return xc, yc, r, np.sqrt(np.mean((np.hypot(pts[:, 0] - xc, pts[:, 1] - yc) - r) ** 2))


if __name__ == "__main__":
    F = fitted()
    B = F["b1"] + F["tp"]
    print(f"plate's outer face b = {B:.2f}")
    rim_px = [(400.5, 150), (410, 115), (432, 102), (460, 125), (472, 160), (468, 200), (455, 219), (418, 200)]
    for bb in (B - 1.9, B, B + 1.9):
        rim = np.array([on_plane_b("08", uv, bb)[[0, 2]] for uv in rim_px])
        xc, yc, r, e = circle_fit(rim)
        print(f"b={bb:.1f}: port center a {xc:.1f} c {yc:.1f}, d {2 * r:.1f}, rim rms {e:.2f} mm")
    for name, pts in (("cbore4", [(400.5, 90), (474, 125), (401, 203), (473, 238)]),
                      ("tap4", [(436, 80), (386, 140), (489, 185), (436, 244)]),
                      ("bottom3", [(407.5, 365), (450, 387.5), (492.5, 411)])):
        ac = np.array([on_plane_b("08", uv, B)[[0, 2]] for uv in pts])
        print(name, np.round(ac, 1).tolist())
