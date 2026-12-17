#!/usr/bin/env python3
"""FT-1 scan controller enclosure (issue 551): a Hammond 1590D die-cast aluminum box with the board on standoffs,
connector cutouts on one long wall, a connector hood with EMC cable glands, a ground stud, and engraved labels; the
two other options (a plastic DIN-rail housing with a shield can, a conductive 3D-printed box) at concept level; the
box placed in FT-1 and checked for clashes.

    python scan_enclosure.py build      # the model; out/*.step, out/*.stl, out/enclosure.json
    python scan_enclosure.py options    # the three options' concept models; out/options.json (fit, shielding)
    python scan_enclosure.py place      # candidate positions in FT-1, clash and clearance check; out/placement.json
    xvfb-run -a python scan_enclosure.py render   # img/*.png
    xvfb-run -a python scan_enclosure.py video    # img/video/*.png (1920 x 1080 frames for the narrated video)

Box frame (mm): origin at the box's outside bottom center, +x along its length, +y across it with the connector
("front") wall at y = -W/2, +z up, the lid on top. Board frame: KiCad's (x right, y down, origin at the board's
top-left corner); a KiCad STEP export has y up, so (X, Y, Z)_step = (x, -y, z) with the board's bottom at Z = 0.

Sources: Hammond's 1590D drawing (dimensions, bosses, screws; read 2026-12-17); the board plan from the main agent
(166 x 100 mm, connector positions; design/board_spec.json once published); connector sizes from the makers' and
MIL-DTL-24308 drawings (see each constant). "est." marks an estimate.
"""
from __future__ import annotations

import json
import math
import os
import pathlib
import sys

import cadquery as cq

HERE = pathlib.Path(__file__).resolve().parent
SC = HERE.parent                                    # control/scan-controller
FT = HERE.parents[2]                                # desktop-lpbf/fast-track
sys.path.insert(0, str(FT / "cad"))
sys.path.insert(0, str(FT.parent / "cad"))
from vendor.electronics import connectors as CON    # noqa: E402
from vendor.electronics import geom as G            # noqa: E402

V = cq.Vector
OUT = HERE / "out"
IMG = HERE / "img"
SCRATCH = pathlib.Path(os.environ.get("SCX_SCRATCH", "/tmp/scx"))
KICAD_STEP = SC / "kicad" / "out" / "scan-controller.step"

# --------------------------------------------------------------------------------------------------------------------
# Hammond 1590D (data sheet: Hammond drawing "1590D", dimensions in mm, read 2026-12-17)
# --------------------------------------------------------------------------------------------------------------------
HB = dict(
    model="Hammond 1590D", L=187.75, W=119.5, H=56.0,        # outside, box + lid (top view; section B-B)
    floor=2.5, lid_t=1.9, lid_total=4.0,                     # floor (section B-B); lid plate and plate + lip
    in_floor=(178.86, 111.61), in_rim=(183.25, 115.00),      # inside length x width at the floor and at the rim
    in_h=51.0,                                               # inside height
    screws=[(sx * 89.0, sy * 55.0) for sx in (-1, 1) for sy in (-1, 1)] + [(0.0, -55.0), (0.0, 55.0)],  # 178 x 110
    boss_r=(115.00 - 100.11) / 2 + 55.0 - 57.5,              # = 4.94: the mid bosses leave 100.11 mm clear
    lid_lip=(182.00, 111.24, 2.0),                           # the lid's lip outline (inside-lid view), wall (est.)
    screw="6-32 UNC x 1/2 in., 6 (supplied)", lid_hole=4.0,
    r_out=6.0, r_in=2.5,                                     # corner radii, est. from the drawing's top view
    material="die-cast aluminum (Hammond: 'Diecast Aluminum Alloy'; A380 class, est.)",
)
H_BODY = HB["H"] - HB["lid_t"]                               # the rim, 54.1 above the bottom
RHO_AL = 2.74e-3                                             # g/mm3, A380 (published)

# --------------------------------------------------------------------------------------------------------------------
# The board (main agent's plan, 2026-12-17 08:2x UTC; design/board_spec.json overrides it once published)
# --------------------------------------------------------------------------------------------------------------------
PLAN = dict(
    w=166.0, h=100.0, t=1.6,
    notch=dict(x=83.0, y=100.2, r=5.5),                      # half-round notch for the front-middle boss
    holes=[(5.0, 5.0), (5.0, 93.0), (161.0, 93.0), (106.0, 5.0)],   # M3, plated, chassis
    # connector edge (y = 100): KiCad x range of each part's body; z_c = height of its opening's center above the
    # board's top (est. until the KiCad STEP), opening (w, h) of the panel cutout
    conns=[
        dict(ref="J2", what="DB-25 female, right angle (CONNFLY DS1037-25FNAKT74-0CC)", x0=10.5, x1=63.5,
             kind="dsub"),
        dict(ref="J3", what="LASER: 4-pin 3.81 mm pluggable header, right angle (KF2EDGR-3.81-4P)", x0=90.0,
             x1=106.5, kind="term", pitch=3.81, n=4),
        dict(ref="J4", what="STATUS IN: 5-pin 3.81 mm pluggable header, right angle (KF2EDGR-3.81-5P)", x0=118.0,
             x1=139.0, kind="term", pitch=3.81, n=5),
        dict(ref="J1", what="24 V IN: 2-pin 5.08 mm pluggable header, right angle (KF2EDGR-5.08-2P)", x0=149.0,
             x1=159.5, kind="term", pitch=5.08, n=2),
    ],
    pico=dict(x0=113.0, x1=166.0, y0=6.0, y1=27.0, usb_y=16.0),   # Pico 2 along the back edge, USB out the right edge
    tall=[dict(ref="C1", what="33 uF 100 V electrolytic", x=150.0, y=60.0, d=10.0, h=10.5),
          dict(ref="PS1", what="B0505S-1WR3", x=40.0, y=50.0, w=11.6, d=6.0, h=10.2),
          dict(ref="PS2", what="B0512S-1WR3", x=100.0, y=50.0, w=11.6, d=6.0, h=10.2)],
)
STANDOFF = 8.0                                               # M3 x 8 hex standoffs, female-female, 5.5 AF
Z_B0 = HB["floor"] + STANDOFF                                # board bottom (10.5) and top (12.1) in the box frame
WALL_SLOPE = ((HB["in_rim"][1] - HB["in_floor"][1]) / 2) / (H_BODY - HB["floor"])     # the inside draft, per mm of z


