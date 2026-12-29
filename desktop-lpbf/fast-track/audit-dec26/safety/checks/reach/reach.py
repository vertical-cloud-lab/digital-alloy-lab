"""Independent reach check for FT-1's direct beam (box, T3 bed). All numbers typed from the design files in
the repo at 499a3a4 (see ../../reach-check.md for file:line). No import of the design's code. mm; origin at the bed center on the
powder plane; +y to the back; z up.

    python reach.py pivot > reach_out_pivot.txt
    python reach.py line > reach_out_line.txt
"""
import json
import math
import os
import sys

import numpy as np
from scipy.optimize import minimize

IN = 25.4
N_FS = 1.4496
F = 254.4
D_BEAM = 5.0
# ---- levels (ft_model.levels, box) ----
DECK_T, SO_L, WELL_H = 10.0, 12.7, 40.0
FLOOR = -(DECK_T + SO_L + WELL_H)            # -62.7 inside floor = deck underside
DECK = FLOOR + DECK_T                        # -52.7 deck top
BOX_T = 0.075 * IN                           # 1.905
LID_IN = 128.73 - 1.905 - (-101.6 + 1.905)   # 226.52 (ef_saginaw.LID_IN)
ROOF_IN = FLOOR + LID_IN                     # 163.82 lid underside
ROOF_OUT = ROOF_IN + BOX_T                   # 165.725
LENS_BOT = 296.2 + 6.1 * (1 - 1 / N_FS)      # 298.09
PIV_AIR = 394.3                              # pivot above the focus (air)
AXIS = np.array([0.0, -30.0])
WIN_C, TUBE_C, CS_C = (0.0, -6.5), (0.0, -10.0), (0.0, -3.0)
HR = 5.0 + 2.5                               # ring height
ZF = ROOF_OUT + HR                           # flange bottom 173.225
CS_Z = 130.0
# box inside and deck outline
XC, YC = -28.0, 45.0
BOX_IN = (16 * IN - 2 * BOX_T, 12 * IN - 2 * BOX_T)
WALL = (XC - BOX_IN[0] / 2, XC + BOX_IN[0] / 2, YC - BOX_IN[1] / 2, YC + BOX_IN[1] / 2)
DECK_XY = (-181.0, 125.0, YC - 122.5, YC + 122.5)
COLLAR_IN = (XC - 342.9 / 2, XC + 342.9 / 2, YC - 241.3 / 2, YC + 241.3 / 2)   # the body's opening (trough collar)

# ---- apertures: name, center, radius, z_lo, z_hi ----
AP_ALL = [
    ("lens exit bore D70 (as drawn)", tuple(AXIS), 35.0, LENS_BOT + 1.5, LENS_BOT + 1.5),
    ("collar floor ring + spigot D80", TUBE_C, 40.0, LENS_BOT - 13.0, LENS_BOT - 4.0),
    ("beam tube D88", TUBE_C, 44.0, ZF + 6.0, LENS_BOT - 10.0),
    ("window flange + spigot D88", TUBE_C, 44.0, ZF, ZF + 9.0),
    ("window ring D90", WIN_C, 45.0, ROOF_OUT, ROOF_OUT + 2.0),
    ("door bore D94 (304)", WIN_C, 47.0, ROOF_IN, ROOF_OUT),
    ("inner clamp ring D90", WIN_C, 45.0, ROOF_IN - 6.0, ROOF_IN),
    ("cover-slide holder D92", CS_C, 46.0, CS_Z - 4.5, ROOF_IN - 6.0),
]
WINDOW = (ROOF_OUT + 2.0, ROOF_OUT + 7.0)    # glass, 5 mm
SLIDE = (CS_Z, CS_Z + 1.0)                   # glass, 1 mm
CFG = {
    "C1 window + holder + slide in": dict(ap=AP_ALL, glass=[WINDOW, SLIDE]),
    "C2 holder (and slide) off, window in": dict(ap=AP_ALL[:-1], glass=[WINDOW]),
    "C3 window glass and holder out, rings and flange on": dict(ap=AP_ALL[:-1], glass=[]),
    "C4 whole MK-02 stack off the lid, tube on (door bore D94 bare)": dict(
        ap=[a for a in AP_ALL if a[0].startswith(("lens", "collar", "beam tube", "door"))], glass=[]),
}
Z_PIV = LENS_BOT + (PIV_AIR - 296.2)         # real height of the pivot (fixed to the head)


def gfac(s2):
    """1 - cos u / sqrt(n^2 - sin^2 u) for tan^2 u = s2: the part of a slab's thickness a ray does not 'use' sideways."""
    c2 = 1.0 / (1.0 + s2)
    return 1.0 - np.sqrt(c2) / np.sqrt(N_FS ** 2 - (1.0 - c2))


