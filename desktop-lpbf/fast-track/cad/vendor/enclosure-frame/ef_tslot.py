"""80/20 30-series and 45-series T-slot parts for the fast track's frame and gantry, drawn from 80/20's dimensioned
drawings (grade B; read 2026-12-10, #350).

80/20 offers STEP files only behind a form, and its terms keep its drawings and CAD its own, so neither is committed;
fetch_vendor.py fetches the two profile drawings, and the numbers below were read off them and the part pages:

  30-3030  https://8020.net/30-3030.html   30.00 square; slot 8.13 open, 9.18 to the core (core 11.64); lips 2.21 at the
           tip (2 deg drop-lock), 2.38 at the root; undercut 16.51 wide, 6.80 deep; diagonal webs 2.54; bore 6.65;
           closed corner cavities about 4.2 square, 1.3 mm in from the faces (scaled off the drawing); 3.144 cm2,
           0.870 kg/m
  45-4545  https://8020.net/45-4545.html   45.00 square; slot 10.13 open, 13.00 to the core (core 19.00); lips 6.00 thick
           (hollow); undercut 20.09 wide, 7.00 deep; webs 3.25; bore 10.00 with 8 grooves; L-shaped corner cavities,
           2.0 mm walls; 7.587 cm2, 2.041 kg/m
  30-4302  inside corner bracket, 2 hole: legs 30 x 30, 4.00 thick, 27.00 wide, one 6.81 hole per leg 15.00 from the
           corner face; with 2 x M6 x 12 button head screws and 2 x 13117 T-nuts
  30-4336  tall gusseted inside corner bracket, 4 hole: legs 60 x 60, 4.00 thick, 27.00 wide, holes at 15.00 and 45.00
           with 12.70 counterbores; 4 screws, 4 T-nuts
  13117    30-series M6 drop-in T-nut: 16.00 long, 8.00 wide, 6.00 tall overall
  14014    30-series 2 hole pivot joint, $31.24 (https://8020.net/14014.html, read 2026-12-10; die-cast zinc): two
           30 x 30 x 7.00 end plates (A = E 30, G 7) with a Ø8.30 centre hole (C), 45.00 long straight (F), the arms
           at the plates' edges with the pins between; one plate on the profile's end tap (M8 x 25 SHCS), the other
           on the face's slot (M6 SHCS and drop-in T-nut, 80/20's 75-3595). Drawn with one pivot at its middle.
  13129    45-series M6 drop-in T-nut, $1.19 (https://8020.net/13129.html, read 2026-12-10): drawn 19.60 x 10.00 x 6.00,
           seated under the 45 slot's 6.00 lips; a 30-series bracket's leg on a 45 post takes it, with an M6 x 16
           button head (4 bracket + 6 lip + 6 nut)
"""
from __future__ import annotations

import functools
import math

import cadquery as cq

V = cq.Vector

P30 = dict(a=30.0, r=2.0, open=8.13, core=11.64, lip_root=2.38, under=16.51, web=2.54, bore=6.65, lobe=(3.6, 1.45),
           cav=(1.31, 5.72, 0.9), area=314.4, kg_m=0.870)   # cav: undimensioned, sized to the stated area
P45 = dict(a=45.0, r=3.0, open=10.13, core=19.0, lip_root=6.0, under=20.09, web=3.25, bore=10.0, grooves=(8, 6.4, 1.1),
           cav=(2.0, 11.3, 1.0), arm=(2.0, 4.0, 14.5), area=758.7, kg_m=2.041)  # cav: as above


def _poly(pts, z0=-1.0, h=3.0):
    return cq.Workplane("XY", origin=(0, 0, z0)).polyline(pts).close().extrude(h).val()


def _rot(s, deg):
    return s.rotate(V(0, 0, 0), V(0, 0, 1), deg)


