"""Calibrate the cameras of photos 06 and 08 on the housing: f and pose from the housing's corners (SCANLAB's 206.9 x
140 x 180 box, the objective axis 57.15 from the entrance face and 79.88 / 60.12 from the sides) and the drawing's holes,
with the principal point held at the 1000 x 1000 image's center. Writes CAL/cam06.npy and CAL/cam08.npy.

Corners are intersections of line segments that OpenCV's LSD found along the housing's edges (their pixels are written
out below; weight 1, photo 06's corner E 0.5); holes and screw heads were picked by hand on zoomed crops (weight 2).
Points that a first fit of photo 08 left 6-16 px off were dropped: the corners E_right (x0, y1, 0) and F_left
(xf, y0, 180), and the D-sub jack screws."""
import sys

import numpy as np

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from camfit import fit, project  # noqa: E402
from common import CAL  # noqa: E402
from scipy.optimize import least_squares  # noqa: E402

X0, Y0, Y1, Z1, XF = -57.15, -79.88, 60.12, 180.0, 149.75
# (head point, pixel, weight)
VIEWS = {
    "06": {   # from below, the -y side and the entrance face toward the camera
        "A (x0,y0,0)": ((X0, Y0, 0.0), (514.89, 499.71), 1.0),
        "B (x0,y0,180)": ((X0, Y0, Z1), (822.60, 379.49), 1.0),
        "C (xf,y0,180)": ((XF, Y0, Z1), (806.93, 817.68), 1.0),
        "D (xf,y0,0)": ((XF, Y0, 0.0), (517.66, 968.08), 1.0),
        "E (xf,y1,0)": ((XF, Y1, 0.0), (297.23, 839.46), 0.5),
        "bottom cb (-49.15,-72.88)": ((-49.15, -72.88, 0.0), (500, 511), 2.0),
        "bottom M6 (-36,-72)": ((-36.0, -72.0, 0.0), (502, 543), 2.0),
        "bottom 6H7 (-21,-72)": ((-21.0, -72.0, 0.0), (502, 580), 2.0),
        "bottom 6H7 (21,-72)": ((21.0, -72.0, 0.0), (502, 677), 2.0),
        "bottom M6 (36,-72)": ((36.0, -72.0, 0.0), (503, 712), 2.0),
        "bottom cb (77.35,-72.88)": ((77.35, -72.88, 0.0), (505, 805), 2.0),
        "bottom cb (144.95,-72.88)": ((144.95, -72.88, 0.0), (504, 946), 2.0),
    },
    "08": {   # from above, the +y side and the entrance face toward the camera
        "E_near (x0,y1,180)": ((X0, Y1, Z1), (360.67, 553.16), 1.0),
        "E_back (x0,y0,180)": ((X0, Y0, Z1), (171.38, 430.32), 1.0),
        "F_near (xf,y1,180)": ((XF, Y1, Z1), (368.11, 1000.36), 1.0),
        "F_right (xf,y1,0)": ((XF, Y1, 0.0), (696.55, 858.78), 1.0),
        "entrance head (53.12,173)": ((X0, 53.12, 173.0), (366.5, 541.5), 2.0),
        "entrance head (-72.88,173)": ((X0, -72.88, 173.0), (191.5, 432.5), 2.0),
        "entrance head (52.62,72.5)": ((X0, 52.62, 72.5), (571.5, 474.5), 2.0),
        "entrance M6 (-67.98,149.93)": ((X0, -67.98, 149.93), (247.5, 421.5), 2.0),
    },
}

def f_sigma(p, X, x, w):
    """1-sigma of f and of the camera's distance with the principal point held: the weighted residuals' Jacobian in the
    7 free parameters, scaled by their variance (camfit.fit's own sd is nan when the principal point is held)."""
    X, x, w = np.asarray(X, float), np.asarray(x, float), np.asarray(w, float)

    def r7(q):
        u, _ = project(np.r_[q[0], p[1], p[2], q[1:]], X)
        return ((u - x) * w[:, None]).ravel()
    sol = least_squares(r7, np.r_[p[0], p[3:]])
    dof = max(1, sol.fun.size - 7)
    cov = np.linalg.pinv(sol.jac.T @ sol.jac) * float(sol.fun @ sol.fun / dof)
    return float(np.sqrt(cov[0, 0])), float(np.sqrt(np.diag(cov)[4:7].sum()))


if __name__ == "__main__":
    CAL.mkdir(parents=True, exist_ok=True)
    for view, pts in VIEWS.items():
        X = [v[0] for v in pts.values()]
        x = [v[1] for v in pts.values()]
        w = [v[2] for v in pts.values()]
        p, err, sd = fit(X, x, 2700.0, (1000, 1000), fix_pp=True, w=w)
        sf, st = f_sigma(p, X, x, w)
        print(f"{view}: f {p[0]:.0f} +- {sf:.0f} px, {len(X)} points, rms {np.sqrt(np.mean(err ** 2)):.2f} px, "
              f"max {err.max():.2f} px, camera {np.linalg.norm(p[6:9]):.0f} +- {st:.0f} mm from the head's origin")
        for k, e in zip(pts, err):
            print(f"   {k:30s} {e:.2f}")
        np.save(CAL / f"cam{view}.npy", p)