def glass_above(z, glass):
    return [max(0.0, b - max(z, a)) for a, b in glass]


def h_air(z, s2, glass, piv_air=PIV_AIR, z_piv=None):
    """Air-equivalent height above the focus of the plane at real height z, for a ray of slope^2 s2."""
    z_piv = Z_PIV if z_piv is None else z_piv
    red = sum(glass_above(z, glass)) * gfac(s2)
    return piv_air - ((z_piv - z) - red)


def pos_pivot(v, z, glass, piv_air=PIV_AIR, z_piv=None):
    """Pivot model. v = (Fx, Fy, dx, dy): focal point F (air frame) and the ray's slope offset from the chief ray."""
    Fp = np.array(v[:2])
    s = (AXIS - Fp) / piv_air + np.array(v[2:4])
    return Fp + s * h_air(z, float(s @ s), glass, piv_air, z_piv)


def pos_line(v, z, glass, z_ref):
    """Any straight line: v = (ax, ay, sx, sy): point at z_ref, slope (horizontal per unit descent)."""
    a, s = np.array(v[:2]), np.array(v[2:4])
    s2 = float(s @ s)
    red = sum(max(0.0, min(b, z_ref) - max(z, a_)) for a_, b in glass) * gfac(s2)
    return a + s * ((z_ref - z) - red)


def support(d, z_t, cfg, model="pivot", dmax=0.0, lim=None, piv_air=PIV_AIR, skip_lens=False, lens_r=None):
    """Farthest reach along unit vector d at height z_t. Returns (value, point, active apertures)."""
    ap, glass = CFG[cfg]["ap"], CFG[cfg]["glass"]
    if skip_lens:
        ap = [a for a in ap if not a[0].startswith("lens")]
    if lens_r is not None:
        ap = [(n, c, (lens_r[0] if n.startswith("lens") else r), (lens_r[1] if n.startswith("lens") else z0),
               (lens_r[1] if n.startswith("lens") else z1)) for n, c, r, z0, z1 in ap]
    z_piv = LENS_BOT + (piv_air - 296.2)
    z_ref = max(a[4] for a in ap)
    if model == "pivot":
        P = lambda v, z: pos_pivot(v, z, glass, piv_air, z_piv)
        x0 = np.array([AXIS[0] + 1.0, AXIS[1] + 20.0, 0.0, 0.0])
    else:
        P = lambda v, z: pos_line(v, z, glass, z_ref)
        x0 = np.array([0.0, -20.0, 0.0, 0.05])
    cons = []
    planes = []
    for n, c, r, z0, z1 in ap:
        for z in sorted({z0, z1}):
            planes.append((n, c, r, z))
            cons.append(dict(type="ineq", fun=lambda v, c=c, r=r, z=z: (r * r - np.sum((P(v, z) - np.array(c)) ** 2)) / r))
    if model == "pivot":
        if dmax > 0:
            cons.append(dict(type="ineq", fun=lambda v: (dmax ** 2 - v[2] ** 2 - v[3] ** 2) * 1e4))
        else:
            cons.append(dict(type="eq", fun=lambda v: v[2] * 100))
            cons.append(dict(type="eq", fun=lambda v: v[3] * 100))
        if lim is not None:
            for i in (0, 1):
                cons.append(dict(type="ineq", fun=lambda v, i=i: F * lim[i] - (v[i] - AXIS[i])))
                cons.append(dict(type="ineq", fun=lambda v, i=i: F * lim[i] + (v[i] - AXIS[i])))
    d = np.array(d, float)
    best = None
    starts = [x0]
    if model == "pivot":
        starts += [np.array([AXIS[0] + 30 * d[0], 5.0 + 30 * d[1], 0, 0])]
    else:
        starts += [np.array([-20 * d[0], -20 - 20 * d[1], 0.1 * d[0], 0.05 + 0.1 * d[1]])]
    for st in starts:
        r_ = minimize(lambda v: -float(d @ P(v, z_t)), st, constraints=cons, method="SLSQP",
                      options=dict(maxiter=400, ftol=1e-10))
        ok = all(c["fun"](r_.x) > -1e-5 for c in cons if c["type"] == "ineq")
        if ok and (best is None or -r_.fun > best[0]):
            best = (-r_.fun, r_.x)
    if best is None:
        return None
    v = best[1]
    act = [f"{n} @z{z:.1f}" for n, c, r, z in planes if r - math.hypot(*(P(v, z) - np.array(c))) < 2e-3]
    if model == "pivot" and lim is not None:
        for i, nm in ((0, "head limit x"), (1, "head limit y")):
            if F * lim[i] - abs(v[i] - AXIS[i]) < 1e-3:
                act.append(nm)
    return best[0], P(v, z_t), act, v


