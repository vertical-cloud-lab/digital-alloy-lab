#!/usr/bin/env python3
"""VF-4 rotary (A axis) programs for FT-1's round pieces (issue 486), each checked on a voxel model (mill4.py).

The shop plan (../README.md, "Milled pieces") puts these on the VF-4's rotary:
  - the lens collars MK-10c (box) and MK-10d (cube): the interlock switch's 2 x M3 and the lens's 2 x M4 set screws,
    "on the 4th axis instead of the on-its-side setup" (every-step video beat 2.0050);
  - the beam tubes MK-10a (box) and MK-10b (cube): the toggle clamps' 8 x M3, then both seams slit with a 0.8 mm
    slitting saw, indexing 180 deg between them, in one clamping on the tube fixture FX-2 (beats 2.0053, 2.0055).
The port blocks' tilted flange planes (MK-19b, MK-21a; beat 2.0071) are in ports.py.

Radial holes. parts.py draws the tubes' 8 x M3 and the collars' 2 x M4 parallel to one axis, because its hole()
takes only the six axis directions: each enters the round outside 21.6-24.8 deg off its normal, and a screw head or a
latch's flat base can't seat square on it. The rotary drills every one of them radial instead, through the same mouth
point on the outside (the shop plan and the routes call them radial). The two collar M3s at y 0 were radial already.
The piece files and drawing sheets still show the parallel holes; the drawings need the note in this folder's
README until parts.py can draw a radial hole.

Frames. On the rotary the piece's axis (parts.py z) lies along the machine's X, its z 0 face toward the tailstock
(+X) at G54 X0, and G54 Y0 Z0 on the A axis. At A0 the piece's +x points up (+Z) and its +y toward +Y; indexing A to
a direction phi (deg, from the piece's +x toward +y) brings that direction to the top. Every pattern here is the same
under phi -> -phi, so a rotary that turns the other way cuts the same piece.

    /tmp/venv/bin/python desktop-lpbf/fast-track/shop/programs/rotary.py [MK-10c ...]
      -> rotary/O3....nc, out/rotary.json, out/rotary.md, out/rotary-backplot/*.png
Needs /tmp/ft-fab/pieces.json (parts.py) for the holes.
"""
from __future__ import annotations

import json
import math
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import mill4 as M4  # noqa: E402

FT = HERE.parents[1]
SCR = pathlib.Path("/tmp/ft-fab")
OUTD = HERE / "rotary"
OUTJ = HERE / "out"
PLOTS = OUTJ / "rotary-backplot"
SPEC = {p["pid"]: p for p in json.load(open(SCR / "pieces.json"))["pieces"]}
IN = 25.4


def mount_fn(x_off=0.0):
    """piece (x, y, z) -> machine (X, Y, Z) at A = a: X = x_off - z, and (Y, Z) = Rx(a) (y, x)"""
    def mount(Pp, a):
        R = M4.rot_x(a)
        q = np.stack([x_off - Pp[:, 2], Pp[:, 1], Pp[:, 0]], 1)
        return q @ R.T
    return mount


def phi_of(x, y):
    return math.degrees(math.atan2(y, x))


def radial_holes(spec, hid):
    """parts.py's hole group -> [(phi deg, r mouth, z)]"""
    for h in spec["holes"]:
        if h["id"] == hid:
            return [(phi_of(p[0], p[1]), math.hypot(p[0], p[1]), p[2]) for p in h["pts"]], h
    raise KeyError(hid)


def tipl(d, ang=118.0):
    return d / 2 / math.tan(math.radians(ang / 2))


def order_by_index(holes):
    """group holes by their A index, indexes in rising order"""
    out = {}
    for ph, r, z in holes:
        out.setdefault(round(ph, 3), []).append((r, z))
    return sorted(out.items())


# ----------------------------------------------------------------------------------------------------------------------
# the lens collars MK-10c, MK-10d
# ----------------------------------------------------------------------------------------------------------------------
COLLAR = dict(ro=68.0, ri=119.8 / 2 + 0.7, H=40.0, floor=6.0,
              jaws=(60.0, 180.0, 300.0), jaw_w=20.0, jaw_in=12.0, jaw_z=(28.0, 40.0), step_z=(40.0, 52.0),
              chuck_r=82.5, chuck_z=(52.0, 130.0))