@functools.lru_cache(maxsize=None)
def section(series):
    """The profile's cross-section as a face on z = 0, centred."""
    p = P30 if series == 30 else P45
    a, h = p["a"], p["a"] / 2
    blank = cq.Workplane("XY").rect(a, a).extrude(1.0).edges("|Z").fillet(p["r"]).val()
    c = p["core"] / 2
    lip = h - p["lip_root"]                           # the lips' underside
    u = p["under"] / 2
    off = p["web"] / 2 * math.sqrt(2)                 # the webs' faces: y = |x| + off
    slot = _poly([(-u, lip), (u, lip), (u, u + off), (c - off, c), (-(c - off), c), (-u, u + off)])
    slot = slot.fuse(_poly([(-p["open"] / 2, lip - 0.5), (p["open"] / 2, lip - 0.5), (p["open"] / 2, h + 1),
                            (-p["open"] / 2, h + 1)]))
    cuts = [_rot(slot, 90 * k) for k in range(4)]
    c0, c1, cr = p["cav"]
    cav = cq.Workplane("XY", origin=(0, 0, -1)).center(h - (c0 + c1) / 2, h - (c0 + c1) / 2).rect(c1 - c0, c1 - c0) \
        .extrude(3).edges("|Z").fillet(cr).val()
    if series == 45:                                   # L-shaped: arms inside the hollow lips
        w0, w1, reach = p["arm"]
        cav = cav.fuse(cq.Workplane("XY", origin=(0, 0, -1)).polyline(
            [(h - reach, h - w1), (h - c0, h - w1), (h - c0, h - w0), (h - reach, h - w0)]).close().extrude(3).val())
        cav = cav.fuse(cq.Workplane("XY", origin=(0, 0, -1)).polyline(
            [(h - w1, h - reach), (h - w0, h - reach), (h - w0, h - c0), (h - w1, h - c0)]).close().extrude(3).val())
        cav = cav.cut(_poly([(h - c1, h - c1), (h - c1 + 4.0, h - c1), (h - c1, h - c1 + 4.0)]))   # the web's end
    cuts += [_rot(cav, 90 * k) for k in range(4)]
    bore = cq.Solid.makeCylinder(p["bore"] / 2, 3, V(0, 0, -1))
    if series == 30:
        rr, lr = p["lobe"]
        for k in range(4):
            ang = math.radians(45 + 90 * k)
            bore = bore.fuse(cq.Solid.makeCylinder(lr, 3, V(rr * math.cos(ang), rr * math.sin(ang), -1)))
    else:
        n, rr, gr = p["grooves"]
        for k in range(n):
            ang = 2 * math.pi * k / n
            bore = bore.fuse(cq.Solid.makeCylinder(gr, 3, V(rr * math.cos(ang), rr * math.sin(ang), -1)))
    cuts.append(bore)
    s = blank.cut(cq.Compound.makeCompound(cuts))
    return [f for f in s.Faces() if abs(f.Center().z) < 1e-6][0]


def area(series):
    return section(series).Area()


def profile(series, p0, axis, L):
    """A length of 30-3030 or 45-4545 whose section's centre starts at p0 and runs L along axis ('x', 'y', 'z'): the
    same call as lpbf_model.tslot()."""
    s = cq.Solid.extrudeLinear(section(series), V(0, 0, L))
    if axis == "x":
        s = s.rotate(V(0, 0, 0), V(0, 1, 0), 90)
    elif axis == "y":
        s = s.rotate(V(0, 0, 0), V(1, 0, 0), -90)
    return s.translate(V(*p0))


def profile_between(series, a, b, up=(0, 0, 1), miter=None, trim=(0.0, 0.0)):
    """A length of profile from point a to point b (section centres), its slots square to 'up'. miter: (n_a, n_b),
    the unit normals of planes through a and b to cut the ends on (a brace's 45 deg ends); trim shortens the ends."""
    a, b = V(*a), V(*b)
    d = (b - a).normalized()
    a, b = a + d * trim[0], b - d * trim[1]
    L = (b - a).Length
    ext = 0.0 if miter is None else 0.75 * (P30 if series == 30 else P45)["a"]
    s = cq.Solid.extrudeLinear(section(series), V(0, 0, L + 2 * ext)).translate(V(0, 0, -ext))
    z = d
    x = V(*up).cross(z)
    x = x.normalized() if x.Length > 1e-9 else V(1, 0, 0).cross(z).normalized()
    y = z.cross(x)
    from OCP.gp import gp_Trsf
    tr = gp_Trsf()
    tr.SetValues(x.x, y.x, z.x, a.x, x.y, y.y, z.y, a.y, x.z, y.z, z.z, a.z)
    s = s.transformShape(cq.Matrix(tr))
    if miter is not None:
        for p, n in ((a, miter[0]), (b, miter[1])):
            n = V(*n).normalized()
            if n.dot(d) * (1 if p is a else -1) > 0:
                n = -n                                 # each normal points out of the brace
            big = cq.Solid.makeBox(400, 400, 400, V(-200, -200, 0))
            zf = n
            xf = V(1, 0, 0) if abs(zf.x) < 0.9 else V(0, 1, 0)
            xf = (xf - zf * xf.dot(zf)).normalized()
            yf = zf.cross(xf)
            t2 = gp_Trsf()
            t2.SetValues(xf.x, yf.x, zf.x, p.x, xf.y, yf.y, zf.y, p.y, xf.z, yf.z, zf.z, p.z)
            s = s.cut(big.transformShape(cq.Matrix(t2)))
    return s


