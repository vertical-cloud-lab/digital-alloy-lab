"""How far the Wiegmann lid opens under the head, with the beam tube's halves off. Point-sampled primitives (the first
version used OCC distances on the model's B-reps and ran past ten minutes, so it was replaced by this).

Lid: its pan's box from the maker's STEP as the box helper placed it (x -213.2..157.2, y -90.2..178.4, z 142.65..164.87),
hinge pin at y 190.55, z 143.70 (6.85 mm inside the back wall's outer face, 5.1 mm above the tub's rim flange).
What rides on the lid: bounding boxes and cylinders read from ft1_parts.json, dropped 0.85 mm (the Wiegmann's lid skin
is that much lower than the Saginaw's). Box frame: the head is assumed raised 3.18 mm with the box.
Obstacles: boxes and cylinders from ft1_parts.json (bounding boxes are conservative for the tilted camera and gussets).
"""
import json, math, pathlib
import numpy as np

OUT = pathlib.Path(__file__).parent
HY, HZ, DROP = 190.55, 143.70, -0.85


def box_pts(x0, x1, y0, y1, z0, z1, h=3.0):
    xs, ys, zs = (np.arange(a, b + 1e-9, h) for a, b in ((x0, x1), (y0, y1), (z0, z1)))
    xs, ys, zs = np.append(xs, x1), np.append(ys, y1), np.append(zs, z1)
    P = []
    for X, Y, Z in ((xs, ys, [z0, z1]), (xs, [y0, y1], zs), ([x0, x1], ys, zs)):
        g = np.array(np.meshgrid(X, Y, Z)).reshape(3, -1).T
        P.append(g)
    return np.vstack(P)


def cyl_pts(cx, cy, r, z0, z1, n=180, hz=2.0):
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    P = []
    for z in np.append(np.arange(z0, z1, hz), z1):
        P.append(np.c_[cx + r * np.cos(a), cy + r * np.sin(a), np.full(n, z)])
    for rr in np.arange(0, r, 4.0):
        P.append(np.c_[cx + rr * np.cos(a), cy + rr * np.sin(a), np.full(n, z1)])
    return np.vstack(P)


d = DROP
LID = {
    "lid pan": box_pts(-213.23, 157.23, -90.18, 178.39, 142.65, 164.87, 4.0),
    "window ring and flange Ø120 (MK-02a/b)": cyl_pts(0, -6.5, 60.0, 165.72 + d, 179.22 + d),
    "flange spigot Ø91 (MK-02b)": cyl_pts(0, -10.0, 45.5, 179.22 + d, 182.22 + d),
    "camera port ring (MK-19)": box_pts(-120, -70, -75, -25, 165.7 + d, 190.9 + d),
    "layer camera lens (bbox)": box_pts(-132.8, -90.7, -79.9, -37.6, 174.6 + d, 217.5 + d),
    "layer camera and wedge (bbox)": box_pts(-152.3, -102.0, -95.2, -46.1, 196.4 + d, 235.1 + d),
    "camera post (bbox)": box_pts(-177.6, -134.7, -102.2, -50.1, 165.7 + d, 212.3 + d),
    "thermocouple plugs on the lid": box_pts(72, 106.2, 0.2, 41.8, 166.0 + d, 174.0 + d),
}
# obstacles: ("box", x0, x1, y0, y1, z0, z1) or ("cyl", cx, cy, r, z0, z1)
OBS = {
    "lens collar MK-10c (Ø136)": ("cyl", 0, -30, 68.0, 288.09, 328.09),
    "collar's tube spigot (Ø87)": ("cyl", 0, -10, 43.5, 285.09, 288.09),
    "f-theta lens (Ø119.8)": ("cyl", 0, -30, 59.9, 298.09, 346.69),
    "tube interlock switch on the collar": ("box", 68, 92, -40, -20, 296.09, 314.09),
    "input mirror block": ("box", -220.45, -116.15, -102.38, -16.68, 340.69, 423.79),
    "mirror mount": ("box", -233.02, -168.47, -100.58, -18.38, 341.96, 398.53),
    "input turret": ("box", -110.55, -69.15, -99.88, -19.88, 352.29, 409.04),
    "MON4 branch plate MK-22a and fold cube": ("box", -283.55, -237.45, -89.88, -29.88, 351.29, 411.29),
    "head plate MK-09a": ("box", -69.15, -57.15, -135.85, 163.35, 356.29, 476.29),
    "far-side plate MK-09f": ("box", 149.75, 159.75, -135.85, 163.35, 356.29, 476.29),
    "gussets MK-09e/g (bbox)": ("box", -124.15, -69.15, -104.6, 26.0, 356.29, 456.29),
    "scan head": ("box", -57.15, 149.75, -109.88, 30.12, 346.69, 531.29),
    "front cross-beam": ("box", -265.5, 209.5, -165.85, -135.85, 426.29, 456.29),
    "back cross-beam": ("box", -265.5, 209.5, 163.35, 193.35, 426.29, 456.29),
}
TOL = 0.5


