"""The enclosure-frame subsystem's real parts, placed for ft_model.build() (#350).

ft_model keeps its own layout (where the box, the cube, the frame and the gantry go); these functions turn that layout
into the vendor parts of ef_cube, ef_saginaw, ef_tslot and ef_safety. Each returns a list of
(name, shape, colour key, part id, group, opacity) for ft_model's add().
"""
from __future__ import annotations

import math

import cadquery as cq

import ef_cube as EFC

V = cq.Vector
H = EFC.FRAME["F"] / 2                                    # 152.4
PT = EFC.PLATE["t"]                                       # the plate's flange, 7.62
KF_STUB = 3.81 + 5.1 + 30.0                               # a KF-25 port's tube end off the plate's flange face

# the front door (the cube's -y face) hinges on its left (-x) edge (FIDELITY.md: a bottom hinge's leaf sits on the
# front rail); in the door plate's own frame (x = world x, y = world z) the hinges are centred at y = +-76.2, and the
# four quick knobs use the plate's own holes and taps: two at the far corners, two at the top and bottom edges' middle
DOOR = dict(hinges=(-76.2, 76.2),
            knobs=(((139.7, 139.7), (114.3, 139.7)), ((139.7, -139.7), (114.3, -139.7)),
                   ((12.7, 139.7), (38.1, 139.7)), ((-12.7, -139.7), (-38.1, -139.7))))


def place(shape, axis, sign, c):
    """A shape in a plate's local frame (flange on z = 0..7.62 outward) onto the cube's face, the cube's centre at c."""
    return EFC._face_place(shape, axis, sign).translate(V(*c))


def door_hinges(c):
    """Two P106868 hinges on the front door's left edge (world). Returns (leaves and pins, screws)."""
    body, scr = EFC.hinge_closed()
    out_b, out_s = [], []
    for yc_ in DOOR["hinges"]:
        for s, out in ((body, out_b), (scr, out_s)):
            # hinge frame -> door plate frame: turn 180 deg about z (its x runs out across the left edge, its y down),
            # then x - 133.35 (its screw line on the plate's 139.7), y + centre, z + the flange
            t = s.rotate(V(0, 0, 0), V(0, 0, 1), 180).translate(V(-133.35, yc_ + 47.625, PT))
            out.append(place(t, "y", -1, c))
    return out_b, out_s


def door_knobs(c, tight=True):
    """The four P107936 quick knobs on the front door (world). Returns (stars, links and pivots, studs)."""
    stars, links, studs = [], [], []
    for (kx, ky), (px, py) in DOOR["knobs"]:
        star, link, stud = EFC.quick_knob(tight=tight)
        ang = math.degrees(math.atan2(ky - py, kx - px))
        for s, out in ((star, stars), (link, links), (stud, studs)):
            t = s.rotate(V(0, 0, 0), V(0, 0, 1), ang).translate(V(px, py, PT))
            out.append(place(t, "y", -1, c))
    return stars, links, studs


def door_open(shapes, c, deg):
    """Swing door-mounted shapes (world) open by deg about the hinges' pin (outward: the free edge toward -y)."""
    px, py = c[0] - H - 6.35, c[1] - H - 6.35
    return [s.rotate(V(px, py, 0), V(px, py, 1), -deg) for s in shapes]


def kf25_port(axis, sign, c, u, v, stub=30.0):
    """A KF-25 bulkhead port at (u, v) in a plate's frame: the U-clamp P108102 with its screws, the centering ring and
    the mating flange with a stub of tube (world). Returns (clamp and screws, ring and flange)."""
    cl, hd = EFC.u_clamp(u, v)
    ring, fl = EFC.kf25_in_port(u, v, stub)
    return [place(cl, axis, sign, c), place(hd, axis, sign, c)], [place(ring, axis, sign, c), place(fl, axis, sign, c)]