# ---------------------------------------------------------------------------------------------------------------------
# brackets and fasteners, in a joint frame: the inside corner at the origin, leg 1 along +u, leg 2 along +v, the
# bracket's width along w = u x v; the legs lie on the two members' faces (leg 1 on the face normal to v, at v = 0)
# ---------------------------------------------------------------------------------------------------------------------
def _frame(o, u, v):
    u, v = V(*u).normalized(), V(*v).normalized()
    w = u.cross(v)
    from OCP.gp import gp_Trsf
    tr = gp_Trsf()
    tr.SetValues(u.x, v.x, w.x, o[0], u.y, v.y, w.y, o[1], u.z, v.z, w.z, o[2])
    return cq.Matrix(tr)


def tnut_13117():
    """30-series M6 drop-in T-nut, local: its top (under the slot's lips) at z = 0, long along x."""
    return cq.Workplane("XY").box(16.0, 8.0, 4.5, centered=(True, True, False)).translate((0, 0, -6.0)).val().fuse(
        cq.Workplane("XY").box(16.0, 8.0, 1.5).val().translate(V(0, 0, -0.75)))


def bhcs_m6(L=12.0):
    """M6 button head cap screw: head 10.5 x 3.3 on z = 0 (on the bracket), shank down -z."""
    hd = cq.Solid.makeSphere(6.6, V(0, 0, -3.5), angleDegrees1=0, angleDegrees2=90)
    hd = hd.intersect(cq.Solid.makeCylinder(5.25, 3.3, V(0, 0, 0)))
    return hd.fuse(cq.Solid.makeCylinder(3.0, L, V(0, 0, -L)))


def tnut_13129():
    """45-series M6 drop-in T-nut, local: its top (under the slot's 6.00 lips) at z = 0, long along x."""
    return cq.Workplane("XY").box(19.6, 10.0, 6.0, centered=(True, True, False)).translate((0, 0, -6.0)).val()


def _shcs(d, k, L):
    """Socket head cap screw, local: head (Ø1.5d x d) on z = 0, shank down -z (Ø d x L)."""
    return cq.Solid.makeCylinder(0.75 * d, k, V(0, 0, 0)).fuse(cq.Solid.makeCylinder(d / 2, L, V(0, 0, -L)))


def _onto(shape, o, z, x):
    """Place a local shape: its +z on z, +x on x, origin at o (world)."""
    o = V(*o) if not isinstance(o, cq.Vector) else o
    z = V(*z).normalized()
    x = (V(*x) - z * V(*x).dot(z)).normalized()
    y = z.cross(x)
    from OCP.gp import gp_Trsf
    tr = gp_Trsf()
    tr.SetValues(x.x, y.x, z.x, o.x, x.y, y.y, z.y, o.y, x.z, y.z, z.z, o.z)
    return shape.transformShape(cq.Matrix(tr))


PIVOT = dict(plate=30.0, t=7.0, hole=8.30, F=45.0)     # 80/20 14014


