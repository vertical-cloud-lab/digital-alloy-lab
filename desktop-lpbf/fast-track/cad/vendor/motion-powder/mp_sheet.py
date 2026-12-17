"""The hoppers (MK-08a/b for the Ø40, MK-28a/b for FT-1T3) as bent 0.79 mm 304 sheet: fab/parts.py's flat patterns
folded with their real inside radius (r = t = 0.79, K 0.44), so the 3D part is what the press brake gives.

Each hopper is two walls. A: wall, the V's lip, and both end walls (with the V's trapezoid). B: wall, lip, and a rivet
flange at each end that nests inside A's end walls. 4 x 3/32 in. blind rivets join them (MK-08: 6 since #492, a
third pair under its 60 mm rim).

fold(kind, fix=True) returns the two walls, the rivets, and a report. fix=False folds fab's patterns as they were
before #349: they counted each wall's flat length as the hopper's inside length, so the two inside radii of the end
bends came on top, and the parts didn't nest or line up. fix=True folds the corrected patterns (FIXES), which
fab/parts.py now draws (MK-08a/b, MK-28a/b).

Hopper frame: x across (wall A at -x), y along the slit, z up from the powder plane (fab's frame).
"""
from __future__ import annotations

import math

import cadquery as cq
from shapely.geometry import LineString

V = cq.Vector
T = 0.79                 # 0.031 in. 304 (fab SHEET_T)
R_IN = 0.79              # inside bend radius = t (fab)
K = 0.44                 # fab K_FACTOR
RIVET = dict(d=2.4, head_d=4.8, head_h=0.8, tail_d=3.2, tail_h=2.2)     # 3/32 in. dome-head blind rivet (est.)

# the corrections fold(fix=True) applies to fab's flat patterns (FIXES are quoted in FIDELITY.md and the PR)
FIXES = [
    "A's wall: flat length hw - 2r between the end bends (fab: hw), so the end walls' inside faces are hw apart",
    "B's wall: flat length hw - 2r - 2t (fab: hw), so its flanges nest inside A's end walls",
    "A's end-wall rivet holes 4.08 mm from the free edge (fab: 2.5), over B's flange holes (2.5 from its bend)",
    "A's end-wall V trapezoid moved r = 0.79 toward A (fab's V bottom is centered 0.79 toward B of the slit)",
    "A's arm-screw holes moved r = 0.79 toward A, onto the arm's M3 at x +-4 (fab's land 0.79 off: Ø3.4 for M3 leaves 0.2)",
]


def ba(angle_deg, t=T, r=R_IN, k=K):
    return math.radians(angle_deg) * (r + k * t)


def _xz_section(mid, t=T, r=R_IN):
    """A bent strip's cross-section in the XZ plane: the mid-surface polyline `mid` [(x, z)], its corners bent at the
    inside radius r, thickened by t. Returns a closed list of (x, z)."""
    import mp_zaber as Z
    pts3 = [V(x, 0, z) for x, z in mid]
    path, _ = Z.bent_path(pts3, r + t / 2, seg_deg=7.5)
    ls = LineString([(p.x, p.z) for p in path])
    poly = ls.buffer(t / 2, cap_style="flat", join_style="round", quad_segs=8)
    return list(poly.exterior.coords)[:-1]


def _prism_xz(pts, y0, y1):
    """polygon in XZ (x, z) extruded from y0 to y1"""
    w = cq.Workplane("XZ", origin=(0, y1, 0)).polyline(pts).close()
    return w.extrude(y1 - y0).val()          # XZ's normal is -y: from y1 toward y0


def _prism_xy(pts, z0, z1):
    return cq.Workplane("XY", origin=(0, 0, z0)).polyline(pts).close().extrude(z1 - z0).val()