def collar_program(pid, onum):
    s = SPEC[pid]
    ro, ri = COLLAR["ro"], COLLAR["ri"]
    ha, _ = radial_holes(s, "A")       # 2 x M3 at phi 0 (radial already)
    hb, _ = radial_holes(s, "B")       # 2 x M4 at phi +-21.57 (parallel to x in parts.py)
    zs = ro + 30.0
    spig = "D%.0f" % (2 * (43.5 if pid == "MK-10c" else 26.5))
    spig_y = 20.0 if pid == "MK-10c" else 6.0
    hdr = [
        "PIECE %s %s, QTY 1. SETUP C ON THE ROTARY IN PLACE OF THE V-BLOCK SETUP [FAB/GCODE/%s_C.NGC]: THE "
        "INTERLOCK SWITCH'S 2 X M3 [RADIAL] AND THE LENS'S 2 X M4 SET SCREWS, DRILLED RADIAL [PARTS.PY DRAWS THEM "
        "PARALLEL TO X], SPOTTED, DRILLED AND RIGID-TAPPED" % (pid, s["name"], pid),
        "HOLD: 3-JAW CHUCK ON THE ROTARY'S FACEPLATE, SOFT JAWS GRIPPING THE D%.1f LENS BORE FROM INSIDE, 12 DEEP, "
        "THE OPEN END ON THE JAWS' STEPS, THE FLOOR AND SPIGOT TOWARD THE TAILSTOCK [NO TAILSTOCK]. JAWS AT 60, 180 "
        "AND 300 DEG FROM THE HOLES' SIDE: THE M4S BREAK INTO THE BORE AT +-21.6 DEG" % (2 * ri),
        "G54: X0 = THE FLOOR'S UNDERSIDE [PIECE Z 0; THE %s SPIGOT HANGS 3 PAST IT], Y0 Z0 = THE A AXIS. A0 = THE "
        "HOLES' SIDE [PIECE +X] UP AND THE SPIGOT'S CENTER [%.0f MM OFF THE AXIS] AT +Y, LEVEL WITH THE AXIS: TOUCH "
        "THE SPIGOT'S OUTSIDE AT ITS TOP AND BOTTOM AT X1.5 Y%.0f; THE MEAN OF THE TWO Z READINGS IS %.0f SIN[A ERROR]"
        % (spig, spig_y, spig_y, spig_y),
        "A+ TAKEN AS THE RIGHT-HAND RULE ABOUT +X; THE HOLES SIT AT A 0 AND +-21.6, SO A ROTARY THAT TURNS THE "
        "OTHER WAY CUTS THE SAME PIECE",
        "STOCK: THE COLLAR AFTER SETUPS A AND B [D136 X 43, LENS BORE AND SPIGOT DONE]",
    ]
    p = M4.Prog(onum, pid + "_C4", "%s ROTARY: RADIAL M3 AND M4" % pid, header=hdr, uses_a=True)
    p.writer = "ROTARY.PY"
    allh = [("A", ph, r, z) for ph, r, z in ha] + [("B", ph, r, z) for ph, r, z in hb]
    # spot: a 90 deg chamfer to the thread's major diameter + 0.3
    first = True
    for ph, grp in order_by_index([(ph, r, z) for _, ph, r, z in allh]):
        k = "A" if abs(ph) < 1e-6 else "B"
        major = 3.0 if k == "A" else 4.0
        if first:
            p.tool(7, -grp[0][1], 0.0, zs, op="spot the 4 holes radially: 90 deg chamfers D3.3 [M3] and D4.3 [M4]")
            first = False
        p.index(ph, zs)
        r = grp[0][0]
        p.drill([(-z, 0.0) for _, z in grp], r + 2.0, r - (major + 0.3) / 2)
    # drills
    for key, hid, d, deep in ((25, "A", 2.5, None), (26, "B", 3.3, None)):
        grp_all = [(ph, r, z) for k, ph, r, z in allh if k == hid]
        idx = order_by_index(grp_all)
        r0 = idx[0][1][0][0]
        if hid == "A":
            zb = r0 - 5.0 - tipl(d)
            op = "drill 2 x D2.5 for M3, 5.0 deep full diameter + the point [Z%.2f], radial at A0" % zb
        else:
            zb = ri - 1.0 - tipl(d)
            op = "drill 2 x D3.3 for M4 through the %.1f wall into the lens bore [Z%.2f], radial at A+-21.57" % (ro - ri, zb)
        p.tool(key, -idx[0][1][0][1], 0.0, zs, op=op)
        for ph, grp in idx:
            p.index(ph, zs)
            p.drill([(-z, 0.0) for _, z in grp], r0 + 2.0, zb, q=d if hid == "B" else None)
    # taps
    for key, hid in (("TAP-M3B", "A"), ("TAP-M4", "B")):
        grp_all = [(ph, r, z) for k, ph, r, z in allh if k == hid]
        idx = order_by_index(grp_all)
        r0 = idx[0][1][0][0]
        v = M4.tool(key)
        if hid == "A":
            zb = r0 - 4.5
            op = "rigid tap M3 x 0.5, bottoming tap to 4.5 deep [full thread to about 4]"
        else:
            zb = ri - 2.5
            op = "rigid tap M4 x 0.7 through the wall, plug tap to Z%.2f [2.5 past the bore]" % zb
        p.tool(key, -idx[0][1][0][1], 0.0, zs, op=op)
        for ph, grp in idx:
            p.index(ph, zs)
            p.tap([(-z, 0.0) for _, z in grp], r0 + 3.0, zb)
    p.index(0.0, zs)
    return p, allh