def reach_table(cfg, model, dmax=0.0, lim=None, piv_air=PIV_AIR, skip_lens=False, lens_r=None, nd=180, planes=(DECK, FLOOR)):
    out = {}
    for z_t in planes:
        row = {}
        for nm, d in (("front -y", (0, -1)), ("back +y", (0, 1)), ("left -x", (-1, 0)), ("right +x", (1, 0))):
            s = support(d, z_t, cfg, model, dmax, lim, piv_air, skip_lens, lens_r)
            row[nm] = dict(reach=round(s[0], 2), pt=[round(float(a), 2) for a in s[1]], clip=s[2])
        far = (0.0, np.array([0.0, 0.0]), [])
        for k in range(nd):
            a = 2 * math.pi * k / nd
            s = support((math.cos(a), math.sin(a)), z_t, cfg, model, dmax, lim, piv_air, skip_lens, lens_r)
            if s is None:
                continue
            r = math.hypot(*(s[1] - AXIS))
            if r > far[0]:
                far = (r, s[1], s[2])
        if nd:
            row["farthest from the lens axis"] = dict(r=round(far[0], 2), pt=[round(float(a), 2) for a in far[1]], clip=far[2])
        x0, x1, y0, y1 = DECK_XY
        row["margin to the deck edge"] = dict(front=round(-row["front -y"]["reach"] - y0, 2), back=round(y1 - row["back +y"]["reach"], 2),
                                              left=round(-row["left -x"]["reach"] - x0, 2), right=round(x1 - row["right +x"]["reach"], 2))
        out[f"z={z_t:.1f}"] = row
    return out


def show(title, tab):
    print("\n## " + title)
    for zk, row in tab.items():
        print(f"  plane {zk}")
        for k, v in row.items():
            print(f"    {k:30s} {json.dumps(v)}")


if __name__ == "__main__":
    print(f"levels: floor {FLOOR:.2f} deck top {DECK:.2f} lid underside {ROOF_IN:.2f} lid top {ROOF_OUT:.3f} lens bottom {LENS_BOT:.3f} "
          f"pivot real z {Z_PIV:.2f}")
    print("box inside x %.2f..%.2f y %.2f..%.2f; deck x %.1f..%.1f y %.1f..%.1f" % (*WALL, *DECK_XY))
    for n, c, r, z0, z1 in AP_ALL:
        print(f"  aperture {n:36s} center {c} r {r:5.1f} z {z0:8.3f}..{z1:8.3f}")
    DW2 = 2 * (D_BEAM / 2) / F
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    res = {}
    for cfg in CFG:
        if which in ("all", "pivot"):
            for lab, kw in (("pivot 394.3, chief ray, unlimited deflection", dict()),
                            ("pivot 394.3, to 2w, unlimited deflection", dict(dmax=DW2)),
                            ("pivot 394.3, chief ray, head +-0.35 rad", dict(lim=(0.35, 0.35))),
                            ("pivot 394.3, to 2w, head +-0.35 rad", dict(lim=(0.35, 0.35), dmax=DW2)),
                            ("pivot 394.3, chief ray, head +-0.26 x / +-0.40 y rad", dict(lim=(0.26, 0.40))),
                            ("pivot 296 (k 0.86), chief ray, unlimited", dict(piv_air=296.0, skip_lens=True)),
                            ("pivot 439 (k 0.58), chief ray, unlimited", dict(piv_air=439.0)),
                            ("pivot 296 (k 0.86), to 2w, unlimited", dict(piv_air=296.0, skip_lens=True, dmax=DW2))):
                t = reach_table(cfg, "pivot", nd=(72 if ("394.3" in lab and "0.26" not in lab) else 0), **kw)
                res[f"{cfg} | {lab}"] = t
                show(f"{cfg} | {lab}", t)
        if which in ("all", "line"):
            for lab, kw in (("any straight line from the lens bore D70", dict()),
                            ("any straight line from a D104 lens exit (ring opening)", dict(lens_r=(52.0, LENS_BOT)))):
                t = reach_table(cfg, "line", nd=72, **kw)
                res[f"{cfg} | {lab}"] = t
                show(f"{cfg} | {lab}", t)
    json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f"reach_{which}.json"), "w"), indent=1, default=lambda o: o if not isinstance(o, np.ndarray) else o.tolist())
