"""Field-calibration grids against the back-reflection keep-out (finding F14).

Two versions of the same S2 step exist:
- PR 508 (c7437d4), commissioning check 7: 9 x 9 crosses at 5 mm over +-20 mm about machine (0, 0), arms +-1 mm,
  50 W at 1000 mm/s, the crosses whose arms reach into the keep-out left out;
- PR 556 (6b4855a), control/ftctl/fieldcal.py: every node of a 5 mm grid inside a 60 mm circle about machine (0, 0),
  arms +-0.6 mm, 40 W at 500 mm/s, and a check grid half a pitch off inside a 55 mm circle.

The lens axis is at machine (0, -30) and the keep-out is 15 mm about it (control/ftctl/config.py, BackReflection).
This script builds both grids from those descriptions (it does not import the repo's code), counts the crosses whose
arms come inside the keep-out, and gives the share of a mirror-like return that reaches the fiber's core at each
(the flat-surface overlap of backreflect.py), and a first estimate of whether the mark melts the plate.
"""
import json
import math
import pathlib

import numpy as np

AXIS = np.array([0.0, -30.0])       # lens axis, machine mm
R_KEEP = 15.0                       # keep-out radius about it
F = 254.4                           # f-theta focal length, mm
LAM = 1.07e-3                       # mm
M2 = 1.1
D_BEAM = 5.0                        # collimated beam, 1/e2 diameter
K_Y, K_X = 0.58, 0.463              # chief-ray factor for the Y and X mirrors (field_ghosts.py, low end)

w0 = 2 * M2 * LAM * F / (math.pi * D_BEAM)          # focus radius, mm
theta0 = D_BEAM / 2 / F                             # far-field half-angle of the focused cone, rad


def core_share_flat(r_mm, k):
    """Share of a mirror-like return from a flat surface r from the lens axis that overlaps the outgoing mode:
    the chief ray is k*r/F off vertical, the return leaves at twice that, and the overlap of two equal Gaussian
    beams tilted by 2*theta is exp(-(2*theta/theta0)^2)."""
    th = k * r_mm / F
    return math.exp(-(2 * th / theta0) ** 2)


def cross_min_dist(p, arm):
    """Nearest distance from the lens axis to either arm of a cross at p."""
    d = []
    for a, b in (((p[0] - arm, p[1]), (p[0] + arm, p[1])), ((p[0], p[1] - arm), (p[0], p[1] + arm))):
        a, b = np.array(a), np.array(b)
        t = np.clip(np.dot(AXIS - a, b - a) / np.dot(b - a, b - a), 0, 1)
        d.append(float(np.hypot(*(a + t * (b - a) - AXIS))))
    return min(d)


def circle_grid(pitch, dia, shift=0.0):
    n = int(math.floor(38.0 / pitch + 1e-9))
    g = np.arange(-n, n + 1) * pitch
    X, Y = np.meshgrid(g, g)
    P = np.c_[X.ravel(), Y.ravel()]
    return P[np.hypot(P[:, 0], P[:, 1]) <= dia / 2 + 1e-9] + shift


def square_grid(half, pitch):
    g = np.arange(-half, half + 1e-9, pitch)
    X, Y = np.meshgrid(g, g)
    return np.c_[X.ravel(), Y.ravel()]


def report(name, P, arm, power_W):
    d = np.array([cross_min_dist(p, arm) for p in P])
    inside = d < R_KEEP - 1e-9
    rows = []
    for p, dd in sorted(zip(P[inside].tolist(), d[inside].tolist()), key=lambda t: t[1]):
        r_axis = float(np.hypot(p[0] - AXIS[0], p[1] - AXIS[1]))
        # the node's offset from the axis is mostly along y for the nodes on x = 0; take the worse (x) factor as a bound
        rows.append(dict(node_mm=p, nearest_mm=round(dd, 2),
                         core_share_y=core_share_flat(max(dd, 0.0), K_Y), core_share_x=core_share_flat(max(dd, 0.0), K_X),
                         r_axis_mm=round(r_axis, 2)))
    return dict(grid=name, crosses=int(len(P)), arm_mm=arm, power_W=power_W, inside_keepout=int(inside.sum()),
                nearest_to_axis_mm=round(float(d.min()), 2), on_axis=bool((d < 1e-6).any()), rows=rows)


