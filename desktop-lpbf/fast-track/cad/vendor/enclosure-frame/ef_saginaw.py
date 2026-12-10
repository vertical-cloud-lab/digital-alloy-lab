"""Saginaw SCE-16EL1208SSLP (the S2 / FT-0 / FT-1 box) drawn as it is, from Saginaw's own STEP file (#350).

Saginaw's CAD package for this part number (STEP, IGES, Parasolid and the sales drawing) downloads without a login
from its part page; fetch_vendor.py fetches it with its sha256. Every number below was measured on that STEP on
2026-12-10. The file is not committed and no geometry is copied from it: these are our CadQuery shapes.

The STEP's frame: the box's centre at the origin, x across the 12 in. width (the hinges on the -x wall), y along the
16 in. length, z out through the door (the back's outer face at z = -101.6, the flange's outer face at +101.6). We
draw in that frame and hand ft_model the model's frame (ft_vendor.saginaw_16el1208sslp's): the inside floor on z = 0,
the 16 in. side along x, the hinges on the +y edge, the latch on the -y side. to_model() makes that turn.

What the STEP shows that the old builder had wrong:
  - the opening is a 9.50 x 13.50 in. formed collar (the "trough collar") standing 18.0 mm off the flange (20.6 to its
    rolled edge), and the poured gasket is a 15.5 x 7.1 mm bead on the door that lands on the collar's top;
  - so the door's inner face is 226.5 mm off the inside floor, not 210.8 (the catalogue's "usable depth" 8.30 in. is
    not the door's height), and its outer face 228.4: the door stands 27.1 mm proud of the flange;
  - the door is a formed pan with 21.0 mm returns, offset 2.35 mm toward the hinges;
  - the latch (SCE-DLSBB, a slotted quarter-turn) is 57.2 mm in from the door's latch edge, its cam hooking under the
    flange; the two concealed hinges sit in the trough between the collar and the hinge wall at +-120.65 mm, their
    knuckles 1.5 mm proud of the door;
  - the collar studs (3/8-16) stand on 17.2 mm collars 12.7 mm tall; ground studs on the door and the hinge wall; a
    2 x 3 in. label on the door's inside.
"""
from __future__ import annotations

import cadquery as cq

V = cq.Vector
IN = 25.4

S = dict(
    W=304.8, L=406.4, D=203.2, t=1.905,          # outside 12 x 16 x 8 in., 14 ga 304
    r_out=3.683, r_in=1.778,                     # the bends at the back and at the flange
    open=(241.3, 342.9),                         # the collar's inside: 9.50 x 13.50 in.
    collar=(111.72, 119.71, 2.04, 122.24),       # vertical to z 111.72, leaning out 2.04 to 119.71, rolled edge to 122.24
    holes=(266.7, 368.3), hole_d=11.11,          # back mounting holes, 10.50 x 14.50 in., 0.4375 in.
    door=(-149.99, 145.29, 393.7), door_z=(107.77, 128.73), door_r=(3.429, 1.524),   # the pan, its returns 20.96 deep
    gasket=(244.6, 347.68, 15.5, 119.71, 126.82, 5.588),   # centre line x by y, width, z from, z to, bottom radius
    latch=(88.14, 0.0), latch_cut=(20.12, 5.0),  # SCE-DLSBB centre; the door's 0.792 in. square cutout, R0.197
    hinge_y=120.65,                              # SCE-3918SS concealed hinges, +-4.75 in.
    studs=(184.15, 285.75), stud=(8.39, 9.9, 15.87, 2.8, 9.525, 15.87),   # 3/8-16 collar stud: neck d, h; collar d, h; thread
    gstud_door=(-97.28, -144.15), gstud_wall=(-95.25, 67.95), gstud=(6.3, 12.7),   # 1/4 in. ground studs
    label=(-84.58, -8.38, -153.67, -102.87),     # 2 x 3 in. on the door's inner face
)
Z_FLOOR = -101.6 + S["t"]                         # the back's inner face: the model's z = 0


def _box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def _cyl(r, p0, d, h):
    return cq.Solid.makeCylinder(r, h, V(*p0), V(*d))