def plan():
    """The board plan: board_spec.json if the main agent has published the 166 mm board, else PLAN."""
    p = json.loads(json.dumps(PLAN))
    try:
        bs = json.load(open(SC / "design" / "board_spec.json"))
    except Exception:  # noqa: BLE001
        return p
    b = bs.get("board", {})
    if abs(b.get("w", 0) - 166.0) < 0.5 or bs.get("final"):
        p["w"], p["h"] = b.get("w", p["w"]), b.get("h", p["h"])
        if bs.get("mounting_holes"):
            p["holes"] = [(h["x"], h["y"]) for h in bs["mounting_holes"]]
        by = {c["ref"]: c for c in bs.get("connectors", [])}
        for c in p["conns"]:
            s = by.get(c["ref"])
            if s and "x0" in s and "x1" in s:
                c["x0"], c["x1"] = s["x0"], s["x1"]
                if "z_center" in s:
                    c["z_c"] = s["z_center"]
        if "U3" in by and "usb_y" in by["U3"]:
            p["pico"]["usb_y"] = by["U3"]["usb_y"]
        if bs.get("notch"):
            p["notch"] = bs["notch"]
    return p


def wall_y_in(z):
    """The front (and back) wall's inside face, |y|, at height z (the draft opens it toward the rim)."""
    return HB["in_floor"][1] / 2 + (z - HB["floor"]) * WALL_SLOPE


def wall_x_in(z):
    return HB["in_floor"][0] / 2 + (z - HB["floor"]) * ((HB["in_rim"][0] - HB["in_floor"][0]) / 2) / (
        H_BODY - HB["floor"])


def board_y0():
    """Box y of the board's connector edge: 1 mm inside the front wall at the board's top (the D-sub flange's
    thickness), so the flange sits against the wall."""
    return -(wall_y_in(Z_B0 + PLAN["t"]) - 1.0)


def kicad_to_box(x, y, p=None):
    """KiCad board coordinates -> box frame (x, y); the board centered in x, its connector edge (y = h) at the
    front wall."""
    p = p or plan()
    return (x - p["w"] / 2, board_y0() + (p["h"] - y))


# --------------------------------------------------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------------------------------------------------
def rrect(lx, ly, r, z0, h):
    """A rounded rectangle prism centered on the z axis, from z0 up by h."""
    w = cq.Workplane("XY").rect(lx, ly).extrude(h)
    if r > 0:
        w = w.edges("|Z").fillet(r)
    return w.val().translate(V(0, 0, z0))


def loft_rect(l0, w0, l1, w1, r, z0, z1):
    """A rounded-rectangle loft from (l0 x w0) at z0 to (l1 x w1) at z1: the drafted inside of a die-cast box."""
    def wire(lx, ly, z):
        return cq.Workplane("XY").workplane(offset=z).rect(lx, ly).val()
    s = cq.Solid.makeLoft([cq.Wire.makePolygon([V(-l0 / 2, -w0 / 2, z0), V(l0 / 2, -w0 / 2, z0), V(l0 / 2, w0 / 2, z0),
                                                V(-l0 / 2, w0 / 2, z0)], close=True),
                           cq.Wire.makePolygon([V(-l1 / 2, -w1 / 2, z1), V(l1 / 2, -w1 / 2, z1), V(l1 / 2, w1 / 2, z1),
                                                V(-l1 / 2, w1 / 2, z1)], close=True)], ruled=True)
    if r > 0:
        try:
            s = cq.Workplane().add(s).edges("not |Z").edges(cq.selectors.BoxSelector((-1e4, -1e4, z0 - 0.1),
                                                                                       (1e4, 1e4, z1 + 0.1))).val() and s
        except Exception:  # noqa: BLE001
            pass
    return s


def text_solid(txt, size, depth, font="DejaVu Sans", bold=True):
    """Text as a solid in its own frame: baseline along +x, centered at the origin, extruded +z by depth."""
    w = cq.Workplane("XY").text(txt, size, depth, kind="bold" if bold else "regular", font=font,
                                halign="center", valign="center", combine=False)
    return w.val() if len(w.vals()) == 1 else cq.Compound.makeCompound(w.vals())


def engrave(body, txt, size, origin, xdir, normal, depth=0.4):
    """Cut txt into a face: origin on the face, normal pointing out of it."""
    t = text_solid(txt, size, depth + 0.5)
    t = G.place(t.translate(V(0, 0, -depth)), origin, xdir, normal)
    return body.cut(t)