def cube_parts(c, holes, kf, mills=None, tilted=None, place_axis=None, opacity=0.45, flat=()):
    """The FT-1V cube, world. c: the cube's centre; holes: {face: [(u, v, r), ...]} bores in each plate's frame;
    kf: {face: [(u, v), ...]} KF-25 bulkhead ports; mills: {face: [(x0, x1, y0, y1)]} grip and boss mill-offs;
    tilted: {face: [(p, u, r)]} bores along a line of sight (world), cut with place_axis(solid, p, u).
    flat: faces whose plate is ours, machined to P108171's outline without its grips (the top plate, MK-13: the
    window ring needs a flat face where P108171 has a grip and its finger pocket).
    Faces: 'top', 'bottom', 'front' (the door), 'back', 'left', 'right'."""
    faces = dict(top=("z", 1), bottom=("z", -1), front=("y", -1), back=("y", 1), left=("x", -1), right=("x", 1))
    names = dict(top="Cube top plate, ours: P108171's outline without its grips, bored for the window ring and the camera port (MK-13)",
                 bottom="Cube bottom plate P108171, bored for the rod gland (MK-14)",
                 front="Cube front plate P108171 = door (2 x hinge P106868, 4 x knob P107936), light port",
                 back="Cube back plate P108171 (KF-25 bulkhead ports)",
                 left="Cube left plate P108171 (pump and gauge ports), light port",
                 right="Cube right plate P108171 (argon in, exhaust, vent)")
    pid = dict(top="MK-13", bottom="MK-14", front="E2", back="E2", left="E2", right="E2")
    mills, tilted = mills or {}, tilted or {}
    out = [("Ideal Vacuum 12 in. Cube frame P107540", EFC.frame().translate(V(*c)), "cube", "E2", "enclosure",
            opacity)]
    oring = EFC.oring()
    rings, screws = [], []
    for f, (ax, sg) in faces.items():
        p = EFC.plate(bores=holes.get(f, ()), kf25=kf.get(f, ()), mill=mills.get(f, ()), ribs=f not in flat)
        sh = place(p, ax, sg, c)
        for (p_, u_, r_) in tilted.get(f, ()):
            sh = sh.cut(place_axis(cq.Solid.makeCylinder(r_, 120.0, V(0, 0, -60.0), V(0, 0, 1)), p_, u_))
        out.append((names[f], sh, "cube", pid[f], "enclosure", opacity))
        rings.append(place(oring, ax, sg, c))
        if f != "front":                                   # the door has no screws: the knobs hold it
            screws += [place(s, ax, sg, c) for s in EFC.plate_screws()]
    out.append(("Cube O-rings P108428 (6, Viton)", cq.Compound.makeCompound(rings), "rubber", "E2", "enclosure", 1.0))
    out.append(("Cube plate screws, 1/4-20 x 5/16 in. SHCS (5 x 16, hardware kit P108176)",
                cq.Compound.makeCompound(screws), "ss_dark", "E2", "enclosure", 1.0))
    hb, hs = door_hinges(c)
    out.append(("Door hinges P106868 (2), on the door's left edge", cq.Compound.makeCompound(hb), "ss_dark", "E2",
                "enclosure", 1.0))
    out.append(("Door hinge screws, 1/4-20 x 5/16 in. SHCS (8)", cq.Compound.makeCompound(hs), "ss_dark", "E2",
                "enclosure", 1.0))
    st, lk, sd = door_knobs(c)
    out.append(("Door quick knobs P107936 (4)", cq.Compound.makeCompound(st + lk), "black", "E2", "enclosure", 1.0))
    out.append(("Door quick-knob studs in the frame's inserts (4)", cq.Compound.makeCompound(sd), "ss_dark", "E2",
                "enclosure", 1.0))
    cls, fls = [], []
    for f, pts in kf.items():
        ax, sg = faces[f]
        for (u, v) in pts:
            a, b = kf25_port(ax, sg, c, u, v)
            cls += a
            fls += b
    if cls:
        out.append(("KF-25 bulkhead U-clamps P108102 with their #10 screws", cq.Compound.makeCompound(cls), "ss",
                    "E5", "enclosure", 1.0))
        out.append(("KF-25 ports: centering rings P101243 and mating flanges (pump, Pirani, argon, exhaust, 2 electrical)",
                    cq.Compound.makeCompound(fls), "ss", "E3", "enclosure", 1.0))
    return out