def _fuse(shapes):
    s = shapes[0]
    for o in shapes[1:]:
        s = s.fuse(o)
    return s


def _frame_ring(wi, li, wo, lo, z0, z1):
    return _box(-wo / 2, wo / 2, -lo / 2, lo / 2, z0, z1).cut(_box(-wi / 2, wi / 2, -li / 2, li / 2, z0 - 1, z1 + 1))


def body():
    """The welded body: walls, back, flange and the trough collar, the back's four mounting holes."""
    W, L, D, t = S["W"], S["L"], S["D"], S["t"]
    h = D / 2
    outer = (cq.Workplane("XY").box(W, L, D).edges("not |Z").fillet(S["r_out"]).val())
    inner = (cq.Workplane("XY").box(W - 2 * t, L - 2 * t, D - 2 * t).edges("not |Z").fillet(S["r_in"]).val())
    b = outer.cut(inner)
    ow, ol = S["open"]
    b = b.cut(_box(-ow / 2 - t, ow / 2 + t, -ol / 2 - t, ol / 2 + t, h - t - 1, h + 1))          # the flange's hole
    zv, zl, lean, zr = S["collar"]
    col = _frame_ring(ow, ol, ow + 2 * t, ol + 2 * t, h - t, zv)                                # vertical collar
    lw = cq.Workplane("XY").workplane(offset=zv)
    lean_o = (lw.rect(ow + 2 * t, ol + 2 * t).workplane(offset=zl - zv).rect(ow + 2 * t + 2 * lean, ol + 2 * t + 2 * lean)
              .loft(ruled=True).val())
    lean_i = (cq.Workplane("XY").workplane(offset=zv - 0.01).rect(ow, ol).workplane(offset=zl - zv + 0.02)
              .rect(ow + 2 * lean, ol + 2 * lean).loft(ruled=True).val())
    col = col.fuse(lean_o.cut(lean_i))
    col = col.fuse(_frame_ring(ow + 2 * lean + 1.3, ol + 2 * lean + 1.3, ow + 2 * t + 2 * lean + 0.6,
                               ol + 2 * t + 2 * lean + 0.6, zl, zr))                           # the rolled edge
    b = b.fuse(col)
    hx, hy = S["holes"]
    b = b.cut(cq.Compound.makeCompound([_cyl(S["hole_d"] / 2, (sx * hx / 2, sy * hy / 2, -h - 1), (0, 0, 1), t + 2)
                                        for sx in (-1, 1) for sy in (-1, 1)]))
    return b


def door(latches=()):
    """The formed door pan with its latch cutout (and ours for latches moved along the edge: their y), closed."""
    x0, x1, L = S["door"]
    z0, z1 = S["door_z"]
    t = S["t"]
    ro, ri = S["door_r"]
    out = _box(x0, x1, -L / 2, L / 2, z0, z1)
    out = cq.Workplane("XY").add(out).faces(">Z").edges().fillet(ro).val()
    inn = cq.Workplane("XY").add(_box(x0 + t, x1 - t, -L / 2 + t, L / 2 - t, z0 - 1, z1 - t)).faces(">Z").edges() \
        .fillet(ri).val()
    d = out.cut(inn)
    a, r = S["latch_cut"]
    for ly in (S["latch"][1],) + tuple(latches):
        cut = cq.Workplane("XY", origin=(S["latch"][0], ly, z1 - t - 1)).rect(a, a).extrude(t + 2) \
            .edges("|Z").fillet(r).val()
        d = d.cut(cut)
    return d


def gasket():
    """The poured-in-place bead on the door's inside, landing on the collar's top."""
    gx, gy, w, z0, z1, r = S["gasket"]
    ring = _frame_ring(gx - w, gy - w, gx + w, gy + w, z0, z1)
    try:
        ring = cq.Workplane("XY").add(ring).faces("<Z").edges().fillet(r - 0.05).val()
    except Exception:
        pass
    return ring


