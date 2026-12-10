"""Ideal Vacuum 12 x 12 x 12 in. Cube (FT-1V's chamber) drawn as it is, from Ideal Vacuum's own STEP files (#350).

Every number here was measured on Ideal Vacuum's STEP files on 2026-12-10 (fetch_vendor.py lists them with their URL
and sha256; the files are not committed). The shapes are our own CadQuery code: no vendor geometry is copied.

  P107540  frame: one 6061-T6 billet, 304.8 mm (12.000 in) outside, 24.13 mm edge members, each face a 256.54 mm square
           opening with R11.43 corners and a 45 deg lead-in 8.89 deep, 20 stainless 1/4-20 inserts on a 5.5 in. square
  P108171  12 x 12 blank plate: a 301.75 mm, 7.62 mm flange with a 6.35 x 45 deg outer chamfer; a 7.62 mm boss with 45 deg
           sides that seats in the frame's lead-in (an inside 1 in. grid of 77 1/4-20 taps); four dog-bone grip ribs and
           four corner bosses (3/8-24 for feet) 7.62 mm proud of the flange; 16 counterbored SHCS holes in a pinwheel; 16
           1/4-20 taps on the screw line for the hinges, knobs and feet
  P106868  hinge kit (two for a 12 x 12 door): a leaf on the door's flange, a leaf on the next plate's flange, pin 6.35
           outside both flanges' planes from the frame's edge
  P107936  quick knob (four per door): a link on a pivot screw in the door's flange tap, its star knob's stud through
           the door's corner hole into the frame's insert
  P108176  hardware kit: Viton O-rings (P108428) and 1/4-20 x 5/16 in. SHCS (16 per plate; the door has none)
  P108102  KF-25 bulkhead U-clamp (5 x #10 SHCS on a 48 mm circle), on a KF-25 bulkhead port bored in a plate (P108174)

Local frames: the frame's centre at the origin; a plate's inner face (the flange's face on the frame) on z = 0, its
boss toward -z, its outer face at +7.62.
"""
from __future__ import annotations

import math

import cadquery as cq

V = cq.Vector
IN = 25.4

# ---------------------------------------------------------------------------------------------------------------------
# measured numbers (mm)
# ---------------------------------------------------------------------------------------------------------------------
FRAME = dict(
    F=304.8,                 # outside, 12.000 in. (bbox 305.82: 0.5 mm features on the faces, not drawn)
    member=24.13,            # edge members 0.95 in. square
    open=256.54, open_r=11.43,   # through opening of every face, 10.10 in. square, R0.45 in.
    lead=8.89,               # 45 deg lead-in from 274.32 (R20.32) at the face to the opening 8.89 deep
    inner_ch=3.81,           # 45 deg chamfer on the edge members' inside corners
    edge_ch=0.76,            # outside edges
    line=139.7,              # insert holes on a 5.5 in. square line
    holes_at=(-139.7, -76.2, -12.7, 12.7, 76.2, 139.7),
    hole_d=6.76, hole_deep=16.1,   # 17/64 in. tap drill for 1/4-20 screw-thread inserts (SS), 0.63 in. deep
    # T-pockets across every edge, four per edge at +-44.5 and +-108.0, each milled from one of the edge's two faces
    # (alternating; found by probing the file): the T lies in that face, its neck opens onto the other face
    tpk=dict(at=(-108.0, -44.5, 44.5, 108.0), head=(37.0, 138.4, 146.6), head_deep=16.0, neck=(11.0, 146.6),
             neck_deep=14.2, ch=2.5),
)
PLATE = dict(
    W=301.75,                # 11.88 in.
    t=7.62,                  # flange
    corner_ch=0.77,          # vertical corners
    top_ch=6.35,             # 45 deg on the outer face's edge (the flange's edge is 1.27 tall)
    boss=7.62, boss_root=(270.5, 19.81), boss_step=0.51,  # 0.51 straight, then 45 deg to 256.28 R12.70 at the tip
    rib=dict(c=43.18, r=10.16, y=99.06, outer=109.22, waist=97.902, h=15.24, base=1.27),  # dog-bone grips, 4
    pocket=dict(off=11.43, r=21.59, waist=86.472, floor=1.27),                            # their pockets
    cboss=dict(c=101.6, w=25.4, r=6.985, h=15.24, fillet=3.175, tap=8.43, tap_bottom=-3.0),  # 3/8-24 for feet
    cbore=(10.39, 6.35), thru=6.76,                       # SHCS 1/4-20: counterbore Ø10.39 x 6.35, through Ø6.76
    screws=((-139.7, -139.7), (-139.7, -76.2), (-139.7, 12.7), (-139.7, 76.2), (-139.7, 139.7), (-76.2, -139.7),
            (-76.2, 139.7), (-12.7, -139.7), (12.7, 139.7), (76.2, -139.7), (76.2, 139.7), (139.7, -139.7),
            (139.7, -76.2), (139.7, -12.7), (139.7, 76.2), (139.7, 139.7)),   # the pinwheel: 16 of the frame's 20
    taps=tuple([(s * 139.7, a) for s in (-1, 1) for a in (-114.3, -38.1, 38.1, 114.3)]
               + [(a, s * 139.7) for s in (-1, 1) for a in (-114.3, -38.1, 38.1, 114.3)]),   # 1/4-20 through the flange
    tap_d=5.10,
    grid=25.4, grid_n=4, grid_deep=7.62,                  # 9 x 9 at 1 in. less the four 3/8-24 corners: 77
)
HINGE = dict(L=95.25, leaf_t=6.35, cb_d=9.53, thru_d=6.53, at=76.2)   # two per door, centred 76.2 either side
KNOB = dict(star_d=33.09, star_t=17.46, link=(11.18, 4.83, 36.58), reach=25.4)   # the star turns on its stud
ORING = dict(cs=3.53, size=265.76)        # P108428 (Viton), the kit's assembly: centre 3.3 mm under the frame's face
UCLAMP = dict(od=60.38, id=41.4, t=10.41, mouth=17.46, bc=48.0, screws_deg=(30, 150, 210, 270, 330),
              screw=(7.94, 4.83), washer=(11.1, 1.14))   # P108102, KF-25; #10-32 SHCS with washers
