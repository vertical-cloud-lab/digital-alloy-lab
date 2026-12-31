"""Fit a pinhole camera to photo E (8182) from picks on parts of byu-vcl's refined model (e80a925) that are NOT the
chamber's round end, then project the chamber's outline for both variants and fit the round end's tip."""
import json, math, sys
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rot

W, H = 3000, 4000
CX, CY = W / 2, H / 2

# --- picks: (name, model point mm Mark A, image px full-res, weight, note)
PICKS = [
    ("cabinet top front left",  (-403.0, 148.0, 1600.0), (1151.7, 2690.0), 1.0, "cabinet box (videos x; front y measured; top vendor)"),
    ("cabinet top front right", (342.0, 148.0, 1600.0),  (2183.0, 2730.0), 1.0, "cabinet box"),
    ("switch plate top left",   (192.0, 138.0, 1145.0),  (1739.4, 3455.6), 1.0, "main_switch (videos)"),
    ("switch plate top right",  (272.0, 138.0, 1145.0),  (1817.5, 3471.3), 1.0, "main_switch (videos)"),
    ("switch plate bottom right", (272.0, 138.0, 1055.0), (1818.4, 3579.7), 1.0, "main_switch (videos)"),
    ("lid knob ball",           (-153.4, -10.2, 1445.9), (1238.6, 2996.4), 1.0, "named point lid_knob_ball (videos)"),
]
# lines: (name, 3-D segment end points, observed image segment end points, weight)
LINES = [
    ("cabinet front left edge",  ((-403.0, 148.0, 1450.0), (-403.0, 148.0, 1600.0)), ((1149.3, 2800.0), (1151.7, 2690.0)), 1.0),
    ("cabinet front right edge", ((342.0, 148.0, 300.0), (342.0, 148.0, 1600.0)), ((2216.0, 3900.0), (2183.0, 2730.0)), 1.0),
]
OPT = dict(extra=[])


def project(params, P, f=None):
    c = params[:3]
    rv = params[3:6]
    ff = f if f is not None else params[6]
    R = Rot.from_rotvec(rv).as_matrix()          # world -> camera
    Pc = (np.asarray(P, float) - c) @ R.T
    u = CX + ff * Pc[:, 0] / Pc[:, 2]
    v = CY + ff * Pc[:, 1] / Pc[:, 2]
    return np.c_[u, v], Pc[:, 2]


def residuals(params, picks, lines, f_fixed):
    out = []
    P = np.array([p[1] for p in picks]); I = np.array([p[2] for p in picks]); w = np.array([p[3] for p in picks])
    uv, z = project(params, P, f_fixed)
    out.extend(((uv - I) * w[:, None]).ravel())
    for name, (a, b), (ia, ib), wl in lines:
        # sample the 3-D segment, measure each projected point's distance to the observed image line
        pts = np.linspace(np.asarray(a), np.asarray(b), 5)
        uvl, _ = project(params, pts, f_fixed)
        ia, ib = np.asarray(ia), np.asarray(ib)
        d = (ib - ia) / np.linalg.norm(ib - ia)
        n = np.array([-d[1], d[0]])
        out.extend(((uvl - ia) @ n) * wl)
    out.extend(np.minimum(z, 0) * 10)               # keep points in front
    return np.array(out)


def look_at(c, t, up=(0, 0, 1)):
    c, t, up = map(lambda v: np.asarray(v, float), (c, t, up))
    zc = (t - c) / np.linalg.norm(t - c)            # camera z: forward
    xc = np.cross(zc, up); xc /= np.linalg.norm(xc)  # camera x: right
    yc = np.cross(zc, xc)                            # camera y: down
    R = np.vstack([xc, yc, zc])                      # world -> camera
    return Rot.from_matrix(R).as_rotvec()


def solve(picks, lines, f_fixed=3000.0, starts=None):
    best = None
    starts = starts or [((x, y, z), (0, 300, 1300)) for x in (-400, 0, 300, 600) for y in (-3500, -2500, -1800)
                        for z in (1400, 1800, 2200)]
    for c0, t0 in starts:
        p0 = np.r_[c0, look_at(c0, t0)]
        if f_fixed is None:
            p0 = np.r_[p0, 3000.0]
        try:
            r = least_squares(residuals, p0, args=(picks, lines, f_fixed), method="lm", max_nfev=20000)
        except Exception:
            continue
        if best is None or r.cost < best.cost:
            best = r
    return best


def report(r, picks, lines, f_fixed):
    P = np.array([p[1] for p in picks]); I = np.array([p[2] for p in picks])
    uv, _ = project(r.x, P, f_fixed)
    e = np.linalg.norm(uv - I, axis=1)
    print(f"camera at {np.round(r.x[:3], 0).tolist()}  f {f_fixed if f_fixed else round(r.x[6], 0)}")
    for p, ee, q in zip(picks, e, uv):
        print(f"  {p[0]:28s} {ee:6.1f} px  (proj {q[0]:7.1f}, {q[1]:7.1f})")
    print(f"  point RMS {math.sqrt(np.mean(e ** 2)):.1f} px")
    for name, (a, b), (ia, ib), wl in lines:
        pts = np.linspace(np.asarray(a), np.asarray(b), 5)
        uvl, _ = project(r.x, pts, f_fixed)
        ia, ib = np.asarray(ia), np.asarray(ib)
        d = (ib - ia) / np.linalg.norm(ib - ia); n = np.array([-d[1], d[0]])
        print(f"  line {name:24s} max off {np.max(np.abs((uvl - ia) @ n)):.1f} px")
    R = Rot.from_rotvec(r.x[3:6]).as_matrix()
    fwd = R[2]
    print("  forward dir", np.round(fwd, 3).tolist(), " pitch up %.1f deg" % math.degrees(math.asin(fwd[2])))
    return math.sqrt(np.mean(e ** 2))


if __name__ == "__main__":
    for ff in (3000.0, None):
        print("=== f", ff)
        r = solve(PICKS, LINES, ff)
        report(r, PICKS, LINES, ff)
        np.save(f"/tmp/photoE_fit/cam_{'fixed' if ff else 'free'}.npy", r.x)
