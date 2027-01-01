#!/usr/bin/env python3
"""The knob set's made parts as shop drawings (decision 4): one letter page each, views projected from knob.py's
solids (hidden-line removal), the numbers that matter dimensioned, the rest in a hole table and notes.

    /tmp/venv/bin/python -P drawings.py      -> drawings/MK-10e.pdf, MK-10f.pdf, MK-10g.pdf, MK-10h.pdf, MK-10k.pdf (+ .png)

Part frames are knob.py's PART_FRAMES (the same as the STEPs in step/).
"""
from __future__ import annotations

import datetime
import math
import pathlib
import sys

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import knob as K  # noqa: E402

C10 = K.C10
plt = C10.plt
from matplotlib.patches import PathPatch, Rectangle  # noqa: E402

OUT = HERE / "drawings"
PAGE = C10.PAGE
RED = C10.RED
IN = 25.4
TODAY = datetime.date.today().isoformat()


def part(name):
    fn, t = K.PART_FRAMES[name]
    return fn().translate(K.V(*t))


class View:
    """a projected view placed on the page: part 2D (u, v) -> page (ox + sc u, oy + sc v)"""

    def __init__(self, S, shape, normal, xdir, ox, oy, sc, label=None, hidden=True, lab_dy=5.0):
        self.S, self.sc, self.ox, self.oy = S, sc, ox, oy
        vis, hid = C10.project(shape, normal, xdir)
        S.lines(vis, ox, oy, sc=sc, color="k", lw=0.45)
        if hidden:
            S.lines(hid, ox, oy, sc=sc, color="0.35", lw=0.25, ls=(0, (2.2, 1.2)))
        import numpy as np
        allp = np.vstack(vis) if vis else np.zeros((1, 2))
        self.u0, self.v0 = allp.min(0)
        self.u1, self.v1 = allp.max(0)
        if label:
            S.text(self.p(0.5 * (self.u0 + self.u1), self.v1)[0], self.p(0, self.v1)[1] + lab_dy, label,
                   fontsize=6.3, fontweight="bold", bbox=None)

    def p(self, u, v):
        return self.ox + self.sc * u, self.oy + self.sc * v

    def x(self, u):
        return self.ox + self.sc * u

    def y(self, v):
        return self.oy + self.sc * v


def sheet(title_id, material, process, mass_g, state, notes, notes_xy=(150.0, 203.0), fs=5.3):
    S = C10.Sheet()
    plt.rcParams["hatch.linewidth"] = 0.25
    S.ax.add_patch(Rectangle((6, 6), PAGE[0] - 12, PAGE[1] - 12, fill=False, lw=0.7))
    S.line(6, 25, PAGE[0] - 6, 25, lw=0.7)
    cells = [(8, title_id, dict(fontsize=13, fontweight="bold")),
             (36, material + "\nMass %.0f g" % mass_g, {}),
             (103, process, {}),
             (160, "State: %s\nSTEP: step/%s.step; this drawing governs\nDrawn %s by script (shop/mk-10e/drawings.py); "
                   "Michael Keyes (117 EB)\nlooks it over before cutting" % (state, title_id.replace(" (+x)", "_plus_x"),
                                                                            TODAY), {})]
    for x, s, kw in cells:
        kw.setdefault("fontsize", 6.0)
        S.text(x, 15.5, s, ha="left", va="center", linespacing=1.3, bbox=None, **kw)
    for x in (33, 100, 157):
        S.line(x, 6, x, 25, lw=0.5)
    S.text(notes_xy[0], notes_xy[1], "\n".join(notes), ha="left", va="top", fontsize=fs, linespacing=1.36, bbox=None)
    return S


def save(S, name, title):
    OUT.mkdir(exist_ok=True)
    S.fig.savefig(OUT / ("%s.pdf" % name), metadata={"Title": title, "Creator": "shop/mk-10e/drawings.py",
                                                     "CreationDate": None})
    S.fig.savefig(OUT / ("%s.png" % name), dpi=110)
    plt.close(S.fig)


def mass(s):
    return s.Volume() * 2.70e-3