KF25 = dict(flange_od=40.0, bore=26.2, ring_od=30.0, port_bore=26.2)


# ---------------------------------------------------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------------------------------------------------
def _box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def _cyl(r, p0, d, h):
    return cq.Solid.makeCylinder(r, h, V(*p0), V(*d))


def _comp(shapes):
    return cq.Compound.makeCompound([s for s in shapes if s is not None])


def _rsq_wire(w, r, z):
    """A w x w square with corner radius r, centred, in the plane z."""
    return cq.Wire.assembleEdges(_rsq_edges(w, r, z))


def _rsq_edges(w, r, z):
    h = w / 2
    pts = []
    es = []
    for (cx, cy, a0) in ((h - r, h - r, 0), (-h + r, h - r, 90), (-h + r, -h + r, 180), (h - r, -h + r, 270)):
        a1 = a0 + 90
        p0 = V(cx + r * math.cos(math.radians(a0)), cy + r * math.sin(math.radians(a0)), z)
        pm = V(cx + r * math.cos(math.radians(a0 + 45)), cy + r * math.sin(math.radians(a0 + 45)), z)
        p1 = V(cx + r * math.cos(math.radians(a1)), cy + r * math.sin(math.radians(a1)), z)
        pts.append((p0, pm, p1))
    for i, (p0, pm, p1) in enumerate(pts):
        es.append(cq.Edge.makeThreePointArc(p0, pm, p1))
        n0 = pts[(i + 1) % 4][0]
        es.append(cq.Edge.makeLine(p1, n0))
    return es


def _rsq_prism(w, r, z0, z1):
    return (cq.Workplane("XY", origin=(0, 0, z0)).rect(w, w).extrude(z1 - z0).edges("|Z").fillet(r).val())


def _chamfer_loops(solid, pick, d):
    """Chamfer (45 deg, d) the edges of the inner wires of the planar faces chosen by pick(face)."""
    es = []
    for f in solid.Faces():
        if f.geomType() == "PLANE" and pick(f):
            for w in f.innerWires():
                es += w.Edges()
    return solid.chamfer(d, None, es)


def _chamfer_loops(solid, pick, d):
    """Chamfer (45 deg, d) the edges of the inner wires of the planar faces chosen by pick(face)."""
    es = []
    for f in solid.Faces():
        if f.geomType() == "PLANE" and pick(f):
            for w in f.innerWires():
                es += w.Edges()
    return solid.chamfer(d, None, es)