def inside(P, o):
    if o[0] == "box":
        _, x0, x1, y0, y1, z0, z1 = o
        return ((P[:, 0] > x0 - TOL) & (P[:, 0] < x1 + TOL) & (P[:, 1] > y0 - TOL) & (P[:, 1] < y1 + TOL)
                & (P[:, 2] > z0 - TOL) & (P[:, 2] < z1 + TOL))
    _, cx, cy, r, z0, z1 = o
    return (np.hypot(P[:, 0] - cx, P[:, 1] - cy) < r + TOL) & (P[:, 2] > z0 - TOL) & (P[:, 2] < z1 + TOL)


def rot(P, a):
    """Open by a degrees: the front (-y) rises about the hinge pin."""
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    dy, dz = P[:, 1] - HY, P[:, 2] - HZ
    return np.c_[P[:, 0], HY + dy * c + dz * s, HZ + dz * c - dy * s]


first = {}
for a in np.arange(0.0, 100.01, 0.25):
    for ln, P in LID.items():
        if ln in first:
            continue
        Q = rot(P, a)
        for on, o in OBS.items():
            if inside(Q, o).any():
                first[ln] = (float(a), on)
                break
print("first contact (within 0.5 mm) as the lid opens, tube halves off, Wiegmann hinge:")
for ln, (a, on) in sorted(first.items(), key=lambda kv: kv[1][0]):
    print("  %6.2f deg  %-42s meets %s" % (a, ln, on))
for ln in LID:
    if ln not in first:
        print("  none to 100 deg  %s" % ln)
amin = min(v[0] for v in first.values())
r_front = math.hypot(-90.18 - HY, 164.87 - HZ)
a0 = math.atan2(164.87 - HZ, HY + 90.18)
print("free angle about %.1f deg; the lid's front top edge then stands %.0f mm above its closed height"
      % (amin - 0.25, r_front * (math.sin(math.radians(amin - 0.25) + a0) - math.sin(a0))))
# the same with the collar slid off the lens as well (lens and its switch stay)
OBS2 = {k: v for k, v in OBS.items() if "collar" not in k and "switch" not in k}
first2 = {}
for a in np.arange(0.0, 100.01, 0.25):
    for ln, P in LID.items():
        if ln in first2:
            continue
        Q = rot(P, a)
        for on, o in OBS2.items():
            if inside(Q, o).any():
                first2[ln] = (float(a), on)
                break
print("with the collar (and its switch) off the lens too:")
for ln, (a, on) in sorted(first2.items(), key=lambda kv: kv[1][0])[:4]:
    print("  %6.2f deg  %-42s meets %s" % (a, ln, on))
json.dump(dict(with_collar=first, collar_off=first2), open(OUT / "lid_swing.json", "w"), indent=1)