def _frame_to_world(shape, ex, ey, ez, o):
    """Map local x, y, z onto the world unit vectors ex, ey, ez (a rotation), then move to o."""
    from OCP.gp import gp_Trsf
    tr = gp_Trsf()
    tr.SetValues(ex[0], ey[0], ez[0], o[0], ex[1], ey[1], ez[1], o[1], ex[2], ey[2], ez[2], o[2])
    return shape.transformShape(cq.Matrix(tr))


def box_interlock(x, y_wall, z_door):
    """The box lid's Omron D4NS-2CF on the outside of the latch-side wall (y_wall, its outer face), the head's top
    22 mm under the door's outer face, and the D4DS-K1 key on our L-bracket screwed to the door's top (world).
    Switch frame -> world: local y (out of the mounting face) = world -y, z = z, x = -x."""
    import ef_safety as SF
    datum = z_door - 22.0 - SF.SW["top"]                     # the switch's datum; its head's top 22 under the door
    sw, key = SF.switch_and_key("top")
    top = SF.SW["top"]                                       # in the switch's frame (datum z = 0)
    drop = (z_door - datum + 3.0) - (top + SF.KEY["gap"])
    br = SF.key_bracket(drop, 8.0 + 7.1 + 25.0).translate(V(0, SF.SW["slot_top"][2], top + SF.KEY["gap"]))
    f = lambda s: _frame_to_world(s, (-1, 0, 0), (0, -1, 0), (0, 0, 1), (x, y_wall, datum))  # noqa: E731
    return [("Lid interlock: Omron D4NS-2CF safety switch (S5), top-entry key, on the box's latch-side wall", f(sw),
             "yellow", "S5", "safety"),
            ("Lid interlock key: Omron D4DS-K1 on its L-bracket on the door (S5)", f(key).fuse(f(br)), "ss_dark", "S5",
             "safety")]


def cube_interlock(c, z_off=72.0):
    """The cube door's D4NS-2CF on the right plate's outer face near the front, lying with its head toward the front
    (its top slot facing -y), z_off above the cube's centre (between the plate's grip and corner boss); the key on our
    L-bracket on the door's right edge, entering +y as the door shuts (world)."""
    import ef_safety as SF
    xp = c[0] + H + PT                                      # the right plate's outer flange face
    y_top = c[1] - H + 12.4                                 # head's top 12.4 in from the frame's front face
    sw, key = SF.switch_and_key("top")
    yd = c[1] - H - PT                                      # the door's outer face
    drop = (y_top - SF.KEY["gap"]) - (yd - 3.0)             # leg from the key's base back to the door's face
    br = SF.key_bracket(drop, 8.0 + (xp - (c[0] + 150.88)) + 30.0)
    br = br.translate(V(0, SF.SW["slot_top"][2], SF.SW["top"] + SF.KEY["gap"]))
    # switch frame -> world: local y (out of the mounting face) = +x, local z (up, to the head) = -y, local x = -z
    o = (xp, y_top + SF.SW["top"], c[2] + z_off)
    f = lambda s: _frame_to_world(s, (0, 0, -1), (1, 0, 0), (0, -1, 0), o)  # noqa: E731
    return [("Door interlock: Omron D4NS-2CF safety switch (S5), on the cube's right plate", f(sw), "yellow", "S5",
             "safety"),
            ("Door interlock key: Omron D4DS-K1 on its L-bracket on the door (S5)", f(key).fuse(f(br)), "ss_dark",
             "S5", "safety")]