def _rsq_loft(w0, r0, z0, w1, r1, z1):
    return cq.Solid.makeLoft([_rsq_wire(w0, r0, z0), _rsq_wire(w1, r1, z1)], True)


def _face_place(shape, axis, sign, F=FRAME["F"]):
    """Move a shape built about +z (its face at z = 0 = the frame's face, outward +z) onto the frame's face (axis,
    sign), the frame centred at the origin."""
    h = F / 2
    if axis == "z":
        s = shape if sign > 0 else shape.rotate(V(0, 0, 0), V(1, 0, 0), 180)
        return s.translate(V(0, 0, sign * h))
    if axis == "x":
        return shape.rotate(V(0, 0, 0), V(0, 1, 0), 90 * sign).translate(V(sign * h, 0, 0))
    return shape.rotate(V(0, 0, 0), V(1, 0, 0), -90 * sign).translate(V(0, sign * h, 0))


# ---------------------------------------------------------------------------------------------------------------------
# P107540 frame
# ---------------------------------------------------------------------------------------------------------------------
def _t_pocket(c):
    """One T-pocket in a canonical frame: the edge along x at (y, z) = (+h, +h), milled from the +z face (the T in
    the x-y plane, its neck open onto the +y face), centred at x = c."""
    T, h = FRAME["tpk"], FRAME["F"] / 2
    L, y0, y1 = T["head"]
    ch = T["ch"]
    head = (cq.Workplane("XY", origin=(0, 0, h - T["head_deep"]))
            .polyline([(c - L / 2 + ch, y0), (c + L / 2 - ch, y0), (c + L / 2, y0 + ch), (c + L / 2, y1),
                       (c - L / 2, y1), (c - L / 2, y0 + ch)]).close().extrude(T["head_deep"] + 1.0).val())
    nw, ny = T["neck"]
    neck = _box(c - nw / 2, c + nw / 2, ny - 0.01, h + 1.0, h - T["neck_deep"], h + 1.0)
    return head.fuse(neck)


def t_pockets():
    """The 48 T-pockets, placed on the 12 edges with the alternation found on P107540.step."""
    out = []
    for ax in range(3):                                           # the edge runs along axis ax
        a, b = [i for i in range(3) if i != ax]
        for sa in (-1, 1):
            for sb in (-1, 1):
                b_first = (sa * sb == 1) != (ax == 1)
                for k, c in enumerate(FRAME["tpk"]["at"]):
                    from_b = b_first if k % 2 == 0 else not b_first
                    m, o, sm, so = (b, a, sb, sa) if from_b else (a, b, sa, sb)
                    # canonical: edge x, milled from +z (m), neck onto +y (o). Map x->ax, z->m (sign sm), y->o (so).
                    shp = _t_pocket(c)
                    out.append(_map_axes(shp, ax, o, m, so, sm))
    return out


def _map_axes(shp, ax, o, m, so, sm):
    """Send canonical (x, y, z) to (axis ax, axis o * so, axis m * sm) by an orthogonal transform."""
    import numpy as np
    M = np.zeros((3, 3))
    M[ax, 0] = 1.0
    M[o, 1] = so
    M[m, 2] = sm
    if np.linalg.det(M) < 0:      # keep it a rotation: the T is symmetric about x = c, so mirror it to -c and send
        shp = shp.mirror("YZ")    # canonical x to -ax instead
        M[ax, 0] = -1.0
    from OCP.gp import gp_Trsf
    tr = gp_Trsf()
    tr.SetValues(M[0, 0], M[0, 1], M[0, 2], 0, M[1, 0], M[1, 1], M[1, 2], 0, M[2, 0], M[2, 1], M[2, 2], 0)
    return shp.transformShape(cq.Matrix(tr))