def melts(power_W, v_mm_s, absorb, k_W_mK=167.0, alpha_m2_s=6.9e-5, T0=25.0):
    """Peak surface temperature under a moving Gaussian spot on a thick plate (steady point value of the
    Gaussian-source solution, integrated numerically along the track)."""
    w = w0 * 1e-3
    a = w / math.sqrt(2)                       # exp(-r^2/a^2) radius
    v = v_mm_s * 1e-3
    q = absorb * power_W
    # T(0,0,0) at the beam center = q/(pi^1.5 k) * int_0^inf exp(-(v t')^2... ) written in s = sqrt(4 alpha t)
    s = np.linspace(1e-9, 600 * a, 1200000)
    t = s ** 2 / (4 * alpha_m2_s)
    integ = np.exp(-(v * t) ** 2 / (a ** 2 + s ** 2)) / (a ** 2 + s ** 2)
    dT = q / (math.pi ** 1.5 * k_W_mK) * np.trapezoid(integ, s)
    return T0 + float(dT)


out = dict(lens_axis_mm=AXIS.tolist(), keepout_mm=R_KEEP, w0_um=w0 * 1e3, theta0_mrad=theta0 * 1e3)

# PR 556: the full grid and its half-pitch check grid
g556 = circle_grid(5.0, 60.0)
c556 = circle_grid(5.0, 55.0, shift=2.5)
out["pr556_grid"] = report("PR 556 fieldcal.grid_points(5, 60)", g556, 0.6, 40.0)
out["pr556_check"] = report("PR 556 check grid (5, 55) + 2.5", c556, 0.6, 40.0)

# PR 556's orientation mark: fieldcal.grid_layer(mark_origin=True) draws an L "beside the lowest-left point", found as
# the first point when sorted by y, then x. In a circular grid that is the bottom node, not a corner.
order = np.lexsort((g556[:, 0], g556[:, 1]))
x0, y0 = g556[order[0]]
ox, oy = x0 + 1.5, y0 + 1.5
L_segs = [((ox, oy + 3.0), (ox, oy)), ((ox, oy), (ox + 1.5, oy))]
L_pts = np.array([np.array(a) + t * (np.array(b) - np.array(a)) for a, b in L_segs for t in np.linspace(0, 1, 301)])
L_r = np.hypot(*(L_pts - AXIS).T)
out["pr556_L_mark"] = dict(lowest_left_node_mm=[float(x0), float(y0)], corner_mm=[float(ox), float(oy)],
                           length_mm=4.5, time_ms_at_500_mm_s=4.5 / 500 * 1e3,
                           nearest_to_axis_mm=float(L_r.min()), farthest_from_axis_mm=float(L_r.max()),
                           core_share_y_at_nearest=core_share_flat(float(L_r.min()), K_Y),
                           core_share_x_at_nearest=core_share_flat(float(L_r.min()), K_X),
                           core_share_y_mean=float(np.mean([core_share_flat(r, K_Y) for r in L_r])),
                           core_share_x_mean=float(np.mean([core_share_flat(r, K_X) for r in L_r])))

# PR 508: 9 x 9 over +-20, the eight named crosses left out; the check grid 8 x 8 at +-17.5, the four at y = -17.5 left out
g508 = square_grid(20.0, 5.0)
left_out = {(x, -20.0) for x in (-10.0, -5.0, 0.0, 5.0, 10.0)} | {(x, -15.0) for x in (-5.0, 0.0, 5.0)}
g508k = np.array([p for p in g508.tolist() if tuple(p) not in left_out])
out["pr508_grid_all81"] = report("PR 508, all 81 (before leaving any out)", g508, 1.0, 50.0)
out["pr508_grid"] = report("PR 508 burned_grid_layer as described (73)", g508k, 1.0, 50.0)
c508 = np.array([p for p in square_grid(17.5, 5.0).tolist()])
c508k = np.array([p for p in c508.tolist() if not (abs(p[1] + 17.5) < 1e-9 and abs(p[0]) < 10.0)])
out["pr508_check_all64"] = report("PR 508 check grid, all 64", c508, 1.0, 50.0)
out["pr508_check"] = report("PR 508 check grid with four at y = -17.5 left out (60)", c508k, 1.0, 50.0)