def trapezoid_d(top, bottom, h, depth, y0):
    """A D-sub 'D' opening in a wall normal to y: top/bottom widths, height h (centered on z = 0), from y0 along -y
    by depth (cutter)."""
    pts = [(-top / 2, h / 2), (top / 2, h / 2), (bottom / 2, -h / 2), (-bottom / 2, -h / 2)]
    s = cq.Workplane("XZ").polyline(pts).close().extrude(depth).val()       # XZ workplane extrudes along -y
    return s.translate(V(0, y0, 0))


# --------------------------------------------------------------------------------------------------------------------
# The box, its lid and its cutouts
# --------------------------------------------------------------------------------------------------------------------
def box_body():
    """The 1590D's body: straight outside (est.; the real one has a slight draft), drafted inside, six bosses."""
    L, W = HB["L"], HB["W"]
    outer = rrect(L, W, HB["r_out"], 0.0, H_BODY)
    inner = cq.Solid.makeLoft([
        cq.Wire.makePolygon([V(-a / 2, -b / 2, z), V(a / 2, -b / 2, z), V(a / 2, b / 2, z), V(-a / 2, b / 2, z)],
                            close=True)
        for (a, b), z in ((HB["in_floor"], HB["floor"]), ((HB["in_rim"][0] + 0.03, HB["in_rim"][1] + 0.03),
                                                            H_BODY + 0.01))], ruled=True)
    body = outer.cut(inner)
    bosses = [G.cyl(HB["boss_r"], (x, y, HB["floor"] - 0.5), "z", H_BODY - HB["floor"] + 0.5) for x, y in HB["screws"]]
    body = body.fuse(G.comp(bosses).intersect(outer)).clean()
    taps = [G.cyl(1.35, (x, y, H_BODY - 12.0), "z", 12.5) for x, y in HB["screws"]]   # 6-32 tap drill (#36), 12 deep
    return body.cut(G.comp(taps))


def lid():
    L, W = HB["L"], HB["W"]
    plate = rrect(L, W, HB["r_out"], H_BODY, HB["lid_t"])
    lx, ly, t = HB["lid_lip"]
    lip_h = HB["lid_total"] - HB["lid_t"]
    lip = rrect(lx, ly, 3.0, H_BODY - lip_h, lip_h).cut(rrect(lx - 2 * t, ly - 2 * t, 1.5, H_BODY - lip_h - 1,
                                                                lip_h + 2))
    lip = lip.cut(G.comp([G.cyl(HB["boss_r"] + 0.4, (x, y, H_BODY - lip_h - 1), "z", lip_h + 2)
                          for x, y in HB["screws"]]))
    holes = G.comp([G.cyl(HB["lid_hole"] / 2, (x, y, H_BODY - 1), "z", HB["lid_t"] + 2) for x, y in HB["screws"]])
    return plate.fuse(lip).cut(holes).clean()


def lid_screws():
    """6-32 x 1/2 in. pan heads (supplied): head 6.6 dia x 2.4 (est.), shank 3.5 x 12.7."""
    out = []
    for x, y in HB["screws"]:
        out.append(G.cyl(3.3, (x, y, HB["H"]), "z", 2.4))
        out.append(G.cyl(1.7, (x, y, HB["H"] - 12.7), "z", 12.7))
    return G.comp(out)


def conn_geometry(p=None):
    """Each connector's opening in the front wall (box frame): dict ref -> (x center, z center, w, h, kind)."""
    p = p or plan()
    zt = Z_B0 + p["t"]
    out = {}
    for c in p["conns"]:
        xc = (c["x0"] + c["x1"]) / 2 - p["w"] / 2
        if c["kind"] == "dsub":
            # CONNFLY DS1037-25F class right-angle D-sub: flange 53.04 x 12.55 (MIL-DTL-24308 B shell), its center
            # ~6.9 above the board's top (est.); the D-shell 38.96 x 10.8 at its widest
            zc = zt + c.get("z_c", 6.9)
            out[c["ref"]] = dict(x=xc, z=zc, w=40.2, h=11.6, kind="dsub", what=c["what"])
        else:
            # pluggable header (KF2EDGR-3.81 / -5.08 class): plug body n x pitch + ~4.0 wide, ~9.5 tall (est.), its
            # center ~5.0 above the board's top (est.); cutout +1.0 mm all round
            zc = zt + c.get("z_c", 5.0)
            w = c["n"] * c["pitch"] + 4.0 + 2.0
            out[c["ref"]] = dict(x=xc, z=zc, w=w, h=11.5, kind="term", what=c["what"])
    # the Pico 2's micro-USB, out the right end wall: plug overmold up to ~11 x 8 (main agent's figure), +0.5 all round
    _, yb = kicad_to_box(p["w"], p["pico"]["usb_y"], p)
    out["USB"] = dict(x=None, y=yb, z=zt + 1.0 + 1.5, w=12.0, h=9.0, kind="usb",
                      what="Pico 2 micro-USB (right end wall), plug overmold up to 11 x 8")
    return out


HOOD = dict(t=1.5, depth=32.0, z0=4.0, z1=36.0, margin=6.0)   # the connector hood: 1.5 mm 5052, est. dims


def hood_span(cg):
    xs = [(g["x"] - g["w"] / 2, g["x"] + g["w"] / 2) for k, g in cg.items() if g["kind"] == "term"]
    return min(a for a, _ in xs) - HOOD["margin"], max(b for _, b in xs) + HOOD["margin"]