def collar_model(pid, allh, lo, hi, h):
    """start (setups A and B done, these four holes not), target (the radial holes), fixture (jaws and chuck), on
    the grid lo..hi at h"""
    s = SPEC[pid]
    ro, ri = COLLAR["ro"], COLLAR["ri"]
    g = M4.Grid(lo, hi, h)
    X = g.coords()
    stl = M4.stl_mask(SCR / "pieces" / ("%s.stl" % pid), g)
    rr = np.hypot(X[0], X[1])
    wall = (rr <= ro + 0.01) & (rr >= ri - 0.01) & (X[2] >= 0) & (X[2] <= COLLAR["H"])
    fill = np.zeros(g.n, bool)
    for hole in [f for f in s["features"] if f["kind"] == "drill"]:   # parts.py's parallel holes, filled back in
        d = hole["d"]
        u = [-1.0, 0.0, 0.0]
        for pt in hole["pts"]:
            fill |= M4.cyl_mask(g, (pt[0] + 0.5, pt[1], pt[2]), u, d / 2 + h, hole["depth"] + 0.52, X)
            apex = (pt[0] - hole["depth"] - tipl(d), pt[1], pt[2])
            fill |= M4.cone_mask(g, apex, u, d / 2 + h, 118.0, X)
    start = stl | (fill & wall)
    target = start.copy()
    for k, ph, r, z in allh:
        d = 2.5 if k == "A" else 3.3
        major = 3.0 if k == "A" else 4.0
        c, sn = math.cos(math.radians(ph)), math.sin(math.radians(ph))
        mouth = (r * c, r * sn, z)
        u = (-c, -sn, 0.0)
        if k == "A":
            L = 5.0
            target &= ~M4.cyl_mask(g, mouth, u, d / 2, L, X)
            apex = (mouth[0] + u[0] * (L + tipl(d)), mouth[1] + u[1] * (L + tipl(d)), z)
            target &= ~M4.cone_mask(g, apex, u, d / 2, 118.0, X)
        else:
            target &= ~M4.cyl_mask(g, (mouth[0] - u[0], mouth[1] - u[1], z), u, d / 2, ro - ri + 3.0, X)
        # the spot's chamfer
        ch = (major + 0.3) / 2
        apex = (mouth[0] + u[0] * ch, mouth[1] + u[1] * ch, z)
        cone = M4.cone_mask(g, apex, u, ch + 0.01, 90.0, X)
        target &= ~cone
    # the fixture: three soft jaws in the bore and on its rim, and the chuck's body
    fx = np.zeros(g.n, bool)
    for ja in COLLAR["jaws"]:
        c, sn = math.cos(math.radians(ja)), math.sin(math.radians(ja))
        radial = X[0] * c + X[1] * sn
        lateral = -X[0] * sn + X[1] * c
        inbore = (radial >= ri - COLLAR["jaw_in"]) & (radial <= ri - 0.05) & (np.abs(lateral) <= COLLAR["jaw_w"] / 2) & \
                 (X[2] >= COLLAR["jaw_z"][0]) & (X[2] <= COLLAR["jaw_z"][1])
        step = (radial >= ri - COLLAR["jaw_in"]) & (radial <= ro - 2.0) & (np.abs(lateral) <= COLLAR["jaw_w"] / 2) & \
               (X[2] > COLLAR["step_z"][0]) & (X[2] <= COLLAR["step_z"][1])
        fx |= inbore | step
    fx |= (rr <= COLLAR["chuck_r"]) & (X[2] > COLLAR["chuck_z"][0]) & (X[2] <= COLLAR["chuck_z"][1])
    fx &= ~start
    return g, start, target, fx