def latch(ly=None):
    """SCE-DLSBB slotted quarter-turn latch, closed: bezel on the door, insert, nut, spring and the cam under the
    flange. Each piece is drawn as its measured outline (bezel and insert round, the cam a hooked bar). ly: moved along
    the latch edge (Saginaw's place: 0)."""
    lx, ly = S["latch"][0], S["latch"][1] if ly is None else ly
    bez = _cyl(14.0, (lx, ly, 128.73), (0, 0, 1), 4.0)
    bez = bez.cut(_box(lx - 1.0, lx + 1.0, ly - 7.0, ly + 7.0, 130.73, 133.0))         # the screwdriver slot
    ins = _box(lx - 8.0, lx + 8.0, ly - 8.0, ly + 8.0, 107.03, 128.73)
    nut = _cyl(15.6, (lx, ly, 121.05), (0, 0, 1), 5.0)
    spr = _cyl(6.75, (lx, ly, 99.08), (0, 0, 1), 15.5)
    cam = _fuse([_box(79.62, 103.0, ly - 10.2, ly + 10.2, 104.8, 111.15),
                 _box(101.0, 133.11, ly - 10.2, ly + 10.2, 94.8, 98.8),
                 _box(101.0, 108.0, ly - 10.2, ly + 10.2, 94.8, 106.0)])
    return _fuse([bez, ins, nut, spr]), cam


def hinge(sy):
    """One SCE-3918SS concealed hinge (sy = +-1 along the length), in the trough between the collar and the hinge
    wall. Simplified: each of its pieces drawn as its measured box, the pin as the L-rod it is."""
    yc = sy * S["hinge_y"]
    def yy(a, b):
        return (yc + sy * (a - 120.65), yc + sy * (b - 120.65)) if sy > 0 else (yc - (b - 120.65), yc - (a - 120.65))
    pcs = []
    y0, y1 = yy(88.15, 153.15)
    pcs.append(_box(-147.5, -123.5, y0, y1, 101.6, 104.6))                                  # housing on the flange
    pcs.append(_box(-132.0, -128.0, y0 + 10, y1 - 10, 104.6, 118.0))
    y0, y1 = yy(103.38, 137.92)
    pcs.append(_box(-148.08, -131.95, y0, y1, 122.0, 126.82))                               # leaf under the door
    y0, y1 = yy(107.95, 133.35)
    kn = cq.Workplane("XY").add(_box(-151.51, -134.14, y0, y1, 109.45, 130.25)).edges("|Y").fillet(5.0).val()
    pcs.append(kn)                                                                          # the knuckle
    y0, y1 = yy(99.06, 142.24)
    pcs.append(_box(-138.35, -125.65, y0, y1, 96.24, 100.2))                                 # bracket under the flange
    py0, py1 = yy(74.98, 164.83)
    pin = _cyl(2.49, (-143.0, py0, 117.6), (0, 1, 0), py1 - py0)
    pend = py1 if sy > 0 else py0
    pin = pin.fuse(_cyl(2.49, (-145.49 + 2.49, pend, 117.6), (1, 0, 0), 14.84 - 2.49))         # the L-pin's handle
    scr = [_cyl(4.06, (-132.0, yc + sy * d, 91.99), (0, 0, 1), 13.54) for d in (-12.5, 12.5)]
    return _fuse(pcs), pin, _fuse(scr)


def studs(keep=(0, 1, 2, 3)):
    """3/8-16 collar studs welded to the back's inside: a 8.4 mm neck, a 15.87 mm (5/8 in.) collar whose top is 12.7 mm
    (0.50 in.) off the back (the subpanel's seat), chamfered 0.9 mm underneath, and 15.87 mm of thread above it. The
    collar's diameter and chamfer are from slicing Saginaw's STEP (#350: the first drawing had a 13.1 mm collar)."""
    sx, sy = S["studs"]
    nd, nh, cd, ch, td, th = S["stud"]
    out = []
    for k, (a, b) in enumerate(((-1, -1), (-1, 1), (1, -1), (1, 1))):
        if k not in keep:
            continue
        x, y = a * sx / 2, b * sy / 2
        cone = cq.Solid.makeCone(cd / 2 - 0.9, cd / 2, 0.9, V(x, y, Z_FLOOR + nh), V(0, 0, 1))
        out.append(_fuse([_cyl(nd / 2, (x, y, Z_FLOOR), (0, 0, 1), nh + 0.01), cone,
                          _cyl(cd / 2, (x, y, Z_FLOOR + nh + 0.9 - 0.01), (0, 0, 1), ch - 0.9 + 0.01),
                          _cyl(td / 2, (x, y, Z_FLOOR + nh + ch - 0.01), (0, 0, 1), th + 0.01)]))
    return out