def frame(holes=True):
    """The billet frame, centred at the origin."""
    F, h = FRAME["F"], FRAME["F"] / 2
    fr = cq.Workplane("XY").box(F, F, F).edges().chamfer(FRAME["edge_ch"]).val()
    op, r = FRAME["open"], FRAME["open_r"]
    for ax in ("x", "y", "z"):                                   # three through openings leave the 12 edge members
        p = _rsq_prism(op, r, -h - 1, h + 1)
        p = p if ax == "z" else p.rotate(V(0, 0, 0), V(0, 1, 0) if ax == "x" else V(1, 0, 0), 90)
        fr = fr.cut(p)
    # the 45 deg lead-in: 274.32 R20.32 at the face to the opening 8.89 deep
    fr = _chamfer_loops(fr, lambda f: abs(abs(f.normalAt().toTuple()[0]) + abs(f.normalAt().toTuple()[1])
                                          + abs(f.normalAt().toTuple()[2]) - 1) < 1e-6
                        and max(abs(c) for c in f.Center().toTuple()) > h - 0.01, FRAME["lead"])
    c, a, Lm = FRAME["inner_ch"], op / 2, op                     # the edge members' inside corners, between the nodes
    tri = (cq.Workplane("YZ", origin=(-Lm / 2, 0, 0)).polyline([(a - 0.01, a - 0.01), (a + c, a - 0.01),
                                                                 (a - 0.01, a + c)]).close().extrude(Lm).val())
    chs = []
    for k in range(4):
        t = tri.rotate(V(0, 0, 0), V(1, 0, 0), 90 * k)
        chs += [t, t.rotate(V(0, 0, 0), V(0, 0, 1), 90), t.rotate(V(0, 0, 0), V(0, 1, 0), -90)]
    fr = fr.cut(_comp(chs))
    fr = fr.cut(_comp(t_pockets()))
    if holes:
        d, dp = FRAME["hole_d"], FRAME["hole_deep"]
        pts = [(u, v) for u in FRAME["holes_at"] for v in FRAME["holes_at"] if abs(u) == 139.7 or abs(v) == 139.7]
        one = _comp([_cyl(d / 2, (u, v, -dp), (0, 0, 1), dp + 1.0) for u, v in pts]
                    + [cq.Solid.makeCone(d / 2, 0.01, d / 2 * 0.6, V(u, v, -dp), V(0, 0, -1)) for u, v in pts])
        fr = fr.cut(_comp([_face_place(one, ax, sg) for ax in ("x", "y", "z") for sg in (-1, 1)]))
    return fr


# ---------------------------------------------------------------------------------------------------------------------
# P108171 plate (and our machining on it)
# ---------------------------------------------------------------------------------------------------------------------
def _rib_outline(off=0.0, z=0.0):
    """The +y grip rib's outline (or its pocket, off = 11.43): straight outer edge, R ends, a waist arc about the
    plate's centre."""
    R = PLATE["rib"]
    c, y, r = R["c"], R["y"], R["r"] + off
    wr = R["waist"] - off
    # waist arc meets the end circles where |p| = wr and |p - (c, y)| = r
    d = math.hypot(c, y)
    # intersection of circle (0,0,wr) and circle ((c,y), r): the point nearer the plate centre side
    a = (wr * wr - r * r + d * d) / (2 * d)
    hh = math.sqrt(max(wr * wr - a * a, 0.0))
    ux, uy = c / d, y / d
    px, py = a * ux, a * uy
    cands = [(px + hh * uy, py - hh * ux), (px - hh * uy, py + hh * ux)]
    xi, yi = min(cands, key=lambda p: p[1])                     # the lower one (toward the centre)
    top = y + r
    es = [cq.Edge.makeLine(V(c, top, z), V(-c, top, z)),
          cq.Edge.makeThreePointArc(V(-c, top, z), V(-c - r, y, z), V(-xi, yi, z)),
          cq.Edge.makeThreePointArc(V(-xi, yi, z), V(0, wr, z), V(xi, yi, z)),
          cq.Edge.makeThreePointArc(V(xi, yi, z), V(c + r, y, z), V(c, top, z))]
    return cq.Wire.assembleEdges(es)


def _rib(off, z0, z1):
    f = cq.Face.makeFromWires(_rib_outline(off, z0))
    return cq.Solid.extrudeLinear(f, V(0, 0, z1 - z0))