# ----------------------------------------------------------------------------------------------------------------------
# the beam tubes MK-10a, MK-10b and the slitting fixture FX-2
# ----------------------------------------------------------------------------------------------------------------------
# FX-2 (drawn in fixtures.py): a 1 in. mandrel held in the rotary's chuck, its tail on the tailstock's live center;
# a fixed flange pinned to it and a clamp flange keyed to it squeeze the tube's ends (an M20 x 1.5 nut, with a
# spacer sleeve for the short tube). Each flange has a pilot that fits the tube's bore (or MK-10a's lower-end
# counterbore) and two 3 mm relief slots at the seams, down past the saw's reach, so the saw runs out into air.
FX2 = dict(mandrel_d=25.4, flange_t=15.0, pilot_l=3.0, slot_w=3.0, slot_below_bore=4.0, chuck_gap=60.0,
           chuck_r=82.5, chuck_l=80.0, nut_af=30.0, nut_t=16.0)
TUBE = {
    "MK-10a": dict(ro=3.75 * IN / 2, ri=3.75 * IN / 2 - 0.125 * IN, cb=(46.0, 3.5), seam_phi=(90.0, -90.0),
                   onum="O31011"),
    "MK-10b": dict(ro=30.16, ri=27.0, cb=None, seam_phi=(0.0, 180.0), onum="O31021"),
}


def tube_len(pid):
    return SPEC[pid]["bbox"][5]


def flange_dims(pid):
    t = TUBE[pid]
    ro, ri = t["ro"], t["ri"]
    od = 2 * ro - 1.0
    pil_top = 2 * ri - 0.1                       # fixed flange's pilot in the bore (0.05 a side)
    pil_bot = 2 * t["cb"][0] - 0.1 if t["cb"] else 2 * ri - 0.1   # clamp flange's pilot (MK-10a: in the counterbore)
    slot_r = ri - FX2["slot_below_bore"]
    return dict(od=od, pil_top=pil_top, pil_bot=pil_bot, slot_r=slot_r)


def saw_y(pid):
    t = TUBE[pid]
    v = M4.tool("SAW")
    return t["ri"] - 1.0 + v["d"] / 2