GROUND_STUD = dict(x=-80.0, z=40.0, thread=5.0, L=20.0)     # M5 stud on the front wall, left of the D-sub, high
FLOOR_HOLES = [(sx * 60.0, sy * 25.0) for sx in (-1, 1) for sy in (-1, 1)]     # 4 x Ø4.5 floor holes for M4 mounting
KNOCKOUT_ETH = dict(x=35.0, z=30.0, w=16.5, h=14.0)          # back wall, engraved outline: drill when fitted


def cutters(p=None):
    """Every hole the box needs, as cutters in the box frame."""
    p = p or plan()
    cg = conn_geometry(p)
    W = HB["W"]
    yo = -W / 2 - 1.0                                           # just outside the front wall
    cs = []
    for k, g in cg.items():
        if g["kind"] == "dsub":
            d = trapezoid_d(39.9, 36.4, g["h"], 12.0, yo + 12.0 - 0.01)
            cs.append(d.translate(V(g["x"], 0, g["z"])))
            for sx in (-1, 1):                                  # 4-40 jack screws at 47.04 c/c: Ø3.2 clearance
                cs.append(G.cyl(1.6, (g["x"] + sx * 23.52, yo, g["z"]), "y", 12.0))
        elif g["kind"] == "term":
            cs.append(G.box(g["x"] - g["w"] / 2, g["x"] + g["w"] / 2, yo, yo + 12.0, g["z"] - g["h"] / 2,
                            g["z"] + g["h"] / 2))
        elif g["kind"] == "usb":
            x0 = HB["L"] / 2 - 12.0
            cs.append(G.box(x0, x0 + 13.0, g["y"] - g["w"] / 2, g["y"] + g["w"] / 2, g["z"] - g["h"] / 2,
                            g["z"] + g["h"] / 2))
    # the hood's four M3 screws into blind tapped holes in the front wall (5 deep: the wall is 3.6-4.4 thick at
    # these heights, so the hole breaks through; the hood's screws are M3 x 6 with a nut-free blind fit, est.)
    hx0, hx1 = hood_span(cg)
    for x in (hx0 + 4.0, hx1 - 4.0):
        for z in (HOOD["z0"] - 0.0 + 1.0, HOOD["z1"] - 1.0):
            pass
    for x in (hx0 + 6.0, hx1 - 6.0):
        cs.append(G.cyl(1.25, (x, yo, HOOD["z1"] + 4.0), "y", 4.0))      # tabs above the hood, M3 tap drill 2.5
        cs.append(G.cyl(1.25, (x, yo, HOOD["z0"] - 0.0 + 0.0), "y", 0.01))
    # ground stud through the front wall
    cs.append(G.cyl(2.75, (GROUND_STUD["x"], yo, GROUND_STUD["z"]), "y", 12.0))
    # floor: 4 x Ø4.5 mounting holes, 4 x M3 countersunk holes for the standoffs
    for x, y in FLOOR_HOLES:
        cs.append(G.cyl(2.25, (x, y, -1.0), "z", HB["floor"] + 2.0))
    for hx, hy in p["holes"]:
        x, y = kicad_to_box(hx, hy, p)
        cs.append(G.cyl(1.7, (x, y, -1.0), "z", HB["floor"] + 2.0))
        cs.append(G.cone(3.3, 1.5, (x, y, -0.01), "z", 1.8))           # 90 deg countersink for an M3 flat head
    return cs, cg


def build_box(p=None, labels=True):
    """The machined body and lid, with every cutout and the engraved labels."""
    p = p or plan()
    body = box_body()
    cs, cg = cutters(p)
    body = body.cut(G.comp(cs)).clean()
    lid_ = lid()
    if labels:
        W, L = HB["W"], HB["L"]
        yf = -W / 2                                             # front wall's outer face
        gd = cg["J2"]
        body = engrave(body, "XY2-100  HEAD", 4.5, (gd["x"], yf, gd["z"] + 12.0), (1, 0, 0), (0, -1, 0))
        body = engrave(body, "PE", 4.0, (GROUND_STUD["x"], yf, GROUND_STUD["z"] + 8.0), (1, 0, 0), (0, -1, 0))
        body = engrave(body, "USB", 4.0, (L / 2, cg["USB"]["y"], cg["USB"]["z"] + 10.0), (0, 1, 0), (1, 0, 0))
        # Ethernet knockout outline on the back wall (engraved 0.4: drill when the W5500 module is fitted)
        k = KNOCKOUT_ETH
        yb = W / 2
        ring = G.box(k["x"] - k["w"] / 2, k["x"] + k["w"] / 2, yb - 0.4, yb + 0.5, k["z"] - k["h"] / 2,
                     k["z"] + k["h"] / 2).cut(G.box(k["x"] - k["w"] / 2 + 0.6, k["x"] + k["w"] / 2 - 0.6, yb - 1,
                                                    yb + 1, k["z"] - k["h"] / 2 + 0.6, k["z"] + k["h"] / 2 - 0.6))
        body = body.cut(ring)
        body = engrave(body, "ETH (opt.)", 3.5, (k["x"], yb, k["z"] + k["h"] / 2 + 4.0), (-1, 0, 0), (0, 1, 0))
        zt = HB["H"]
        lid_ = engrave(lid_, "FT-1 SCAN CONTROLLER", 7.0, (0, 12.0, zt), (1, 0, 0), (0, 0, 1), depth=0.4)
        lid_ = engrave(lid_, "XY2-100  |  LASER GATE  |  0-10 V", 4.5, (0, 0.0, zt), (1, 0, 0), (0, 0, 1))
        lid_ = engrave(lid_, "BYU Vertical Cloud Lab  -  issue 551", 3.5, (0, -12.0, zt), (1, 0, 0), (0, 0, 1))
        lid_ = engrave(lid_, "24 V DC  ~2 W", 3.5, (0, -24.0, zt), (1, 0, 0), (0, 0, 1))
    return body, lid_, cg