def plate(bores=(), mill=(), taps_extra=(), kf25=(), grid=True, ribs=True, holes=True):
    """P108171 in its local frame. bores: (x, y, r) through; mill: (x0, x1, y0, y1) regions where we mill the grips and
    corner bosses down to the flange (our machining); kf25: (x, y) KF-25 bulkhead ports (P108174's: a Ø26.2 bore, the
    flat face, five #10-32 taps on a 48 mm circle). Returns the solid."""
    W, t = PLATE["W"], PLATE["t"]
    body = cq.Workplane("XY").box(W, W, t, centered=(True, True, False)).faces(">Z").edges().chamfer(PLATE["top_ch"])
    try:
        body = body.edges("|Z").chamfer(PLATE["corner_ch"])
    except Exception:                                              # the 0.77 corner breaks: cosmetic
        pass
    body = body.val()
    w0, r0 = PLATE["boss_root"]
    boss = _rsq_prism(w0, r0, -PLATE["boss"], 0.01)
    boss = boss.chamfer(PLATE["boss"] - PLATE["boss_step"], None,
                        [e for e in boss.Edges() if e.Center().z < -PLATE["boss"] + 0.01])   # 45 deg to the tip
    body = body.fuse(boss)
    R, Pk, Cb = PLATE["rib"], PLATE["pocket"], PLATE["cboss"]
    if ribs:
        pockets, grips = [], []
        for k in range(4):
            pockets.append(_rib(Pk["off"], Pk["floor"], t + 1).rotate(V(0, 0, 0), V(0, 0, 1), 90 * k))
            grips.append(_rib(0.0, Pk["floor"] - 0.01, R["h"]).rotate(V(0, 0, 0), V(0, 0, 1), 90 * k))
        for p in pockets:
            body = body.cut(p)
        for g in grips:
            body = body.fuse(g)
        for sx in (-1, 1):
            for sy in (-1, 1):
                b = (cq.Workplane("XY").box(Cb["w"], Cb["w"], Cb["h"] - t, centered=(True, True, False))
                     .edges("|Z").fillet(Cb["r"]).faces(">Z").edges().fillet(Cb["fillet"] - 0.01).val())
                body = body.fuse(b.translate(V(sx * Cb["c"], sy * Cb["c"], t - 0.01)))
    for (x0, x1, y0, y1) in mill:                                  # our machining: grips and bosses milled flush
        body = body.cut(_box(x0, x1, y0, y1, t, R["h"] + 1))
    if holes:
        cb_d, cb_h = PLATE["cbore"]
        cuts = [_cyl(PLATE["thru"] / 2, (x, y, -1), (0, 0, 1), t + 2) for x, y in PLATE["screws"]]
        cuts += [_cyl(cb_d / 2, (x, y, t - cb_h), (0, 0, 1), R["h"]) for x, y in PLATE["screws"]]
        body = body.cut(_comp(cuts))
        body = body.cut(_comp([_cyl(PLATE["tap_d"] / 2, (x, y, -0.5), (0, 0, 1), t + 1.0) for x, y in
                               tuple(PLATE["taps"]) + tuple(taps_extra)]))
        if ribs:
            body = body.cut(_comp([_cyl(Cb["tap"] / 2, (sx * Cb["c"], sy * Cb["c"], Cb["tap_bottom"]), (0, 0, 1),
                                        Cb["h"] - Cb["tap_bottom"] + 1) for sx in (-1, 1) for sy in (-1, 1)]))
    if grid:
        g, n = PLATE["grid"], PLATE["grid_n"]
        pts = [(i * g, j * g) for i in range(-n, n + 1) for j in range(-n, n + 1) if not (abs(i) == n and abs(j) == n)]
        body = body.cut(_comp([_cyl(PLATE["tap_d"] / 2, (x, y, -PLATE["boss"] - 0.5), (0, 0, 1), PLATE["grid_deep"] + 0.5)
                               for x, y in pts]))
    for (x, y, r) in bores:
        body = body.cut(_cyl(r, (x, y, -PLATE["boss"] - 1), (0, 0, 1), PLATE["rib"]["h"] + PLATE["boss"] + 2))
    for (x, y) in kf25:
        body = body.cut(_cyl(KF25["port_bore"] / 2, (x, y, -PLATE["boss"] - 1), (0, 0, 1), 40.0))
        body = body.cut(_comp([_cyl(1.95, (x + UCLAMP["bc"] / 2 * math.cos(math.radians(a)),
                                          y + UCLAMP["bc"] / 2 * math.sin(math.radians(a)), t - 9.5), (0, 0, 1), 10.0)
                               for a in UCLAMP["screws_deg"]]))
    return body