def frame_brackets(xc, zb, h, ry, z_rail_top, ux, hp, y_f, z_beam, four=True):
    """80/20 30-4302 inside corner brackets, with their M6 button head screws and drop-in T-nuts, wherever two members
    meet with a face under each leg (world). The support posts stand at the rails' ends, flush with them, so they
    take brackets on their inner faces only: on the base rail, on the base cross member's top, and under the
    support rail. The back posts (45) stand 7.5 mm in from the support rail's end, too little for any leg outside,
    so each has one bracket, inside, between the box and the post. A leg on a 45 post takes a 13129 T-nut and an
    M6 x 16. Returns [(name, shape, colour, pid, group)]."""
    import ef_tslot as T
    jts = []                                                 # (corner, u, v, nut series under (leg u, leg v))
    for cx, s in ((xc - 275.0, 1), (xc + 275.0, -1)):        # s: inward along x
        for py, sy in ((ry[0], 1), (ry[1], -1)):             # sy: inward along y
            jts.append(((cx + s * h, py, zb + 2 * h), (s, 0, 0), (0, 0, 1), (30, 30)))          # on the base rail
            jts.append(((cx, py + sy * h, zb + 2 * h), (0, sy, 0), (0, 0, 1), (30, 30)))        # on the cross member
            jts.append(((cx + s * h, py, z_rail_top - 2 * h), (s, 0, 0), (0, 0, -1), (30, 30)))  # under the rail
        jts.append(((cx + s * h, ry[0] + h, zb + h), (s, 0, 0), (0, 1, 0), (30, 30)))   # base cross member's ends
        jts.append(((cx + s * h, ry[1] - h, zb + h), (s, 0, 0), (0, -1, 0), (30, 30)))
    if four:
        for x, s in ((ux[0], 1), (ux[1], -1)):               # the back posts (45) on the support rail: inside
            jts.append(((x + s * hp, ry[1], z_rail_top), (s, 0, 0), (0, 0, 1), (30, 45)))
        for yb in (ry[1], y_f):                              # the cross-beams into the posts, top and bottom
            for x, s in ((ux[0] + hp, 1), (ux[1] - hp, -1)):
                jts.append(((x, yb, z_beam + h), (s, 0, 0), (0, 0, 1), (30, 45)))
                jts.append(((x, yb, z_beam - h), (s, 0, 0), (0, 0, -1), (30, 45)))
    brs, scs, nts = [], [], []
    for o, u, v, ser in jts:
        b, sc, n = T.bracket(o, u, v, "30-4302", ser)
        brs.append(b)
        scs += sc
        nts += n
    n45 = sum(ser.count(45) for *_, ser in jts)
    n30 = 2 * len(jts) - n45
    return [(f"Frame corner brackets: 80/20 30-4302 x {len(jts)} (inside faces only: the posts stand at the rails' "
             f"ends)", cq.Compound.makeCompound(brs), "alu", "E4", "frame"),
            (f"Bracket screws, M6 button heads: x 12 ({n30}), x 16 into the 45 posts ({n45})",
             cq.Compound.makeCompound(scs), "ss_dark", "E4", "frame"),
            (f"Drop-in T-nuts, 80/20 13117 ({n30}) and 13129 in the 45 posts ({n45})", cq.Compound.makeCompound(nts),
             "ss_dark", "E4", "frame")]


FOOT_T = 9.525      # the front posts' feet, 3/8 in. 6061: under 9.75 so the M6 heads on the leg clear the base


def front_feet(ux, hp, y_f, ry0, h, zb, t=FOOT_T):
    """Our L feet for the front posts (3/8 in. 6061, cut and drilled): a plate under the post with an M12 flat head
    (countersunk flush underneath) up into the post's end tap (45-4545's bore, tapped M12), a leg up the front base
    rail's face with two M6 button heads into its slot (T-nuts), and two #10 wood screws into the bench (world)."""
    import ef_tslot as T
    feet, scr = [], []
    for x in ux:
        base = cq.Solid.makeBox(2 * hp + 20, (ry0 - h) - (y_f - hp - 10), t, V(x - hp - 10, y_f - hp - 10, zb))
        leg = cq.Solid.makeBox(2 * hp + 20, t, 2 * h - t, V(x - hp - 10, ry0 - h - t, zb + t))
        f = base.fuse(leg)
        f = f.cut(cq.Solid.makeCylinder(6.6, t + 2, V(x, y_f, zb - 1)))                  # M12 clearance
        f = f.cut(cq.Solid.makeCone(12.5, 6.5, 6.0, V(x, y_f, zb - 0.01), V(0, 0, 1)))  # 90 deg countersink (DIN 7991)
        for dx in (-hp + 2, hp - 2):
            f = f.cut(cq.Solid.makeCylinder(3.4, t + 2, V(x + dx, ry0 - h - t - 1, zb + h), V(0, 1, 0)))
            f = f.cut(cq.Solid.makeCylinder(2.6, t + 2, V(x + dx, y_f - hp - 2, zb - 1)))
        feet.append(f)
        scr.append(cq.Solid.makeCone(12.0, 6.0, 6.0, V(x, y_f, zb + 0.2), V(0, 0, 1)).fuse(
            cq.Solid.makeCylinder(6.0, 30.0, V(x, y_f, zb + 0.2))))                       # M12 x 30 flat head, flush
        for dx in (-hp + 2, hp - 2):
            sh = T.bhcs_m6().rotate(V(0, 0, 0), V(1, 0, 0), 90).translate(V(x + dx, ry0 - h - t, zb + h))
            scr.append(sh)
            scr.append(cq.Solid.makeCylinder(4.2, 2.6, V(x + dx, y_f - hp - 2, zb + t)).fuse(
                cq.Solid.makeCylinder(2.4, 25.0, V(x + dx, y_f - hp - 2, zb + t - 25.0))))   # #10 pan-head wood screw
    return [("Front-post feet: 3/8 in. 6061 L, M12 into the post's end tap, M6 into the rail's slot (2)",
             cq.Compound.makeCompound(feet), "alu_dark", "E4", "frame"),
            ("Front-post foot screws: M12 flat heads, M6 button heads, #10 wood screws", cq.Compound.makeCompound(scr),
             "ss_dark", "E4", "frame")]