# --------------------------------------------------------------------------------------------------------------------
# The connector hood with EMC glands, the ground stud, standoffs, mounting screws
# --------------------------------------------------------------------------------------------------------------------
def hood(cg):
    """A bent 1.5 mm 5052 hood over the three pluggable connectors (LASER, STATUS, 24 V), screwed to the front wall
    through two tabs above it; an M16 cable gland in its front face on each plug's axis: EMC glands (brass, nickel
    plated, with a shield contact) for the laser and status cables, a plain nylon one for 24 V. It ends the cable
    shields 360 degrees on metal bonded to the box, relieves the plugs' strain, and closes the plug cutouts."""
    t, dep, z0, z1 = HOOD["t"], HOOD["depth"], HOOD["z0"], HOOD["z1"]
    x0, x1 = hood_span(cg)
    yf = -HB["W"] / 2
    outer = G.box(x0, x1, yf - dep, yf, z0, z1)
    inner = G.box(x0 + t, x1 - t, yf - dep + t, yf + 1.0, z0 + t, z1 - t)
    shell = outer.cut(inner)
    tab = G.box(x0, x1, yf - t, yf, z1, z1 + 9.0)                      # the tab flange up the wall, 2 screws
    shell = shell.fuse(tab)
    shell = shell.cut(G.comp([G.cyl(1.7, (x, yf - t - 1, z1 + 4.0), "y", t + 2) for x in (x0 + 6.0, x1 - 6.0)]))
    glands, gl_items = [], []
    for ref, kind in (("J3", "EMC"), ("J4", "EMC"), ("J1", "nylon")):
        g = cg[ref]
        zc = (z0 + z1) / 2
        shell = shell.cut(G.cyl(8.25, (g["x"], yf - dep - 1, zc), "y", t + 2))
        it = CON.cable_gland("M16", (4.0, 9.0) if kind == "EMC" else (5.0, 10.0), wall_t=t)
        it = it.placed((g["x"], yf - dep, zc), (1, 0, 0), (0, -1, 0))   # gland outside: -y
        gl_items.append((ref, kind, it))
    screws = G.comp([G.cyl(2.75, (x, yf - t - 1.6, z1 + 4.0), "y", 1.6) for x in (x0 + 6.0, x1 - 6.0)])
    return shell, gl_items, screws


def ground_stud():
    """M5 x 20 stainless stud through the front wall: inside, nut and star washer; outside, star washer, the ring
    lug of the bonding wire (green/yellow 4 mm2 to the cabinet's PE bar), flange nut."""
    x, z = GROUND_STUD["x"], GROUND_STUD["z"]
    yf = -HB["W"] / 2
    yin = -wall_y_in(z)
    parts = [G.cyl(2.5, (x, yin + 6.0, z), "-y", 20.0),                     # the stud (bolt from inside)
             G.hexagon(8.0, (x, yin + 6.0, z), "-y", 3.5),                  # head inside
             G.hexagon(8.0, (x, yf - 1.0, z), "-y", 4.0),                   # nut outside
             G.cyl(5.0, (x, yf - 0.0, z), "-y", 1.0)]                       # star washer (outside)
    lug = G.comp([G.tube(5.0, 2.7, (x, yf - 5.0, z), "-y", 1.0),
                  G.box(x - 3.0, x + 3.0, yf - 6.0, yf - 5.0, z - 24.0, z - 4.0)])   # ring lug tongue down
    wire = G.cyl(2.2, (x, yf - 5.5, z - 24.0), "-z", 45.0)                  # 4 mm2 green/yellow, est.
    return G.comp(parts), lug, wire


def standoffs(p):
    out_s, out_sc = [], []
    for hx, hy in p["holes"]:
        x, y = kicad_to_box(hx, hy, p)
        out_s.append(G.hexagon(5.5, (x, y, HB["floor"]), "z", STANDOFF))
        out_sc.append(G.cone(3.0, 1.5, (x, y, 0.0), "z", 1.65))             # M3 x 6 flat head from below (flush)
        out_sc.append(G.cyl(2.75, (x, y, Z_B0 + p["t"]), "z", 2.0))        # M3 x 6 pan head on the board
    return G.comp(out_s), G.comp(out_sc)


def mount_screws():
    """4 x M4 x 12 pan heads through the floor, inside (fitted before the board): into the panel's tapped holes or the
    bench (wood screws at P3)."""
    return G.comp([G.cyl(3.5, (x, y, HB["floor"]), "z", 2.8) for x, y in FLOOR_HOLES])