# ---------------------------------------------------------------------------------------------------------------
def draw_bracket():
    b = part("MK-10e_plus_x")
    sc = 1.0
    th = math.radians(K.TH_C)
    c, s = math.cos(th), math.sin(th)
    bx, by = K.NB["x"] - K.TX, K.NB["y"] - K.TY                     # the knob's bore in the part frame (52, 92)
    pin_x = bx + K.PIN_OFF
    z_pt, z_ct = K.Z_PT - K.Z_PB, K.Z_CT - K.Z_PB
    z_rail = K.Z_ST - K.ANG_T - K.Z_PB
    hz = {lab: [K.T0 + z - K.Z_PB for z in K.HOLE_Z[lab]] for lab in ("+x", "-x")}
    top = {lab: K.PAD_TOP[lab] - K.Z_PB for lab in ("+x", "-x")}
    notes = [
        "NOTES",
        "1. Two parts: this one, the +x bracket, and its mirror image, the -x bracket, which differs",
        "    only where marked -x. Mark each +X or -X on the plate's top. Stock: 6061-T6511 bar",
        "    2 x 4 in., a 4.0 in. (101.6) length each (the Jan 4 list's new line; see README).",
        "2. Pad: seat R%.1f about the part's origin (the tube's axis; the tube is R50.8), the pad" % K.PAD_R,
        "    %.0f wide on its axis at %.0f deg from +x; back face %.1f from the origin (13.7 on the axis)." % (
            2 * K.PAD_V, K.TH_C, K.PAD_U),
        "3. Pad holes: 2 x Ø4.2 through the pad along its axis, +x at z %.0f and %.0f; -x at z %.0f and %.0f" % (
            hz["+x"][0], hz["+x"][1], hz["-x"][0], hz["-x"][1]),
        "    (MK-10a's holes: 20 apart on +x, 16 on -x). M4 x 16 button heads into MK-10a.",
        "4. Knob bore: Ø%.1f +0.1/0 through at (%.0f, %.0f), square to the bottom within 0.1." % (K.BORE_D, bx, by),
        "    Collar Ø%.0f, its top (the knob's seat) %.2f ±0.05 over the bottom." % (K.COLLAR_D, z_ct),
        "5. Pin hole: Ø2.5 drilled (H12, the ISO 13337 spring pin's hole; it is pressed in) from the",
        "    bottom, %.2f deep, at (%.2f, %.0f). The pin goes in from below after the knob." % (
            K.PIN_TOP - K.Z_PB, pin_x, by),
        "6. Rail: 2 x M4 x 0.7, 12 deep (tap drill 3.3 x 14), at (%.1f, %.0f) and (%.1f, %.0f)," % (
            K.SCREWS_X[0], K.SLOT_Y - K.TY, K.SCREWS_X[1], K.SLOT_Y - K.TY),
        "    for the slide's shoulder screws (McMaster 90265A210). Rail top %.2f ±0.05." % z_rail,
        "7. Pad top: +x %.1f, -x %.1f. Plate %.1f thick. Inside corners of the plate R%.1f." % (
            top["+x"], top["-x"], z_pt, K.CORNER_R),
        "8. ISO 2768-m. Break edges 0.2 to 0.5. Bare 6061.",
        "9. Setups (README, cam.py): A top side in the vise (the bar's bottom 6 in the jaws);",
        "    B flipped, soft jaws on the plate's x faces: face to 0, the pin hole; C the pad",
        "    holes, the bottom face on an angle plate, drilled from the seat side.",
    ]
    S = sheet("MK-10e", "Material: 6061-T6511 bar, 2 x 4 in. Stock:\n101.6 long each. +x shown; -x its mirror",
              "Three setups: A top (vise), B bottom\n(soft jaws), C pad holes (angle plate)\nScale 1:1, mm, third angle. "
              "ISO 2768-m", mass(b), "for review (Jan 1)", notes, notes_xy=(150.0, 203.0), fs=5.15)
    # front (from -y): x right, z up; top: x right, y up; right (from +x): y right... use from -x? keep 3rd angle:
    fv = View(S, b, (0, -1, 0), (1, 0, 0), 10.0, 36.0, sc, "FRONT (from -y)")
    tv = View(S, b, (0, 0, 1), (1, 0, 0), 10.0, 95.0 - 36.84 * sc + 5.0, sc, "TOP", lab_dy=14.0)
    # along the pad's axis, looking at its back face: u along the pad's width, v = z
    av = View(S, b, (c, s, 0), (-s, c, 0), 188.0, 36.0, sc, "ON THE PAD (along its axis)", lab_dy=12.0)
    # dimensions: top view
    S.hdim(tv.x(14.0), tv.x(104.0), tv.y(126.0) + 7.0, "90.0", tv.y(116.0), tv.y(126.0))
    S.vdim(tv.y(bx * 0 + by), tv.y(126.0), tv.x(104.0) + 8.0, "%.0f" % (126.0 - by), tv.y(by), tv.y(126.0), dx=1.7)
    S.cline(tv.x(bx - 11), tv.y(by), tv.x(bx + 11), tv.y(by))
    S.cline(tv.x(bx), tv.y(by - 11), tv.x(bx), tv.y(by + 11))
    S.leader(tv.p(bx + 2.0, by + 1.5), (tv.x(bx) + 12.0, tv.y(by) + 24.0), "bore Ø5.0 thru, note 4\nat (52, 92)")
    S.leader(tv.p(pin_x, by - 1.0), (tv.x(bx) + 14.0, tv.y(by) - 14.0), "pin hole Ø2.5 from below,\nnote 5")
    for x in K.SCREWS_X:
        S.cline(tv.x(x - 4), tv.y(K.SLOT_Y - K.TY), tv.x(x + 4), tv.y(K.SLOT_Y - K.TY))
    S.leader(tv.p(K.SCREWS_X[1], K.SLOT_Y - K.TY), (tv.x(104.0) + 3.0, tv.y(K.SLOT_Y - K.TY) - 10.0), "2 x M4, note 6")
    r_mid = 57.0
    S.leader(tv.p(r_mid * c - 4.0, r_mid * s + 6.0), (tv.x(0) + 2.0, tv.y(70.0)), "pad, notes 2, 3", ha="left")
    S.cline(tv.x(44 * c), tv.y(44 * s), tv.x(72 * c), tv.y(72 * s))
    S.text(tv.x(72 * c) + 1.0, tv.y(72 * s) + 2.5, "the pad's axis, %.0f° from +x\nthrough the origin (note 2)" % K.TH_C,
           ha="left", fontsize=4.8, bbox=None)
    # front view
    S.vdim(fv.y(0), fv.y(top["+x"]), fv.x(14.0) - 6.0, "%.1f (-x %.1f)" % (top["+x"], top["-x"]), fv.x(14.0), dx=-1.7)
    S.vdim(fv.y(0), fv.y(z_ct), fv.x(bx) - 0.1, "", fv.x(bx))
    S.text(fv.x(bx) - 2.2, fv.y(z_ct / 2), "%.2f" % z_ct, rotation=90, fontsize=5.4)
    S.vdim(fv.y(0), fv.y(z_rail), fv.x(104.0) + 6.0, "%.2f" % z_rail, fv.x(104.0), dx=1.9)
    S.vdim(fv.y(0), fv.y(z_pt), fv.x(104.0) + 14.0, "%.0f" % z_pt, fv.x(104.0), dx=1.9)
    # on the pad: the two holes
    for z, lab in ((hz["+x"][0], ""), (hz["+x"][1], "")):
        S.cline(av.x(-6.0), av.y(z), av.x(6.0), av.y(z))
    S.vdim(av.y(0), av.y(hz["+x"][0]), av.x(av.u1 / 1.0) + 6.0, "%.0f" % hz["+x"][0], av.x(av.u1), dx=1.9)
    S.vdim(av.y(0), av.y(hz["+x"][1]), av.x(av.u1) + 13.0, "%.0f (-x %.0f)" % (hz["+x"][1], hz["-x"][1]),
           av.x(av.u1), dx=1.9)
    S.hdim(av.x(-K.PAD_V), av.x(K.PAD_V), av.y(top["+x"]) + 4.0, "%.0f" % (2 * K.PAD_V), av.y(top["+x"]))
    S.text(av.x(0), av.y(-6.5), "2 x Ø4.2 thru, note 3", fontsize=5.2, bbox=None)
    save(S, "MK-10e", "MK-10e knob bracket (+x; -x mirror)")
    return mass(b)