def box_mounting(xc, yc, z_floor_in, z_under):
    """The box held down on the support rails through the back's four Ø11.1 mounting holes (Saginaw's STEP: 10.50 x
    14.50 in., over the rails at y +-133.35): an M6 x 12 button head on an Ø18 x 1.5 sealing washer inside, its shank
    through the back into a 13117 T-nut in the rail's top slot (world)."""
    import ef_saginaw as SG
    import ef_tslot as T
    hy, hx = SG.S["holes"][0] / 2, SG.S["holes"][1] / 2          # the STEP's x is across 12 in.: model y
    out = []
    for a in (-1, 1):
        for b in (-1, 1):
            x, y = xc + a * hx, yc + b * hy
            out.append(cq.Solid.makeCylinder(9.0, 1.5, V(x, y, z_floor_in)).cut(
                cq.Solid.makeCylinder(3.2, 2.0, V(x, y, z_floor_in - 0.25))))
            out.append(T.bhcs_m6(12.0).translate(V(x, y, z_floor_in + 1.5)))   # M6 x 12: clear of the core
            out.append(T.tnut_13117().translate(V(x, y, z_under - 2.25)))
    return [("Box mounting screws: 4 x M6 x 12 button heads on sealing washers, through the back's holes into the "
             "support rails' T-nuts", cq.Compound.makeCompound(out), "ss_dark", "E4", "frame")]


FAN = dict(a=120.0, t=25.0, holes=105.0, hole_d=4.3, bore=116.0, hub=38.0, blades=7)
FAN_NAME = "Noctua NF-F12 industrialPPC-24V-2000 SP IP67 PWM"


def fan_120(c, axis, up):
    """The enclosure fan (E7): Noctua NF-F12 industrialPPC-24V-2000 SP IP67 PWM, the Q100 model's successor on the
    same NF-F12 frame. 120 x 120 x 25 mm, mounting holes 105 x 105 mm (Noctua's spec pages, read 2026-12-10); the
    bore, hub, seven blades and the outlet's struts are as a 120 mm fan has them, not dimensioned by Noctua (grade B
    for the outline and holes). c: the fan's centre; axis: the way it blows; up: a direction in its face (world)."""
    import ef_tslot as T
    a, t = FAN["a"], FAN["t"]
    fr = cq.Workplane("XY").box(a, a, t).edges("|Z").fillet(4.0).val()
    fr = fr.cut(cq.Solid.makeCylinder(FAN["bore"] / 2, t + 2, V(0, 0, -t / 2 - 1)))
    for sx in (-1, 1):
        for sy in (-1, 1):
            fr = fr.cut(cq.Solid.makeCylinder(FAN["hole_d"] / 2, t + 2,
                                              V(sx * FAN["holes"] / 2, sy * FAN["holes"] / 2, -t / 2 - 1)))
    r_h = FAN["hub"] / 2
    s = fr.fuse(cq.Solid.makeCylinder(r_h, t - 1.0, V(0, 0, -t / 2 + 0.5)))
    for k in range(4):                                   # the motor's struts, on the outlet side
        st = cq.Workplane("XY").box(FAN["bore"] / 2 - r_h + 1.0, 3.0, 5.0, centered=(False, True, False)).val()
        s = s.fuse(st.translate(V(r_h - 0.5, 0, t / 2 - 5.0)).rotate(V(0, 0, 0), V(0, 0, 1), 45 + 90 * k))
    for k in range(FAN["blades"]):                       # blades, pitched 35 deg, inside the bore
        bl = cq.Workplane("XY").box(FAN["bore"] / 2 - 2.0 - r_h + 1.0, 2.0, 22.0, centered=(False, True, True)).val()
        bl = bl.rotate(V(0, 0, 0), V(1, 0, 0), 55).translate(V(r_h - 0.5, 0, -2.5))   # clear of the struts
        s = s.fuse(bl.rotate(V(0, 0, 0), V(0, 0, 1), 360.0 / FAN["blades"] * k))
    return T._onto(s, c, axis, up)