# --------------------------------------------------------------------------------------------------------------------
# The board: KiCad's STEP when it exists, else a stand-in from the plan
# --------------------------------------------------------------------------------------------------------------------
def board_standin(p=None):
    """The board in the box frame: outline with the notch and holes, and boxes for its tall parts and connectors
    (mating faces at the front wall). Returns {name: (shape, color)}."""
    p = p or plan()
    w, h, t = p["w"], p["h"], p["t"]
    x0, y_front = -w / 2, board_y0()
    slab = G.box(x0, x0 + w, y_front, y_front + h, Z_B0, Z_B0 + t)
    n = p["notch"]
    nx, ny = kicad_to_box(n["x"], n["y"], p)
    slab = slab.cut(G.cyl(n["r"], (nx, ny, Z_B0 - 1), "z", t + 2))
    slab = slab.cut(G.comp([G.cyl(1.6, (*kicad_to_box(hx, hy, p), Z_B0 - 1), "z", t + 2) for hx, hy in p["holes"]]))
    zt = Z_B0 + t
    cg = conn_geometry(p)
    parts = {"board": (slab, "pcb")}
    conn = []
    for c in p["conns"]:
        g = cg[c["ref"]]
        xc = g["x"]
        yf = y_front                                                     # the board's edge
        if g["kind"] == "dsub":
            s = CON.DSUB["B"]
            fl = G.box(xc - s["fw"] / 2, xc + s["fw"] / 2, yf - 1.0, yf, g["z"] - s["fh"] / 2, g["z"] + s["fh"] / 2)
            body = G.box(xc - 27.0, xc + 27.0, yf, yf + 15.0, zt, g["z"] + 5.5)     # insulator and shield, est.
            dsh = trapezoid_d(38.96, 35.4, 10.8, 6.0, yf - 1.0).translate(V(xc, 0, g["z"]))
            posts = G.comp([G.hexagon(4.8, (xc + sx * 23.52, yf - 1.0, g["z"]), "-y", 4.6) for sx in (-1, 1)])
            conn.append((f"{c['ref']} D-sub 25 F", G.comp([fl, body, dsh, posts]), "steel"))
        else:
            wbody = c["n"] * c["pitch"] + 4.0
            hdr = G.box(xc - wbody / 2, xc + wbody / 2, yf - 0.5, yf + 9.5, zt, zt + 10.0)
            conn.append((f"{c['ref']} header", hdr, "term_green"))
            plug = G.box(xc - wbody / 2 + 0.3, xc + wbody / 2 - 0.3, yf - 15.5, yf - 0.5, g["z"] - 4.7,
                         g["z"] + 4.7)                                    # the mated plug (est. 15 long)
            conn.append((f"{c['ref']} plug", plug, "term"))
    pc = p["pico"]
    (ax, ay), (bx, by_) = kicad_to_box(pc["x0"], pc["y0"], p), kicad_to_box(pc["x1"], pc["y1"], p)
    pico = G.box(min(ax, bx), max(ax, bx), min(ay, by_), max(ay, by_), zt, zt + 1.0)
    chip = G.box((ax + bx) / 2 - 3.5, (ax + bx) / 2 + 3.5, (ay + by_) / 2 - 3.5, (ay + by_) / 2 + 3.5, zt + 1.0,
                 zt + 1.9)
    _, uy = kicad_to_box(p["w"], pc["usb_y"], p)
    usb = G.box(max(ax, bx) - 5.0, max(ax, bx) + 1.3, uy - 3.9, uy + 3.9, zt + 1.0, zt + 3.9)
    conn.append(("U3 Raspberry Pi Pico 2", G.comp([pico, chip]), "pcb_green"))
    conn.append(("U3 micro-USB", usb, "steel"))
    for tpart in p["tall"]:
        x, y = kicad_to_box(tpart["x"], tpart["y"], p)
        if "d" in tpart and "w" not in tpart:
            s = G.cyl(tpart["d"] / 2, (x, y, zt), "z", tpart["h"])
        else:
            s = G.box(x - tpart["w"] / 2, x + tpart["w"] / 2, y - tpart["d"] / 2, y + tpart["d"] / 2, zt,
                      zt + tpart["h"])
        conn.append((f"{tpart['ref']} {tpart['what']}", s, "dark"))
    for name, s, col in conn:
        parts[name] = (s, col)
    return parts


def board_from_step(p=None):
    """KiCad's STEP placed in the box frame, or None if it isn't there yet."""
    if not KICAD_STEP.exists():
        return None
    p = p or plan()
    shp = cq.importers.importStep(str(KICAD_STEP)).val()
    bb = shp.BoundingBox()
    # KiCad exports with y up: board x from 0 to w, y from -h to 0 (page origin at the top-left); bottom at z = 0
    dx = -p["w"] / 2 - bb.xmin if abs(bb.xmax - bb.xmin - p["w"]) < 1.0 else -p["w"] / 2
    return {"board (KiCad STEP)": (shp.translate(V(-p["w"] / 2, board_y0() + p["h"], Z_B0)), "pcb")}