def _quarter(cx, cy, r0, r1, a0, a1, z0, z1):
    """a bend: annular sector about a vertical axis at (cx, cy), radii r0..r1, angles a0..a1 (deg), z0..z1"""
    n = 12
    outer = [(cx + r1 * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + r1 * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
             for i in range(n + 1)]
    inner = [(cx + r0 * math.cos(math.radians(a1 - (a1 - a0) * i / n)), cy + r0 * math.sin(math.radians(a1 - (a1 - a0) * i / n)))
             for i in range(n + 1)]
    return _prism_xy(outer + inner, z0, z1)


def dims(kind):
    """hopper dimensions from ft_model's P / T3 (hl across, hw along the slit, hh tall, vz the lip's bend line, xs the
    slit's half-width, zsl its lips' z)"""
    import ft_model as M
    if kind == "t3":
        hl, hw, hh = M.T3["hopper"]
        return dict(hl=hl, hw=hw, hh=hh, vz=float(M.T3["hopper_v"]), xs=0.75, zsl=1.0, pid="MK-28")
    hl, hw, h_arm = M.P["hopper"]
    # #413: the 1.5 mm slit with its lips' lowest corners at z 1 (until #413: a 3.0 mm slot at z 2). #492: the walls run
    # up to hopper_rim (60); the arm's screws and the rivets under the arm stay keyed to h_arm (35, the rim until then)
    return dict(hl=hl, hw=hw, hh=M.P.get("hopper_rim", h_arm), h_arm=h_arm, vz=float(M.P["hopper_v"]),
                xs=M.P["hopper_slit"] / 2, zsl=M.P["hopper_lip_z"], pid="MK-08")


def lip(d):
    """#413: the V lip as the brake folds fab's flat (fab/parts.py lip_fold(): inside radius r = t; the lip's inner
    corners xs from the center, its lowest corners at zsl, the wall's flat ending at vz)."""
    import pathlib
    import sys
    fab = str(pathlib.Path(__file__).resolve().parents[3] / "fab")
    if fab not in sys.path:
        sys.path.insert(0, fab)
    import parts as F
    return F.lip_fold(d["hl"], d["vz"], d["xs"], d["zsl"], T, R_IN)


def fold(kind="t3", fix=True):
    """dict(A=solid, B=solid, rivets=compound, screws_A=[(p, axis)], report=dict)"""
    d = dims(kind)
    hl, hw, hh, vz, xs, zsl = d["hl"], d["hw"], d["hh"], d["vz"], d["xs"], d["zsl"]
    t, r = T, R_IN
    hwA = hw - 2 * r if fix else hw            # flat length of each wall between its end bends
    hwB = hw - 2 * r - 2 * t if fix else hw
    e = hl - 2 * t                             # A's end walls' flat width (fab)
    out = {}
    rep = {}
    for half in ("A", "B"):
        s = -1 if half == "A" else 1
        hw_ = hwA if half == "A" else hwB
        xm = s * (hl / 2 - t / 2)              # the wall's mid-surface
        # wall + lip: mid-line from the top, down to the lip's bend line, then to the slit's lip. #413: the lip as fab's
        # flat folds (lip_fold): its mid-line's corner is where the wall's and the lip's mid-surfaces meet, so the arc
        # (r + t/2) starts at vz and the tip's corners land at (xs, ...) and (..., zsl); until #413 the mid-line ran to
        # (xs + t/2, zsl + t/2), 0.24 mm off the slit and 0.4 mm above the lips' lowest corners on the T3
        lf = lip(d)
        th = math.radians(lf["angle"])
        mt = ((lf["it"][0] + lf["ot"][0]) / 2, (lf["it"][1] + lf["ot"][1]) / 2)
        z_sharp = mt[1] + (hl / 2 - t / 2 - mt[0]) / math.tan(th)
        mid = [(xm, hh), (xm, z_sharp), (s * mt[0], mt[1])]
        sec = _xz_section(mid)
        wall = _prism_xz(sec, -hw_ / 2, hw_ / 2)
        parts = [wall]
        # end bends (vertical axis) over the wall's straight part, z vz..hh, and the end walls / flanges
        xi = s * (hl / 2 - t)                  # the wall's inside face
        cxb = xi - s * r                       # bend center x
        for sy in (-1, 1):
            cyb = sy * hw_ / 2
            if half == "A":                    # turn from -x... the wall at -x, end wall toward +x
                a0, a1 = (90.0, 180.0) if sy > 0 else (180.0, 270.0)
            else:                              # B at +x: flange toward -x
                a0, a1 = (0.0, 90.0) if sy > 0 else (270.0, 360.0)
            parts.append(_quarter(cxb, cyb, r, r + t, a0, a1, vz, hh))
            y_in = sy * (hw_ / 2 + r)          # the end wall's / flange's inside face
            y_out = sy * (hw_ / 2 + r + t)
            ya, yb = min(y_in, y_out), max(y_in, y_out)
            if half == "A":
                xb = cxb                       # the flat starts where the bend ends
                dv = r if fix else 0.0         # V trapezoid shifted toward A
                wa = hl / 2 - xs - t - dv
                wb = e - (hl / 2 - xs - t) - dv
                prof = [(xb, hh), (xb, vz), (xb + wa, zsl), (xb + wb, zsl), (xb + e, vz), (xb + e, hh)]
                parts.append(_prism_xz(prof, ya, yb))
                rep[f"A end wall {'+' if sy > 0 else '-'}y: V bottom x"] = (round(xb + wa, 2), round(xb + wb, 2))
                rep["A end wall free edge x"] = round(xb + e, 2)
            else:
                xb = cxb                       # flange from the bend's end toward -x, 4.2 long (fab), z vz+2..hh
                prof = [(xb, hh), (xb, vz + 2.0), (xb - 4.2, vz + 2.0), (xb - 4.2, hh)]
                parts.append(_prism_xz(prof, ya, yb))
            rep[f"{half} {'+' if sy > 0 else '-'}y end: inside face y"] = round(y_in, 3)
        sol = parts[0]
        for p_ in parts[1:]:
            sol = sol.fuse(p_)
        sol = sol.clean()
        out[half] = sol
    # holes: rivets (along y) through A's end walls and B's flanges; arm screws (A's +y end wall); clamp M2 (wall A)
    xB_flange_hole = (hl / 2 - t - r) - 2.5
    xA_hole = (-(hl / 2) + t + r + e) - (4.08 if fix else 2.5)
    rep["rivet hole x: A end wall / B flange"] = (round(xA_hole, 2), round(xB_flange_hole, 2))
    h_arm = d.get("h_arm", hh)                         # #492: MK-08's arm end (35) under its 60 mm rim
    hwall = h_arm - vz
    zr = (vz + 8.0, vz + hwall - (12.0 if (fix and kind != "t3") else 10.0))   # #349: MK-08's upper pair 2 lower,
    #                                                  under its arm (the head stood 0.4 into it)
    if hh > h_arm + 10.0:                              # #492: a third pair 5 under the taller rim (fab mk08_hopper)
        zr = zr + (hh - 5.0,)
    ylim = hw / 2 + 3 * t + 2
    cutA, cutB, rivets = [], [], []
    for sy in (-1, 1):
        for z_ in zr:
            cutA.append(cq.Solid.makeCylinder(1.25, 2 * ylim, V(xA_hole, -ylim, z_), V(0, 1, 0)))
            cutB.append(cq.Solid.makeCylinder(1.25, 2 * ylim, V(xB_flange_hole, -ylim, z_), V(0, 1, 0)))
    # arm screws: Ø3.4 on A's +y end wall at the end wall's middle +-4, z h_arm - 4
    xe_mid = (-(hl / 2) + t + r) + e / 2 - (r if fix else 0.0)
    screws_A = []
    for dx in (-4.0, 4.0):
        cutA.append(cq.Solid.makeCylinder(1.7, 10.0, V(xe_mid + dx, hw / 2 - 3, h_arm - 4.0), V(0, 1, 0)))
        screws_A.append((xe_mid + dx, h_arm - 4.0))
    rep["arm screw holes x (A's +y end wall)"] = [round(xe_mid - 4, 2), round(xe_mid + 4, 2)]
    # cord-clamp M2 through wall A
    zcs = vz + 6.0 if kind == "t3" else 6.0 + 3.0
    ycs = (-20.0, 20.0) if kind == "t3" else ((-12.0, 12.0) if fix else (-15.0, 15.0))   # #349: MK-08's clear of MK-29
    for yy in ycs:
        cutA.append(cq.Solid.makeCylinder(1.2, 6.0, V(-hl / 2 - 2.0, yy, zcs), V(1, 0, 0)))
    A, B = out["A"], out["B"]
    for c_ in cutA:
        A = A.cut(c_)
    for c_ in cutB:
        B = B.cut(c_)
    # rivets: dome head outside A's end walls, set tail inside B's flanges
    rv = RIVET
    yA_out = hwA / 2 + r + t
    yB_in = hwB / 2 + r
    for sy in (-1, 1):
        for z_ in zr:
            head = cq.Solid.makeCylinder(rv["head_d"] / 2, rv["head_h"], V(xA_hole, sy * yA_out, z_), V(0, sy, 0))
            body = cq.Solid.makeCylinder(rv["d"] / 2, abs(yA_out - yB_in) + 0.0, V(xA_hole, sy * yB_in, z_), V(0, sy, 0))
            tail = cq.Solid.makeCylinder(rv["tail_d"] / 2, rv["tail_h"], V(xA_hole, sy * yB_in, z_), V(0, -sy, 0))
            rivets.append(head.fuse(body).fuse(tail))
    rep["inside length between A's end walls"] = round(hwA + 2 * r, 2)
    rep["B's flanges outside faces |y|"] = round(hwB / 2 + r + t, 3)
    rep["A's end walls inside faces |y|"] = round(hwA / 2 + r, 3)
    rep["outside length (A's end walls)"] = round(hwA + 2 * r + 2 * t, 2)
    rep["rivet holes line up"] = abs(xA_hole - xB_flange_hole) < 0.2
    rep["B nests in A"] = (hwB / 2 + r + t) <= (hwA / 2 + r) + 1e-6
    return dict(A=A, B=B, rivets=cq.Compound.makeCompound(rivets), screws_A=screws_A, report=rep, dims=d,
                y_end_out=yA_out)