def pivot_14014(q, n, d, along, face_series=30):
    """A 14014 pivot joint at a brace's end (world). q: where the brace's centre line meets the member's face; n: the
    face's outward normal; d: the brace's direction away from the face; along: the member's axis (its slot's
    direction); face_series: 30 or 45 (the T-nut and the M6's length). The pivot sits 22.5 off the face on the
    brace's centre line, so the brace's square end is 22.5 beyond it. Returns (pivot, screws, nuts, end)."""
    q, n, d = V(*q), V(*n).normalized(), V(*d).normalized()
    a, t, F = PIVOT["plate"], PIVOT["t"], PIVOT["F"]
    piv = q + d * ((F / 2) / d.dot(n))
    f0 = piv - n * (F / 2)                               # plate A's centre, on the face
    end = piv + d * (F / 2)                              # plate B's outer face: the brace's end
    ax = n.cross(d).normalized()                         # the pivot's axis (the plates' E direction)
    hole = cq.Solid.makeCylinder(PIVOT["hole"] / 2, t + 2, V(0, 0, -1))
    plate = cq.Workplane("XY").box(a, a, t, centered=(True, True, False)).edges("|Z").fillet(2.0).val().cut(hole)
    arm_len = F / 2 - t + 6.0                            # from a plate's inner face past the pin
    parts = [_onto(plate, f0, n, ax), _onto(plate, end - d * t, d, ax)]
    arm = cq.Workplane("XY").box(4.0, 26.0, arm_len, centered=(True, True, False)).val()
    for sgn in (-1, 1):                                  # A's arms at the plates' edges, B's inside them; the
        parts.append(_onto(arm, f0 + n * t + ax * (sgn * 13.0), n, ax))      # middle stays clear for the heads
        parts.append(_onto(arm, end - d * t + ax * (sgn * 9.0), -d, ax))
    parts.append(cq.Solid.makeCylinder(3.0, a, piv - ax * (a / 2), ax))   # the pins (one line)
    piv_s = parts[0]
    for x in parts[1:]:
        piv_s = piv_s.fuse(x)
    m6 = 16.0 if face_series == 30 else 18.0             # 75-3595 on a 30 face; 80/20's 45 kit length on a 45
    scr = [_onto(_shcs(6.0, 6.0, m6), f0 + n * t, n, ax), _onto(_shcs(8.0, 8.0, 25.0), end - d * t, -d, ax)]
    tn = tnut_13117() if face_series == 30 else tnut_13129()
    tn = _onto(tn, f0 - n * (2.38 if face_series == 30 else 6.0), n, along)
    return piv_s, scr, [tn], (end.x, end.y, end.z)


def bracket(o, u, v, kind="30-4302", series_nut=(30, 30)):
    """An inside corner bracket at a joint (see the frame note above), with its screws and T-nuts. series_nut gives
    the series of the member under each leg (leg 1, the one along u, sits on the member that runs along u): a leg on
    a 45 post takes a 13129 T-nut and an M6 x 16. Returns (bracket, screws, nuts)."""
    if isinstance(series_nut, int):
        series_nut = (series_nut, series_nut)
    tall = kind == "30-4336"
    leg, t, w = (60.0 if tall else 30.0), 4.0, 27.0
    holes = (15.0, 45.0) if tall else (15.0,)
    b = cq.Workplane("XY").box(leg, t, w, centered=False).translate((0, 0, -w / 2)).val().fuse(
        cq.Workplane("XY").box(t, leg, w, centered=False).translate((0, 0, -w / 2)).val())
    if tall:                                            # the gusset: a 4 mm web on the centre line
        b = b.fuse(cq.Workplane("XY").polyline([(t, t), (leg * 0.75, t), (t, leg * 0.75)]).close().extrude(4.0)
                   .translate((0, 0, -2.0)).val())
    scr, nut = [], []
    for hpos in holes:
        for (pt, n), ser in zip((((hpos, 0.0, 0.0), (0, 1, 0)), ((0.0, hpos, 0.0), (1, 0, 0))), series_nut):
            hole = cq.Solid.makeCylinder(3.405, 3 * t, V(*pt) - V(*n) * t, V(*n))
            b = b.cut(hole)
            if tall:
                b = b.cut(cq.Solid.makeCylinder(6.35, 2 * t, V(*pt) + V(*n) * 1.5, V(*n)))
            nrm = V(*n)
            ax = V(0, 0, 1).cross(nrm)                 # turn local +z onto the leg's normal (head up, shank in)
            ang = math.degrees(math.acos(max(-1.0, min(1.0, nrm.z))))
            sh = bhcs_m6(12.0 if ser == 30 else 16.0).rotate(V(0, 0, 0), ax, ang)
            scr.append(sh.translate(V(*pt) + nrm * t))
            tn = tnut_13117() if ser == 30 else tnut_13129()
            if n[0]:                                    # long along the member: v for leg 2
                tn = tn.rotate(V(0, 0, 0), V(0, 0, 1), 90)
            tn = tn.rotate(V(0, 0, 0), ax, ang)
            nut.append(tn.translate(V(*pt) - nrm * (2.38 if ser == 30 else 6.0)))
    M = _frame(o, u, v)
    f = lambda s: s.transformShape(M)  # noqa: E731
    return f(b), [f(s) for s in scr], [f(s) for s in nut]