def ground_studs():
    d, h = S["gstud"]
    gx, gy = S["gstud_door"]
    s1 = _cyl(d / 2, (gx, gy, S["door_z"][1] - S["t"] - h), (0, 0, 1), h)
    wy, wz = S["gstud_wall"]
    s2 = _cyl(d / 2, (-S["W"] / 2 + S["t"], wy, wz), (1, 0, 0), h)
    return s1, s2


def label():
    x0, x1, y0, y1 = S["label"]
    z = S["door_z"][1] - S["t"]
    return _box(x0, x1, y0, y1, z - 0.51, z)


def to_model(shape):
    """STEP frame -> ft_model's box frame (inside floor z = 0, 16 in. along x, hinges on +y)."""
    return shape.rotate(V(0, 0, 0), V(0, 0, 1), -90).translate(V(0, 0, -Z_FLOOR))


def saginaw_16el1208sslp(latches=None, keep_studs=(0, 1, 2, 3)):
    """Drop-in for ft_vendor.saginaw_16el1208sslp(): the same keys, the real geometry, plus the parts the old builder
    did not draw. Lengths in the model's frame. latches: the latches' places along the latch edge (STEP y; None:
    Saginaw's one in the middle); keep_studs: which of the four panel studs stay (STEP order (-x,-y), (-x,+y), (+x,-y),
    (+x,+y))."""
    ls = [latch(ly) for ly in (latches or (S["latch"][1],))]
    lb, cam = _fuse([x[0] for x in ls]), _fuse([x[1] for x in ls])
    hs = [hinge(sy) for sy in (-1, 1)]
    g1, g2 = ground_studs()
    t = S["t"]
    d = dict(body=body(), gasket=gasket(), door=door(latches or ()), latch=lb.fuse(cam), latch_body=lb, latch_cam=cam,
             hinges=_fuse([h[0] for h in hs]), hinge_pins=_fuse([h[1] for h in hs]),
             hinge_screws=_fuse([h[2] for h in hs]), studs=_fuse(studs(keep_studs)), ground_studs=g1.fuse(g2),
             ground_stud_door=g1, ground_stud_wall=g2, label=label())
    d = {k: to_model(v) for k, v in d.items()}
    zf = -Z_FLOOR
    ow, ol = S["open"]
    d.update(rim=101.6 + zf, lid_in=S["door_z"][1] - t + zf, lid_out=S["door_z"][1] + zf,
             collar_top=S["collar"][3] + zf, inside=(S["L"] - 2 * t, S["W"] - 2 * t), opening=(ol, ow),
             door_off=(0.0, -(S["door"][0] + S["door"][1]) / 2), latch_xy=(S["latch"][1], -S["latch"][0]),
             hinge_axis=(S["W"] / 2 - 9.4, 117.6 + zf), door_bottom=S["door_z"][0] + zf)   # the L-pin: (y, z), along x
    return d


LID_IN = S["door_z"][1] - S["t"] - Z_FLOOR        # 226.52: the door's inner face over the inside floor
HINGE_PIN = (S["W"] / 2 - 9.4, 117.6 - Z_FLOOR)   # (y, z) of the L-pins' axis in the model's frame (along x)
# Ours (#350): Saginaw's one latch sits 88 mm off the box's centre line, which on our layout is 44 mm from the window's
# centre, under the window stack and inside the door's window bore; two of the same latch at the door's front corners,
# +-120 mm along the edge (STEP y), clear it. The two back panel studs sit under the X-LSM150B's ends: cut off flush.
# #363's merge: the -x latch moves 40 mm further out, to -160: at -120 its bezel stood under #352's layer-camera post
# foot (MK-20a, Ø30 on the door at about x -150 to -160, y -66), 360 mm3 in FT-1
LATCHES = (-160.0, 120.0)
KEEP_STUDS = (2, 3)                                # the front pair in the model's frame (STEP x > 0: the latch side)