def draw_slide():
    sl = part("MK-10f")
    sc = 1.0
    zk = K.ZK - K.Z_ST
    ys = K.SLOT_Y - (K.KY + K.K_T / 2)
    xa = K.SCREWS_X[0] - K.SLOT_W / 2 - K.TRAVEL - K.SL_X0
    xb = K.SCREWS_X[1] + K.SLOT_W / 2 - K.SL_X0
    notes = [
        "NOTES",
        "1. Two the same, one for each half. Stock: 6061-T6 angle 2-1/2 x 2-1/2 x 1/4 in.,",
        "    sawn and filed to %.1f ±0.3 (the ends aren't milled; the slot's ends are the stops)." % K.SL_L,
        "2. Slot: %.1f +0.1/0 wide, closed, %.2f to %.2f from the end x 0, its center %.1f from" % (K.SLOT_W, xa, xb, ys),
        "    the upright's outer face (y 0). It rides on two Ø6 shoulder screws (McMaster 90265A210);",
        "    its ends are the slide's stops: %.0f of travel." % K.TRAVEL,
        "3. Key holes: 4 x M4 x 0.7 through the upright (tap drill 3.3), at x %.1f and %.1f," % K.K_HOLES_X,
        "    z %.2f and %.2f from the top (15 apart, the D4DS-K1's slots). The key (L248) goes on" % (
            zk + K.K_HOLE_PITCH / 2, zk - K.K_HOLE_PITCH / 2),
        "    the outer face (y 0) with 2 x M4 x 8 socket heads: the two holes nearer the key's end;",
        "    the same part serves both halves (it is turned end for end).",
        "4. The angle's inside radius and the legs as bought (6.35 thick).",
        "5. ISO 2768-m. Break edges 0.2 to 0.5. Bare 6061.",
        "6. Setups (README, cam.py): A the top leg up, jaws on the upright and the leg's edge: the slot;",
        "    B the upright's outer face up on parallels: the 4 holes.",
    ]
    S = sheet("MK-10f", "Material: 6061-T6 angle 2-1/2 x 2-1/2\nx 1/4 in. Stock: 67 long, sawn and filed (2)",
              "Two setups: A top leg up (the slot),\nB the upright (4 x M4)\nScale 1:1, mm, third angle. ISO 2768-m",
              mass(sl), "for review (Jan 1)", notes, notes_xy=(150.0, 200.0))
    fv = View(S, sl, (0, -1, 0), (1, 0, 0), 20.0, 36.0 + 63.5, sc, "FRONT (the upright's outer face)", lab_dy=16.0)
    tv = View(S, sl, (0, 0, 1), (1, 0, 0), 20.0, 120.0, sc, "TOP", lab_dy=12.0)
    rv = View(S, sl, (1, 0, 0), (0, 1, 0), 100.0, 36.0 + 63.5, sc, "RIGHT")
    S.hdim(fv.x(0), fv.x(K.SL_L), fv.y(-63.5) - 5.0, "%.1f" % K.SL_L, fv.y(-63.5))
    for x in K.K_HOLES_X:
        S.cline(fv.x(x), fv.y(zk - 11), fv.x(x), fv.y(zk + 11))
    S.hdim(fv.x(0), fv.x(K.K_HOLES_X[0]), fv.y(0) + 4.0, "%.1f" % K.K_HOLES_X[0], fv.y(0))
    S.hdim(fv.x(0), fv.x(K.K_HOLES_X[1]), fv.y(0) + 10.0, "%.1f" % K.K_HOLES_X[1], fv.y(0))
    S.vdim(fv.y(0), fv.y(zk + K.K_HOLE_PITCH / 2), fv.x(K.SL_L) + 6.0, "%.2f" % -(zk + K.K_HOLE_PITCH / 2),
           fv.x(K.SL_L), dx=1.9)
    S.vdim(fv.y(0), fv.y(zk - K.K_HOLE_PITCH / 2), fv.x(K.SL_L) + 13.0, "%.2f" % -(zk - K.K_HOLE_PITCH / 2),
           fv.x(K.SL_L), dx=1.9)
    S.text(fv.x(K.SL_L / 2), fv.y(zk) - 0.0, "4 x M4, note 3", fontsize=5.2, bbox=None)
    S.hdim(tv.x(xa), tv.x(xb), tv.y(63.5) + 5.0, "%.2f to %.2f" % (xa, xb), tv.y(ys), tv.y(ys))
    S.vdim(tv.y(0), tv.y(ys), tv.x(K.SL_L) + 6.0, "%.1f" % ys, tv.x(K.SL_L), dx=1.9)
    S.leader(tv.p((xa + xb) / 2, ys + K.SLOT_W / 2), (tv.x(xb) - 20.0, tv.y(63.5) - 4.0), "slot %.1f +0.1/0, note 2" % K.SLOT_W)
    save(S, "MK-10f", "MK-10f key slide")
    return mass(sl)