# ---------------------------------------------------------------------------------------------------------------------
# the front knee braces (#350): 80/20's 45 degree support, too short a brace for two 14014 pivots
# ---------------------------------------------------------------------------------------------------------------------
# #363 child 8: the counterbores measured off 80/20's own model of the part (ef_support45.py): Ø19.05 (3/4 in.),
# the seat 6.35 (1/4 in.) below the mitre face, a Ø8.33 (21/64 in.) hole; they were our estimate (Ø17, 8, 8.5)
SUP45 = dict(C=160.0, seat=6.35, cb=19.05, hole=8.33, washer=(8.51, 16.0, 1.6), screw=16.0)
SUP45["kf"] = (SUP45["C"] - 30.0) / math.sqrt(2)      # 91.92: the centreline's ends this far from the inside corner


def tnut_13025():
    """30-series M8 self-aligning slide-in T-nut (80/20 13025, $2.58, https://8020.net/13025.html, read 2026-12-10):
    16 x 16, its body 4.2 thick under the 2.38 lips (chamfered to clear the slot's webs), and a 7.8 wide x 1.8
    projection in the slot's mouth. Local: the profile's face at z = 0, long along x."""
    body = (cq.Workplane("XY").box(16.0, 16.0, 4.2, centered=(True, True, False)).edges("|X").edges("<Z").chamfer(1.5)
            .val().translate(V(0, 0, -2.38 - 4.2)))
    return body.fuse(cq.Workplane("XY").box(16.0, 7.8, 1.8, centered=(True, True, False)).val().translate(V(0, 0, -2.38)))


def tnut_13049():
    """45-series M8 self-aligning slide-in T-nut (80/20 13049, $2.73, https://8020.net/13049.html, read 2026-12-10):
    20 long x 19.5 wide, its body 5.5 thick under the 6.00 lips (chamfered to clear the slot's webs), and a 9.8 wide x
    5.1 projection in the slot's mouth. Local as tnut_13025."""
    body = (cq.Workplane("XY").box(20.0, 19.5, 5.5, centered=(True, True, False)).edges("|X").edges("<Z").chamfer(1.2)
            .val().translate(V(0, 0, -6.0 - 5.5)))
    return body.fuse(cq.Workplane("XY").box(20.0, 9.8, 5.1, centered=(True, True, False)).val().translate(V(0, 0, -6.0)))


def support_45(pa, na, sa, pb, nb, sb, up, series=(45, 30)):
    """80/20 30-2565: a 30-3030 45 degree support, 160 mm along its long edge, mitred both ends; $27.23 with two
    M8 x 16 SHCS (11-8516), two 8.51 mm washers (11-6042) and two 13025 slide-in T-nuts
    (https://8020.net/30-2565.html, read 2026-12-10). pa, pb: the centreline's ends on the two members' faces; na, nb:
    those faces' normals, out of the member into the support; sa, sb: each member's slot direction. Each end's screw
    goes square into the member's slot from a counterbore in the support's outer face: Ø19.05, its seat 6.35 off the
    mitre face, a Ø8.33 hole (80/20's model, ef_support45.py). A 45-series face takes a 13049 for the kit's 13025.
    Returns (support, screws, washers, nuts)."""
    s = profile_between(30, pa, pb, up=up, miter=(na, nb))
    scr, was, nut = [], [], []
    t_w = SUP45["washer"][2]
    w = cq.Solid.makeCylinder(SUP45["washer"][1] / 2, t_w, V(0, 0, 0)).cut(
        cq.Solid.makeCylinder(SUP45["washer"][0] / 2, t_w, V(0, 0, 0)))
    for p, n, sl, ser in ((pa, na, sa, series[0]), (pb, nb, sb, series[1])):
        p, n = V(*p), V(*n).normalized()
        s = s.cut(cq.Solid.makeCylinder(SUP45["hole"] / 2, SUP45["seat"] + 2.0, p - n * 1.0, n))
        s = s.cut(cq.Solid.makeCylinder(SUP45["cb"] / 2, 40.0, p + n * SUP45["seat"], n))
        was.append(_onto(w, p + n * SUP45["seat"], n, sl))
        scr.append(_onto(_shcs(8.0, 8.0, SUP45["screw"]), p + n * (SUP45["seat"] + t_w), n, sl))
        nut.append(_onto(tnut_13049() if ser == 45 else tnut_13025(), p, n, sl))
    return s, scr, was, nut