def tube_program(pid):
    t = TUBE[pid]
    s = SPEC[pid]
    L = tube_len(pid)
    ro, ri = t["ro"], t["ri"]
    zs = ro + 30.0
    ha, _ = radial_holes(s, "A")
    hb, _ = radial_holes(s, "B")
    holes = ha + hb
    fd = flange_dims(pid)
    sv = M4.tool("SAW")
    yc = saw_y(pid)
    hdr = [
        "PIECE %s %s, QTY 1, AFTER THE ST-25Y [ENDS FACED%s]. ONE CLAMPING ON FX-2: THE TOGGLE CLAMPS' 8 X M3 "
        "DRILLED RADIAL [PARTS.PY DRAWS THEM PARALLEL TO THE SEAM'S AXIS], SPOTTED, DRILLED AND RIGID-TAPPED, THEN "
        "BOTH SEAMS SLIT WITH A 0.8 MM SAW, A 180 DEG INDEX BETWEEN THEM" % (
            pid, s["name"], ", THE LOWER END'S D92 X 3.5 COUNTERBORE" if t["cb"] else ""),
        "HOLD: FX-2 [SHOP/PROGRAMS/FIXTURES.PY]: THE 1 IN. MANDREL IN THE ROTARY'S CHUCK, ITS TAIL ON THE "
        "TAILSTOCK'S LIVE CENTER; THE TUBE BETWEEN THE FIXED FLANGE [D%.2f, PILOT D%.2f] AND THE CLAMP FLANGE "
        "[PILOT D%.2f], THE NUT TIGHT. THE FLANGES' RELIEF SLOTS LINE UP WITH THE SEAMS [PIECE PHI %s]" % (
            fd["od"], fd["pil_top"], fd["pil_bot"], " AND ".join("%g" % a for a in t["seam_phi"])),
        "G54: X0 = THE TUBE'S LOWER END [PIECE Z 0, AT THE CLAMP FLANGE], THE UPPER END AT X-%.2f; Y0 Z0 = THE A "
        "AXIS; A0 = THE FLANGES' SLOTS LEVEL [THE +Y SLOT AT 3 O'CLOCK SEEN FROM THE TAILSTOCK]" % L,
        "A+ TAKEN AS THE RIGHT-HAND RULE ABOUT +X; THE HOLES AND SEAMS ARE THE SAME UNDER A -> -A",
        "THE SAW'S TOOL LENGTH IS SET TO THE BLADE'S LOWER FACE, SO Z-0.4 PUTS THE 0.79 KERF ON THE AXIS'S "
        "HEIGHT; ITS EDGE REACHES 1.0 INSIDE THE BORE [ARBOR AXIS AT Y%.2f]. FEED +X: CONVENTIONAL WITH M03" % yc,
    ]
    p = M4.Prog(t["onum"], pid + "_R", "%s ROTARY: 8 X M3 RADIAL, SLIT BOTH SEAMS" % pid, header=hdr, uses_a=True)
    p.writer = "ROTARY.PY"
    idx = order_by_index(holes)
    p.tool(7, -idx[0][1][0][1], 0.0, zs, op="spot 8 x M3 radially: 90 deg chamfer D3.3")
    for ph, grp in idx:
        p.index(ph, zs)
        p.drill([(-z, 0.0) for _, z in grp], ro + 2.0, ro - 1.65)
    zb = ri - 0.5 - tipl(2.5)
    p.tool(25, -idx[0][1][0][1], 0.0, zs, op="drill 8 x D2.5 through the %.2f wall [Z%.2f]" % (ro - ri, zb))
    for ph, grp in idx:
        p.index(ph, zs)
        p.drill([(-z, 0.0) for _, z in grp], ro + 2.0, zb)
    zt = ri - 2.0
    p.tool("TAP-M3", -idx[0][1][0][1], 0.0, zs, op="rigid tap 8 x M3 x 0.5 through the wall [Z%.2f]" % zt)
    for ph, grp in idx:
        p.index(ph, zs)
        p.tap([(-z, 0.0) for _, z in grp], ro + 3.0, zt)
    # the seams: the seam at piece phi goes to +Y (3 o'clock) at A = phi - 90
    x_start = -L - (math.sqrt((sv["d"] / 2) ** 2 - (yc - ro) ** 2) + 2.0)
    x_end = 3.0
    y_out = yc + 40.0
    f = M4.tool_feed("SAW")
    p.tool("SAW", x_start, y_out, zs, op="slit seam 1, then index 180 and slit seam 2: 0.79 kerf on the axis's "
           "height, X%.1f to X%.1f at %.0f mm/min" % (x_start, x_end, f))
    for k, ph in enumerate(t["seam_phi"]):
        a = ((ph - 90.0 + 180.0) % 360.0) - 180.0
        if k:
            p.g0(z=zs)
            p.index(a, zs)
            p.g0(x=x_start, y=y_out)
        else:
            p.index(a, zs)
        p.comment("SEAM %d: PIECE PHI %g AT 3 O'CLOCK" % (k + 1, ph))
        p.g0(z=-0.4)
        p.g1(y=yc, f=f / 2)
        p.g1(x=x_end, f=f)
        p.g1(y=y_out, f=f * 2)
        p.g0(z=zs)
    p.index(0.0, zs)
    return p, holes