def draw_fin():
    fn = part("MK-10g")
    sc = 1.0
    zk = K.ZK - K.LID_TOP
    notes = [
        "NOTES",
        "1. One part. Stock: 6061-T6511 bar 1/2 x 1-1/4 in., sawn and filed to 96.0 ±0.3.",
        "2. Switch holes: 4 x M4 x 0.7 through (along x, tap drill 3.3): at y 41.0, z %.2f and %.2f;" % (
            zk - 10.5, zk + 10.5),
        "    at y 88.0, z %.2f and %.2f (the D4NS's slot and hole, 47 apart)." % (zk - 11.0, zk + 11.0),
        "    Both D4NS-4CF (S5-SHELL-SW) mount back to back, one each side, each by its own M4 x 35",
        "    socket heads and washers into these threads from its side: at most 6.3 of thread each.",
        "3. Lid holes: 2 x M4 x 0.7, 10 deep (tap drill 3.3 x 12), in the bottom at y 14.0 and 66.0,",
        "    on the center line. M4 x 10 up through the lid, under bonded seals (light).",
        "4. y 0 is the switches' head end (2.5 behind the window flange's back edge).",
        "5. ISO 2768-m. Break edges 0.2 to 0.5. Bare 6061.",
        "6. Setups (README, cam.py): A on its side in the vise (x up): the 4 holes;",
        "    B bottom up: the 2 holes.",
    ]
    S = sheet("MK-10g", "Material: 6061-T6511 bar 1/2 x 1-1/4 in.\nStock: 96 long, sawn and filed",
              "Two setups: A on its side (4 x M4),\nB bottom up (2 x M4)\nScale 1:1, mm, third angle. "
              "ISO 2768-m", mass(fn), "for review (Jan 1)", notes, notes_xy=(150.0, 200.0))
    sv = View(S, fn, (1, 0, 0), (0, 1, 0), 20.0, 120.0, sc, "SIDE (from +x)", lab_dy=12.0)
    tv = View(S, fn, (0, 0, -1), (0, 1, 0), 20.0, 80.0, sc, "BOTTOM (from below)")
    ev = View(S, fn, (0, 1, 0), (-1, 0, 0), 128.0, 120.0, sc, "END")
    S.hdim(sv.x(0), sv.x(96.0), sv.y(31.75) + 6.0, "96.0", sv.y(31.75))
    S.vdim(sv.y(0), sv.y(31.75), sv.x(96.0) + 6.0, "31.75 (as bought)", sv.x(96.0), dx=1.9)
    for y, dz in ((41.0, 10.5), (88.0, 11.0)):
        S.cline(sv.x(y), sv.y(zk - dz - 4), sv.x(y), sv.y(zk + dz + 4))
    S.hdim(sv.x(0), sv.x(41.0), sv.y(0) - 5.0, "41.0", sv.y(0))
    S.hdim(sv.x(0), sv.x(88.0), sv.y(0) - 11.0, "88.0", sv.y(0))
    S.text(sv.x(64.0), sv.y(zk), "4 x M4 thru, note 2", fontsize=5.2, bbox=None)
    for y in (14.0, 66.0):
        S.cline(tv.x(y), tv.y(-9.0), tv.x(y), tv.y(9.0))
    S.hdim(tv.x(0), tv.x(14.0), tv.y(-6.35) - 5.0, "14.0", tv.y(-6.35))
    S.hdim(tv.x(0), tv.x(66.0), tv.y(-6.35) - 11.0, "66.0", tv.y(-6.35))
    S.text(tv.x(40.0), tv.y(0) + 0.0, "2 x M4 x 10 deep, note 3", fontsize=5.2, bbox=None)
    save(S, "MK-10g", "MK-10g switch fin")
    return mass(fn)