def plate_screws(skip=()):
    """The 1/4-20 x 5/16 in. SHCS in a plate's counterbores, local frame; skip: positions left empty (the door's)."""
    z0 = PLATE["t"] - PLATE["cbore"][1]
    return [_shcs_quarter((x, y, z0), (0, 0, -1)) for x, y in PLATE["screws"] if (x, y) not in skip]


def oring():
    """The plate's Viton O-ring (P108428), local frame: a 3.53 mm cord round the boss's root, in the frame's 45 deg
    lead-in, where Ideal Vacuum's assembly puts it."""
    cs, s = ORING["cs"], ORING["size"]
    z = -3.3
    path = _rsq_wire(s - cs, 12.0, z)
    e0 = path.Edges()[1]                                           # a straight edge: start the profile there
    p0 = e0.startPoint()
    d = (e0.endPoint() - p0).normalized()
    prof = cq.Wire.makeCircle(cs / 2, p0, d)
    return cq.Solid.sweep(prof, [], path, makeSolid=True, isFrenet=False)


# ---------------------------------------------------------------------------------------------------------------------
# P106868 hinge and P107936 quick knob (door hardware)
#
# The hinge is drawn in its own frame, measured on P106868.step: the pin's axis along +y at (x, z) = (25.4, -1.27);
# leaf A on the door's flange (its underside z = 0 on the door's outer face; the door's screw line at x = 6.35, so the
# frame's face on the hinge side is at x = 19.05); leaf B on the next plate's outer face, x = 26.67. Ideal Vacuum's file
# (and its door kit P109184) draws leaf B 23.0 deg open about the pin; turned shut, its two screws sit on the next
# plate's screw line (z = -20.32, 139.7 from the centre) to 0.01 mm, which is how we know the closed pose is right.
# ---------------------------------------------------------------------------------------------------------------------
HPIN = (25.4, -1.27)
KNUCKLE_A = ((16.0, 31.75), (47.75, 63.5), (79.5, 95.25))      # leaf A's knuckles along the pin
KNUCKLE_B = ((0.25, 16.0), (32.0, 47.75), (63.75, 79.5))       # leaf B's


def _xz_prism(pts_arcs, y0, y1):
    """Extrude an (x, z) outline along +y from y0 to y1. pts_arcs: a list of ('l', (x, z)) / ('a', (xm, zm), (x, z))."""
    w = cq.Workplane("XZ", origin=(0, y0, 0))
    first = pts_arcs[0][1]
    w = w.moveTo(*first)
    for it in pts_arcs[1:]:
        if it[0] == "l":
            w = w.lineTo(*it[1])
        else:
            w = w.threePointArc(it[1], it[2])
    # XZ workplane's normal is -y: extrude negative to go +y
    return w.close().extrude(-(y1 - y0)).val()


def _hinge_leaf_a():
    t = HINGE["leaf_t"]
    # plan: two ears (screws) joined by a spine, chamfered 4 mm, R4 inside corners (z = 3 section of P106868)
    plan = (cq.Workplane("XY").polyline([(0, 4.0), (4.0, 0), (15.0, 0), (19.05, 4.05), (19.05, 91.2), (15.0, 95.25),
                                         (4.0, 95.25), (0, 91.25), (0, 78.0), (3.7, 74.3), (12.7, 74.3), (12.7, 21.0),
                                         (3.7, 21.0), (0, 17.3)]).close().extrude(t).val())
    plan = plan.cut(_comp([_cyl(HINGE["cb_d"] / 2, (6.35, y, 1.27), (0, 0, 1), t) for y in (9.525, 85.725)]
                          + [_cyl(HINGE["thru_d"] / 2, (6.35, y, -1), (0, 0, 1), t + 2) for y in (9.525, 85.725)]))
    prof = [("l", (12.65, 0.0)), ("l", (13.42, 0.0)), ("a", (16.27, -1.03), (17.91, -1.86)), ("l", (21.36, -5.31)),
            ("a", (31.115, -1.27), (27.63, 3.99)), ("l", (22.05, 6.35)), ("l", (12.65, 6.35))]
    kn = [_xz_prism(prof, a, b) for a, b in KNUCKLE_A]
    leaf = plan
    for k in kn:
        leaf = leaf.fuse(k)
    return leaf.cut(_cyl(3.175, (HPIN[0], -1, HPIN[1]), (0, 1, 0), 100))