def tube_model(pid, holes, lo, hi, h):
    t = TUBE[pid]
    L = tube_len(pid)
    ro, ri = t["ro"], t["ri"]
    fd = flange_dims(pid)
    g = M4.Grid(lo, hi, h)
    X = g.coords()
    rr = np.hypot(X[0], X[1])
    start = (rr <= ro) & (rr >= ri) & (X[2] >= 0) & (X[2] <= L)
    if t["cb"]:
        start &= ~((rr < t["cb"][0]) & (X[2] < t["cb"][1]))
    target = start.copy()
    for ph, r, z in holes:
        c, sn = math.cos(math.radians(ph)), math.sin(math.radians(ph))
        u = (-c, -sn, 0.0)
        target &= ~M4.cyl_mask(g, (r * c - u[0], r * sn - u[1], z), u, 1.25, ro - ri + 3.0, X)
        ch = 3.3 / 2
        apex = (r * c + u[0] * ch, r * sn + u[1] * ch, z)
        target &= ~M4.cone_mask(g, apex, u, ch + 0.01, 90.0, X)
    # the kerf: parts.py's 0.8 slab through both seams (split axis x for the box's tube, y for the cube's)
    split_x = abs(t["seam_phi"][0]) == 90.0
    kerf = (np.abs(X[0]) <= 0.4) if split_x else (np.abs(X[1]) <= 0.4)
    target &= ~kerf
    # FX-2 around it
    fx = rr <= FX2["mandrel_d"] / 2
    top = (X[2] > L) & (X[2] <= L + FX2["flange_t"]) & (rr <= fd["od"] / 2)
    top |= (X[2] > L - FX2["pilot_l"]) & (X[2] <= L) & (rr <= fd["pil_top"] / 2)
    cbd = t["cb"][1] if t["cb"] else 0.0
    bot = (X[2] >= -FX2["flange_t"]) & (X[2] < 0) & (rr <= fd["od"] / 2)
    bot |= (X[2] >= 0) & (X[2] < (cbd if t["cb"] else FX2["pilot_l"]) - 0.5) & (rr <= fd["pil_bot"] / 2)
    slot = ((np.abs(X[0]) <= FX2["slot_w"] / 2) if split_x else (np.abs(X[1]) <= FX2["slot_w"] / 2)) & \
           (rr >= fd["slot_r"])
    fx |= (top | bot) & ~slot
    fx &= ~start
    return g, start, target, fx


# ----------------------------------------------------------------------------------------------------------------------
def collar_boxes(pid, allh):
    out = [("whole collar, jaws and chuck", (-84, -84, -4.0), (84, 84, 60.0), 0.8)]
    for k, ph, r, z in allh:
        c, sn = math.cos(math.radians(ph)), math.sin(math.radians(ph))
        x, y = r * c, r * sn
        out.append(("hole %s at phi %.2f, z %.0f" % (k, ph, z), (x - 12.5, y - 9.0, z - 4.5), (x + 4.0, y + 9.0, z + 4.5),
                    0.1))
    return out


def tube_boxes(pid, holes):
    t = TUBE[pid]
    L = tube_len(pid)
    ro, ri = t["ro"], t["ri"]
    R = ro + 4.0
    out = [("whole tube and FX-2", (-R, -R, -FX2["flange_t"] - 2.0), (R, R, L + FX2["flange_t"] + 2.0), 0.6)]
    for ph in t["seam_phi"]:
        c, sn = math.cos(math.radians(ph)), math.sin(math.radians(ph))
        # a box round the seam: 5 across the kerf, from 5 inside the bore to 1 outside, the full length
        ax = [(-2.5, 2.5), (ri - 5.0, ro + 1.0)] if abs(sn) > 0.5 else [(ri - 5.0, ro + 1.0), (-2.5, 2.5)]
        if sn < -0.5:
            ax[1] = (-(ro + 1.0), -(ri - 5.0))
        if c < -0.5:
            ax[0] = (-(ro + 1.0), -(ri - 5.0))
        out.append(("seam at phi %g" % ph, (ax[0][0], ax[1][0], -3.0), (ax[0][1], ax[1][1], L + 3.0), 0.133))
    groups = {}
    for ph, r, z in holes:
        groups.setdefault(round(ph, 2), []).append((r, z))
    for ph, grp in sorted(groups.items()):
        c, sn = math.cos(math.radians(ph)), math.sin(math.radians(ph))
        r = grp[0][0]
        pts = [(r * c, r * sn), ((ri - 3.0) * c, (ri - 3.0) * sn)]
        xs, ys = [q[0] for q in pts], [q[1] for q in pts]
        zz = [z for _, z in grp]
        out.append(("holes at phi %.2f" % ph, (min(xs) - 3.5, min(ys) - 3.5, min(zz) - 3.5),
                    (max(xs) + 3.5, max(ys) + 3.5, max(zz) + 3.5), 0.12))
    return out