def draw_nut_block():
    nb = part("MK-10h")
    sc = 2.0
    sw, sl, r = K.NB_SLOT
    notes = [
        "NOTES",
        "1. Two the same. Stock: 6061-T6511 bar 1 in. square, sawn 24, faced to %.2f ±0.05." % K.NB_H,
        "2. Pocket from the bottom: %.2f +0.05/0 x %.1f, R%.1f corners, %.2f +0.1/0 deep: a 10-32 x 3/4 in." % (
            sw, sl, r, K.NUT_L + K.NB["float"]),
        "    zinc-plated steel coupling nut (McMaster 90264A430, 5/16 hex) drops in and can't turn;",
        "    it floats 1.0 and the knob pulls it up against the %.1f lip." % K.NB["lip"],
        "3. Bore Ø%.1f +0.1/0 through, 0.5 x 45 deg chamfer at the top (the knob's lead-in)." % K.BORE_D,
        "4. 2 x M4 x 0.7, 10 deep (tap drill 3.3 x 12) in the bottom at (8.5, 8.5) and (-8.5, -8.5):",
        "    M4 x 10 up through the lid under bonded seals (light). Lid holes Ø5.5 (±1 to line up).",
        "5. ISO 2768-m. Break edges 0.2 to 0.5. Bare 6061.",
        "6. Setups (README, cam.py): A bottom up in the vise: the pocket, the 2 holes, the bore;",
        "    B top up: face to length, the chamfer.",
    ]
    S = sheet("MK-10h", "Material: 6061-T6511 bar 1 in. square\nStock: 24 long (2 parts)",
              "Two setups: A bottom up (pocket, holes,\nbore), B top up (face, chamfer)\nScale 2:1, mm, third angle. "
              "ISO 2768-m", mass(nb), "for review (Jan 1)", notes, notes_xy=(150.0, 200.0))
    tv = View(S, nb, (0, 0, 1), (1, 0, 0), 50.0, 150.0, sc, "TOP", lab_dy=13.0)
    bv = View(S, nb, (0, 0, -1), (1, 0, 0), 115.0, 150.0, sc, "BOTTOM (the 2 holes mirror the top's view)", lab_dy=13.0)
    # section A-A through the axis, along x: the half at y > 0, seen from -y (the cut face toward the viewer)
    half = nb.cut(K.box(-20, 20, -20, 0, -1, 30))
    fv = View(S, half, (0, -1, 0), (1, 0, 0), 50.0, 50.0, sc, "SECTION A-A (y = 0)", hidden=False)
    for pth in C10.cut_faces(half, 1, 0.0, (1, 0, 0), (0, 0, 1)):
        import numpy as np
        v = np.array(pth.vertices) * sc + np.array([fv.ox, fv.oy])
        from matplotlib.path import Path as MPath
        S.ax.add_patch(PathPatch(MPath(v, pth.codes), fill=False, hatch="//////", ec="0.45", lw=0))
    S.hdim(tv.x(-12.7), tv.x(12.7), tv.y(12.7) + 5.0, "25.4 (as bought)", tv.y(12.7))
    S.hdim(bv.x(-sw / 2), bv.x(sw / 2), bv.y(12.7) + 5.0, "%.2f" % sw, bv.y(sl / 2 * 0 + 4.0))
    S.vdim(bv.y(-sl / 2), bv.y(sl / 2), bv.x(12.7) + 6.0, "%.1f" % sl, bv.x(sw / 2), dx=1.9)
    S.vdim(fv.y(0), fv.y(K.NB_H), fv.x(12.7) + 6.0, "%.2f" % K.NB_H, fv.x(12.7), dx=1.9)
    S.vdim(fv.y(0), fv.y(K.NUT_L + K.NB["float"]), fv.x(-12.7) - 6.0, "%.2f" % (K.NUT_L + K.NB["float"]),
           fv.x(-12.7), dx=-1.9)
    for dx, dy in ((8.5, 8.5), (-8.5, -8.5)):
        S.cline(bv.x(dx - 3), bv.y(-dy), bv.x(dx + 3), bv.y(-dy))
    S.text(bv.x(0), bv.y(-12.7) - 5.0, "2 x M4 x 10 deep, note 4", fontsize=5.2, bbox=None)
    S.text(tv.x(0), tv.y(-12.7) - 5.0, "Ø5.0 thru, 0.5 x 45°", fontsize=5.2, bbox=None)
    save(S, "MK-10h", "MK-10h nut block")
    return mass(nb)