# does the mark melt aluminum? 6061 and 5052 melt from about 580 to 650 C
out["peak_surface_C"] = {f"{P:g} W, {v:g} mm/s, absorbed {A:g}": round(melts(P, v, A))
                         for P, v in ((40.0, 500.0), (50.0, 1000.0)) for A in (0.1, 0.2, 0.3, 0.5)}
# self-check of the temperature integral: v = 0 must give q / (2 sqrt(pi) k a)
a = w0 * 1e-3 / math.sqrt(2)
out["self_check_stationary_K"] = dict(numeric=melts(40.0, 0.0, 0.5) - 25.0,
                                      closed_form=0.5 * 40.0 / (2 * math.sqrt(math.pi) * 167.0 * a))



def lands(X, Y, f=F):
    """Where an ideal f-theta lens puts the spot when the two mirrors are commanded linearly (optical angles X/f about
    the first mirror's axis and Y/f about the second's, no correction table). The direction after both mirrors is
    (sin a, cos a sin b, cos a cos b); the lens maps the angle from its axis to radius f*theta and keeps the azimuth.
    The mirrors' separation and the lens's own distortion are left out, so this is the geometric part only."""
    a, b = X / f, Y / f
    d = np.array([math.sin(a), math.cos(a) * math.sin(b), math.cos(a) * math.cos(b)])
    th = math.acos(d[2])
    if th < 1e-12:
        return 0.0, 0.0
    return f * th * d[0] / math.sin(th), f * th * d[1] / math.sin(th)


# field positions about the lens axis (x, y - (-30)): the T3 blanks are 104 x 13 mm at machine y = -7.5, 8.5, 24.5
dist = {}
for name, (X, Y) in {"bed corner (20, 20) machine": (20.0, 50.0), "bed edge (0, 20)": (0.0, 50.0),
                     "bar 1 end, outer edge (52, -1)": (52.0, 29.0), "bar 2 end, outer edge (52, 15)": (52.0, 45.0),
                     "bar 3 end, outer edge (52, 31)": (52.0, 61.0), "bar 3 mid, outer edge (0, 31)": (0.0, 61.0),
                     "grid edge of PR 556 (30, 0)": (30.0, 30.0)}.items():
    x, y = lands(X, Y)
    dist[name] = dict(commanded_from_axis_mm=[X, Y], error_um=[round((x - X) * 1e3), round((y - Y) * 1e3)])
out["uncorrected_two_mirror_distortion"] = dist
pathlib.Path(__file__).with_name("out").mkdir(exist_ok=True)
pathlib.Path(__file__).with_name("out").joinpath("grid_keepout.json").write_text(json.dumps(out, indent=1))
for k in ("pr556_grid", "pr556_check", "pr508_grid_all81", "pr508_grid", "pr508_check_all64", "pr508_check"):
    r = out[k]
    print(f"{r['grid']}: {r['crosses']} crosses, {r['inside_keepout']} inside the keep-out, nearest "
          f"{r['nearest_to_axis_mm']} mm, on the axis: {r['on_axis']}")
    for row in r["rows"][:12]:
        print(f"    node {row['node_mm']}, arm nearest {row['nearest_mm']} mm: flat-mirror core share "
              f"{row['core_share_y']:.2e} (y) to {row['core_share_x']:.2e} (x)")
print("PR 556 L mark:", {k: (round(v, 4) if isinstance(v, float) else v) for k, v in out["pr556_L_mark"].items()})
print("peak surface temperature, C:", out["peak_surface_C"])
print("self-check, stationary rise K:", out["self_check_stationary_K"])
for k, v in dist.items():
    print("uncorrected field error at", k, v["error_um"], "um")