# --------------------------------------------------------------------------------------------------------------------
# Assembly
# --------------------------------------------------------------------------------------------------------------------
def assembly(p=None, with_board=True, explode=0.0, labels=True):
    """{name: (shape, color_hex)} in the box frame. explode > 0 lifts the lid, the board and the hood apart (mm)."""
    p = p or plan()
    body, lid_, cg = build_box(p, labels=labels)
    col = G.COLORS
    al = "#c3c7cc"
    A = {"Box: Hammond 1590D body (die-cast aluminum, natural)": (body, al),
         "Lid: Hammond 1590D (die-cast aluminum, natural)": (lid_.translate(V(0, 0, 2.2 * explode)), al),
         "Lid screws: 6-32 x 1/2 in. pan head (6, supplied)": (lid_screws().translate(V(0, 0, 2.5 * explode)),
                                                               col["dark"])}
    so, sc = standoffs(p)
    A["Standoffs: M3 x 8 hex, F-F, 5.5 AF (4)"] = (so.translate(V(0, 0, 0.6 * explode)), col["brass"])
    A["Standoff screws: M3 x 6 flat head below, M3 x 6 pan head above (4 + 4)"] = (sc.translate(V(0, 0, 0.6 * explode)),
                                                                                    col["dark"])
    A["Mounting screws: M4 x 12 pan head through the floor (4)"] = (mount_screws(), col["dark"])
    hs, glands, hsc = hood(cg)
    ex = V(0, -1.2 * explode, 0)
    A["Connector hood: 1.5 mm 5052, bent, 2 x M3 to the front wall"] = (hs.translate(ex), al)
    A["Hood screws: M3 x 6 pan head (2)"] = (hsc.translate(ex), col["dark"])
    for ref, kind, it in glands:
        nm = {"J3": "LASER", "J4": "STATUS", "J1": "24 V"}[ref]
        what = "EMC cable gland M16, nickel-plated brass with shield contact" if kind == "EMC" else \
            "cable gland M16, nylon"
        A[f"Gland ({nm}): {what}"] = (it.shape().translate(ex), "#b9a46a" if kind == "EMC" else col["dark"])
    st, lug, wire = ground_stud()
    A["Ground stud: M5 x 20 stainless, nuts and star washers"] = (st, col["steel"])
    A["Ground lug: ring lug M5, 4 mm2"] = (lug, col["copper"])
    A["Bonding wire: 4 mm2 green/yellow to the cabinet PE bar"] = (wire, col["pe_yellow"])
    if with_board:
        b = board_from_step(p) or board_standin(p)
        for k, (s, c) in b.items():
            A[f"Board: {k}"] = (s.translate(V(0, 0, 0.6 * explode)), col.get(c, c))
    # hood labels (engraved on its front face)
    hood_s = A["Connector hood: 1.5 mm 5052, bent, 2 x M3 to the front wall"][0]
    yfh = -HB["W"] / 2 - HOOD["depth"] - 1.2 * explode
    for ref, txt in (("J3", "LASER"), ("J4", "STATUS IN"), ("J1", "24 V")):
        hood_s = engrave(hood_s, txt, 3.6, (cg[ref]["x"], yfh, HOOD["z1"] - 4.2), (1, 0, 0), (0, -1, 0), depth=0.3)
    A["Connector hood: 1.5 mm 5052, bent, 2 x M3 to the front wall"] = (hood_s, al)
    return A, cg


def volume_mass(A):
    out = {}
    for k in ("Box: Hammond 1590D body (die-cast aluminum, natural)", "Lid: Hammond 1590D (die-cast aluminum, natural)",
              "Connector hood: 1.5 mm 5052, bent, 2 x M3 to the front wall"):
        out[k] = round(A[k][0].Volume() * RHO_AL, 1)
    return out


# --------------------------------------------------------------------------------------------------------------------
# Exports
# --------------------------------------------------------------------------------------------------------------------
def to_assembly(A, name):
    asm = cq.Assembly(name=name)
    for k, (s, c) in A.items():
        if s is None:
            continue
        safe = "".join(ch if ch.isalnum() else "_" for ch in k)[:60]
        asm.add(s, name=safe, color=cq.Color(c) if isinstance(c, str) and c.startswith("#") else None)
    return asm


def export_all(A, prefix, stl=True):
    OUT.mkdir(exist_ok=True)
    asm = to_assembly(A, prefix.replace("-", "_"))
    asm.export(str(OUT / f"{prefix}.step"))
    if stl:
        comp = G.comp([s for s, _ in A.values() if s is not None])
        cq.exporters.export(comp, str(OUT / f"{prefix}.stl"), tolerance=0.08, angularTolerance=0.2)


def cmd_build():
    p = plan()
    A, cg = assembly(p)
    OUT.mkdir(exist_ok=True)
    enc = {k: v for k, v in A.items() if not k.startswith("Board:")}
    export_all(enc, "scan-controller-enclosure")
    export_all(A, "scan-controller-enclosure-with-board")
    for k in ("Box: Hammond 1590D body (die-cast aluminum, natural)", "Lid: Hammond 1590D (die-cast aluminum, natural)",
              "Connector hood: 1.5 mm 5052, bent, 2 x M3 to the front wall"):
        nm = {"Box": "body", "Lid": "lid", "Connector hood": "hood"}[k.split(":")[0]]
        cq.exporters.export(A[k][0], str(OUT / f"scan-controller-enclosure-{nm}.stl"), tolerance=0.05,
                            angularTolerance=0.15)
    m = volume_mass(A)
    checks = fit_checks(p, A, cg)
    summary(p, cg, m, checks)
    print(json.dumps(checks, indent=1))