FAN_STRIP = dict(t=3.0, w=30.0, z=(-62.0, 105.0), m6=(75.0, 97.0), m4=30.0)   # z: from the fan's centre


def fan_on_post(x_face, y_slot, z_c):
    """FT-1's fan (E7) on the back left post's inner (+x) face (#350). The fan's two back corner holes sit on the
    post's slot line, so one 3 mm 6061 strip (ours, 30 wide, 167 tall) on the face carries it: two M6 x 16 button
    heads into 13129 T-nuts above the fan hold the strip, and two M4 x 30 pan heads through the fan's corner holes
    thread into the strip, their tips in the slot's mouth. The strip clears the post's base bracket by 2.6 mm.
    Returns (the fan's centre, [(name, shape, colour, pid, sub)])."""
    import ef_tslot as T
    t, w, h = FAN_STRIP["t"], FAN_STRIP["w"], FAN["holes"] / 2
    x1 = x_face + t                                      # the strip's outer face: the fan's intake face on it
    z0, z1 = z_c + FAN_STRIP["z"][0], z_c + FAN_STRIP["z"][1]
    m6z = [z_c + d for d in FAN_STRIP["m6"]]
    m4z = [z_c - h, z_c + h]
    st = cq.Workplane("XY").box(t, w, z1 - z0, centered=False).translate((x_face, y_slot - w / 2, z0)).val()
    for z_, r_ in [(z_, 3.4) for z_ in m6z] + [(z_, 2.0) for z_ in m4z]:   # M6 clearance; M4 tapped (drawn at Ø4)
        st = st.cut(cq.Solid.makeCylinder(r_, t + 2, V(x_face - 1, y_slot, z_), V(1, 0, 0)))
    scr, nut = [], []
    for z_ in m6z:
        scr.append(T._onto(T.bhcs_m6(16.0), (x1, y_slot, z_), (1, 0, 0), (0, 0, 1)))
        nut.append(T._onto(T.tnut_13129(), (x_face - 6.0, y_slot, z_), (1, 0, 0), (0, 0, 1)))
    m4 = cq.Solid.makeCylinder(3.5, 2.5, V(0, 0, 0)).fuse(cq.Solid.makeCylinder(2.0, FAN_STRIP["m4"], V(0, 0, -FAN_STRIP["m4"])))
    for z_ in m4z:
        scr.append(T._onto(m4, (x1 + FAN["t"], y_slot, z_), (1, 0, 0), (0, 0, 1)))
    c = (x1 + FAN["t"] / 2, y_slot - h, z_c)
    cmp = cq.Compound.makeCompound
    return c, [(f"Fan strip on the back left post: 3 mm 6061, {w:g} x {z1 - z0:g} (E7, ours)", st, "alu", "E7", "enclosure"),
               ("Fan strip screws: M6 x 16 button heads into 13129 T-nuts (2), M4 x 30 pan heads through the fan (2)",
                cmp(scr), "ss_dark", "E7", "enclosure"),
               ("Fan strip T-nuts: 13129 in the post's slot (2)", cmp(nut), "ss_dark", "E7", "enclosure")]