def _hinge_leaf_b():
    """Leaf B closed: a 6.35 plate on the next plate's outer face (x 26.67-33.02), ears down to z -26.67 at the screws,
    a spine to -13.97, knuckles over the pin (sections of P106868 turned 23.0 deg shut)."""
    x0, x1 = 26.67, 33.02
    pl = [(0.25, -22.86), (4.06, -26.67), (17.40, -26.67), (21.21, -22.86), (21.21, -18.73), (25.97, -13.97),
          (69.79, -13.97), (74.55, -18.73), (74.55, -22.86), (78.36, -26.67), (91.69, -26.67), (95.50, -22.86),
          (95.50, -11.43), (91.69, -7.62), (3.0, -7.62), (0.25, -10.37)]
    leaf = (cq.Workplane("YZ", origin=(x0, 0, 0)).polyline(pl).close().extrude(x1 - x0).val())
    prof = [("l", (24.81, -8.76)), ("l", (21.36, -5.31)), ("a", (21.10, 0.70), (25.40, 4.445)), ("l", (30.66, 0.96)),
            ("l", (33.02, -4.61)), ("l", (33.02, -9.0)), ("l", (26.68, -9.0)), ("l", (26.68, -13.25))]
    for a, b in KNUCKLE_B:
        leaf = leaf.fuse(_xz_prism(prof, a, b))
    for y in (9.775, 85.975):
        leaf = leaf.cut(_cyl(HINGE["cb_d"] / 2, (x0 + 1.27, y, -20.32), (1, 0, 0), 10))
        leaf = leaf.cut(_cyl(HINGE["thru_d"] / 2, (x0 - 1, y, -20.32), (1, 0, 0), 10))
    return leaf.cut(_cyl(3.175, (HPIN[0], -1, HPIN[1]), (0, 1, 0), 100))


def _orient(shape, p0, d):
    """Move a shape drawn along +z from the origin so that it starts at p0 along the unit vector d."""
    dz = V(*d).normalized()
    ax = V(0, 0, 1).cross(dz)
    if ax.Length > 1e-9:
        shape = shape.rotate(V(0, 0, 0), ax, math.degrees(math.acos(max(-1.0, min(1.0, dz.z)))))
    elif dz.z < 0:
        shape = shape.rotate(V(0, 0, 0), V(1, 0, 0), 180)
    return shape.translate(V(*p0))


def shcs(dia, L, head_d, head_h, key, p0, d):
    """A socket head cap screw: the head's underside at p0, the shank along d (into the work), the hex socket in the
    head (key across flats)."""
    hd = cq.Workplane("XY").circle(head_d / 2).extrude(head_h).val().translate(V(0, 0, -head_h))
    sock = cq.Workplane("XY").polygon(6, key / math.cos(math.pi / 6)).extrude(head_h * 0.6).val().translate(
        V(0, 0, -head_h - 0.01))
    sh = hd.cut(sock).fuse(cq.Workplane("XY").circle(dia / 2).extrude(L).val())
    return _orient(sh, p0, d)


def _shcs_quarter(p0, d, L=7.94):
    """1/4-20 x 5/16 SHCS (head 9.53 x 6.35, 3/16 hex)."""
    return shcs(6.35, L, 9.53, 6.35, 4.76, p0, d)


def hinge_closed():
    """One P106868 hinge, closed, in its own frame (see above). Returns (leaves and pin, four screws)."""
    pin = _cyl(3.15, (HPIN[0], 0.0, HPIN[1]), (0, 1, 0), 95.25).fuse(_cyl(3.8, (HPIN[0], 95.25, HPIN[1]), (0, 1, 0), 3.17))
    clip = _cyl(3.96, (HPIN[0], -2.21, HPIN[1]), (0, 1, 0), 2.2)
    body = _comp([_hinge_leaf_a(), _hinge_leaf_b(), pin, clip])
    scr = [_shcs_quarter((6.35, y, 1.27), (0, 0, -1)) for y in (9.525, 85.725)]
    scr += [_shcs_quarter((28.0 - 0.06, y, -20.32), (-1, 0, 0)) for y in (9.775, 85.975)]
    return body, _comp(scr)