# --------------------------------------------------------------------------------------------------------------------
# Fit checks inside the box: board vs bosses and walls, parts vs lid, connectors vs cutouts
# --------------------------------------------------------------------------------------------------------------------
def fit_checks(p, A, cg):
    body = A["Box: Hammond 1590D body (die-cast aluminum, natural)"][0]
    lid_ = A["Lid: Hammond 1590D (die-cast aluminum, natural)"][0]
    out = {}
    brd = {k: v for k, v in A.items() if k.startswith("Board:")}
    worst = []
    for k, (s, _) in brd.items():
        for nm, other in (("box", body), ("lid", lid_)):
            v = s.intersect(other).Volume()
            if v > 1e-3:
                worst.append(dict(part=k, against=nm, mm3=round(v, 2)))
    out["board_vs_box_and_lid_clash_mm3"] = worst
    # clearance of the board's outline to the bosses (2D)
    w, h = p["w"], p["h"]
    corners = [kicad_to_box(x, y, p) for x, y in ((0, 0), (w, 0), (0, h), (w, h))]
    cl = []
    nx, ny = kicad_to_box(p["notch"]["x"], p["notch"]["y"], p)
    for bx, by in HB["screws"]:
        # nearest point of the board rectangle (minus the notch) to the boss center
        xs = min(max(bx, -w / 2), w / 2)
        ys = min(max(by, board_y0()), board_y0() + h)
        d = math.hypot(bx - xs, by - ys) - HB["boss_r"]
        if math.hypot(bx - nx, by - ny) < p["notch"]["r"]:
            d = p["notch"]["r"] - math.hypot(bx - nx, by - ny) - HB["boss_r"]
        cl.append(dict(boss=(bx, by), clearance_mm=round(d, 2)))
    out["board_to_bosses"] = cl
    zt = Z_B0 + p["t"]
    tall = max([zt + t_["h"] for t_ in p["tall"]] + [cg["J2"]["z"] + 6.3])
    out["top_clearance_mm"] = round((H_BODY - (HB["lid_total"] - HB["lid_t"])) - tall, 1)
    out["board_end_gap_mm"] = round(wall_x_in(Z_B0) - w / 2, 2)
    out["usb_receptacle_to_outer_face_mm"] = round(HB["L"] / 2 - (w / 2 + 1.3), 2)
    return out


# --------------------------------------------------------------------------------------------------------------------
# Summary JSON
# --------------------------------------------------------------------------------------------------------------------
def summary(p, cg, mass, checks, placement=None):
    path = OUT / "enclosure.json"
    old = json.load(open(path)) if path.exists() else {}
    d = dict(
        chosen=dict(model="Hammond 1590D (natural finish), with a bent 5052 connector hood and M16 glands",
                    why="see README.md: the only option that fits the 166 x 100 board as laid out, shields ~40-80 dB "
                        "(estimate) from 100 kHz up with the hood fitted, bonds to the cabinet's PE through its stud "
                        "and floor, and costs ~$20-45 (search snippets)"),
        source="Hammond drawing 1590D (data sheet), read 2026-12-17; est. where noted",
        outside_mm=dict(L=HB["L"], W=HB["W"], H=HB["H"], note="box + lid; the hood adds 32 mm at the front and its "
                                                                   "glands ~24 more (est.)"),
        inside_mm=dict(L_floor=HB["in_floor"][0], W_floor=HB["in_floor"][1], L_rim=HB["in_rim"][0],
                       W_rim=HB["in_rim"][1], H=HB["in_h"], clear_width_between_mid_bosses=100.11),
        wall_mm=dict(floor=HB["floor"], lid=HB["lid_t"], side_at_rim=round((HB["W"] - HB["in_rim"][1]) / 2, 2),
                     side_at_floor=round((HB["W"] - HB["in_floor"][1]) / 2, 2)),
        material=HB["material"], conductivity_S_per_m="~1.6e7 (A380, 27 % IACS, published)",
        mass_g_model=mass, mass_g_total_est=round(sum(mass.values()) + 60.0, 0),
        internal_volume_cm3_est=round(HB["in_floor"][0] * HB["in_floor"][1] * HB["in_h"] / 1000.0, 0),
        surface_area_cm2_est=round(2 * (HB["L"] * HB["W"] + HB["L"] * HB["H"] + HB["W"] * HB["H"]) / 100.0, 0),
        board=dict(w=p["w"], h=p["h"], standoff=STANDOFF, board_bottom_z=Z_B0, board_top_z=Z_B0 + p["t"],
                   kicad_to_box="box_x = x - w/2; box_y = %.2f + (h - y)" % board_y0(),
                   source="KiCad STEP" if KICAD_STEP.exists() else "stand-in from the main agent's plan"),
        cutouts={k: {kk: (round(vv, 2) if isinstance(vv, float) else vv) for kk, vv in g.items()} for k, g in cg.items()},
        ground_stud=GROUND_STUD, floor_mounting_holes=FLOOR_HOLES, ethernet_knockout=KNOCKOUT_ETH,
        hood=dict(HOOD, glands="M16 x 1.5: EMC (nickel-plated brass, shield contact) for LASER and STATUS IN, nylon for "
                               "24 V"),
        fit_checks=checks,
        thermal_notes="board ~1.5 W typical, 2.2 W max (spec.md section 9, estimate); the box's outside area is "
                      "~%d cm2" % round(2 * (HB["L"] * HB["W"] + HB["L"] * HB["H"] + HB["W"] * HB["H"]) / 100.0),
    )
    if placement is not None:
        d["placement"] = placement
    elif "placement" in old:
        d["placement"] = old["placement"]
    json.dump(d, open(path, "w"), indent=1)
    print(f"wrote {path}")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "build"
    if cmd == "build":
        cmd_build()
    else:
        import scan_enclosure_extra as X   # noqa: PLC0415  (options, placement, renders, video frames)
        X.main(cmd, sys.argv[2:])