def draw_knob():
    kn = part("MK-10k")
    sc = 2.0
    notes = [
        "NOTES",
        "1. From a stock part: McMaster 91746A380, 18-8 stainless knurled-head thumb screw,",
        "    10-32 x 2 in. (thread 1-15/16 in.), head 5/8 in. x 3/16 in. Two, and a spare.",
        "2. Turn the undercut: Ø%.1f ±0.05 from %.1f to %.1f from the tip, 30 deg chamfers 0.6 long" % (
            K.UNDERCUT_D, K.UC[0], K.UC[1]),
        "    at both ends. It leaves %.0f of thread at the tip (into the nut) and %.1f under the head" % (
            K.UC[0], K.KNOB_L - K.UC[1]),
        "    (it guides in the bracket's Ø5.0 bore). The spring pin (Ø2.5) rides in the undercut.",
        "3. Hold it by the head in a 5/8 in. collet, the tip in a live center (a small center drill in",
        "    the tip, or a female center). Light cuts: the shank is Ø4.8 and 52 long.",
        "4. Leave the thread's crests as they are. Deburr the chamfers' edges by hand.",
        "5. Lathe program: programs/MK-10k.nc (README).",
    ]
    S = sheet("MK-10k", "Material: 18-8 stainless (a stock thumb\nscrew, McMaster 91746A380)",
              "One setup: the lathe, by the head\n(collet), the tip on a live center\nScale 2:1, mm, third angle",
              kn.Volume() * 8.0e-3, "for review (Jan 1)", notes, notes_xy=(150.0, 200.0))
    sv = View(S, kn, (0, -1, 0), (0, 0, 1), 20.0, 110.0, sc, "SIDE (the tip at the left)", lab_dy=26.0)
    S.hdim(sv.x(0), sv.x(K.UC[0]), sv.y(K.KNOB_D / 2) + 8.0, "%.1f" % K.UC[0], sv.y(K.KNOB_D / 2))
    S.hdim(sv.x(0), sv.x(K.UC[1]), sv.y(K.KNOB_D / 2) + 16.0, "%.1f" % K.UC[1], sv.y(K.KNOB_D / 2))
    S.hdim(sv.x(0), sv.x(K.KNOB_L), sv.y(-K.HEAD_D / 2) - 6.0, "50.8 (2 in.)", sv.y(-K.HEAD_D / 2))
    S.leader(sv.p((K.UC[0] + K.UC[1]) / 2, -K.UNDERCUT_D / 2), (sv.x(30.0), sv.y(-12.0)),
             "Ø%.1f ±0.05, note 2" % K.UNDERCUT_D)
    save(S, "MK-10k", "MK-10k knob")
    return kn.Volume() * 8.0e-3


if __name__ == "__main__":
    for fn in (draw_bracket, draw_slide, draw_fin, draw_nut_block, draw_knob):
        print(fn.__name__, "%.0f g" % fn(), flush=True)