def run(pid, prog, model_fn, boxes, expect, mount, unroll=None):
    """every box: the coarse one for collisions over the whole setup, the fine ones for gouges and material left"""
    OUTD.mkdir(exist_ok=True)
    PLOTS.mkdir(parents=True, exist_ok=True)
    fn = "%s_%s.nc" % (prog.onum, prog.name)
    text = prog.text()
    (OUTD / fn).write_text(text)
    moves = M4.interp(text)
    checks = []
    for k, (label, lo, hi, h) in enumerate(boxes):
        g, start, target, fx = model_fn(lo, hi, h)
        res, final, _ = M4.simulate(text, prog.tools_by_h(), g, start, target, mount, fixture=fx, expect=expect,
                                    moves=moves)
        res["check"] = label
        checks.append(res)
        if k == 0:
            gouge = start & ~final & target
            M4.backplot(PLOTS / fn.replace(".nc", ".png"), "%s %s: %s" % (prog.onum, pid, prog.title), moves, g,
                        final, target, mount, gouge=gouge, fixture=fx, unroll=unroll)
        del g, start, target, fx, final
    fine = checks[1:]
    res = dict(pid=pid, file="rotary/" + fn, onum=prog.onum, lines=len(text.splitlines()),
               tools=["T%d %s" % (h, M4.tool(k)["name"]) for k, h in sorted(prog.tmap.items(), key=lambda kv: kv[1])],
               indexes=sorted({m["a"] for m in moves}), ops=prog.ops, run_min=round(M4.run_minutes(moves), 2),
               expect=expect,
               removed_pct=round(min(c["removed_pct"] for c in fine), 1),
               gouge_cm3=round(sum(c["gouge_cm3"] for c in fine), 4),
               gouge_deep_cm3=round(sum(c["gouge_deep_cm3"] for c in fine), 4),
               gouge_max_mm=max(c["gouge_max_mm"] for c in fine),
               left_cm3=round(sum(c["left_cm3"] for c in fine), 4),
               left_thick_cm3=round(sum(c["left_thick_cm3"] for c in fine), 4),
               left_max_mm=max(c["left_max_mm"] for c in fine),
               rapid_hits=sum((c["rapid_hits"] for c in checks), []),
               holder_hits=sum((c["holder_hits"] for c in checks), []),
               saw_arbor_hits=sum((c["saw_arbor_hits"] for c in checks), []),
               fixture_cut_cm3=round(max(c["fixture_cut_cm3"] for c in checks), 4),
               checks=checks)
    return res


def main(argv):
    want = set(argv[1:])
    results = []
    jobs = []
    for pid, on in (("MK-10c", "O31031"), ("MK-10d", "O31041")):
        jobs.append((pid, lambda pid=pid, on=on: collar_program(pid, on), "collar"))
    for pid in ("MK-10a", "MK-10b"):
        jobs.append((pid, lambda pid=pid: tube_program(pid), "tube"))
    for pid, fn, kind in jobs:
        if want and pid not in want:
            continue
        prog, holes = fn()
        if kind == "collar":
            mfn = lambda lo, hi, h, pid=pid, holes=holes: collar_model(pid, holes, lo, hi, h)
            boxes = collar_boxes(pid, holes)
            expect = "none: the collar is finished after this setup"
        else:
            mfn = lambda lo, hi, h, pid=pid, holes=holes: tube_model(pid, holes, lo, hi, h)
            boxes = tube_boxes(pid, holes)
            expect = "none: the half-shells are finished (deburr and the light-baffle strip at the bench)"
        unroll = (COLLAR["ri"], COLLAR["ro"]) if kind == "collar" else (TUBE[pid]["ri"], TUBE[pid]["ro"])
        res = run(pid, prog, mfn, boxes, expect, mount_fn(0.0), unroll=unroll)
        results.append(res)
        print("%-7s %s  %5.2f min  removed %5.1f %%  gouge %.4f cm3 (deep %.4f, max %.2f mm)  left %.3f cm3 "
              "(thick %.3f)  rapids %d  holder %d  saw arbor %d  fixture cut %.4f cm3" % (
                  pid, res["file"], res["run_min"], res["removed_pct"], res["gouge_cm3"], res["gouge_deep_cm3"],
                  res["gouge_max_mm"], res["left_cm3"], res["left_thick_cm3"], len(res["rapid_hits"]),
                  len(res["holder_hits"]), len(res["saw_arbor_hits"]), res["fixture_cut_cm3"]))
    old = []
    jp = OUTJ / "rotary.json"
    if want and jp.exists():
        old = [r for r in json.loads(jp.read_text()) if r["pid"] not in want]
    allr = sorted(old + results, key=lambda r: r["onum"])
    jp.write_text(json.dumps(allr, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