def quick_knob(tight=True):
    """One P107936 quick knob in its own frame: the door's outer face z = 0, the link's pivot screw at the origin (in a
    flange tap), the knob and its stud at (25.4, 0) over the door's corner hole. tight: the star screwed down onto the
    link (Ideal Vacuum's model shows it 6.52 up, the stud's tip at the frame's face). Returns (star, link and pivot
    screw, stud)."""
    lk_w, lk_t, _ = KNOB["link"]
    up = 0.0 if tight else 6.52
    link = (cq.Workplane("XY").slot2D(25.4 + lk_w, lk_w).extrude(lk_t).val().translate(V(12.7, 0, 0)))
    link = link.cut(_cyl(3.4, (25.4, 0, -1), (0, 0, 1), lk_t + 2))
    piv = _cyl(5.55, (0, 0, lk_t), (0, 0, 1), 1.06).fuse(_cyl(3.175, (0, 0, -6.99), (0, 0, 1), 6.99 + lk_t))
    z0 = lk_t + up
    star = _cyl(KNOB["star_d"] / 2, (25.4, 0, z0), (0, 0, 1), KNOB["star_t"])
    for k in range(5):
        a = math.radians(36 + 72 * k)
        star = star.cut(_cyl(5.2, (25.4 + 19.6 * math.cos(a), 19.6 * math.sin(a), z0 - 1), (0, 0, 1), KNOB["star_t"] + 2))
    star = star.cut(_cyl(12.6, (25.4, 0, z0 - 0.01), (0, 0, 1), KNOB["star_t"] - 5.0))    # moulded: a cup under the
    star = star.fuse(_cyl(6.0, (25.4, 0, z0), (0, 0, 1), KNOB["star_t"] - 4.9))          # top, round a threaded hub
    stud = _cyl(3.175, (25.4, 0, -14.22 + up), (0, 0, 1), 14.22 + z0 + 6.0)
    return star, _comp([link, piv]), stud


# ---------------------------------------------------------------------------------------------------------------------
# P108102 KF-25 bulkhead U-clamp and the parts in the port (local frame of the plate: port at (x, y), outer face t)
# ---------------------------------------------------------------------------------------------------------------------
def u_clamp(x, y, rot=0.0):
    t = PLATE["t"]
    U = UCLAMP
    ring = _cyl(U["od"] / 2, (0, 0, t), (0, 0, 1), U["t"]).cut(_cyl(U["id"] / 2, (0, 0, t - 1), (0, 0, 1), U["t"] + 2))
    ring = ring.cut(_box(-U["od"], U["od"], U["mouth"], U["od"], t - 1, t + U["t"] + 1))   # the mouth: a chord cut
    ring = ring.cut(cq.Solid.makeCone(U["id"] / 2 + 3.0, U["id"] / 2, 3.0, V(0, 0, t - 0.01), V(0, 0, 1)))  # the flange's taper
    heads = []
    for a in U["screws_deg"]:
        c = (U["bc"] / 2 * math.cos(math.radians(a)), U["bc"] / 2 * math.sin(math.radians(a)))
        heads.append(_cyl(U["screw"][0] / 2, (c[0], c[1], t + U["t"] + U["washer"][1]), (0, 0, 1), U["screw"][1]))
        heads.append(_cyl(U["washer"][0] / 2, (c[0], c[1], t + U["t"]), (0, 0, 1), U["washer"][1]))
    body, hd = ring, _comp(heads)
    tf = lambda s: s.rotate(V(0, 0, 0), V(0, 0, 1), rot).translate(V(x, y, 0))  # noqa: E731
    return tf(body), tf(hd)


def kf25_in_port(x, y, stub=30.0):
    """The KF-25 flange clamped in a bulkhead port: centering ring (P101243: Ø30 x 3.8 rim, Viton O-ring) and the
    connecting part's KF-25 flange (Ø40 x 5.1 with its tube), local frame."""
    t = PLATE["t"]
    ring = _cyl(15.0, (x, y, t), (0, 0, 1), 3.81).cut(_cyl(12.7, (x, y, t - 1), (0, 0, 1), 6))
    fl = _cyl(20.0, (x, y, t + 3.81), (0, 0, 1), 5.1).cut(_cyl(12.7, (x, y, t + 3.0), (0, 0, 1), 8))
    tube = _cyl(13.5, (x, y, t + 3.81 + 5.1), (0, 0, 1), stub).cut(_cyl(12.0, (x, y, t + 3.0), (0, 0, 1), stub + 8))
    return _comp([ring]), _comp([fl, tube])
