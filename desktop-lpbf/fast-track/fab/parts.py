"""Fabrication-ready models of the fast-track machine's made parts MK-01..MK-24, split into the pieces a machinist makes
(#260, PR 294 round 2; ported to CAD v2, the g3 gantry, in round 3).

The assembly model (../cad/ft_model.py, owned by the CAD worker and not edited here) draws each made part as an envelope.
This file rebuilds every piece in its own part frame from ft_model's parameters (P, levels()) and adds what a shop needs:
bolt, tapped and clearance holes at every joint (ISO metric coarse, ISO 273 medium clearances, ISO 4762 / 10642 heads),
O-ring glands (Parker O-Ring Handbook ORD 5700 tables, see GLANDS), drill points on blind holes, corner radii a cutter can
leave, and the stock, route and setups for each piece. Every cut is recorded as a feature (drill, pocket, groove, bore,
opening), with its entry direction and tool, so cam.py (FreeCAD CAM, headless) can program it without guessing.

    /tmp/venv/bin/python desktop-lpbf/fast-track/fab/parts.py      # builds all pieces, writes /tmp/ft-fab/pieces/*.brep,
                                                                    # /tmp/ft-fab/pieces.json (CAM spec), out/pieces.csv
Frames: mm. Each piece's +Z is its first setup's tool axis; "pos" says where its origin sits in ft_model's world frame.
"""
from __future__ import annotations

import json
import math
import pathlib
import sys

import cadquery as cq

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "cad"))
sys.path.insert(0, str(HERE))
import ft_model as M  # noqa: E402
import tools as T  # noqa: E402

P = M.P
if "clamp_h" in P or P["deck"][0] != 245.0 or P.get("gantry") != "four_post_braced_front_g3" or not hasattr(M, "T3"):
    sys.exit("parts.py builds the FT-1T3 fab set from ft_model with the g3 gantry and the T3 bed (after c318c2f); this "
             "ft_model is not that model. Round 3's v2 set is parts.py at 555a01d, the v1 set at e3853cf.")
T3, D25, RC150, W3 = M.T3, M.D25, M.RC150, P["win_t3"]
V = cq.Vector
IN = 25.4
OUT = HERE / "out"
SCRATCH = pathlib.Path("/tmp/ft-fab")

L_BOX, L_CUBE = M.levels("FT-1"), M.levels("FT-1V")
XC, YC = P["deck_c"]
WX, WY = M.window_centre("FT-1")          # window stack center in the box: (0, -6.5) for the T3 plate (FT-1T3)
TXB, TYB = M.tube_centre("FT-1")          # beam-tube center section in the box (0, -10 since 1d1b944; was -13)
CSX, CSY = M.cs_centre("FT-1")            # cover-slide holder center in the box (0, -3.0 since 1d1b944; was -4.5)
WXC, WYC = M.window_centre("FT-1V")       # the cube's Ø50.8 stack (FT-1V only since FT-1T3): (0, -21)
TXC, TYC = M.tube_centre("FT-1V")         # the cube's beam-tube center (0, -24)
LAX, LAY = P["axis_off"]                  # lens axis (0, -30)


def frame():
    """The g3 gantry's numbers, as ft_model.build() computes them (four 45 mm posts, two 30 mm cross-beams at the head
    flange, the head flange plate on the entrance face, its top flange and gussets, the far-side plate)."""
    h = 15.0
    ry = (YC - P["rail_dy"], YC + P["rail_dy"])
    ux = (XC - 260.0, XC + 260.0)
    hb = L_BOX["head_bot"]
    hp = P["post"] / 2
    y_f = ry[0] - h - P["front_post_gap"] - hp
    xe = LAX - P["head_obj_x"]
    z_beam = hb + 90.0
    z_up_top = P["lens_ffl"] + P["dz_cube"] + 90.0 + h + 30.0     # as ft_model (#350: 30 above FT-1V's beam)
    return dict(h=h, ry=ry, ux=ux, hb=hb, hp=hp, y_f=y_f, xe=xe, fl_x0=xe - 12.0, fl_x1=xe, z_beam=z_beam,
                z_up_top=z_up_top, zb=P["bench_z"], z_rail_top=L_BOX["under"], xf0=xe + P["head"][0],
                y_in=LAY - P["head_disp"], z_in=hb + P["head_in_z"], zt=z_beam + h)


FR = frame()

# --------------------------------------------------------------------------------------------------------------------
# O-ring glands, Parker O-Ring Handbook ORD 5700 (values in inches as tabulated; see README "O-ring glands" for the
# table numbers and what was read). AS568 sizes: ID x W, inches.
# --------------------------------------------------------------------------------------------------------------------
AS568 = {"-031": (1.739, 0.070), "-030": (1.614, 0.070), "-112": (0.487, 0.103), "-140": (2.237, 0.103)}
# Parker O-Ring Handbook ORD 5700 (2018), read from the PDF 2026-11-27 (see README "O-ring glands"):
GLANDS = dict(
    # Design Table 5-2 (p. 5-32), 2-112 on a 0.499 +0/-0.002 rod: throat .501 +.001/-0, groove dia A-1 .675 +.002/-0,
    # width G .140 +.005/-0; Design Chart 5-2-a: gland depth L .088-.090, squeeze .010-.018 (10-17 %), R .005-.015
    rod=dict(oring="-112", A1=(0.675, 0.677), G=(0.140, 0.145), L=(0.088, 0.090), R=(0.005, 0.015), rod_B=(0.497, 0.499)),
    # Design Chart 4-3 (p. 4-18), face seals: depth L and the width G for vacuum and gases (narrower than for liquids)
    face_070=dict(L=(0.050, 0.054), G=(0.084, 0.089)),
    face_103=dict(L=(0.074, 0.080), G=(0.120, 0.125)),
)
FACE_ID_FACTOR = 1.005    # external pressure (vacuum): groove ID = mean O-ring ID, tolerance +1 % (Chart 4-3 notes)


def mm(x):
    return x * IN


# --------------------------------------------------------------------------------------------------------------------
# geometry helpers
# --------------------------------------------------------------------------------------------------------------------
def box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def cyl(r, z0, z1, x=0.0, y=0.0):
    return cq.Solid.makeCylinder(r, z1 - z0, V(x, y, z0))


def cylax(r, p0, d, length):
    return cq.Solid.makeCylinder(r, length, V(*p0), V(*d))


def ring(ro, ri, z0, z1, x=0.0, y=0.0):
    return cyl(ro, z0, z1, x, y).cut(cyl(ri, z0 - 1, z1 + 1, x, y))


def rbox(x0, x1, y0, y1, z0, z1, r):
    """box with vertical edges rounded to r"""
    w = cq.Workplane("XY").workplane(offset=z0).center((x0 + x1) / 2, (y0 + y1) / 2).rect(x1 - x0, y1 - y0)
    s = w.extrude(z1 - z0)
    if r > 0:
        s = s.edges("|Z").fillet(r)
    return s.val()


def slot_xy(x0, x1, y0, y1, z0, z1):
    """obround (full-round ends) in XY"""
    w, h = x1 - x0, y1 - y0
    wp = cq.Workplane("XY").workplane(offset=z0).center((x0 + x1) / 2, (y0 + y1) / 2)
    if w >= h:
        s = wp.slot2D(w, h, 0).extrude(z1 - z0)
    else:
        s = wp.slot2D(h, w, 90).extrude(z1 - z0)
    return s.val()


def polar(r, deg):
    a = math.radians(deg)
    return (r * math.cos(a), r * math.sin(a))


UNIT = {"-z": (0, 0, -1), "+z": (0, 0, 1), "-x": (-1, 0, 0), "+x": (1, 0, 0), "-y": (0, -1, 0), "+y": (0, 1, 0)}
# setup "up" = the part direction that faces the spindle. A hole drilled along direction d is cut in the setup whose up
# is -d (a hole drilled downward, "-z", is cut with the part's +Z up).
UP_OF = {"-z": "+Z", "+z": "-Z", "-x": "+X", "+x": "-X", "-y": "+Y", "+y": "-Y"}
# rows: setup x, y, z expressed in part coordinates (freecad_cam.py's convention)
ROT = {"+Z": ((1, 0, 0), (0, 1, 0), (0, 0, 1)), "-Z": ((1, 0, 0), (0, -1, 0), (0, 0, -1)),
       "+X": ((0, 1, 0), (0, 0, 1), (1, 0, 0)), "-X": ((0, -1, 0), (0, 0, 1), (-1, 0, 0)),
       "+Y": ((1, 0, 0), (0, 0, -1), (0, 1, 0)), "-Y": ((-1, 0, 0), (0, 0, -1), (0, -1, 0))}


def to_setup(up, p):
    r = ROT[up]
    return tuple(sum(r[i][k] * p[k] for k in range(3)) for i in range(3))


# --------------------------------------------------------------------------------------------------------------------
# the piece record
# --------------------------------------------------------------------------------------------------------------------
class Piece:
    def __init__(self, pid, mk, name, *, material, qty, route, state, stock, stock_pn="", blank=None, seal=False,
                 pos=""):
        self.pid, self.mk, self.name = pid, mk, name
        self.material, self.qty, self.route, self.state = material, qty, route, state
        self.stock, self.stock_pn, self.blank, self.seal, self.pos = stock, stock_pn, blank, seal, pos
        self.solid = None           # finished piece, part frame
        self.pre = None             # what the mill setups start from if not the blank (turned piece, bought plate)
        self.cam_solid = None       # the piece without the features cut by hand after milling (CAM model, sim target)
        self.lathe_fill = None      # material the mill leaves for the lathe (sim target = solid + this)
        self.features = []          # CAM features
        self.holes = []             # hole table rows
        self.setups = []            # mill setups
        self.lathe = []             # lathe operations (time estimate)
        self.manual = []            # other shop steps: (what, minutes)
        self.tol, self.notes, self.changes = [], [], []
        self.finish = "6061: deburr, break edges 0.2-0.5 x 45 deg; as machined, Ra 3.2 um unless stated"
        self.sheet = None           # sheet-metal flat pattern record
        self.buy = None
        self.outside = None         # work sent to an outside shop (FT-1T3: MK-24's wire EDM): what, hours, $, lead days

    # --- cutting with records -----------------------------------------------------------------------------------
    def cut(self, s):
        self.solid = self.solid.cut(s)

    def hole(self, hid, kind, size, pts, axis="-z", depth=None, through=False, thread=None, note="", tool=None,
             tip=True, cbore_tool=4):
        """kind: tap | clear | cbore | csk | plain | ream | press. pts: hole mouths (x, y, z) in the part frame.
        depth: full-diameter depth (blind). Draws the drilled hole (tapped holes at the tap drill) with a 118 deg
        point on blind holes, plus the counterbore or countersink."""
        d = dict(tap=T.TAP_DRILL.get(size), clear=T.CLEAR.get(size), cbore=T.CLEAR.get(size), csk=T.CLEAR.get(size))
        dd = d.get(kind) if kind in d else float(size)
        if dd is None:
            dd = float(size)
        if tool is None:
            tool = T.drill_tool(dd)
        u = UNIT[axis]
        L = depth if not through else 0.0
        for (x, y, z) in pts:
            if through:
                # through: long enough to leave the part (cut 200 mm), no point
                c = cylax(dd / 2, (x - u[0] * 1.0, y - u[1] * 1.0, z - u[2] * 1.0), u, 300.0)
            else:
                c = cylax(dd / 2, (x - u[0] * 0.01, y - u[1] * 0.01, z - u[2] * 0.01), u, L + 0.01)
                if tip:
                    tipl = dd / 2 / math.tan(math.radians(59.0))
                    c = c.fuse(cq.Solid.makeCone(dd / 2, 0.0, tipl, V(x + u[0] * L, y + u[1] * L, z + u[2] * L), V(*u)))
            self.cut(c)
            if kind == "cbore":
                cd, ch = T.CBORE[size]
                self.cut(cylax(cd / 2, (x - u[0], y - u[1], z - u[2]), u, ch + 1.0))
            if kind == "csk":
                cd = T.CSK[size]
                self.cut(cq.Solid.makeCone(cd / 2 + 1.0, 0.0, cd / 2 + 1.0, V(x - u[0], y - u[1], z - u[2]), V(*u)))
        f = dict(kind="drill", hid=hid, axis=axis, d=dd, tool=tool, pts=[list(p) for p in pts], depth=L, through=through,
                 size=size, hole_kind=kind)
        self.features.append(f)
        if kind == "cbore":
            cd, ch = T.CBORE[size]
            self.features.append(dict(kind="cbore", hid=hid, axis=axis, d=cd, depth=ch, tool=cbore_tool,
                                      pts=[list(p) for p in pts], hole_d=dd))
        if kind == "csk":
            self.features.append(dict(kind="csk", hid=hid, axis=axis, d=T.CSK[size], tool=7, pts=[list(p) for p in pts]))
        call = {"tap": "%s x %s deep thread, tap drill %.2f x %s" % (size, thread or "-", dd,
                                                                    "through" if through else "%.1f" % L),
                "clear": "%.1f %s clearance %s" % (dd, size, "through" if through else "x %.1f" % L),
                "cbore": "%.1f through, c'bore %.1f x %.1f (%s SHCS)" % (dd, T.CBORE[size][0], T.CBORE[size][1], size)
                if kind == "cbore" else "",
                "csk": "%.1f through, c'sink 90 deg to %.1f (%s flat head)" % (dd, T.CSK.get(size, 0), size)
                if kind == "csk" else "",
                }.get(kind) or ("%.2f %s %s" % (dd, kind, "through" if through else "x %.1f" % L))
        self.holes.append(dict(id=hid, n=len(pts), kind=kind, size=size, callout=call + ((" - " + note) if note else ""),
                               axis=axis, pts=[[round(c, 2) for c in p] for p in pts]))

    def pocket(self, name, solid, probe, axis="-z", tool=3, kind="pocket", note="", z_top=None):
        """cut a pocket, groove or step (solid) and record it: probe = a point on its floor (part frame); z_top = the
        coordinate (along the axis) where the pocket starts, if not the part's face"""
        self.cut(solid)
        self.features.append(dict(kind=kind, name=name, axis=axis, tool=tool, probe=list(probe), note=note,
                                  z_top=z_top))

    def boss(self, name, probe, z_base, axis="-z", tool=2):
        """material round a boss that stands up from a face: Adaptive outside the boss's top face (probe = a point on
        it, part frame) down to z_base (the face round it, along the axis). The piece solid already has the boss."""
        self.features.append(dict(kind="boss", name=name, axis=axis, tool=tool, probe=list(probe), z_base=z_base))

    def opening(self, name, solid, probe, z_exit, axis="-z", tool=3):
        """a through opening (non-round): profiled round its inside. probe = a point on the entry face next to it;
        z_exit = the coordinate along the axis where it leaves the part (part frame)"""
        self.cut(solid)
        self.features.append(dict(kind="opening", name=name, axis=axis, tool=tool, probe=list(probe), z_exit=z_exit))

    def bore(self, name, r, x, y, z_top, z_bot, axis="-z", tool=2, finish=None):
        """round bore over 10 mm: helix-milled (finish by boring head where noted)"""
        u = UNIT[axis]
        if axis in ("-z", "+z"):
            self.cut(cyl(r, min(z_top, z_bot) - 0.01, max(z_top, z_bot) + 0.01, x, y))
        else:
            raise NotImplementedError
        self.features.append(dict(kind="bore", name=name, axis=axis, tool=tool, r=r, xy=[x, y], z_top=z_top,
                                  z_bot=z_bot, finish=finish))

    def setup(self, up, *, face=None, outline=None, label="", hold="", stock_note="", repeat=1):
        """face: (tool, z_to) in the setup frame; outline: (tool, z_to) adaptive outside of the setup's top face;
        repeat: the same program run this many times (an indexed feature)"""
        n = "ABCDEFG"[len(self.setups)]
        self.setups.append(dict(name="%s_%s" % (self.pid, n), up=up, face=face, outline=outline, label=label,
                                hold=hold, stock_note=stock_note, repeat=repeat))

    def lathe_op(self, what, minutes):
        self.lathe.append((what, round(minutes, 2)))

    # --- summary ------------------------------------------------------------------------------------------------
    def n_holes(self):
        return sum(h["n"] for h in self.holes)

    def record(self):
        bb = self.solid.BoundingBox() if self.solid is not None else None
        return dict(pid=self.pid, mk=self.mk, name=self.name, material=self.material, qty=self.qty, route=self.route,
                    state=self.state, stock=self.stock, stock_pn=self.stock_pn, blank=self.blank, seal=self.seal,
                    pos=self.pos, bbox=[round(v, 2) for v in (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)]
                    if bb else None, volume_cm3=round(self.solid.Volume() / 1000, 2) if self.solid is not None else None,
                    features=self.features, holes=self.holes, setups=self.setups, lathe=self.lathe,
                    manual=self.manual, tol=self.tol, notes=self.notes, changes=self.changes, finish=self.finish,
                    sheet=self.sheet, buy=self.buy, outside=self.outside, n_holes=self.n_holes())


def raster_gcode(region, z_top, z_floor, tool, step=0.6, stepover=0.4):
    """zig-zag raster and a finishing contour for an open pocket (FreeCAD 1.0.2's Pocket, Adaptive and MillFace do not
    clear a floor face that is open to the side): region = shapely polygon of the pocket in the setup's XY; the tool
    centre stays inside region eroded by its radius. Returns G-code lines in the setup frame (tool already loaded)."""
    import shapely
    from shapely.geometry import LineString
    d = T.TOOLS[tool]["d"]
    f = T.feed_mm_min(tool)
    core = region.buffer(-d / 2 - 0.02)
    lines = []
    zs = []
    z = z_top
    while z > z_floor + 1e-6:
        z = max(z - step, z_floor)
        zs.append(z)
    minx, miny, maxx, maxy = core.bounds
    for z in zs:
        y = miny
        k = 0
        while y <= maxy + 1e-9:
            seg = core.intersection(LineString([(minx - 1, y), (maxx + 1, y)]))
            parts = [g for g in getattr(seg, "geoms", [seg]) if not g.is_empty and g.length > 0]
            for g in sorted(parts, key=lambda g: g.coords[0][0], reverse=bool(k % 2)):
                c = list(g.coords) if k % 2 == 0 else list(g.coords)[::-1]
                lines += ["G0 Z%.3f" % (z_top + 2.0), "G0 X%.3f Y%.3f" % c[0], "G1 Z%.3f F%.1f" % (z, f / 2),
                          "G1 X%.3f Y%.3f F%.1f" % (c[-1][0], c[-1][1], f)]
            y += stepover * d
            k += 1
        for ring in [core.exterior] + list(core.interiors):
            c = list(ring.coords)
            lines += ["G0 Z%.3f" % (z_top + 2.0), "G0 X%.3f Y%.3f" % c[0], "G1 Z%.3f F%.1f" % (z, f / 2)]
            lines += ["G1 X%.3f Y%.3f F%.1f" % (x, y_, f) for x, y_ in c[1:]]
    lines.append("G0 Z%.3f" % (z_top + 5.0))
    return lines


def helix_cbore_gcode(pts, d, z_top, z_floor, tool, pitch=0.5, finish=0.1):
    """issue 486: a counterbore of diameter d from z_top to z_floor at each (x, y), helix-milled with `tool` (feeds in
    mm/min, as cam.py's Custom ops take them): a helix down at the roughing radius, a full circle on the floor, then a
    finishing circle at full radius. Climb (G3, counterclockwise inside the hole) throughout."""
    tl = T.TOOLS[tool]
    f = T.feed_mm_min(tool)
    r_f = d / 2 - tl["d"] / 2
    r_r = r_f - finish
    lines = []
    for x, y in pts:
        lines += ["G0 Z%.3f" % (z_top + 5.0), "G0 X%.3f Y%.3f" % (x + r_r, y), "G0 Z%.3f" % (z_top + 1.0),
                  "G1 Z%.3f F%.1f" % (z_top + 0.1, f / 2)]
        z = z_top + 0.1
        while z > z_floor + 1e-9:
            z = max(z - pitch, z_floor)
            lines.append("G3 X%.3f Y%.3f Z%.3f I%.3f J0.000 F%.1f" % (x + r_r, y, z, -r_r, f / 2))
        lines.append("G3 X%.3f Y%.3f I%.3f J0.000 F%.1f" % (x + r_r, y, -r_r, f))
        lines.append("G1 X%.3f Y%.3f F%.1f" % (x + r_f, y, f))
        lines.append("G3 X%.3f Y%.3f I%.3f J0.000 F%.1f" % (x + r_f, y, -r_f, f))
        lines.append("G1 X%.3f Y%.3f F%.1f" % (x + r_f - 0.5, y, f))
        lines.append("G0 Z%.3f" % (z_top + 5.0))
    return lines


def groove_gcode(p0, p1, w, z_top, z_floor, tool, step=0.5, end_in=False):
    """a straight slot of width w from p0 to p1 (setup XY), cut with a smaller end mill in offset passes per step-down
    (two up to 2 tool diameters; #363: more, at most 0.75 D apart, for the 7.0 mm lead grooves, where two left the
    middle 3 mm); end_in: each pass stops D/2 short of p1, so the tool stays inside a slot that ends at p1 (its far
    corners then R D/2: lead_groove_solid()). G-code lines in the setup frame (tool loaded)"""
    d = T.TOOLS[tool]["d"]
    f = T.feed_mm_min(tool)
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    n = math.hypot(dx, dy)
    nx, ny = -dy / n, dx / n
    if end_in:
        p1 = (p1[0] - dx / n * d / 2, p1[1] - dy / n * d / 2)
    off = max(0.0, (w - d) / 2 - 0.02)
    k_ = max(2, math.ceil(2 * off / (0.75 * d)) + 1) if off > 0 else 1
    offs = [-off + 2 * off * i / (k_ - 1) for i in range(k_)] if k_ > 1 else [0.0]
    lines, z = [], z_top
    while z > z_floor + 1e-6:
        z = max(z - step, z_floor)
        for k, o in enumerate(offs):
            a = (p0[0] + nx * o, p0[1] + ny * o)
            b = (p1[0] + nx * o, p1[1] + ny * o)
            if k % 2:
                a, b = b, a
            lines += ["G0 Z%.3f" % (z_top + 2.0), "G0 X%.3f Y%.3f" % a, "G1 Z%.3f F%.1f" % (z, f / 2),
                      "G1 X%.3f Y%.3f F%.1f" % (b[0], b[1], f)]
    lines.append("G0 Z%.3f" % (z_top + 5.0))
    return lines


def lead_groove_solid(r0, r1, w, depth, tool=5):
    """a lead groove along +x from r0 to r1 (the hole's center), w wide, depth up from z 0 (and 1 below), its far
    corners R D/2 as groove_gcode(end_in=True) leaves them with the tool's D"""
    d = T.TOOLS[tool]["d"]
    g = cq.Workplane("XY").box(r1 - r0, w, depth + 1.0, centered=False).translate(V(r0, -w / 2, -1.0))
    return g.edges("|Z and >X").fillet(d / 2 - 0.01).val()


def blank_box(x0, x1, y0, y1, z0, z1):
    return dict(type="box", box=[x0, x1, y0, y1, z0, z1])


def blank_cyl(r, z0, z1):
    return dict(type="cyl", r=r, z=[z0, z1])


def blank_solid(b):
    if b["type"] == "box":
        return box(*b["box"])
    return cyl(b["r"], *b["z"])


# --------------------------------------------------------------------------------------------------------------------
# lathe time estimate (this folder's estimate: feeds and lengths, conservative manual-lathe numbers for 6061)
# --------------------------------------------------------------------------------------------------------------------
def turn_min(d_from, d_to, length, rpm=None, f=0.15, doc=1.5, v=150.0):
    """minutes to turn (or bore) a diameter from d_from to d_to over length: radial passes of doc, feed f mm/rev,
    surface speed v m/min at the larger diameter, +20 % for approach and retract"""
    passes = max(1, math.ceil(abs(d_from - d_to) / 2 / doc))
    rpm = rpm or min(2500.0, 1000 * v / (math.pi * max(d_from, d_to)))
    return 1.2 * passes * length / (f * rpm)


def face_min(d_out, d_in=0.0, passes=1, f=0.12, v=150.0):
    rpm = min(2500.0, 1000 * v / (math.pi * d_out))
    return 1.2 * passes * (d_out - d_in) / 2 / (f * rpm)


def drill_min(d, depth, f=None, v=60.0):
    f = f or min(0.15, 0.025 * d)
    rpm = min(2500.0, 1000 * v / (math.pi * d))
    return 1.5 * depth / (f * rpm)          # x1.5 for pecking


def part_min(d, f=0.04, v=100.0):
    rpm = min(2000.0, 1000 * v / (math.pi * d))
    return 1.3 * d / 2 / (f * rpm)


# ====================================================================================================================
# MK-01 deck plate
# ====================================================================================================================
def lsm_base_taps(model="X-LSM100B-E03"):
    """M3 taps in the deck under a Zaber X-LSM's base slots (ft_vendor: 3.6 wide, 2.75 long, every 20 mm at y +-10), at the
    slots' centers. X-LSM100B (the cube's deck, FT-1V): 8 of its 16 slots, at rc_x0 5, y 82. X-LSM150B (the box's deck,
    FT-1T3): 8 of its 20, at RC150 x0 6.25, y 106"""
    import ft_vendor as VEN
    D = VEN.LSM_MODELS[model]
    if model == "X-LSM100B-E03":
        x0, yr, ks, s0 = P["rc_x0"], P["rc_y"], (0, 2, 5, 7), 9.5 - 78.8
        assert len(D["base_slots"]) == 16
    else:
        x0, yr, ks, s0 = RC150["x0"], RC150["y"], (0, 3, 6, 9), 20.3 - 104.2
        assert len(D["base_slots"]) == 20
    pts = []
    for k in ks:
        x = x0 + (s0 + 20 * k) + 1.375
        pts += [(x, yr + sy) for sy in (-10.0, 10.0)]
    return pts


SHIELD_FOOT_X = (-60.0, 10.0, 80.0)         # MK-12b's foot screws into the cube's deck (fab), at y = rc_y - 31
SHIELD_FOOT_X150 = (-85.0, 6.25, 97.5)      # MK-12's foot (X-LSM150B shield) into the box's deck, at y = RC150 y - 31
DECK_BOX_X = (min(P["deck_box"][0], -181.0), max(P["deck_box"][1], 125.0))   # fab: 306 long, 4 mm longer each end
                                            # than ft_model's first -177..121, so the panel studs' Ø16 nut counterbores
                                            # (6.1 mm from those ends) stay whole; ft_model has drawn 306 since 262e1da


def deck_cutout(t, t3=True):
    """the deck's through cut-out for the overflow cups: the Ø40's (x 20..62, y +-26, as round 3) and, on the box's deck,
    the T3 block's: 11 x 62 about the slot's center, for MK-30's 10.4 x 61 (ft_model: ovf_x +-2, cy +- (ovf_y + 2),
    9 x 61), joined, every corner R4 (a 1/4 in. cutter)"""
    from shapely.geometry import box as sbox
    cy3 = T3["c"][1]
    poly = sbox(P["ovf_x"][0] - 2, -26.0, 62.0, 26.0)
    if t3:
        xo = (T3["ovf_x"][0] + T3["ovf_x"][1]) / 2
        poly = poly.union(sbox(xo - 5.5, cy3 - 31.0, xo + 5.5, cy3 + 31.0))
    poly = poly.buffer(4.0, join_style=1).buffer(-8.0, join_style=1).buffer(4.0, join_style=1)
    pts = [(round(x, 4), round(y, 4)) for x, y in list(poly.exterior.coords)[:-1]]
    sol = cq.Workplane("XY").workplane(offset=-1).polyline(pts).close().extrude(t + 2).val()
    return sol, poly


def mk01():
    """the box's deck (S1 to FT-1; FT-1T3): 306 x 245 x 10 (ft_model 298), on the box's four #10 panel studs"""
    import ft_vendor as VEN
    t = P["deck_t"]
    x0, x1 = DECK_BOX_X
    y0, y1 = YC - P["deck"][1] / 2, YC + P["deck"][1] / 2
    pc = Piece("MK-01", "MK-01", "Box deck plate 306 x 245 (X-LSM150B, both beds, on the panel studs)",
               material="6061-T651", qty=1, route="CNC mill", state="S1",
               stock="1/2 in. 6061-T651 plate (12.7 +0/+0.69), 316 x 255 cut from a 12 x 24 in. sheet; faced to 10.0",
               stock_pn="McMaster 89155K135 (1/2 x 12 x 24 in., read 2026-11-17 in PR 266's mcmaster-parts.csv)",
               blank=blank_box(x0 - 5, x1 + 5, y0 - 5, y1 + 5, -1.35, 11.35),
               pos="part (x, y) = world (x, y); part z 0 = the deck's underside (world z -62.7 in the box)")
    pc.solid = rbox(x0, x1, y0, y1, 0, t, 3.0)
    pc.bore("rod hole", 10.0, 0, 0, t, 0, tool=3)
    cut, _ = deck_cutout(t, t3=True)
    pc.opening("overflow-cup cut-out, both beds (Ø40 and T3)", cut, (40.0, 30.0, t), 0.0, tool=3)
    so = P["so_xy"]
    cx3, cy3 = T3["c"]
    pc.hole("A", "cbore", "M3", [(sx, sy, 0.0) for sx in (-so, so) for sy in (-so, so)], axis="+z", through=True,
            note="Ø40 well block's standoffs (MK-03): M3 x 35 SHCS up through the Macor standoff")
    pc.hole("A2", "cbore", "M3", [(cx3 + a, cy3 + b, 0.0) for a, b in T3["so"]], axis="+z", through=True,
            note="T3 well block's standoffs (MK-24): M3 x 35 SHCS up through the Macor standoff")
    g = P["gland_screw"]
    pc.hole("B", "tap", "M5", [(sx, sy, t) for sx in (-g, g) for sy in (-g, g)], through=True, thread="through",
            note="rod-gland screws from below, inside the gland's face seal; the S1 target stand screws into them from "
                 "above")
    pc.hole("D", "tap", "M3", [(x, y, t) for x, y in lsm_base_taps("X-LSM150B-E03")], through=True, thread="through",
            note="X-LSM150B base: M3 screws down through 8 of its 20 base slots (Zaber STEP, ft_vendor.LSM150)")
    ys = RC150["y"] - 31.0
    pc.hole("E", "tap", "M3", [(x, ys, t) for x in SHIELD_FOOT_X150], through=True, thread="through",
            note="stage-shield foot (MK-12)")
    sx_, sy_ = VEN.SAG["studs"][0] / 2, VEN.SAG["studs"][1] / 2
    studs = [(XC + a * sx_, YC + b * sy_) for a in (-1, 1) for b in (-1, 1)]
    pc.hole("F", "plain", "5.5", [(x, y, t) for x, y in studs], through=True,
            note="the box's four #10 panel studs (4.8): 5.5 through (ft_model 5.6)")
    for k, (x, y) in enumerate(studs):
        pc.bore("stud base c'bore %d, 11 x 4.5 from below" % (k + 1), 5.5, x, y, 0.0, 4.5, axis="+z", tool=3)
        pc.bore("stud nut c'bore %d, 16 x 3.5 from above" % (k + 1), 8.0, x, y, t, t - 3.5, tool=3)
    pc.setup("-Z", face=(1, 1.35), label="bottom up: face, c'bores A, A2 and the stud bases, drill every through hole",
             hold="plate in 6 in. vise jaws on the 316 mm blank's margins (or toe clamps), on parallels")
    pc.setup("+Z", face=(1, t), outline=(2, -0.3), label="top up: face to 10.0, rod hole, cut-out, nut c'bores, "
             "outline through", hold="screwed to a sacrificial plate through holes A, A2 and B (12 screws)")
    pc.tol += ["thickness 10.00 +-0.05; flatness 0.1 over the plate (it carries the stage and both well blocks)",
               "holes A, A2, B, D located +-0.1 from the rod hole (datum); stud holes F +-0.2 (the box's studs: "
               "Saginaw's drawing, 11.25 x 7.25 in.)"]
    pc.changes += ["FT-1T3: the box's deck is its own piece, %.0f x %.0f (ft_model as first drawn 298 x 245, x -177..121): "
                   "4 mm longer each end, because the panel studs' Ø16 nut c'bores sit 6.1 mm from those ends and would "
                   "break out by 1.9 mm (and the Ø11 c'bores from below leave 0.6 mm); fab x %.0f..%.0f, which ft_model "
                   "has drawn since 262e1da" % (x1 - x0, y1 - y0, x0, x1),
                   "on the box's four #10 panel studs: 5.5 through, 11 x 4.5 c'bore from below for the stud's base, 16 "
                   "x 3.5 from above for the nut; no MK-23 clamps, no screws through the floor",
                   "X-LSM150B base taps (8 of its 20 slots, Zaber's STEP) in place of the X-LSM100B's; the shield "
                   "foot's 3 taps at y %.0f under the X-LSM150B shield" % ys,
                   "both blocks' standoff patterns (Ø40: +-33; T3: (+-48, %.1f / %.1f)) and both overflow cut-outs "
                   "joined into one opening, R4 corners" % (cy3 - 40, cy3 + 40),
                   "kept: gland taps through (the S1 target stand screws into them); the cube's M6 holes are on the "
                   "cube's own deck MK-01c"]
    return pc


def mk01_cube():
    """the cube's deck (FT-1V): round 3's 245 x 245 deck, with the X-LSM100B"""
    t = P["deck_t"]
    x0, x1 = XC - P["deck"][0] / 2, XC + P["deck"][0] / 2
    y0, y1 = YC - P["deck"][1] / 2, YC + P["deck"][1] / 2
    pc = Piece("MK-01c", "MK-01", "Cube deck plate 245 x 245 (FT-1V: X-LSM100B, Ø40 only)", material="6061-T651", qty=1,
               route="CNC mill", state="FT-1V",
               stock="1/2 in. 6061-T651 plate (12.7 +0/+0.69), 255 x 255 cut from a 12 x 24 in. sheet; faced to 10.0",
               stock_pn="McMaster 89155K135 (1/2 x 12 x 24 in., read 2026-11-17 in PR 266's mcmaster-parts.csv)",
               blank=blank_box(x0 - 5, x1 + 5, y0 - 5, y1 + 5, -1.35, 11.35),
               pos="part (x, y) = world (x, y); part z 0 = the deck's underside (world z -41.7 in the cube)")
    pc.solid = rbox(x0, x1, y0, y1, 0, t, 3.0)
    pc.bore("rod hole", 10.0, 0, 0, t, 0, tool=3)
    pc.opening("overflow-cup cut-out", rbox(P["ovf_x"][0] - 2, 62, -26, 26, -1, t + 1, 4.0), (40.0, 30.0, t), 0.0,
               tool=3)
    so = P["so_xy"]
    pc.hole("A", "cbore", "M3", [(sx, sy, 0.0) for sx in (-so, so) for sy in (-so, so)], axis="+z", through=True,
            note="well-block standoffs: M3 x 35 SHCS up through the Macor standoff")
    g = P["gland_screw"]
    pc.hole("B", "tap", "M5", [(sx, sy, t) for sx in (-g, g) for sy in (-g, g)], through=True, thread="through",
            note="rod-gland screws from below through MK-14, inside the gland's face seal")
    pc.hole("C", "clear", "M6", [(XC + sx * 112.0, YC + sy * 92.1, t) for sx in (-1, 1) for sy in (-1, 1)],
            through=True, note="M6 x 16 down into MK-14's blind taps")
    pc.hole("D", "tap", "M3", [(x, y, t) for x, y in lsm_base_taps("X-LSM100B-E03")], through=True, thread="through",
            note="X-LSM100B base: M3 screws down through its base slots (Zaber STEP, ft_vendor.LSM); 8 of the 16 slots")
    pc.hole("E", "tap", "M3", [(x, P["rc_y"] - 31.0, t) for x in SHIELD_FOOT_X], through=True, thread="through",
            note="stage-shield foot (MK-12b)")
    pc.setup("-Z", face=(1, 1.35), label="bottom up: face, c'bores, drill every through hole",
             hold="plate in 6 in. vise jaws on the 255 mm blank's margins (or toe clamps), on parallels")
    pc.setup("+Z", face=(1, t), outline=(2, -0.3), label="top up: face to 10.0, rod hole, cut-out, outline through",
             hold="screwed to a sacrificial plate through holes A and B (8 screws)")
    pc.tol += ["thickness 10.00 +-0.05; flatness 0.1 over the plate (it carries the stage and the well block)",
               "holes A, B, D located +-0.1 from the rod hole (datum)"]
    pc.changes += ["FT-1T3: round 3's deck (MK-01) is now the cube's alone (FT-1V keeps the X-LSM100B and the Ø40); the "
                   "box has its own 306 mm deck (MK-01)",
                   "as round 3: 245 mm square, X-LSM100B base taps from Zaber's STEP, 4 x M6 clearance for the cube's "
                   "deck screws, 4 M3 c'bored for the standoffs, gland taps through, 3 M3 for the shield foot"]
    return pc


# ====================================================================================================================
# MK-02 window stack: window ring, retaining flange, inner clamp ring (box), cover-slide holder (base + cover)
# ====================================================================================================================
WR_H, WR_LIP = 12.0, 4.0          # window ring height and lip (model: 10 and 2)
BC_R = 42.0                        # the stack's 8 x M5 bolt circle
TIE_R = 40.0                       # beam-tube tie rods (4 x M4)


def win_groove():
    """face groove under the window for AS568-030 (ID 1.614 x 0.070), sized for vacuum (external pressure): groove ID
    = O-ring ID +0.5 % (Chart 4-3: + 1 %), vacuum width and depth from the 0.070 row"""
    oid, w = AS568["-030"]
    gid = mm(oid) * FACE_ID_FACTOR
    gw = mm(sum(GLANDS["face_070"]["G"]) / 2)
    gd = mm(sum(GLANDS["face_070"]["L"]) / 2)
    return gid / 2, gid / 2 + gw, gd


def base_groove():
    """bottom-face groove of the window ring for AS568-140 (2.237 x 0.103), vacuum sizing"""
    oid, w = AS568["-140"]
    gid = mm(oid) * FACE_ID_FACTOR
    return gid / 2, gid / 2 + mm(sum(GLANDS["face_103"]["G"]) / 2), mm(sum(GLANDS["face_103"]["L"]) / 2)


def mk02_ring():
    pc = Piece("MK-02g", "MK-02", "Window ring Ø100, Ø50.8 seat (cube)", material="6061-T651", qty=1,
               route="CNC mill", state="FT-1V",
               stock="3/4 in. 6061-T651 plate, 106 x 106 square (faced to 12.0)",
               stock_pn="McMaster 89155K155 (3/4 x 12 x 24 in., $211.96 read 2026-11-22 in audit-prices.csv)",
               blank=blank_box(-53, 53, -53, 53, -3.5, 15.55), seal=True,
               pos="part z 0 = ring underside = cube top plate top (world z 270.8)")
    pc.solid = cyl(50.0, 0, WR_H)
    pc.bore("beam aperture", 19.0, 0, 0, WR_H, 0, tool=2)
    pc.pocket("window seat bore", cyl(P["window_d"] / 2 + 0.25, WR_LIP, WR_H + 1), (24.0, 0.0, WR_LIP), tool=3,
              kind="pocket")
    r0, r1, gd = win_groove()
    pc.pocket("window O-ring groove (AS568-030)", ring(r1, r0, WR_LIP - gd, WR_LIP + 0.1), ((r0 + r1) / 2, 0, WR_LIP - gd),
              tool=5, kind="groove", z_top=WR_LIP)
    b0, b1, bd = base_groove()
    pc.pocket("base O-ring groove (AS568-140)", ring(b1, b0, -0.1, bd), ((b0 + b1) / 2, 0, bd), axis="+z", tool=5,
              kind="groove")
    pc.hole("A", "clear", "M5", [(*polar(BC_R, 45 * k), WR_H) for k in range(8)], through=True,
            note="8 x M5 flat-head through flange and ring into MK-13's taps")
    pc.setup("-Z", face=(2, 3.5 - 0.0), outline=(2, -6.0), label="bottom up: face, base O-ring groove, outline half")
    pc.setup("+Z", face=(2, WR_H), outline=(2, 5.5), label="top up: face to 12.0, aperture, seat, window groove, "
             "holes, the outline down to 5.5 (A cut 0-6)", hold="soft jaws on the OD's lower 5 mm")
    pc.tol += ["window seat floor (z 4): flatness 0.01, Ra 0.4 um (Parker Chart 4-3: 16 RMS for gas and vacuum face seals)",
               "base face (z 0): flatness 0.02, Ra 0.4 um (16 RMS), lay circular", "seat bore 51.30 +0.10/0",
               "O-ring grooves: floor Ra 0.8 um (32 RMS), sides Ra 1.6; floor corner radius 0.13-0.38 (.005-.015 in.)"]
    pc.changes += ["height 10 -> 12 and the lip 2 -> 4 mm: a 2 mm lip cannot carry a 1.32 mm deep O-ring groove",
                   "aperture 44 -> 38 mm so the window groove fits inside the 51.3 seat (the scanned beam at the window "
                   "is 26.8 mm across in the box, 16.8 mm in the cube: 5.6 mm margin)",
                   "added: window face groove (AS568-030) and base face groove (AS568-140), both sized for vacuum",
                   "added: 8 x M5 holes on a 84 mm circle (one bolt circle clamps flange, window, ring and lid)",
                   "FT-1T3: the cube's alone (FT-1V); the box has the Ø120 stack for the Ø100 window (MK-02a-e)"]
    return pc


SPIG_R, SPIG_H = P["tube_spigot"]            # the beam tube's locating spigots: outer radius 26.5, 3 tall (v2)
SPIG_W = 1.5                                  # spigot wall (ft_model: tube(sp_r, sp_r - 1.5, ...))


def mk02_flange():
    t = 6.0
    sx, sy = TXC - WXC, TYC - WYC                # spigot center = the cube's tube center, relative to its window: (0, -3)
    pc = Piece("MK-02h", "MK-02", "Window retaining flange Ø100 (cube; beam-tube spigot on top)", material="6061-T651",
               qty=1, route="CNC mill", state="FT-1V", stock="3/8 in. 6061 plate (9.53) faced to 9.0, 106 x 106",
               stock_pn="3/8 in. 6061-T651 plate (PN not read)", blank=blank_box(-53, 53, -53, 53, -0.265, 9.265),
               pos="part z 0 = flange underside = ring top (world z 282.8, cube); the spigot at part "
                   "(%.0f, %.0f) is the beam tube's centre" % (sx, sy))
    sp = ring(SPIG_R, SPIG_R - SPIG_W, t - 0.01, t + SPIG_H, sx, sy)
    pc.solid = cyl(50.0, 0, t).fuse(sp).clean()
    # aperture 38: the spigot's bore comes within 19 mm of the window centre on its +y side, so a 44 aperture would cut
    # it; the scanned beam at the flange is 26.2 across, within 14.8 of the window centre (beam_centre, beam_radius)
    pc.bore("beam aperture 37.6 (from the spigot top)", 18.8, 0, 0, t + SPIG_H, 0, tool=2)
    pc.pocket("window recess (2.2 deep: window + 0.8 mm FKM cushion ring)", cyl(P["window_d"] / 2 + 0.25, -1, 2.2),
              (24.0, 0, 2.2), axis="+z", tool=3)
    pc.boss("beam-tube spigot %.0f x %.1f wall x %.0f tall, centred on the tube (round it: down to the face)"
            % (2 * SPIG_R, SPIG_W, SPIG_H), (sx + SPIG_R - SPIG_W / 2, sy, t + SPIG_H), t, tool=2)
    pc.features.append(dict(kind="pocket", name="inside the spigot, outside the aperture (crescent, down to the face)",
                            axis="-z", tool=3, probe=[sx, sy - SPIG_R + SPIG_W + 1.2, t], note="", z_top=None))
    pc.hole("A", "csk", "M5", [(*polar(BC_R, 45 * k), t) for k in range(8)], through=True,
            note="M5 x 25 (box) / M5 x 20 (cube) flat-head ISO 10642, flush")
    pc.setup("-Z", face=(2, 0.265), label="bottom up: face, window recess")
    pc.setup("+Z", face=(2, t + SPIG_H), outline=(2, -0.3), label="top up: face the spigot top, cut round the spigot "
             "to 6.0, inside it, aperture, c'sinks, outline")
    pc.tol += ["recess depth 2.20 +0.05/0 (sets the cushion's squeeze)",
               "spigot OD %.2f -0.10/0 (the tube's bore is 54): the half-shells slide off it sideways" % (2 * SPIG_R)]
    pc.changes += ["v2: the beam tube's centre section is two half-shells that slide off sideways, so the flange carries "
                   "a %.0f mm spigot inside the tube's bore (ft_model) in place of v1's 60.5 socket and 4 M4 tie rods"
                   % (2 * SPIG_R),
                   "FT-1T3: the cube's alone (FT-1V): the spigot centered on the cube's tube, (%.0f, %.0f) from its "
                   "window (round 3 made this flange for the box's (0, -6))" % (sx, sy),
                   "aperture 44 -> 38 (the window ring's is 38 too): the spigot's bore passes 19 mm from the window "
                   "centre on its +y side",
                   "kept from v1: recess 2.2 mm deep, 8 x M5 countersinks on the 84 mm circle (the model's 6 x M4 flat "
                   "heads at r 40 would have to pass the fab's 8-screw stack)"]
    return pc


def mk02_holder():
    """cover-slide holder split at the slide plane so the slide pocket is a 1.2 mm 2.5D pocket"""
    out = []
    pcb = Piece("MK-02i", "MK-02", "Cover-slide holder base Ø70, Ø44 opening (cube)", material="6061-T651", qty=1,
                route="CNC mill", state="FT-1V", stock="1/4 in. 6061 plate faced to 5.6, 76 x 76",
                stock_pn="1/4 in. 6061 plate (PN not read)", blank=blank_box(-38, 38, -38, 38, 0.0, 6.35),
                pos="part z 5.6 = slide plane; z 0 = holder bottom (world 124.5 box)")
    h = 5.6
    pcb.solid = cyl(35.0, 0, h)
    pcb.bore("aperture", P["cs_id"] / 2, 0, 0, h, 0, tool=2)
    sl = cyl(25.3, h - 1.2, h + 1).fuse(box(0, 40, -25.3, 25.3, h - 1.2, h + 1))
    pcb.cut(sl)
    from shapely.geometry import Point, box as sbox
    # the 1/4 in. cutter (T3) is wider than the 5.3 mm ring between the aperture (r 20) and the pocket wall (r 25.3),
    # so the region keeps only r < 16.8 out: the tool centre runs at r 20.0-22.1 and its edge overhangs the aperture,
    # which is already cut through. (An exclusion at r 19 left no room for the cutter on the -x side, and the voxel
    # check found the back half of the pocket uncut.)
    reg = Point(0, 0).buffer(25.3, 256).union(sbox(0, -25.3, 40.0, 25.3)).difference(Point(0, 0).buffer(16.8, 256))
    pcb.features.append(dict(kind="custom_gcode", name="slide pocket 50.6 x 1.2 deep, open to +x (raster)", axis="-z",
                             tool=3, late=True, gcode=raster_gcode(reg, h, h - 1.2, 3)))
    pcb.hole("A", "clear", "M4", [(*polar(30.0, a), h) for a in (90, 180, 270)], through=True)
    pcb.setup("+Z", face=(2, h), outline=(2, -0.3), label="top up: face, aperture, slide pocket, holes, outline")
    pcb.tol += ["slide pocket depth 1.20 +0.10/0 for a 1.0 mm cover slide"]
    pcb.changes += ["the model's one-piece holder had a 1.2 mm undercut slot; split at the slide plane into a base "
                    "with an open 2.5D pocket and a plain cover, held by the same 3 x M4 screws",
                    "v2: opening 40 -> %.0f (ft_model cs_id); OD 70 and the pocket as v1" % P["cs_id"]]
    zs = P["cs_z"]                                         # slide's lower face above the bed
    # issue 486: the cube's cover reaches the drop tube MK-02f, whose bottom is ft_model's cs_top (zs + 10) less the
    # 2.1 mm mk02_drop() shortens it by, so the cover is (zs + 12.1) - (the base's top, zs + 1.2) = 10.9 tall. It was
    # taken from the box's roof (L_BOX), which #350 moved up, and read 26.7
    hc = round((zs + 10.0 + 2.1) - (zs + 1.2), 2)
    pcc = Piece("MK-02j", "MK-02", "Cover-slide holder cover Ø70 (cube, %.1f tall)" % hc, material="6061-T651", qty=1,
                route="CNC mill", state="FT-1V", stock="1/2 in. 6061 plate faced to %.1f, 76 x 76" % hc,
                stock_pn="1/2 in. 6061 plate (PN not read)",
                blank=blank_box(-38, 38, -38, 38, 0.0, 12.7), pos="part z 0 = the base's top (stacks on the base)")
    pcc.solid = cyl(35.0, 0, hc)
    pcc.bore("aperture", P["cs_id"] / 2, 0, 0, hc, 0, tool=2)
    pcc.hole("A", "clear", "M4", [(*polar(30.0, a), hc) for a in (90, 180, 270)], through=True,
             note="M4 x 20 into the drop tube MK-02f")
    pcc.setup("+Z", face=(2, hc), outline=(2, -0.3), label="top up: face, aperture, holes, outline")
    pcc.changes += ["v2: the holder hangs from the clamp ring with no gap (ft_model cs_top = the ring's underside), so "
                    "the cover is %.1f tall (v1 4.4); opening %.0f" % (hc, P["cs_id"]),
                    "in the cube ft_model hangs the holder 2.1 mm lower under the drop tube (MK-02f): the drop tube is "
                    "made 2.1 mm shorter so round 3's 11.0 cover fits",
                    "FT-1T3: the cube's alone (FT-1V); the box's holder is the Ø120 one for the Ø101.6 slide (MK-02d/e)"]
    pcc.changes += ["issue 486 (settled): %.1f tall, from the cube's drop tube MK-02f (its bottom at ft_model's cs_top "
                    "less 2.1 mm), not the box's roof, which #350 moved up and made this cover read 26.7" % hc]
    return [pcb, pcc]


STK_R = 55.0                       # the box stack's 8 x M3 flat heads (fab; ft_model draws 8 x M4 at r 55.5)
HOLD_R = 55.5                      # the box holder's 4 x M4, about the holder's center
HOLD_A = (155.0, 195.0, 235.0, 265.0)   # on the holder's -x half (its +x half is the slide's entry), between the stack's


def mk02_box():
    """FT-1T3: the box's window stack (S2 on) for Edmund #29-606 (Ø100 x 5 fused silica) and a Ø101.6 x 1.1 cover slide
    (ft_model P['win_t3']): window ring, retaining flange with the beam tube's spigot, inner clamp ring, cover-slide
    holder (base and cover). All Ø120; the box is a purge box (+5-10 mbar argon), so the seals are flat FKM gaskets, not
    the cube stack's vacuum O-ring glands."""
    out = []
    ro, ri = W3["ring_or"], W3["ring_ir"]
    wd, wt = W3["window"]
    hr = wt + 2.5                                   # ring height (ft_model): 2 mm seat floor + window + 0.5
    rs = wd / 2 + 0.25                              # seat bore 100.5
    # --- window ring ---
    pc = Piece("MK-02a", "MK-02", "Window ring Ø120, Ø100.5 seat (box)", material="6061-T651", qty=1, route="CNC mill",
               state="S2", stock="3/8 in. 6061-T651 plate (9.53) faced to %.1f, 126 x 126" % hr,
               stock_pn="3/8 in. 6061-T651 plate (PN not read)", blank=blank_box(-63, 63, -63, 63, -1.0, 8.53),
               seal=True, pos="part z 0 = ring underside = door top (world z %.2f); center at the window center "
                              "(%.1f, %.1f)" % (L_BOX["roof_out"], WX, WY))
    pc.solid = cyl(ro, 0, hr)
    pc.bore("beam aperture %.0f" % (2 * ri), ri, 0, 0, hr, 0, tool=2)
    pc.pocket("window seat %.1f x %.1f deep (window on a 0.8 mm FKM gasket)" % (2 * rs, hr - 2.0),
              cyl(rs, 2.0, hr + 1), ((ri + rs) / 2, 0.0, 2.0), tool=3)
    pc.hole("A", "clear", "M3", [(*polar(STK_R, 45 * k), hr) for k in range(8)], through=True,
            note="8 x M3 x 20 flat heads through flange, ring and door into MK-02c's taps")
    pc.setup("-Z", face=(2, 1.0), label="bottom up: face the base (gasket face)", hold="vise on the blank's margins")
    pc.setup("+Z", face=(2, hr), outline=(2, -0.3), label="top up: face to %.1f, aperture, seat, holes, outline through"
             % hr, hold="screwed to a sacrificial plate through holes A")
    pc.tol += ["seat floor (z 2): flatness 0.02, Ra 0.8 um (the window and its gasket rest on it)",
               "seat bore %.2f +0.10/0 (Edmund #29-606 is Ø100; its tolerance not read)" % (2 * rs),
               "base face: flatness 0.05 (a flat FKM gasket or RTV on the door)"]
    pc.changes += ["FT-1T3 (new): ft_model's Ø120 ring with a Ø100 seat, %.1f tall, Ø90 aperture (the beam needs r 37.2 "
                   "about the window center at the door: 7.8 mm margin)" % hr,
                   "seals: 0.8 mm FKM flat gaskets under the window and under the flange's 0.7 recess, and one under the "
                   "ring on the door (bought, knife-cut): the box is a purge box; the cube's stack keeps its glands",
                   "8 x M3 flat heads at r %.0f (ft_model's first M4 at r 55.5, whose 9.2 c'sink breaks the Ø120 rim, M3 at r 55 since 262e1da; see "
                   "MK-02b)" % STK_R]
    out.append(pc)
    # --- retaining flange with the beam tube's spigot (ft_model d82410f: everything that meets the tube is about its center) ---
    t = 6.0
    sp_r, sp_h = W3["spigot_lo"]                    # Ø91 x 3 spigot (1.5 wall) about the tube's center
    fl_ir = W3["flange_ir"]                         # the flange bored Ø88 about the tube's center: Ø88 from the window up
    sx, sy = TXB - WX, TYB - WY                     # (0, -3.5): the tube's center from the window's
    pc = Piece("MK-02b", "MK-02", "Window retaining flange Ø120 (box; Ø%.0f bore and Ø%.0f spigot about the beam tube)"
               % (2 * fl_ir, 2 * sp_r), material="6061-T651", qty=1, route="CNC mill", state="S2",
               stock="1/2 in. 6061-T651 plate (12.7) faced to %.1f, 126 x 126" % (t + sp_h),
               stock_pn="McMaster 89155K135 (1/2 x 12 x 24 in.)", blank=blank_box(-63, 63, -63, 63, -1.85, t + sp_h + 1.85),
               pos="part z 0 = flange underside = ring top (world z %.2f); the bore and the spigot are about part "
                   "(%.1f, %.1f), the beam tube's center" % (L_BOX["roof_out"] + hr, sx, sy))
    sp = ring(sp_r, sp_r - 1.5, t - 0.01, t + sp_h, sx, sy)
    pc.solid = cyl(ro, 0, t).fuse(sp).clean()
    pc.bore("bore Ø%.0f about the tube's center, through the spigot and the flange" % (2 * fl_ir), fl_ir, sx, sy,
            t + sp_h, 0, tool=2)
    pc.pocket("window recess Ø%.1f x 0.7 (window's top gasket)" % (2 * rs), cyl(rs, -1, 0.7), (sx, sy - fl_ir - 1.0, 0.7),
              axis="+z", tool=3)
    pc.boss("beam-tube spigot Ø%.0f x 1.5 wall x %.0f tall, centered on the tube (round it: down to the face)"
            % (2 * sp_r, sp_h), (sx + sp_r - 0.75, sy, t + sp_h), t, tool=2)
    pc.hole("A", "csk", "M3", [(*polar(STK_R, 45 * k), t) for k in range(8)], through=True,
            note="M3 x 20 flat-head ISO 10642, flush (the tube's half-shells slide off over them)")
    pc.setup("-Z", face=(2, 1.85), label="bottom up: face, window recess")
    pc.setup("+Z", face=(2, t + sp_h), outline=(2, -0.3), label="top up: face the spigot top, cut round the spigot "
             "to 6.0, the bore through, c'sinks, outline", hold="screwed down through holes A to a sacrificial plate")
    need = M.beam_need_r("FT-1", L_BOX["roof_out"] + hr, (TXB, TYB))
    rim = rs - 0.25 - (fl_ir + abs(sy))             # the window's seat left under the bore at -y
    csk_r = 6.9 / 2                                 # M3 flat head's c'sink
    to_sp = min(math.hypot(STK_R * math.cos(math.radians(45 * k)) - sx, STK_R * math.sin(math.radians(45 * k)) - sy)
                for k in range(8)) - sp_r - csk_r
    pc.tol += ["recess depth 0.70 +0.05/0 (sets the gaskets' squeeze: 1.6 mm of FKM to 1.2)",
               "spigot OD %.2f -0.10/0 (the half-shells' counterbore is Ø%.0f); bore and spigot concentric within 0.05"
               % (2 * sp_r, 2 * W3["tube_cb"][0])]
    pc.changes += ["FT-1T3 (new): ft_model's Ø120 x 6 flange about the window's center",
                   "d82410f (ft_model, answering this fab's question on 262e1da's Ø90 about the window's center, whose "
                   "aperture undercut the spigot over 227 deg and ran 1.0 mm past the tube's outside at +y): bored "
                   "Ø%.0f about the tube's center (%.1f mm off the window's), with a Ø%.0f x 1.5 wall x %.0f spigot "
                   "about it, so the bore is Ø%.0f from the window up and the spigot sits on the flange all round. The "
                   "bore and the spigot are cut in the one top setup, about the one center" % (2 * fl_ir, -sy, 2 * sp_r,
                                                                                            sp_h, 2 * fl_ir),
                   "the window keeps a %.1f mm seat under the bore at -y; beam_need_r about the tube's center at the "
                   "flange: r %.1f, %.1f mm margin (ft_model: +2.09 mm to 2w at pivot 439)" % (rim, need, fl_ir - need),
                   "8 x M3 flat heads at r %.0f about the window: ft_model's first M4 at r 55.5 needed a 9.2 c'sink, "
                   "0.1 mm past the Ø120 rim; M3's 6.9 leaves 1.5 mm to the rim and %.1f mm to the spigot's foot "
                   "(ft_model has M3 at r 55 since 262e1da)" % (STK_R, to_sp)]
    out.append(pc)
    # --- inner clamp ring (under the door) ---
    pc = Piece("MK-02c", "MK-02", "Inner clamp ring Ø120 (box)", material="6061-T651", qty=1, route="CNC mill",
               state="S2", stock="1/4 in. 6061 plate (6.35) faced to 6.0 on top, 126 x 126",
               stock_pn="1/4 in. 6061 plate (PN not read)", blank=blank_box(-63, 63, -63, 63, 0.0, 6.35),
               pos="part z 0 = underside (world z %.2f), top against the door; center at the window's" % (L_BOX["roof_in"] - 6))
    t = 6.0
    pc.solid = cyl(ro, 0, t)
    pc.bore("aperture %.0f" % (2 * ri), ri, 0, 0, t, 0, tool=2)
    pc.hole("A", "tap", "M3", [(*polar(STK_R, 45 * k), t) for k in range(8)], through=True, thread="through (6)",
            note="the window stack's 8 x M3 x 20 flat heads")
    hx, hy = CSX - WX, CSY - WY                     # the holder's center from the window's: (0, 3.5)
    pc.hole("B", "tap", "M4", [(hx + HOLD_R * math.cos(math.radians(a)), hy + HOLD_R * math.sin(math.radians(a)), t)
                               for a in HOLD_A], through=True, thread="through", note="cover-slide holder (4 x M4 x 25)")
    pc.setup("+Z", face=(2, t), outline=(2, -0.3), label="top up: face, aperture, holes, outline",
             hold="screwed to a sacrificial plate through holes A")
    pc.changes += ["FT-1T3 (new): ft_model's Ø120 x 6 ring with the Ø90 aperture; 8 x M3 taps for the stack, 4 x M4 taps "
                   "for the holder on its -x half (the slide enters from +x)"]
    out.append(pc)
    # --- cover-slide holder: base (slide pocket) and cover ---
    cs_ri = W3["cs_id"] / 2
    sl_d, sl_t = W3["slide"]
    pr_ = sl_d / 2 + 0.3                            # pocket radius 51.1 (ft_model: slide + 0.3)
    pd = sl_t + 0.2                                 # pocket depth 1.2 (1.3 for the 1.1 mm slide drawn until #348)
    hb = 4.4 + pd                                   # base 5.6: the slide's lower face 4.4 above the holder's bottom
    ho = 60.0                                       # fab: Ø120 (ft_model Ø112, whose 4.9 mm rim outside the pocket can't
                                                    # take a screw)
    pcb = Piece("MK-02d", "MK-02", "Cover-slide holder base Ø120, Ø%.0f opening (box; slide pocket Ø%.1f)"
                % (2 * cs_ri, 2 * pr_), material="6061-T651", qty=1, route="CNC mill", state="S2",
                stock="1/4 in. 6061 plate (6.35) faced to %.1f, 126 x 126" % hb, stock_pn="1/4 in. 6061 plate (PN not read)",
                blank=blank_box(-63, 63, -63, 63, 0.0, 6.35),
                pos="part z %.1f = top (slide pocket's mouth); z 0 = holder bottom (world %.1f); center at the holder's "
                    "(%.1f, %.1f)" % (hb, P["cs_z"] - 4.4, CSX, CSY))
    pcb.solid = cyl(ho, 0, hb)
    pcb.bore("opening %.0f" % (2 * cs_ri), cs_ri, 0, 0, hb, 0, tool=2)
    pcb.cut(cyl(pr_, hb - pd, hb + 1).fuse(box(0, ho + 5, -pr_, pr_, hb - pd, hb + 1)))
    from shapely.geometry import Point, box as sbox
    d3 = T.TOOLS[3]["d"]
    reg = Point(0, 0).buffer(pr_, 256).union(sbox(0, -pr_, ho + 8.0, pr_)).difference(
        Point(0, 0).buffer(cs_ri - d3 / 2 + 0.5, 256))
    pcb.features.append(dict(kind="custom_gcode", name="slide pocket %.1f x %.1f deep, open to +x (raster)" % (2 * pr_, pd),
                             axis="-z", tool=3, late=True, gcode=raster_gcode(reg, hb, hb - pd, 3)))
    hp = [(HOLD_R * math.cos(math.radians(a)), HOLD_R * math.sin(math.radians(a))) for a in HOLD_A]
    pcb.hole("A", "clear", "M4", [(x, y, hb) for x, y in hp], through=True)
    pcb.setup("+Z", face=(2, hb), outline=(2, -0.3), label="top up: face, opening, slide pocket, holes, outline",
              hold="screwed to a sacrificial plate through holes A")
    pcb.tol += ["slide pocket depth %.2f +0.10/0 for the %.1f mm slide (Ø%.1f, Esco P140040; parts.csv L8b)"
                % (pd, sl_t, sl_d)]
    pcb.changes += ["FT-1T3 (new): split at the slide plane as round 2's holder: a base with an open %.1f mm pocket and a "
                    "plain cover, Ø%.0f opening (ft_model)" % (pd, 2 * cs_ri),
                    "Ø120, not ft_model's first Ø112 (Ø120 since 262e1da): outside the Ø102.2 pocket ft_model's ring is 4.9 mm wide, too narrow for "
                    "a screw; the 4 x M4 sit at r %.1f (2.2 mm to the pocket, 2.3 mm to the rim) at %s deg about the "
                    "holder's center, 3.5 mm behind the window's (1d1b944): there the clamp ring's taps keep 1.3 mm or "
                    "more to its Ø120 rim and 5.8 mm or more to the stack's M3" % (HOLD_R, "/".join("%.0f" % a for a in HOLD_A))]
    pcb.changes += ["#348: the slide pocket %.1f deep and the base %.1f thick, for the 1.0 mm slides bought (Esco "
                    "P140040; parts.csv L8b), not the 1.1 drawn before (1.3 and 5.7)" % (pd, hb)]
    out.append(pcb)
    hc = round((L_BOX["roof_in"] - 6.0) - (P["cs_z"] + pd), 2)    # from the base's top
    # issue 486 (settled): the cover is the model's height, 26.6, from 1-1/4 in. plate faced both sides. The holder
    # hangs from the clamp ring MK-02c, which ft_model puts under the door's inner face since #350, and the slide
    # stays at cs_z; a shorter cover would move the slide or need a spacer. Screws: M4 x 40 SHCS with a 2.5 mm spacer
    # (or three M4 washers) under each head, up through the base (5.6) and the cover (26.6): 40 - 32.2 - 2.5 = 5.3 mm
    # in MK-02c's 6.0 mm thread, 0.7 short of the door (ISO 4762's +-0.5 on the length leaves 0.2)
    m4_len, m4_sp = 40.0, 2.5
    m4_eng = m4_len - (hb + hc) - m4_sp
    blank_t = mm(1.25)
    pcc = Piece("MK-02e", "MK-02", "Cover-slide holder cover Ø120 (box, %.1f tall)" % hc, material="6061-T651", qty=1,
                route="CNC mill", state="S2", stock="1-1/4 in. 6061-T651 plate (31.75), 126 x 126, faced both sides to "
                                                  "%.1f" % hc,
                stock_pn="1-1/4 in. 6061-T651 plate, 6 x 6 in. or larger (PN not read)",
                blank=blank_box(-63, 63, -63, 63, -(blank_t - hc) / 2, hc + (blank_t - hc) / 2),
                pos="part z 0 = the base's top (stacks on the base)")
    pcc.solid = cyl(ho, 0, hc)
    pcc.bore("opening %.0f" % (2 * cs_ri), cs_ri, 0, 0, hc, 0, tool=2)
    pcc.hole("A", "clear", "M4", [(x, y, hc) for x, y in hp], through=True,
             note="M4 x %.0f SHCS with a %.1f mm spacer under the head, up through the base and this cover into MK-02c: "
                  "%.1f mm of thread in its 6.0" % (m4_len, m4_sp, m4_eng))
    pcc.setup("-Z", face=(2, 0.0), label="bottom up: face the bottom (the base's seat)",
              hold="vise on the blank's edges, on parallels")
    pcc.setup("+Z", face=(2, hc), outline=(2, -0.3), label="top up: face to %.1f, opening, holes, outline" % hc,
              hold="toe clamps on the blank's corners, then screwed to a sacrificial plate through holes A")
    pcc.tol += ["height %.2f +-0.10; top and bottom parallel within 0.05 (the slide's height under the clamp ring)" % hc]
    pcc.changes += ["FT-1T3 (new): the holder hangs from the clamp ring (ft_model cs_top = the ring's underside), so the "
                    "cover is %.1f tall; Ø120 and Ø%.0f as the base" % (hc, 2 * cs_ri)]
    pcc.changes += ["#348: 0.1 taller, as the base's top drops 0.1 with the 1.0 mm slide's pocket",
                    "issue 486 (settled): %.1f tall, the model's height (ft_model puts the box's roof on the door's "
                    "inner face since #350, so the clamp ring is 15.7 mm higher than when the cover was 10.9). From "
                    "1-1/4 in. plate faced both sides (two setups; it is no longer a 1/2 in. flat plate). The 4 x M4 "
                    "become M4 x %.0f SHCS with a %.1f mm spacer under each head (were M4 x 25, which reach only with "
                    "the 10.9 cover): %.1f mm of thread in MK-02c's 6.0" % (hc, m4_len, m4_sp, m4_eng)]
    out.append(pcc)
    return out


# ====================================================================================================================
# MK-03 well block (+ Macor standoffs)
# ====================================================================================================================
D25_FL_R, D25_FL_A = 26.0, (90.0, 180.0, 270.0)   # the Ø25 sleeve's flange screws (fab; ft_model r 21.5 at 90/210/330)


def mk03():
    bw, bd, bh = P["well"]
    pc = Piece("MK-03", "MK-03", "Well block, 40.00 H7 bore", material="6061-T6511", qty=1, route="CNC mill",
               state="FT-0", stock="6061 bar 1-3/4 x 3-1/2 in. (44.45 x 88.9) sawn 84 long",
               stock_pn="6061 rectangular bar 1-3/4 x 3-1/2 in. (PN not read)",
               blank=blank_box(-42, 42, -44.45, 44.45, -2.2, 42.25), seal=False,
               pos="part (x, y) = world (x, y); part z 0 = block underside (world z -40 box, -19 cube)")
    pc.solid = box(-bw / 2, bw / 2, -bd / 2, bd / 2, 0, bh)
    pc.bore("40.00 H7 bore, top half (rough by helix; finish with a boring head)", P["bore"] / 2, 0, 0, bh, bh / 2 - 0.5,
            tool=2, finish="boring head to 40.000-40.025, Ra 0.8")
    pc.bore("40.00 H7 bore, bottom half (rough by helix from below)", P["bore"] / 2, 0, 0, 0.0, bh / 2 + 0.5, axis="+z",
            tool=2)
    x0, x1 = P["ovf_x"]
    oy = P["ovf_y"]
    sl = slot_xy(x0, x1, -oy, oy, -1, bh + 1)
    pc.opening("overflow slot 7 x 44 (top half)", sl, (x1 + 3.0, 0, bh), bh / 2 - 0.5, tool=3)
    pc.features.append(dict(kind="opening", name="overflow slot (bottom half)", axis="+z", tool=3,
                            probe=[x1 + 3.0, 0, 0.0], z_exit=bh / 2 + 0.5))
    hd, hdep = P["heater_hole"]
    pc.hole("A", "plain", "%.1f" % hd, [(-bw / 2, sy, bh / 2) for sy in P["blk_heaters"]], axis="+x", depth=hdep,
            note="block heaters, %g x %g mm cartridges (24 V 50 W): drill %.1f x %g" % (P["heater_d"], P["heater_l"], hd,
                                                                                      hdep))
    pc.hole("B", "plain", "2.0", [(-bw / 2, 0.0, bh - 8.0)], axis="+x", depth=15.0,
            note="block thermocouple, 1/16 in. sheath, 8 mm under the top, between the heaters (model: 1.6)")
    so = P["so_xy"]
    pc.hole("C", "tap", "M3", [(sx, sy, 0.0) for sx in (-so, so) for sy in (-so, so)], axis="+z", depth=8.0,
            thread="6", note="Macor standoffs (screws from under the deck)")
    pc.hole("D", "tap", "M3", [(sx, -33.5, bh) for sx in (-27.0, 27.0)], depth=8.0, thread="6", note="slot nozzle")
    pc.hole("E", "tap", "M3", [(sx, 33.5, bh) for sx in (-29.5, 29.5)], depth=8.0, thread="6",
            note="exhaust collector")
    pc.hole("F", "tap", "M3", [(*polar(D25_FL_R, a), 0.0) for a in D25_FL_A], axis="+z", depth=8.0, thread="6",
            note="the Ø25 sleeve's flange (MK-29a) from below; used only with the Ø25 swap (FT-1T3)")
    pc.setup("+Z", face=(2, bh), outline=(2, bh / 2 - 1.0), label="top up: face, outline to mid-height, bore, "
                                                                      "slot half, top holes")
    pc.setup("-Z", face=(2, 0.0), outline=(2, -(bh / 2 + 1.0)), label="bottom up: face to 40.00, outline, slot half, "
                                                                       "standoff taps, the Ø25 flange's taps")
    pc.setup("-X", label="-X face up: four heater holes and the thermocouple hole", hold="vise on the faced Y faces")
    pc.tol += ["bore 40.000 +0.025/0 (H7), cylindricity 0.01, Ra 0.8 um; perpendicular to the top face within 0.02",
               "top face (powder plane): flatness 0.02, Ra 0.8; height 40.00 +-0.02; bore edge sharp (0.1 max)",
               "heater holes 6.10 +0.05/0: a 6 mm cartridge heater wants 0.05-0.1 mm diametral clearance"]
    pc.changes += ["v2: four 6.1 x 21 heater holes from the -x face at y -30, -15, 15, 30 (v1: two 6.40 x 40); the "
                   "thermocouple hole comes from -x too, 8 mm under the top at y 0 (v1: from +y), so the +Y setup goes "
                   "(3 setups, v1 4); it clears the heaters by 11 mm in y and 8 mm in z, and the bore by 5 mm",
                   "thermocouple hole 2.0 for the 1/16 in. (1.59) sheath (model 1.6: a press fit)",
                   "overflow slot drawn with full-round ends (R3.5): cut from both faces with a long 1/4 in. cutter",
                   "added: 4 M3 for the standoffs, 2 M3 for the nozzle, 2 M3 for the collector",
                   "FT-1T3: 3 more M3 from below at r %.0f (%s deg) for the Ø25 sleeve's flange (MK-29a). ft_model puts "
                   "them at r 21.5, where an M3 thread breaks into the Ø40 bore (r 20)" % (D25_FL_R, ", ".join(
                       "%.0f" % a for a in D25_FL_A))]
    mac = Piece("MK-03s", "MK-03", "Macor standoffs (4)", material="Macor (from H4's 5/16 in. rod)", qty=4,
                route="lathe (carbide, slow) or diamond saw + drill", state="FT-0",
                stock="McMaster 8489K75 Macor rod, 5/16 in. x 6 in. (parts.csv H4)", stock_pn="McMaster 8489K75",
                blank=blank_cyl(mm(5 / 16) / 2, -0.5, 13.2))
    mac.solid = ring(mm(5 / 16) / 2, T.CLEAR["M3"] / 2, 0, P["so_l"])
    mac.lathe_op("part off at 13.2 (slow feed, carbide; Macor dust: wet), each", 3.0)
    mac.lathe_op("face both ends to 12.70 +-0.02, each", 2.5)
    mac.lathe_op("drill 3.4 through (carbide, 0.02 mm/rev, pecking), each", 2.5)
    mac.tol += ["length 12.70 +-0.02 (four alike within 0.01, so the block sits level)"]
    mac.changes += ["ft_model draws Ø6.35 (so_d); the H4 rod is 5/16 in. (7.94): set so_d = 7.94 or turn them down",
                    "drilled 3.4 for an M3 304 screw from under the deck. The four screws add ~3 W of conduction at "
                    "200 C (estimate: 304, 7 mm2, 23 mm path); titanium M3 screws would cut that to ~1.2 W"]
    mac.finish = "as cut; no chips left in the bore"
    return [pc, mac]


# ====================================================================================================================
# MK-04 heater plate, MK-05 substrates
# ====================================================================================================================
SOCKET_D = 12.95
LG_TOOL = 3             # #363: the 7.0 mm lead grooves (MK-04, MK-25) with the 1/4 in. end mill, their far corners R3.2
MK04_SCREW_A = 90.0     # MK-04's set screw, deg in the plate frame (grooves at 30, 150, 270): the rods' dimple angle


def mk04():
    D, H = P["plate_d"], P["hp_t"]
    hd, hdep = P["heater_hole"]
    gw, gd = P["lead_groove"]
    pc = Piece("MK-04", "MK-04", "Heater plate", material="6061-T6511", qty=1, route="lathe + CNC mill", state="FT-0",
               stock="6061 round bar 1-3/4 in. (44.45) sawn 30 long",
               stock_pn="McMaster 1610T family (6061 rod, length chosen on the page; 1610T27 is the 3-1/4 in. size "
                        "in plate-materials.csv); 1-3/4 in. suffix not read",
               blank=blank_cyl(mm(1.75) / 2, -3.0, H + 3.0),
               pos="part z 0 = plate underside (world z -30 at the start of a build, box)")
    turned = cyl(D / 2, 0, H)
    rz0 = H - 7.0
    turned = turned.cut(ring(D / 2 + 1, D / 2 - P["rope"], rz0, rz0 + P["rope"]))
    turned = turned.cut(cyl(SOCKET_D / 2, -0.1, P["socket"]))
    turned = turned.cut(cq.Solid.makeCone(SOCKET_D / 2, 0, SOCKET_D / 2 / math.tan(math.radians(59)),
                                          V(0, 0, P["socket"]), V(0, 0, 1)))
    pc.solid = turned
    pc.pre = turned
    r = P["heater_r"]
    pc.hole("A", "plain", "%.1f" % hd, [(*polar(r, a), 0.0) for a in (30.0, 150.0)], axis="+z", depth=hdep,
            note="plate heaters, %g x %g mm cartridges, leads out of the bottom into the grooves" % (P["heater_d"],
                                                                                                  P["heater_l"]))
    pc.hole("B", "plain", "2.0", [(*polar(r, 270.0), 0.0)], axis="+z", depth=hdep,
            note="plate thermocouple, 1/16 in. sheath (model 1.6; 10 x D: parabolic drill)")
    # lead grooves in the underside, each hole to the socket (ft_model lead_groove): cut after the holes, in the bottom-up
    # setup (setup frame = (x, -y, -z)); #363: the 7.0 mm width with the 1/4 in. cutter (T3) in two passes, 1.75 a step
    # (the 2 mm cutter took two passes for the 3 mm width)
    for k, a in enumerate((30.0, 150.0, 270.0)):
        p0 = polar(SOCKET_D / 2 - 1.0, a)
        p1 = polar(r, a)
        g = lead_groove_solid(SOCKET_D / 2 - 1.5, r, gw, gd, tool=LG_TOOL)
        pc.cut(g.rotate(V(0, 0, 0), V(0, 0, 1), a))
        pc.features.append(dict(kind="custom_gcode", name="lead groove %d, %.0f x %.1f deep, socket to the %s hole"
                                % (k + 1, gw, gd, "heater" if k < 2 else "thermocouple"), axis="+z", tool=LG_TOOL,
                                late=True, gcode=groove_gcode((p0[0], -p0[1]), (p1[0], -p1[1]), gw, 0.0, -gd, LG_TOOL,
                                                              step=gd / 2, end_in=True)))
    pc.hole("C", "tap", "M2", [(*polar(17.1, 90 + 120 * k), H) for k in range(3)], depth=3.5, thread="3.0",
            note="substrate screws; 0.5 mm above the rope groove: do not deepen")
    # the set screw at 90 deg, between the heater grooves (30, 150): at 0 deg the 7.0 x 3.5 grooves (6bffdcbe) left 0.25
    # mm between its drill and the 30 deg groove; here 2.2
    pc.hole("D", "tap", "M3", [(*polar(D / 2, MK04_SCREW_A), 5.0)], axis="-y", depth=13.0,
            thread="9 (set screw M3 x 8 dog point, sunk 1 mm below the OD)",
            note="holds the rod: the dog point enters a 2.5 hole in the rod; at 90 deg, between the heater holes' grooves")
    pc.lathe_op("face, turn 39.80 x 26 (from 44.45)", face_min(44.45) + turn_min(44.45, D, 26))
    pc.lathe_op("rope groove 3 x 3 (3 mm grooving tool)", 1.2 * 3 / (0.05 * 1000) * 3)
    pc.lathe_op("drill 12 + bore the rod socket 12.95 x 8", drill_min(12.0, 10) + turn_min(12.0, SOCKET_D, 8))
    pc.lathe_op("part off; face to %.2f in a soft-jaw second op" % H, part_min(44.45) + face_min(D) + 3.0)
    pc.setup("-Z", label="bottom up in a 5C collet block: heater and thermocouple holes, three lead grooves",
             hold="5C collet block")
    pc.setup("+Z", label="top up in the collet block: 3 x M2", hold="5C collet block")
    pc.setup("+Y", label="collet block on its side: radial M3 set-screw hole (at 90 deg)", hold="5C collet block, side")
    pc.tol += ["OD 39.80 0/-0.025 (with the 40.000-40.025 bore: 0.200-0.250 mm diametral clearance)",
               "top face flatness 0.02, Ra 1.6; parallel to the bottom within 0.03; length %.2f +-0.05" % H,
               "rod socket 12.95 +0.05/0 x 8.0", "heater holes %.2f +0.05/0" % hd]
    pc.changes += ["v2: %.0f mm thick (v1 28); two %.1f x %g heater holes for %g x %g mm cartridges at r %.1f (v1 6.40 for "
                   "1/4 in.); three %g x %g lead grooves in the underside from the holes to the socket (ft_model)"
                   % (H, hd, hdep, P["heater_d"], P["heater_l"], r, gw, gd),
                   "kept from v1: rod socket 12.95 (model 12.8) with an M3 dog-point set screw, now at z 5 (clear of "
                   "the grooves); thermocouple hole 2.0 (model 1.6); 3 x M2 x 3 for the substrate",
                   "#363: the lead grooves 7.0 x 3.5 (were 3.0 x 2.5: a KT-CP0013's two Ø3.08 sleeved leads side by "
                   "side). At 0 deg the set screw's drill came within 0.25 mm of the 30 deg groove, so it moves to 90 "
                   "deg, between the two heater grooves (2.2 mm); the rods' notches are re-indexed from its dimple"]
    pc.finish = "6061 as machined; top face Ra 1.6"
    return pc


# issue 451 (analysis/optics/back-reflection, second study): a glass-bead-blasted powder face returns 0.05 W into the
# fiber core (0.4 W in 1 % of spots) over the T3 plate at 400 W; an as-faced one with its marks along x returns 4 W, and
# 22 W in 1 % of spots, and a polished one up to 276 W near the lens axis. What counts is the slope: an RMS slope of
# 0.3 rad or more (0.2 along one profile, Rdq) keeps it under 0.25 W; a light blast at 0.05-0.1 rad gives 3-10 W bursts
# (sim/run_sensitivity.py)
SUB_BLAST_TOL = ("top face: glass-bead blast after the final facing (fine beads, about 2-3 bar, until the face is evenly "
                 "matte with no facing marks left: Ra about 1.5-3 um, and if a profilometer is at hand an RMS slope "
                 "Rdq of 0.2 (11 deg) or more); flatness 0.02 measured after blasting")
SUB_BLAST_FINISH = ("6061: deburr, break edges 0.2-0.5 x 45 deg; top face glass-bead blasted after its final facing "
                    "(issue 451), the rest as machined, Ra 3.2 um")
SUB_BLAST_CHANGE = ("issue 451: top face glass-bead blasted after facing (was as faced Ra 1.6), so it scatters the "
                    "beam instead of returning it to the fiber; blast again after each skim")


def mk05():
    D, H = P["plate_d"], P["sub_t"]
    pc = Piece("MK-05", "MK-05", "Substrate discs (10)", material="6061-T6511", qty=10, route="lathe + CNC mill",
               state="FT-0", stock="6061 round bar 1-3/4 in., one 100 mm length makes ten discs",
               stock_pn="McMaster 1610T family, 1-3/4 in. (suffix not read)", blank=blank_cyl(mm(1.75) / 2, -0.4, 6.4),
               pos="part z 0 = disc underside")
    turned = cyl(D / 2, 0, H)
    pc.pre = turned
    pc.solid = turned
    pc.hole("A", "csk", "M2", [(*polar(17.1, 90 + 120 * k), H) for k in range(3)], through=True,
            note="M2 x 4 flat head ISO 10642; heads 0.1-0.2 below the top")
    pc.lathe_op("turn 39.80 x 70 once for ten discs (from 44.45)", turn_min(44.45, D, 70) / 10)
    pc.lathe_op("face + chamfer + part off at 6.4, each", face_min(D) + part_min(D))
    pc.lathe_op("second op: face to 6.00 in soft jaws, each", face_min(D) + 1.5)
    pc.setup("+Z", label="top up, ten at a time in a fixture plate with ten 39.85 pockets", hold="fixture plate (FX-1)")
    pc.tol += ["OD 39.80 0/-0.025; thickness 6.00 +-0.03; top face flatness 0.02 (powder layer reference)",
               SUB_BLAST_TOL]
    pc.changes += ["none: the 3 x M2 countersinks at r 17.1 are the model's", SUB_BLAST_CHANGE]
    pc.finish = SUB_BLAST_FINISH
    return pc


# ====================================================================================================================
# MK-06 rods, MK-07 gland, MK-17 collar (bought)
# ====================================================================================================================
def rod_length(L):
    return P["socket"] + L["rod_vis"]


# FT-1T3: each bed has its own plate-and-rod (the plate's leads are potted in the rod), so the box has three rods: the
# Ø40's (MK-06a, 3 notches, 6 wires), the T3's (MK-06c: a notch under each of MK-25's five lead grooves, 10 wires) and
# the Ø25's (MK-06d: its heater and thermocouple sit on the axis over the socket, so no notches; 4 wires). Notch and
# dimple angles in the rod's frame (dimple_a: where the plate's set screw is). The Ø40's rod is in the plate's frame
# (#363: MK-04's set screw, so the dimple, at 90 deg; the notches under the grooves at 270/30/150, as mp_model swaps it
# in unturned); the T3's and Ø25's keep the dimple at 0 deg.
ROD_NOTCH_BELOW = 3.0   # the notches start this far below the socket mouth (#364; was 1.0)
ROD_BED = {"d40": dict(notch_a=(270.0, 30.0, 150.0), dimple_a=MK04_SCREW_A, wires=6),
           "t3": dict(notch_a=tuple(sorted(round((math.degrees(math.atan2(T3["c"][1] + b, a)) - 270.0) % 360.0, 1)
                                           for a, b in tuple(T3["hp_heaters"]) + (T3["hp_tc"],))), dimple_a=0.0,
                      wires=10),
           "d25": dict(notch_a=(), dimple_a=0.0, wires=4)}


def mk06(which, bed="d40"):
    L = L_BOX if which == "box" else L_CUBE
    ln = rod_length(L)
    rb = ROD_BED[bed]
    pid = {"d40": "MK-06" + ("a" if which == "box" else "b"), "t3": "MK-06c", "d25": "MK-06d"}[bed]
    pc = Piece(pid, "MK-06",
               "Piston rod, %s (%.1f long)" % (("box" if which == "box" else "cube, %.0f mm longer" % (
                   rod_length(L_CUBE) - rod_length(L_BOX))) + {"d40": "", "t3": ", T3 bed", "d25": ", Ø25 bed"}[bed],
                   ln),
               material="304 seamless tube 1/2 x 0.035 in.", qty=1, route="cut-off saw + lathe + CNC mill",
               state=("FT-0" if which == "box" else "FT-1V") if bed == "d40" else "FT-1T3",
               stock="seamless 304 tube, 1/2 in. OD x 0.035 in. wall (12.70 x 0.89), cut %.0f long" % (ln + 4),
               stock_pn="McMaster 89895K family ('Smooth-Bore Seamless 304 Stainless Steel Tubing'; 89895K623 is "
                        "the 2-1/4 in. size in mcmaster-parts.csv); 1/2 x 0.035 in. suffix not read",
               blank=blank_cyl(P["rod_od"] / 2, -2.0, ln + 2.0),
               pos="part z 0 = rod bottom end; z %.1f = top end in the plate socket" % ln)
    ro, ri = P["rod_od"] / 2, P["rod_od"] / 2 - P["rod_wall"]
    turned = ring(ro, ri, 0, ln)
    pc.pre = turned
    pc.solid = turned
    gw, gd = P["lead_groove"]
    da = rb["dimple_a"]
    rel = "/".join("%g" % ((a - da) % 360.0) for a in rb["notch_a"])     # each notch from the dimple, as indexed
    # #364: from 3 mm below the socket mouth (was 1): each cartridge's open end sits 0.5 mm above the plate's underside
    # and its leads leave downward, hanging 2.6 mm below it (mp_leads), so they cross the wall there, not in the groove
    z0, z1 = ln - P["socket"] - ROD_NOTCH_BELOW, ln - P["socket"] + gd   # at the socket mouth, under the lead grooves
    # #363: through the wall across the notch's whole width (the bore's wall at x = gw/2 lies sqrt(ri^2 - (gw/2)^2) off
    # the axis: 4.19 for the 7.0 notch; -ri + 0.3 reached it only for |x| < 1.8)
    y_in = math.sqrt(ri ** 2 - (gw / 2) ** 2) - 0.3
    nb = box(-gw / 2, gw / 2, -ro - 1, -y_in, z0, z1)                 # a notch at 270 deg (-y)
    notches = [nb.rotate(V(0, 0, 0), V(0, 0, 1), a - 270.0) for a in rb["notch_a"]]
    if notches:
        # the CAM model and the voxel check carry one notch at 270 deg; the indexer sets each angle
        pc.cut(nb)
        pc.features.append(dict(kind="custom_slot", name="lead notch %.0f x %.1f through one wall (x%d: index to %s deg "
                                "from the dimple)" % (gw, z1 - z0, len(notches), rel), axis="+y",
                                tool=8, center=[0.0, -ro, (z0 + z1) / 2], size=[gw, z1 - z0], depth=ro - y_in))
    dp = (ro * math.cos(math.radians(da)), ro * math.sin(math.radians(da)), ln - P["socket"] + 5.0)
    d_ax = {0.0: "-x", 90.0: "-y"}[da]
    pc.hole("A", "plain", "2.5", [dp], axis=d_ax, depth=P["rod_wall"] + 0.3,
            note="set-screw dimple, one wall (the plate's M3 dog point at z 5), at %g deg" % da, tool=T.drill_tool(2.5))
    pc.cam_solid = pc.solid                   # the CAM model and the voxel check carry the first notch only
    if notches:
        u = UNIT[d_ax]
        pc.solid = pc.pre.cut(cylax(1.25, (dp[0] - u[0] * 0.01, dp[1] - u[1] * 0.01, dp[2]), u, P["rod_wall"] + 0.31))
        for n in notches:
            pc.cut(n)
    pc.lathe_op("face both ends to length +-0.1, 0.5 x 15 deg lead-in chamfer at the top end",
                2 * face_min(12.7) + 3.0)
    pc.lathe_op("polish the OD (gland zone) to Ra <= 0.4 um, 320 then 600 grit", 6.0)
    pc.manual.append(("pot the lead plug: %.0f mm of vacuum epoxy in the lower end round the %d leads (mix, fill, "
                      "cure overnight)" % (P["plug_l"], rb["wires"]), 30.0 + 2.0 * (rb["wires"] - 6)))
    if notches:
        pc.setup("-Y", label="in a V-block on a 5C indexer: lead notch, then index to each of %s deg from the dimple"
                 % rel, hold="5C collet indexer", repeat=len(notches))
    pc.setup(UP_OF[d_ax], label="turned to the dimple: set-screw dimple", hold="5C collet indexer")
    pc.tol += ["OD 12.62-12.73 (0.497-0.501 in.), measured: ASTM A269 allows +-0.13, which takes the rod seal "
               "outside Parker's 10-17 % squeeze; gland zone polished to 16 RMS (Ra ~0.4 um; Parker 10-20 uin)",
               "length %.1f +-0.1; ends square within 0.05" % ln,
               "no weld seam: seamless tube only (a welded seam leaks past the rod seal)",
               ("notches lined up with the plate's lead grooves (%s deg from the set screw)"
                % rel.replace("/", ", ")) if notches else "no notches: the leads leave the plate on the axis"]
    pc.changes += ["v2: the 5 x 10 lead window becomes three %.0f x %.1f notches at 120 deg at the socket mouth, under the "
                   "plate's lead grooves (ft_model); the leads run down the rod to a %.0f mm potted plug in its lower "
                   "end" % (gw, z1 - z0, P["plug_l"]),
                   "length %.1f from ft_model's levels (rod_vis %.2f + socket %.0f)" % (ln, L["rod_vis"], P["socket"]),
                   "kept from v1: 2.5 dimple for the plate's set screw (now 5 mm above the socket mouth)"]
    if notches:
        half = math.degrees(math.asin(gw / 2 / ro))
        sa = sorted(rb["notch_a"])
        web = min((sa[(i + 1) % len(sa)] - sa[i]) % 360.0 for i in range(len(sa))) - 2 * half
        pc.changes += ["#363: the notches %.0f x %.1f (were 3 x 3.5) for the plate's 7.0 x 3.5 lead grooves, cut through "
                       "the wall across their whole width (%.2f deep from the top of the tube)%s" % (
                           gw, z1 - z0, ro - y_in,
                           "; the dimple moves to 90 deg with MK-04's set screw (at 0 deg the 30 deg notch's edge "
                           "passed 0.25 mm under it), so the notches are %s deg from it and stay under the grooves at "
                           "270/30/150 in the plate's frame" % rel if bed == "d40" else "")]
        pc.changes += ["#364: the notches start %.0f mm below the socket mouth (were 1), so %.1f tall: each cartridge's leads leave its open end downward and hang 2.6 mm below the plate's underside (mp_leads), under the groove" % (
            ROD_NOTCH_BELOW, z1 - z0)]
        if web < 0:
            pc.notes += ["NOT RESOLVED (#363): %d notches %.0f wide on a Ø%.1f tube overlap (each spans %.0f deg; the "
                         "closest are %.0f deg apart), so together they open a %.0f deg window %.1f tall at the socket "
                         "mouth and leave one %.0f deg web round the dimple. Fewer, shared windows, or narrower notches "
                         "with the sleeves stopped short of the rod, need a decision before this rod is cut" % (
                             len(sa), gw, 2 * ro, 2 * half, web + 2 * half,
                             (sa[-1] - sa[0]) + 2 * half, z1 - z0, 360.0 - ((sa[-1] - sa[0]) + 2 * half))]
    if bed != "d40":
        pc.changes += ["FT-1T3 (new): the %s bed's own rod, as MK-06a (ft_model: the rod stays on the Ø40's center and "
                       "each bed's leads are potted in its own rod), %d wires; %s" % (
                           "T3" if bed == "t3" else "Ø25", rb["wires"],
                           "five notches under MK-25's lead grooves, at %s deg from the set-screw dimple (MK-25's set "
                           "screw comes from the plate's front face)" % rel
                           if bed == "t3" else "no notches: MK-29c's heater and thermocouple sit over the socket, so "
                           "their leads go straight down the rod")]
    pc.finish = "304: deburr inside and out; polish OD as above; passivate optional"
    return pc


def gland_dims():
    """rod groove diameter (Parker A-1, mid tolerance) and width (G, mid)"""
    g = GLANDS["rod"]
    return mm(sum(g["A1"]) / 2), mm(sum(g["G"]) / 2)


THROAT = 12.95


def mk07():
    a, t = 60.0, P["gland_t"]
    pc = Piece("MK-07", "MK-07", "Rod gland plate, 2 x AS568-112 rod seals", material="6061-T651", qty=1,
               route="CNC mill + lathe (4-jaw)", state="FT-0", stock="1/2 in. 6061 plate, 64 x 64 (faced to 12.0)",
               stock_pn="McMaster 89155K135 offcut", blank=blank_box(-32, 32, -32, 32, -0.35, 12.35), seal=True,
               pos="part z 12 = top face, against the box floor's underside (world z -64.6)")
    pc.solid = rbox(-a / 2, a / 2, -a / 2, a / 2, 0, t, 3.0)
    gdia, gw = gland_dims()
    land = (t - 2 * gw) / 3
    lathe_cut = cyl(THROAT / 2, -1, t + 1)
    for k in range(2):
        z0 = land + k * (gw + land)
        lathe_cut = lathe_cut.fuse(cyl(gdia / 2, z0, z0 + gw))
    pc.cut(lathe_cut)
    pc.pre = blank_solid(pc.blank).cut(lathe_cut)      # turned first (4-jaw on the sawn blank), then milled
    # face groove for AS568-031 round rod and bolts (vacuum sizing)
    oid, w = AS568["-031"]
    g0 = mm(oid) * FACE_ID_FACTOR / 2
    g1 = g0 + mm(sum(GLANDS["face_070"]["G"]) / 2)
    gd = mm(sum(GLANDS["face_070"]["L"]) / 2)
    pc.pocket("face O-ring groove (AS568-031)", ring(g1, g0, t - gd, t + 0.1), ((g0 + g1) / 2, 0, t - gd), tool=5,
              kind="groove")
    g = P["gland_screw"]
    pc.hole("A", "cbore", "M5", [(sx, sy, 0.0) for sx in (-g, g) for sy in (-g, g)], axis="+z",
            through=True, note="M5 SHCS with bonded seals up through the floor into the deck (box M5 x 25, cube M5 x 45)")
    pc.hole("B", "tap", "M3", [(sx, -25.0, 0.0) for sx in (-12.0, 12.0)], axis="+z", depth=6.0, thread="5",
            note="FT-0 lead terminal bracket (MK-17b) under the gland")
    pc.setup("+Z", face=(2, t), outline=(2, 3.0), label="top up: face, outline, face O-ring groove")
    pc.setup("-Z", face=(2, 0.0), outline=(2, -3.5), label="bottom up: face to 12.0, the outline's last 3.5 mm, c'bores",
             hold="vise on the outline A cut")
    pc.lathe_op("4-jaw on the sawn 64 x 64 blank: face, drill 12, bore the throat 12.95", face_min(64) + drill_min(12.0, 14) +
                turn_min(12.0, THROAT, 13, f=0.08))
    pc.lathe_op("two internal grooves %.2f x %.2f wide (internal grooving tool, 3 mm insert, 2 plunges each)"
                % (gdia, gw), 2 * 2 * 1.2 * (gdia - THROAT) / 2 / (0.03 * 1200))
    pc.lathe_op("chamfer the throat 0.5 x 20 deg both ends (O-ring lead-in)", 2.0)
    pc.tol += ["throat 12.95 +0.05/0 (rod 12.70 +-0.13 as bought)",
               "rod grooves %.2f +0.05/0 dia x %.2f +0.13/0 wide (Parker gland depth %.2f-%.2f mm)"
               % (gdia, gw, mm(GLANDS["rod"]["L"][0]), mm(GLANDS["rod"]["L"][1])),
               "rod grooves: bottom 32 RMS (Ra 0.8), sides 32 RMS; corner radius 0.13-0.38 (Parker p. 5-31)", "top face flatness 0.02, Ra 0.4 um (16 RMS, face seal)",
               "grooves concentric with the throat within 0.03"]
    pc.changes += ["v2 took the fab's gland: 60 x 60 x 12, 4 x M5 at (+-12.5, +-12.5) inside the face seal; added 2 x M3 "
                   "underneath for the FT-0 lead terminal bracket (MK-17b)",
                   "two internal rod grooves for AS568-112 (0.487 x 0.103 in.), 1.6 mm lands in the 12 mm plate",
                   "throat 12.90 -> 12.95 (rod tolerance); face groove for AS568-031 round both the rod and the "
                   "bolts; 4 x M5 c'bored at (+-12.5, +-12.5), inside the face seal, so no bolt hole leaks",
                   "material 6061 (the model colours it stainless): no galling risk at this speed, easier to groove"]
    return pc


def mk17_buy():
    pc = Piece("MK-17", "MK-17", "FT-0 rod collar (buy)", material="aluminium clamp collar", qty=1, route="buy",
               state="FT-0", stock="Ruland CL-8-A one-piece clamp collar, 2024 aluminum, 1/2 in. bore, 1-1/8 in. OD x 13/32 "
                                   "in., #8-32 clamp screw, 1.281 in. clearance diameter",
               stock_pn="Ruland CL-8-A (distributor listing, Zoro G2321821, read 2026-12-10; Ruland's page returns 403 "
                        "to the runner; price not recorded)")
    pc.solid = ring(mm(1.125) / 2, mm(0.5) / 2, 0, mm(13 / 32))
    pc.buy = "a stock 1/2 in. bore clamp collar does the job of the model's 30 x 10 split collar"
    pc.changes += ["bought instead of made: the model's Ø30 x 10 split collar is a catalogue part",
                   "#349: Ruland CL-8-A, not MCL-8-A: Ruland's M prefix is its metric range, and MCL-8-A is the 8 mm bore "
                   "collar (Ø18 x 9, M3), which won't go on the 1/2 in. rod. The sizes given here were CL-8-A's"]
    return pc


# ====================================================================================================================
# MK-08 hopper (sheet), cord clamp, arm, carriage bracket
# ====================================================================================================================
SHEET_T = 0.79          # 0.031 in. 304
K_FACTOR = 0.44


def bend_allowance(angle_deg, t=SHEET_T, r=None, k=K_FACTOR):
    r = r if r is not None else t
    return math.radians(angle_deg) * (r + k * t)


def lip_fold(hl, vz, xs, zsl, t=SHEET_T, r=SHEET_T):
    """#413: a hopper's V lip as the brake bends it (inside radius r, as flat/flat_b.py's fold_wall folds the flat), so
    that the flat pattern folds to the hopper as drawn. The wall's flat ends at z = vz (the bend's start); the lip's tip
    lands with its inner corner at x = xs (half the slit: the slit is the gap between the lips' inner corners) and its
    lowest corner at z = zsl. Solved for the bend angle and the lip's straight length L past the bend.

    Returns dict(angle (deg, from the wall's plane), L, flat (L + the bend allowance: how far the lip's flat runs below
    the bend line), and the +x wall's section points (x, z): outer and inner faces at the bend's start (o0, i0) and end
    (o1, i1), and the tip's outer and inner corners (ot, it)).

    Until #413 the flats took L = hypot(hl/2 - xs, vz - zsl) - t, which leaves out the arc: folded, the lips came ~1 mm
    further in and lower than drawn (MK-28's 1.5 mm slit folded to 0.4 at z 1.0; MK-08's 3.0 mm slot at z 2 to 1.9 at
    z 0.9)."""
    xc = hl / 2 - t - r                                   # the bend's center for the +x wall (z = vz)

    def f(th):
        L_ = (xc + r * math.cos(th) - xs) / math.sin(th)  # inner corner at x = xs
        return vz - (r + t) * math.sin(th) - L_ * math.cos(th) - zsl, L_   # lowest corner at z = zsl

    lo, hi = math.radians(5.0), math.radians(89.5)
    for _ in range(100):
        mid = 0.5 * (lo + hi)
        if f(lo)[0] * f(mid)[0] <= 0:
            hi = mid
        else:
            lo = mid
    th = 0.5 * (lo + hi)
    L = f(th)[1]
    c, s_ = math.cos(th), math.sin(th)
    d = (-s_, -c)
    o1 = (xc + (r + t) * c, vz - (r + t) * s_)
    i1 = (xc + r * c, vz - r * s_)
    return dict(angle=math.degrees(th), L=L, flat=L + bend_allowance(math.degrees(th), t, r),
                o0=(hl / 2, vz), i0=(hl / 2 - t, vz), o1=o1, i1=i1,
                ot=(o1[0] + L * d[0], o1[1] + L * d[1]), it=(i1[0] + L * d[0], i1[1] + L * d[1]))


def mk08_hopper():
    hl, hw, hh = P["hopper"]
    # #413: the V re-cut to the T3's outlet (MK-28's slit): the lips' lowest corners 1.0 above the powder plane, their
    # inner corners 1.5 apart, from the lip's bend at z 6 as before. Until #413 the slot was drawn 3.0 at z 2 and kept
    # flowing after the vibrator stopped (#355's DEM: ~6 g a stroke, 90-120 layers' worth). Only the lip's flat, its
    # bend angle and the end walls' V trapezoids change; the walls, rivets, arm screws and the clamp's M2 do not.
    vz, xs_, zsl = P["hopper_v"], P["hopper_slit"] / 2, P["hopper_lip_z"]
    z_riv, z_m2 = 14.0, 9.0
    lf = lip_fold(hl, vz, xs_, zsl)
    pcs = []
    for half, ends in (("A", True), ("B", False)):
        pc = Piece("MK-08" + ("a" if half == "A" else "b"), "MK-08",
                   "Hopper wall %s (%s)" % (half, "with both end walls" if ends else "with rivet flanges"),
                   material="304 sheet 0.031 in. (0.79)", qty=1, route="sheet: laser-cut and bent (SendCutSend)",
                   state="FT-1", stock="SendCutSend 304 stainless (0.030-0.031 in. gauge as listed by them)",
                   stock_pn="flat pattern out/dxf/%s.dxf" % ("MK-08a" if ends else "MK-08b"),
                   pos="hopper frame: x across the hopper, y along the slot, z up from the slot")
        # 3D: wall at x = -hl/2 (A) or +hl/2 (B), lip to the slot, end walls (A) or 5 mm flanges (B)
        s = 1 if half == "B" else -1
        t_ = SHEET_T

        def xz_prism(pts, yc, half_len):
            return cq.Workplane("XZ", origin=(0, yc, 0)).polyline(pts).close().extrude(half_len, both=True).val()

        wall_pts = [(s * hl / 2, vz), (s * hl / 2, hh), (s * (hl / 2 - t_), hh), (s * (hl / 2 - t_), vz)]
        lip_pts = [(s * x, z) for x, z in (lf["o0"], lf["i0"], lf["i1"], lf["it"], lf["ot"], lf["o1"])]   # as folded
        sh = xz_prism(wall_pts, 0.0, hw / 2).fuse(xz_prism(lip_pts, 0.0, hw / 2))
        if ends:
            prof = [(-hl / 2, hh), (hl / 2, hh), (hl / 2, vz), (xs_, zsl), (-xs_, zsl), (-hl / 2, vz)]
            for sy in (-1, 1):
                sh = sh.fuse(xz_prism(prof, sy * (hw / 2 + t_ / 2), t_ / 2))
        else:
            for sy in (-1, 1):
                sh = sh.fuse(box(hl / 2 - 5.0, hl / 2, sy * (hw / 2 - t_ / 2) - t_ / 2, sy * (hw / 2 - t_ / 2) + t_ / 2,
                                 vz + 2.0, hh))
        sh = sh.clean()
        pc.solid = sh
        # flat pattern: wall height 29 (6..35), ends 20 x 29 (A) or flanges 5 (B), the lip from lip_fold() (#413: 10.06
        # below the bend line at 66.0 deg; it was 9.89 at 64.8, which folds to a 1.9 mm slot at z 0.9)
        lip_ang = lf["angle"]
        h_wall = hh - vz
        bends = [dict(line="lip", angle=round(lip_ang, 1), inside_r=SHEET_T, allowance=round(bend_allowance(lip_ang), 3))]
        if ends:
            bends += [dict(line="end -y", angle=90.0, inside_r=SHEET_T, allowance=round(bend_allowance(90), 3)),
                      dict(line="end +y", angle=90.0, inside_r=SHEET_T, allowance=round(bend_allowance(90), 3))]
        else:
            bends += [dict(line="flange -y", angle=90.0, inside_r=SHEET_T, allowance=round(bend_allowance(90), 3)),
                      dict(line="flange +y", angle=90.0, inside_r=SHEET_T, allowance=round(bend_allowance(90), 3))]
        ba90 = bend_allowance(90)
        # flat outline (u along y, v up the wall; v < 0 = lip). End walls unfold sideways (u beyond +-hw/2).
        # #349: each wall's flat between its end bends is the inside length less the bends' inside radii (A: hw - 2r)
        # and, for B, less A's two end walls too (hw - 2r - 2t), so A folds to hw inside and B's flanges nest in it
        # (folded at r = t in cad/vendor/motion-powder/mp_sheet.py; fab's first patterns used hw for both)
        r_in = SHEET_T
        hwf = hw - 2 * r_in if ends else hw - 2 * r_in - 2 * SHEET_T
        pts = []
        v_lip = -lf["flat"]
        if ends:
            e = hl - 2 * SHEET_T          # end wall width
            u0, u1 = -hwf / 2 - ba90 - e, hwf / 2 + ba90 + e
            # #413: each end wall carries the V's trapezoid below the bend line, as MK-28a's do: until #413 the end walls
            # stopped at the lip's bend (to be "trimmed to the funnel at assembly", with nothing below the bend to
            # trim), which left the V's two ends open, a 4 mm tall triangle each, beside the slot
            ub = hwf / 2 + ba90
            dz = vz - zsl                            # the V's height
            wa = hl / 2 - xs_ - SHEET_T - r_in       # where A's lip meets the slit, from the end bend's end (#349: - r)
            wb = e - (hl / 2 - xs_ - SHEET_T) - r_in
            pts = [(-hwf / 2, v_lip), (hwf / 2, v_lip), (hwf / 2, 0.0), (ub, 0.0), (ub + wa, -dz), (ub + wb, -dz),
                   (u1, 0.0), (u1, h_wall), (u0, h_wall), (u0, 0.0), (-ub - wb, -dz), (-ub - wa, -dz), (-ub, 0.0),
                   (-hwf / 2, 0.0)]
        else:
            u0, u1 = -hwf / 2 - ba90 - 4.2, hwf / 2 + ba90 + 4.2
            pts = [(-hwf / 2, v_lip), (hwf / 2, v_lip), (hwf / 2, 2.0), (u1, 2.0), (u1, h_wall), (u0, h_wall), (u0, 2.0),
                   (-hwf / 2, 2.0)]
        holes = []
        if ends:
            # arm screws on the +y end wall (2 x 3.4) and rivet holes on both end walls (2 x 2.5 each). #349: the arm
            # screws r toward A (onto the arm's M3 at x +-4 once bent), the rivets 4.08 from the free edge (over B's
            # flange holes, 2.5 from its bend)
            ue = hwf / 2 + ba90 + e / 2 - r_in
            holes += [(ue - 4.0, h_wall - 4.0, 3.4), (ue + 4.0, h_wall - 4.0, 3.4)]
            for uu in (-(hwf / 2 + ba90 + e - 4.08), hwf / 2 + ba90 + e - 4.08):
                holes += [(uu, z_riv - vz, 2.5), (uu, h_wall - 12.0, 2.5)]   # #349: upper pair 2 lower, under the arm
            # cord-clamp screws (M2) near the wall's bottom; #349: at +-12 (were +-15), where their heads clear the
            # Ø25 outlet insert (MK-29), whose blocks start at |y| 15. #413: still at z 9, now 4.0 above the bend line
            holes += [(-12.0, z_m2 - vz, 2.4), (12.0, z_m2 - vz, 2.4)]
        else:
            for uu in (-(hwf / 2 + ba90 + 2.5), hwf / 2 + ba90 + 2.5):
                holes += [(uu, z_riv - vz, 2.5), (uu, h_wall - 12.0, 2.5)]   # #349: with A's
        pc.sheet = dict(thickness=SHEET_T, k_factor=K_FACTOR, outline=[[round(a, 3), round(b, 3)] for a, b in pts],
                        holes=[[round(a, 3), round(b, 3), d] for a, b, d in holes], bends=bends,
                        note="end walls with the V's trapezoid in the flat pattern (its slanted edges meet the lips "
                        "inside: seal with RTV); #413" if ends else "flanges riveted to A's end walls")
        pc.manual.append(("rivet the two walls: 4 x 3/32 in. 304 blind rivets, seal the end seams with RTV; set the "
                          "slit to 1.5 with a shim (#413)", 20.0))
        pc.tol += ["bend angles +-1 deg; slit 1.5 +-0.2 after riveting (shim to set; #413, was slot 3.0 +-0.3)"]
        pc.changes += ["the model's solid hopper is a bent shell: two walls of 0.79 mm 304, A with both end walls, B "
                       "with rivet flanges; 4 blind rivets (no welding). #413: A's end walls carry the V's trapezoids "
                       "in the flat pattern, as MK-28a's (they stopped at the lip's bend, leaving the V's ends open)",
                       "#349: flat pattern corrected after folding it at r = t: the wall's flat %.2f between the end "
                       "bends (was %.0f, which folds to %.2f inside)%s" % (
                           hwf, hw, hw + 2 * r_in, "; arm-screw holes 0.79 toward A, rivet holes 4.08 from the free "
                           "edge (were 2.5: 1.58 off B's); the upper rivet pair 2 lower (h_wall - 12): its heads stood "
                           "0.4 into the arm; the clamp's M2 holes at +-12 (were +-15: the heads under the Ø25 insert)"
                           if ends else "; B's flanges now nest inside A's end walls (they landed on "
                           "them); the upper rivet holes 2 lower with A's")]
        pc.changes += ["#413: the V re-cut to MK-28's outlet: a 1.5 mm slit (between the lips' inner corners) with the "
                       "lips' lowest corners at z %.1f (drawn until #413: a 3.0 mm slot at z 2.0). The lip's flat runs "
                       "%.2f below the bend line (was 9.89) and is bent %.1f deg (was 64.8), from lip_fold(): the old "
                       "flat ignored the bend's arc and folds to a 1.9 mm slot at z 0.9. The DEM: as drawn the slot "
                       "kept flowing after the vibrator stopped (~6 g a stroke); re-cut, a parked pulse doses 0.06-0.14 "
                       "g and the heap under the slit chokes it (issue 388, hopper_fix.py)" % (zsl, lf["flat"], lip_ang)]
        pc.finish = "as supplied (2B); deburr the slit edges"
        pcs.append(pc)
    return pcs


def mk08_clamp():
    hl, hw, hh = P["hopper"]
    pc = Piece("MK-08c", "MK-08", "Cord clamp", material="6061-T6511", qty=1, route="CNC mill", state="FT-1",
               stock="6061 bar 1/4 x 1/2 in. sawn 50 long", stock_pn="6061 bar 1/4 x 1/2 in. (PN not read)",
               blank=blank_box(-2.0, 4.35, -25.0, 25.0, -1.5, 13.7),
               pos="part x 0 = face against hopper wall A; z 0 = blade plane (powder plane)")
    # part frame: x from -4 (outer) to 0 (wall side), z 1.5..13.0 (lowered 1.5 so the groove holds the cord centre;
    # #349: up to 13 so its M2 meet wall A's holes at z 9, 3 above the lip's bend line)
    pc.solid = box(0, 4.0, -hw / 2, hw / 2, 1.5, 13.0)
    pc.pocket("cord slot 3.2 x 1.6 along y", box(0.4, 3.6, -hw / 2 - 1, hw / 2 + 1, 1.0, 3.1), (2.0, 0, 3.1),
              axis="+z", tool=5, kind="pocket", note="the cord sits half in it, bonded with RTV")
    pc.hole("A", "tap", "M2", [(0.0, sy, 9.0) for sy in (-12.0, 12.0)], axis="+x", depth=3.5, thread="3",
            note="M2 x 3 button head through hopper wall A from inside (2.2 into the thread; #349: x 5 bottomed "
                 "out and would reach the clamp's outer face)")
    pc.setup("+Z", face=(2, 13.0), outline=(3, 1.2), label="top up: face, outline")
    pc.setup("-Z", face=(2, -1.5), label="bottom up: face, cord groove")
    pc.setup("-X", label="wall face up: 2 x M2")
    pc.changes += ["clamp lowered 1.5 mm (z 1.5..10.5) with a 3.2 x 1.6 slot underneath, so the cord's centre stays "
                   "at the blade plane + 1.5", "added: 2 x M2 to wall A",
                   "#349: the M2 at z 9.0 (were 6.0: 3 mm under wall A's holes, which sit 3 above the lip's bend line "
                   "at z 6), and the clamp 2.5 taller (to z 13) to keep land over them; at y +-12 (were +-15), where "
                   "the heads inside the hopper clear the Ø25 outlet insert (MK-29)"]
    return pc


def mk08_arm(which="box"):
    """the Ø40 hopper's arm: on FT-1's X-LSM150B (y 106, the box: MK-08d) or FT-1V's X-LSM100B (y 82: MK-08f)"""
    hl, hw, hh = P["hopper"]
    yr = RC150["y"] if which == "box" else P["rc_y"]
    y0, y1 = hw / 2 + SHEET_T, yr - 14.0        # from the end wall's outside face (#349: was hw/2, its inside) to the
    #                                             upright's back
    pc = Piece("MK-08d" if which == "box" else "MK-08f", "MK-08",
               "Hopper arm, Ø40 (%s, %.0f long)" % ("X-LSM150B" if which == "box" else "cube's X-LSM100B", y1 - y0),
               material="6061-T6511", qty=1, route="CNC mill", state="FT-1" if which == "box" else "FT-1V",
               stock="6061 bar 3/8 x 3/4 in. sawn %.0f long" % (y1 - y0 + 4), stock_pn="6061 bar 3/8 x 3/4 in. (PN not read)",
               blank=blank_box(-9.53, 9.53, y0 - 2, y1 + 2, -0.76, 8.77),
               pos="part (x, y) = hopper frame; z 0 = arm underside (powder plane + %.0f)" % (hh - 8))
    pc.solid = box(-8, 8, y0, y1, 0, 8)
    pc.hole("A", "cbore", "M3", [(0.0, y1 - 4.0, 8.0)], through=True,
            note="to the bracket's notch: M3 x 10 SHCS (4.6 under the head, 5.4 into the bracket's 6 of thread; #349: "
                 "x 12 bottomed out)")
    pc.hole("C", "tap", "M3", [(sx, y0, 4.0) for sx in (-4.0, 4.0)], axis="+y", depth=8.0, thread="6",
            note="hopper end wall: M3 x 6 button heads from inside the hopper (5.2 into the thread; #349: x 8 "
                 "bottomed out)")
    pc.setup("+Z", face=(2, 8.0), outline=(2, -0.3), label="top up: face, outline through (on parallels, tabs "
                                                             "kept by 0.3 skin), c'bores")
    pc.setup("-Z", face=(2, 0.0), label="bottom up: face to 8.0")
    pc.setup("-Y", label="hopper end up (vise): 2 x M3")
    pc.changes += ["v2: %.0f long, from the hopper's end wall (y %.0f) to the back of the bracket's upright (y %.0f): the "
                   "X-LSM100B's centre line is at y %.0f (v1 95.5)" % (y1 - y0, y0, y1, yr),
                   "added: 1 M3 c'bored into the bracket notch, 2 M3 tapped into the hopper's end wall; the vibration "
                   "motor is held by a cable tie or hose clamp (not machined)",
                   "FT-1T3: %s" % ("FT-1's X-LSM150B sits at y 106 (RC150), 24 mm behind the X-LSM100B, so the Ø40 "
                                   "hopper's arm on FT-1 is 24 mm longer than round 3's; the cube's X-LSM100B keeps a "
                                   "45 mm arm (MK-08f)" if which == "box" else
                                   "FT-1V keeps the X-LSM100B at y 82: its own 45 mm arm (round 3's MK-08d); FT-1's arm "
                                   "is MK-08d")]
    return pc


def mk08_bracket():
    """X-LSM100B carriage bracket (ft_model: foot 40 x 40 x 6 on the carriage, upright 40 x 8 up to the arm's top).
    Frame: x about the hopper center, y world, z from the powder plane."""
    import ft_vendor as VEN
    yr = RC150["y"]                                       # FT-1's X-LSM150B (the cube's X-LSM100B has the same carriage)
    hh = P["hopper"][2]
    z_car = L_BOX["deck_top"] + P["rc_h"]                 # carriage top above the powder plane: -31.7
    z_top = hh                                            # arm top: +35
    yf0, yf1 = yr - 22.0, yr + 18.0                       # foot (ft_model)
    yw0, yw1 = yr - 22.0, yr - 14.0                       # upright
    H = z_top - z_car
    pc = Piece("MK-08e", "MK-08", "Carriage bracket (L: 6 mm foot on the X-LSM100B carriage, 8 mm upright)",
               material="6061-T6511", qty=1, route="CNC mill", state="FT-1",
               stock="6061 bar 1-3/4 x 3 in. (44.45 x 76.2) sawn 43 long", stock_pn="6061 bar 1-3/4 x 3 in. (PN not read)",
               blank=blank_box(-21.5, 21.5, yf0 - 2.2, yf0 - 2.2 + 44.45, z_car - 4.5, z_car - 4.5 + 76.2),
               pos="part (x, y, z) = hopper frame: x about the hopper center, y world, z from the powder plane")
    web = box(-20, 20, yw0, yw1, z_car, z_top)
    foot = box(-20, 20, yf0, yf1, z_car, z_car + 6.0)
    s = web.fuse(foot).clean()
    rf = 6.5                         # inside corner = the 1/2 in. cutter's radius + 0.15
    s = s.fuse(box(-20, 20, yw1, yw1 + rf, z_car + 6.0, z_car + 6.0 + rf).cut(
        cylax(rf, (-21, yw1 + rf, z_car + 6.0 + rf), (1, 0, 0), 42)))
    pc.solid = s
    pc.pocket("arm notch 16 x 8", box(-8.05, 8.05, yw0 - 1, yw1 + 1, z_top - 8.0, z_top + 1), (5.0, yr - 18, z_top - 8.0),
              tool=3)
    pc.hole("A", "tap", "M3", [(0.0, yr - 18.0, z_top - 8.0)], depth=8.0, thread="6", note="arm screw")
    car = [(x, yr + y) for (x, y) in VEN.LSM["car_m3"] if abs(x) == 15.0 and y in (-5.0, 15.0)]
    pc.hole("B", "cbore", "M3", [(x, y, z_car + 6.0) for x, y in car], through=True, cbore_tool=9,
            note="to the X-LSM100B carriage's M3 taps (Zaber STEP: ft_vendor.LSM car_m3), heads 0.4 under the foot top: "
                 "the shield clears the foot by 2 mm. Long-reach c'bore (61 mm under the upright's top). M3 x 6 SHCS, no "
                 "longer: 2.6 under the head, 3.4 into the carriage's top plate, which is 3.7 thick on a solid block "
                 "(#349: Zaber's drawing and STEP)")
    pc.setup("+X", face=(2, 20.0), outline=(2, 0.0), label="L profile up (x up): face, outline of the L to x 0",
             hold="bar in the vise, 22 mm out")
    pc.setup("-X", face=(2, 20.0), outline=(2, -0.5), label="flip: face to 40.0 wide, the rest of the outline (20.5)",
             hold="vise on the outline A cut")
    pc.setup("+Z", label="foot down on parallels: arm notch, M3, c'bores (long-reach 1/8 in. cutter)",
             hold="vise on the upright's y faces")
    pc.changes += ["v2: redesigned for the X-LSM100B carriage (ft_model): foot 40 x 40 x 6 on four of the carriage's M3 "
                   "taps (Zaber's STEP), upright 40 x 8, %.1f tall; the shield sits 2 mm over the foot, so v1's 3 mm "
                   "foot is gone" % H,
                   "the arm sits in a 16 x 8 notch in the upright's top",
                   "FT-1T3: unchanged; it serves FT-1's X-LSM150B and FT-1V's X-LSM100B: the two carriages' M3 patterns "
                   "are the same in Zaber's STEPs (ft_vendor.LSM150 car_m3 = LSM car_m3)"]
    return pc


# ====================================================================================================================
# MK-09 scan-head plate and collimator saddle
# ====================================================================================================================
# g3 gantry pieces. ft_model draws the flange plate up to the head's top (hb + 125), through the top flange; here the
# plate stops under the top flange (hb + 5 .. the beams' tops), which sits on it and on both beams.
GUSSET_Y = P["head_gussets_y_g2"]            # (-100.6, -15, 22): under the head's footprint (#348: the third 15 -> 22)
GUSSET_Z = (45.0, 85.0)                      # the full triangle's screws up the plate (part y), where it is wide enough
GUSSET_Z_TRAP = (82.0,)                      # #364: the trapezoid's one screw up the plate, 5.2 over its lower edge:
                                             # under the top flange's holes' points (z 86.7) and MK-09a's top-edge taps
BRK_Y = (10.0, 25.0)                         # angle-bracket screws from each end of a plate


def gusset_split():
    """#364 (ft_model build(), the gusset block): the gussets over the hurrySCAN input stack (lo_parts.input_stack() on
    MK-09's outer face) stop P['head_gusset_stop'] above its top (the input plate's face): trapezoids. Returns (z_c, the
    trapezoids' y, the full triangles' y), z_c up from the flange plate's bottom edge (hb + 5), as the gussets' part z"""
    f = FR
    st = M.LO.input_stack()
    sbb = cq.Compound.makeCompound([st[k] for k in ("plate", "rail", "turret", "base", "block", "mount")]).translate(
        V(LAX - 12.0, LAY, f["hb"])).BoundingBox()
    gt = 4.0                                   # ft_model's half-thickness (8 mm gussets) in its "over the stack" test
    over = tuple(y for y in GUSSET_Y if sbb.ymin - gt < y < sbb.ymax + gt)
    full = tuple(y for y in GUSSET_Y if y not in over)
    return sbb.zmax + P["head_gusset_stop"] - (f["hb"] + 5.0), over, full


GZ_C, GUSSET_Y_TRAP, GUSSET_Y_FULL = gusset_split()
GUSSET_TRAP_DY = -1.0       # issue 486: the trapezoids' top-edge screws (M4) sit 1.0 mm to -y of their mid-planes
assert GZ_C <= GUSSET_Z_TRAP[0] - 5.0, "the trapezoid's screw needs 5 mm to its lower edge (z_c %.1f)" % GZ_C


def gusset_z(gy):
    return GUSSET_Z_TRAP if gy in GUSSET_Y_TRAP else GUSSET_Z


def mk09_plate():
    f = FR
    y0, y1 = f["y_f"] + f["h"], f["ry"][1] - f["h"]       # between the cross-beams' inner faces
    z0, z1 = f["hb"] + 5.0, f["zt"]                        # to the beams' tops (the top flange sits on it)
    Lp, Hp = y1 - y0, z1 - z0
    t = 12.0
    pc = Piece("MK-09a", "MK-09", "Scan-head flange plate (on the head's entrance face, between the cross-beams)",
               material="6061-T651", qty=1, route="CNC mill", state="S1",
               stock="1/2 in. 6061-T651 plate, %.0f x %.0f from a 12 x 24 in. sheet; faced to 12.0" % (Lp + 10, Hp + 10),
               stock_pn="McMaster 89155K135 (second blank from the deck's sheet)",
               blank=blank_box(-5, Lp + 5, -5, Hp + 5, -0.35, 12.35),
               pos="part x = world y - %.2f; part y = world z - %.1f; part z 0 = the face on the head (world x %.1f), "
                   "z 12 = the outer face (-x)" % (y0, z0, f["xe"]))
    pc.solid = rbox(0, Lp, 0, Hp, 0, t, 3.0)
    xi, zi = f["y_in"] - y0, f["z_in"] - z0
    pc.bore("input-turret opening 52", 26.0, xi, zi, t, 0, tool=2)
    # head screws: between the gussets (part x 35, 121, 158) and clear of the bracket taps and the turret opening. #363
    # put the opening's center 25 up the plate (head_in_z 30, was 43.5), so it now breaks through the bottom edge and the
    # lower pair moves out from x 50 and 100 to 40 and 112 (their c'bores 7.5 clear of it)
    ha = [(40.0, 10.0), (112.0, 10.0), (50.0, 70.0), (100.0, 70.0)]
    assert min(math.hypot(x - xi, z - zi) for x, z in ha) - 5.5 > 26.0 + 5.0
    pc.hole("A", "cbore", "M6", [(x, z, t) for x, z in ha], through=True,
            note="M6 into the hurrySCAN's entrance face: PATTERN EST. (SCANLAB's drawing gives M6 screws and 6 h6 pins, "
                 "no positions; on this unit they sit under the input stack's base plate): drill to the drawing")
    pc.hole("B", "tap", "M5", [(x, f["z_beam"] - z0, t) for x in (BRK_Y[0], BRK_Y[1], Lp - BRK_Y[1], Lp - BRK_Y[0])],
            through=True, thread="through", note="angle brackets MK-09c to the cross-beams' faces")
    pc.hole("C", "csk", "M5", [(gy - y0, z, 0.0) for gy in GUSSET_Y for z in gusset_z(gy)], axis="+z", through=True,
            note="gussets MK-09e (y %s: 2 each) and MK-09g (y %s, the trapezoids over the input stack: 1 each, %.0f up): "
                 "flat heads flush on the head's side, put in before the head" % (
                     ", ".join("%.1f" % y for y in GUSSET_Y_FULL), ", ".join("%.1f" % y for y in GUSSET_Y_TRAP),
                     GUSSET_Z_TRAP[0]))
    pc.hole("D", "tap", "M5", [(x, Hp, t / 2) for x in (40.0, 110.0, 190.0, 260.0)], axis="-y", depth=12.0,
            thread="10", note="top flange MK-09d down into the plate's top edge")
    pc.setup("-Z", face=(1, 0.35), label="head face up: face, gusset c'sinks", hold="vise jaws on the blank's long edges")
    pc.setup("+Z", face=(1, t), outline=(2, -0.3), label="outer face up: face to 12.0, turret opening, c'bores, bracket "
             "taps, outline", hold="screwed down through holes A to a sacrificial plate")
    pc.setup("+Y", label="top edge up: 4 x M5 for the top flange", hold="vise, plate on edge")
    pc.tol += ["thickness 12.0 +-0.05; flatness 0.05 on the head face", "top edge square to the head face within 0.05"]
    pc.changes += ["v2: the head hangs by its entrance face from a %.0f x %.0f x 12 plate between both cross-beams (g3 "
                   "frame), not on a 275 mm horizontal plate" % (Lp, Hp),
                   "ft_model draws the plate %.0f tall, up through the top flange (they overlap by 12 mm); here it stops "
                   "under the flange, which bolts to its top edge (4 x M5). The FEA took them as one piece" % (Hp + 20),
                   "added: turret opening 52 (model), 4 x M6 for the head (pattern est.), 4 x M5 for the angle brackets, "
                   "%d x M5 c'sinks for the gussets, 4 x M5 in the top edge" % sum(len(gusset_z(y)) for y in GUSSET_Y),
                   "#363/#364: the turret opening 13.5 lower (head_in_z 30, SCANLAB's drawing; it now opens through the "
                   "bottom edge, as the model's), the lower M6 pair moved clear of it, one gusset screw (not two) at y "
                   "-100.6 and -15, where the gussets stop above the input stack; pos follows the head's 4.6 mm rise",
                   "not here yet (the model's #348 cuts, MK-09 being #350's): the window for the head's DIGITAL_IN and "
                   "POWER IN plugs (the gusset at y -15 overlaps its -y edge by 2.9 mm), and holes for the input stack's "
                   "rail and base plate"]
    return pc


def mk09_angles():
    """flange-to-beam (2) and far-side (2) angle brackets: 1-1/2 x 1-1/2 x 3/16 in. 6061 angle, sawn 30 long; leg A on
    the plate, leg B on the cross-beam's face (one M6 into a drop-in T-nut)"""
    t, a, hgt = 4.76, 38.1, 30.0
    pc = Piece("MK-09c", "MK-09", "Angle brackets, plates to the cross-beams (4: 2 flange plate, 2 far-side plate)",
               material="6061-T6 angle", qty=4, route="saw + CNC mill",
               state="S1", stock="6061 angle 1-1/2 x 1-1/2 x 3/16 in. sawn 30 long (4 from one 6 in. length)",
               stock_pn="6061 equal angle 1-1/2 x 3/16 in. (PN not read)",
               pos="part x along leg B, y along leg A, z up the 30 mm height; leg A on the plate, leg B on the beam")
    ang = box(0, t, 0, a, 0, hgt).fuse(box(0, a, 0, t, 0, hgt)).clean()
    pc.pre = ang
    pc.solid = ang
    pc.blank = blank_box(0, a, 0, a, 0, hgt)
    pc.hole("A", "clear", "M5", [(t, y, hgt / 2) for y in (BRK_Y[0] + t, BRK_Y[1] + t)], axis="-x", through=True,
            note="M5 x 10 into the plate's taps")
    pc.hole("B", "clear", "M6", [(22.0, t, hgt / 2)], axis="-y", through=True,
            note="M6 x 12 into a drop-in T-nut in the beam's face slot")
    pc.setup("+X", label="leg B down in the vise: 2 x 5.5 in leg A", hold="vise, four at a time on a stop")
    pc.setup("+Y", label="leg A down: 6.6 in leg B", hold="vise, four at a time")
    pc.changes += ["new in v2 (MK-09 in ft_model): two at the flange plate's ends; g3 adds two at the far-side plate's "
                   "ends. Drawn in ft_model as a corner of three 4 mm plates; made here from standard angle"]
    return pc


def mk09_topflange():
    f = FR
    x0, x1 = f["fl_x0"] - P["head_flange"], f["fl_x1"]
    y0, y1 = f["y_f"] - f["h"], f["ry"][1] + f["h"]
    t = 12.0
    pc = Piece("MK-09d", "MK-09", "Head-plate top flange on both cross-beams", material="6061-T651", qty=1,
               route="CNC mill", state="S1",
               stock="1/2 in. 6061-T651 plate, %.0f x %.0f, faced to 12.0" % (x1 - x0 + 8, y1 - y0 + 8),
               stock_pn="McMaster 89155K135 (offcut of the deck's sheet)",
               blank=blank_box(x0 - 4, x1 + 4, y0 - 4, y1 + 4, -0.35, 12.35),
               pos="part (x, y) = world (x, y); part z 0 = underside, on the cross-beams' tops (world z %.1f)" % f["zt"])
    pc.solid = rbox(x0, x1, y0, y1, 0, t, 3.0)
    # issue 486: ft_model's two cuts (#348, #364), drawn here as the model cuts them. The slot over the head's POWER IN
    # plug runs from a 9 mm bridge at the -x edge out through the +x edge; the notch at the -x edge clears MK-22b's
    # 84 mm flange (the adapter as ft_model places lo_parts.collimator_adapter() on the input stack) by 1.5 mm. Both
    # are open to an edge, so they are part of the outline: the vendor's DXF, and the outline's Adaptive here
    yk = LAY + P["head_side"][1] + M.LO.HS25["conn_y"]
    slot = (x0 + 9.0, x1, yk - 12.0, yk + 13.0)
    st0 = M.LO.input_stack()
    sx0 = V(LAX, LAY, f["hb"]) + V(-(f["fl_x1"] - f["fl_x0"]), 0, 0)
    pp0, pd0 = st0["port"]
    a22 = M.LO.place(M.LO.collimator_adapter(), (V(*pp0) + sx0).toTuple(), st0["axes"][0],
                     V(*pd0).cross(st0["axes"][0])).BoundingBox()
    notch = (x0, a22.xmax + 1.5, a22.ymin - 1.5, a22.ymax + 1.5)
    # corner radii a 1/2 in. cutter leaves (R6.35 + 0.15) at the cuts' inside corners
    rr = T.TOOLS[2]["d"] / 2 + 0.15
    pc.cut(rbox(slot[0], slot[1] + rr + 1.0, slot[2], slot[3], -1.0, t + 1.0, rr))
    pc.cut(rbox(notch[0] - rr - 1.0, notch[1], notch[2], notch[3], -1.0, t + 1.0, rr))
    pc.notes += ["issue 486: POWER IN slot x %.1f to the +x edge, y %.2f to %.2f (25 wide, a 9 mm bridge at the -x edge); "
                 "notch for MK-22b x to %.2f, y %.2f to %.2f (its 84 mm flange + 1.5 a side); inside corners R%.2f "
                 "(1/2 in. cutter)" % (slot[0], slot[2], slot[3], notch[1], notch[2], notch[3], rr)]
    pc.hole("A", "cbore", "M6", [(x, y, t) for x in (x0 + 18.0, x0 + 42.0) for y in (f["y_f"], f["ry"][1])],
            through=True, note="M6 x 20 into drop-in T-nuts in both beams' top slots")
    yp0 = f["y_f"] + f["h"]
    pc.hole("B", "cbore", "M5", [((f["fl_x0"] + f["fl_x1"]) / 2, yp0 + x, t) for x in (40.0, 110.0, 190.0, 260.0)],
            through=True, note="M5 x 25 into the flange plate's top edge")
    pc.hole("C", "cbore", "M5", [(x, gy, t) for x in (f["fl_x0"] - 15.0, f["fl_x0"] - 40.0) for gy in GUSSET_Y_FULL],
            through=True, note="M5 x 20 into the full gusset's top edge (MK-09e at y %s), 15 and 40 out from the "
                               "flange plate" % ", ".join("%.1f" % y for y in GUSSET_Y_FULL))
    # issue 486: the slot's -y edge (y %.2f) passes 2.1 mm inside the gusset at y -15 (8 mm: y -19 to -11), so an M5
    # can't sit there: its 5.5 hole needs y <= -16.1 and its thread in the gusset y >= -15.7. M4 at the gusset's
    # mid-plane - 1.0 fits both (hole 0.9 mm from the slot; thread 1.0 mm from the gusset's face); the c'bore breaks
    # 0.9 mm into the slot's wall, which the head clears. Both MK-09g take it, so the two stay one piece
    xs_c = (f["fl_x0"] - 15.0, f["fl_x0"] - 40.0)
    cd4, ch4 = T.CBORE["M4"]
    trap_y = [gy + GUSSET_TRAP_DY for gy in GUSSET_Y_TRAP]
    open_y = [y for y in trap_y if y + cd4 / 2 > slot[2] - 1e-6]      # c'bores the slot's wall cuts into
    shut_y = [y for y in trap_y if y not in open_y]
    if shut_y:
        pc.hole("D", "cbore", "M4", [(x, y, t) for x in xs_c for y in shut_y], through=True,
                note="M4 x 16 into the trapezoid gusset's top edge (MK-09g at y %s), 1.0 mm to -y of its mid-plane "
                     "(issue 486)" % ", ".join("%.1f" % (y - GUSSET_TRAP_DY) for y in shut_y))
    if open_y:
        # FreeCAD's Helix finds no circle in a c'bore the slot's wall has cut (it posts nothing), so these two are a
        # hand-written helix with the 1/8 in. end mill, after the through holes
        pc.hole("E", "clear", "M4", [(x, y, t) for x in xs_c for y in open_y], through=True,
                note="M4 x 16 into the trapezoid gusset's top edge (MK-09g at y %s), 1.0 mm to -y of its mid-plane; "
                     "c'bore %.1f x %.1f, open %.1f mm into the POWER IN slot's wall (issue 486)" % (
                         ", ".join("%.1f" % (y - GUSSET_TRAP_DY) for y in open_y), cd4, ch4,
                         max(y + cd4 / 2 - slot[2] for y in open_y)))
        for x in xs_c:
            for y in open_y:
                pc.cut(cylax(cd4 / 2, (x, y, t + 1.0), (0.0, 0.0, -1.0), ch4 + 1.0))
        pc.features.append(dict(kind="custom_gcode", name="c'bores %.1f x %.1f at holes E, open to the POWER IN slot "
                                "(helix)" % (cd4, ch4), axis="-z", tool=4, late=True,
                                gcode=helix_cbore_gcode([(x, y) for x in xs_c for y in open_y], cd4, t, t - ch4, 4)))
    pc.setup("-Z", face=(1, 0.35), label="underside up: face", hold="vise on the blank's long edges")
    pc.setup("+Z", face=(1, t), outline=(2, -0.3), label="top up: face to 12.0, c'bores, outline",
             hold="toe clamps; then screwed down through holes A")
    pc.changes += ["new in v2 (g2/g3 frame, ft_model): a %.0f x %.0f x 12 flange on both beams' tops, bolted to the "
                   "flange plate's top edge and the three gussets" % (x1 - x0, y1 - y0),
                   "issue 486: drawn here at last, as ft_model cuts them: the slot over the head's POWER IN plug (y "
                   "%.1f to %.1f, 9 mm bridge at the -x edge, open at +x) and the notch at the -x edge round MK-22b's "
                   "flange (x to %.1f, y %.1f to %.1f). The slot passes over the gusset at y -15, so the trapezoids' "
                   "screws (holes D and E) are M4 1.0 mm off their mid-planes (were M5 on them, holes C, whose c'bores "
                   "the slot cut through); the slot's wall still opens holes E's c'bores 0.9 mm, so they are a "
                   "hand-written helix" % (slot[2], slot[3], notch[1], notch[2], notch[3]),
                   "#364 (resume): %.0f deep (was 60), so the POWER IN slot's 9 mm bridge sits 30.6 mm past the "
                   "+-15 V plug (it had 7.6). At 60, MK-22b's flange stopped 8.4 mm short of the -x edge; at %.0f it "
                   "reaches about %.1f mm in, so this piece needs the model's notch (MK-22b's footprint plus 1.5 mm) "
                   "and the slot before it is made. The Xometry quote of issue 367 priced the 60 mm piece" % (
                       P["head_flange"], P["head_flange"], P["head_flange"] - 60.0 - 8.4)]
    return pc


def mk09_gussets():
    """the head plate's gussets, between the flange plate's outer face and the top flange. #364: ft_model draws the one
    at y 22 as the full triangle and the two over the hurrySCAN input stack (y -100.6, -15) as trapezoids that stop
    P['head_gusset_stop'] above its input plate. Two pieces, as the file names variants: MK-09e, the triangle (1), and
    MK-09g, the trapezoid (2). Part frame for both: x 0 = the flange plate's outer face, x < 0 away from the head;
    z 0 = the plate's bottom edge; y 0 = the gusset's mid-plane"""
    f = FR
    H = f["zt"] - (f["hb"] + 5.0)
    W = P["head_gusset_w"]                     # #364: the gussets stay 55 wide; the flange grew to 83
    t = mm(5 / 16)
    zc = GZ_C
    xc = -W * zc / H                               # where the trapezoid's slanted edge meets its lower edge
    out = []
    for pid, ys, qty in (("MK-09e", GUSSET_Y_FULL, len(GUSSET_Y_FULL)), ("MK-09g", GUSSET_Y_TRAP, len(GUSSET_Y_TRAP))):
        trap = pid == "MK-09g"
        z0b = zc if trap else 0.0
        name = ("Head-plate gussets over the input stack, trapezoids (%d)" % qty if trap
                else "Head-plate gusset, full triangle (%d)" % qty)
        pc = Piece(pid, "MK-09", name, material="6061-T651", qty=qty, route="CNC mill", state="S1",
                   stock="5/16 in. 6061 plate (7.94), %.0f x %.0f each" % (W + 8, H - z0b + 8),
                   stock_pn="5/16 in. 6061-T651 plate (PN not read)",
                   blank=blank_box(-W - 4, 4, -t / 2, t / 2, z0b - 4, H + 4),
                   pos="part x 0 = the flange plate's outer face (world x %.1f), x < 0 away from the head; z 0 = the "
                       "plate's bottom edge (world z %.1f in S1 to FT-1); at world y %s" % (
                           f["fl_x0"], f["hb"] + 5.0, ", ".join("%.1f" % g for g in ys)))
        pts = [(0.0, z0b), (0.0, H), (-W, H)] + ([(xc, zc)] if trap else [])
        pc.solid = cq.Workplane("XZ").polyline(pts).close().extrude(t / 2, both=True).val()
        za = GUSSET_Z_TRAP if trap else GUSSET_Z
        pc.hole("A", "tap", "M5", [(0.0, 0.0, z) for z in za], axis="-x", depth=12.0, thread="10",
                note="from the flange plate (flat heads on the head side)" + (
                    "; the trapezoid's plate edge is %.1f long (z %.1f-%.0f), so one screw, %.1f over its lower edge "
                    "and clear of holes B's points (z %.1f)" % (H - zc, zc, H, za[0] - zc,
                                                                 H - 12.0 - 2.1 / math.tan(math.radians(59.0)))
                    if trap else ""))
        if trap:
            # issue 486: under MK-09d's POWER IN slot the top flange can't take an M5 on the mid-plane (MK-09d holes D)
            pc.hole("B", "tap", "M4", [(x, GUSSET_TRAP_DY, H) for x in (-15.0, -40.0)], depth=12.0, thread="10",
                    note="from the top flange (MK-09d holes D), 1.0 mm to -y of the mid-plane: wall 1.3 mm to the "
                         "tap drill, 1.0 to the thread; tap straight")
        else:
            pc.hole("B", "tap", "M5", [(x, 0.0, H) for x in (-15.0, -40.0)], depth=12.0, thread="10",
                    note="from the top flange; 8 mm edge: tap straight")
        pc.setup("+Y", face=(2, t / 2), outline=(2, -t / 2 - 0.3),
                 label="flat up: outline of the %s" % ("trapezoid" if trap else "triangle"),
                 hold="screwed to a sacrificial plate, or %s from one blank on tabs" % ("both" if trap else "all"))
        pc.setup("+X", label="plate edge up (vise): %d x M5" % len(za), hold="vise")
        pc.setup("+Z", label="top edge up (vise): 2 x %s" % ("M4, 1.0 mm off the mid-plane" if trap else "M5"),
                 hold="vise")
        pc.changes += ["new in v2 (g2/g3 frame): %.0f x %.0f triangles, 8 mm in ft_model, 5/16 in. (7.94) plate here; "
                       "bolted to the flange plate and the top flange (the model fuses them)" % (W, H)]
        if trap:
            pc.changes += ["issue 486: the top edge's two screws are M4, 1.0 mm to -y of the mid-plane (MK-09d's holes "
                           "D): MK-09d's POWER IN slot passes 2.1 mm inside the gusset at y -15, where an M5 on the "
                           "mid-plane has no room"]
            pc.changes += ["#364 (new piece): ft_model's gussets at y -100.6 and -15 stop %.0f mm above the input "
                           "stack's input plate (they crossed its rail, input plate and turret), so the triangle's "
                           "lower %.1f mm is cut off: a trapezoid with a %.1f mm plate edge and a %.1f mm lower edge. "
                           "One plate-edge screw at z %.0f (MK-09a's holes C follow); MK-09's FEA to re-run"
                           % (P["head_gusset_stop"], zc, H - zc, -xc, za[0])]
        else:
            pc.changes += ["#364: the one at y 22 (#348 moved it from 15, off the POWER IN plug) stays the full triangle; "
                           "the two over the input stack are MK-09g now (was MK-09e, qty 3)"]
        out.append(pc)
    return out


def mk09_farplate():
    f = FR
    y0, y1 = f["y_f"] + f["h"], f["ry"][1] - f["h"]
    z0, z1 = f["hb"] + 5.0, f["hb"] + 125.0
    Lp, Hp, t = y1 - y0, z1 - z0, 10.0
    pc = Piece("MK-09f", "MK-09", "Head far-side support plate, between both cross-beams (g3)", material="6061-T651",
               qty=1, route="CNC mill", state="S1",
               stock="1/2 in. 6061-T651 plate, %.0f x %.0f, faced to 10.0" % (Lp + 10, Hp + 10),
               stock_pn="McMaster 89155K135 (second sheet)", blank=blank_box(-5, Lp + 5, -5, Hp + 5, -1.35, 11.35),
               pos="part x = world y - %.2f; part y = world z - %.1f; part z 0 = the face on the head's far side "
                   "(world x %.1f)" % (y0, z0, f["xf0"]))
    pc.solid = rbox(0, Lp, 0, Hp, 0, t, 3.0)
    hy = (LAY - P["head_side"][0] + 15.0 - y0, LAY + P["head_side"][1] - 15.0 - y0)
    pc.hole("A", "cbore", "M5", [(x, z, t) for x in hy for z in (20.0, 100.0)], through=True,
            note="into the head's far face: PATTERN EST. (no holes known there: tap the housing or use its cover "
                 "screws; check with SCANLAB)")
    pc.hole("B", "tap", "M5", [(x, f["z_beam"] - z0, t) for x in (BRK_Y[0], BRK_Y[1], Lp - BRK_Y[1], Lp - BRK_Y[0])],
            through=True, thread="through", note="angle brackets MK-09c to the cross-beams")
    pc.setup("-Z", face=(1, 1.35), label="head face up: face", hold="vise jaws on the long edges")
    pc.setup("+Z", face=(1, t), outline=(2, -0.3), label="outer face up: face to 10.0, c'bores, taps, outline",
             hold="screwed down through holes A")
    pc.changes += ["new in v2 (g3, the frame to build: 62 / 101 / 179 Hz in the FEA): a %.0f x %.0f x 10 plate on the "
                   "head's far (+x) face, held at both ends by angle brackets on the cross-beams" % (Lp, Hp),
                   "the head's far face has no published mounting holes: the 4 x M5 here are an estimate"]
    return pc


def port_world(Lv):
    """where MK-22b sits, as ft_model.build() places lo_parts.collimator_adapter(): the input stack (lo_parts.input_stack(),
    #363's three-photo fit) on MK-09's outer face, 12 mm out from the head's entrance face. Returns the port's center on
    the input plate's top face, world (x, y, z), for the level set Lv (L_BOX or L_CUBE)"""
    (px, py, pz), _ = M.LO.input_stack()["port"]
    return LAX - 12.0 + px, LAY + py, Lv["head_bot"] + pz


def mk22_adapter():
    """collimator adapter on the hurrySCAN's input plate (#348, #363; ft_model draws it with
    lo_parts.collimator_adapter(), and this is the same piece): L1's fiber ends in IPG's own collimator (Ø27, 27.4 from a
    calibrated photo: measure it on arrival), which stands vertically on the input plate's Ø48.7 port, so v2's clamp block
    under the front cross-beam (drawn for the QBH collimator L2, not needed) has nothing to hold. An 84 x 84 x 8 flange
    (R4 corners) on the plate's 4 tapped holes, measured on a Ø70 circle on the plate's axes (#363,
    ../cad/vendor/laser-optics/recon/hs25/bp.py, +-0.5; recon/mk22_holes.py checks lo_parts' flange on them), a slit
    sleeve Ø42 x 28 bored to the collimator with a 3 mm lip and its Ø18 beam hole at the plate, and an M4 clamp boss the
    sleeve's full length. Part frame: z 0 = the plate face, the sleeve up (+z = world +z); the bore's axis on the part's
    z axis; +x = world -x (the boss away from the head), +y = world -y (lo_parts' local frame: x = part x, y = -part y,
    z = -part z)."""
    A_ = M.LO.ADAPTER
    fw, t, fr = A_["flange"]                       # 84, 8, R4
    sd, sl = A_["sleeve"]                          # Ø42 x 28
    hr, lip = A_["holes"], A_["lip"]               # the Ø70 circle's radius 35, the 3 mm lip
    ze = t + sl                                    # 36 overall
    rb = M.LO.COLL["d1"] / 2 + 0.05                # the collimator's Ø27 + 0.10: re-cut to the measured diameter + 0.10
    xw, yw, zw = port_world(L_BOX)
    zv = port_world(L_CUBE)[2]
    pc = Piece("MK-22b", "MK-22", "Collimator adapter on the hurrySCAN's input plate: 84 mm flange and slit sleeve",
               material="6061-T6511", qty=1, route="CNC mill + saw slit", state="S1",
               stock="6061 bar 3-1/2 x 3-1/2 in. (88.9 square) sawn 40 long: 2.4 mm a side over the 84 mm flange (a "
                     "2-1/2 or 3 in. bar no longer covers it)",
               stock_pn="6061 bar 3-1/2 x 3-1/2 in. (PN not read)",
               blank=blank_box(-44.45, 44.45, -44.45, 44.45, -2.0, ze + 2.0),
               pos="part z 0 = the input plate's top face (world z %.1f in S1 to FT-1, %.1f in FT-1V), +z = world +z; "
                   "the bore's axis on the plate's Ø48.7 port at world (%.1f, %.1f); part +x = world -x, +y = world -y"
                   % (zw, zv, xw, yw))
    pc.solid = rbox(-fw / 2, fw / 2, -fw / 2, fw / 2, 0, t, fr).fuse(cyl(sd / 2, t - 0.01, ze)).fuse(
        box(19.0, 29.0, -6.0, 6.0, t - 0.01, ze)).clean()
    pc.bore("beam hole Ø18 through the 3 mm lip", 9.0, 0.0, 0.0, 0.0, lip, axis="+z", tool=2)
    pc.boss("sleeve Ø42 and clamp boss 10 x 12, the sleeve's full length (round them: down to the flange)",
            (0.0, sd / 2 - 1.0, ze), t, tool=2)
    pc.bore("collimator bore %.2f, %.0f deep to the lip" % (2 * rb, ze - lip), rb, 0.0, 0.0, ze, lip, tool=6)
    pc.hole("A", "clear", "M4", [(hr, 0.0, t), (-hr, 0.0, t), (0.0, hr, t), (0.0, -hr, t)], through=True,
            note="M4 x 12 SHCS into the input plate's 4 tapped holes round the port, on a Ø70 circle on the flange's "
                 "axes (measured +-0.5: ../cad/vendor/laser-optics/recon/hs25/bp.py; recon/mk22_holes.py checks the "
                 "flange on them)")
    pc.hole("B", "tap", "M4", [(24.0, 6.0, 22.0)], axis="-y", through=True, thread="5",
            note="clamp screw across the slit: drill 3.3 through both halves, tap through, then open the +y half to 4.5")
    pc.hole("C", "clear", "M4", [(24.0, 6.0, 22.0)], axis="-y", depth=5.4, tip=False,
            note="the +y half opened to 4.5 so the screw pulls the halves together")
    pc.cam_solid = pc.solid
    pc.cut(box(13.0, 30.0, -0.75, 0.75, 10.0, ze + 1.0))
    pc.manual.append(("slit 1.5 wide from the bore out through the boss, 26 long, stopping 2 mm short of the flange "
                      "(slitting saw or bandsaw)", 10.0))
    pc.setup("-Z", face=(2, 0.0), outline=(2, -8.3), label="plate face up: face, the beam hole, the flange's outline",
             hold="vise on the bar's sides")
    pc.setup("+Z", face=(2, ze), label="sleeve end up: face to 36.0, round the sleeve and boss to the flange, the "
             "collimator bore, holes A", hold="vise on the flange's edges (8 mm)")
    pc.setup("+Y", label="boss side up: the clamp-screw hole", hold="vise on the flange's x edges, the sleeve level")
    pc.tol += ["bore %.2f +0.05/0 (the collimator's Ø27 is from photos: measure the collimator's diameter before "
               "boring and re-cut to it + 0.10), square to the plate face within 0.05" % (2 * rb),
               "plate face flat within 0.02 (it seats on the input plate and sets the collimator square to the beam)",
               "holes A on Ø70.0 +-0.1, on the flange's axes (the taps were measured +-0.5: check them on the plate "
               "before drilling)"]
    pc.notes += ["the flange overhangs the input plate's edge on part +y (world -y) by 3.3 mm (the plate spans 38.7 / "
                 "42.3 mm either side of the port there); nothing of the stack is under the overhang"]
    pc.changes += ["#348 (redrawn): v2's clamp block hung under the front cross-beam held the QBH collimator L2, which "
                   "the laser doesn't need: its fiber ends in IPG's own collimator, which stands vertically on the input "
                   "plate's port (listing photos 06 and 08). Now a flange on the plate's 4 x M4 and a slit sleeve",
                   "#363: the 84 x 84 flange of lo_parts.collimator_adapter(), with its 4 x M4 on the Ø70 circle on the "
                   "flange's axes that #363 measured on the plate (was 56 x 56 on an estimated 44 mm square); the stock "
                   "goes from a 2-1/2 in. square bar to 3-1/2 in.; the port moved with #363's three-photo fit of the "
                   "input stack and the head's 4.6 mm rise (pos above). The collimator's diameter is still from photos: "
                   "measure it before boring"]
    return pc


def mk22_cage():
    pc = Piece("MK-22a", "MK-22", "Coaxial branch plate: SM1 bore and 30 mm cage on the mirror block's back face",
               material="6061-T651", qty=1, route="CNC mill", state="S1",
               stock="3/8 in. 6061 plate (9.53), 64 x 64, faced to 8.0", stock_pn="3/8 in. 6061 plate (PN not read)",
               blank=blank_box(-32, 32, -32, 32, -0.76, 8.77), pos="part z 0 = the face on the mirror block")
    t = 8.0
    pc.solid = rbox(-30, 30, -30, 30, 0, t, 3.0)
    pc.bore("SM1 bore 25.6 (SM1 thread: Thorlabs SM1 tap)", 12.8, 0, 0, t, 0, tool=3)
    pc.hole("A", "plain", "6.1", [(sx * 15.0, sy * 15.0, t) for sx in (-1, 1) for sy in (-1, 1)], through=True,
            note="30 mm cage rods (6 mm), bonded or held by M3 set screws from the edge")
    pc.hole("B", "cbore", "M4", [(sx * 22.0, sy * 22.0, t) for sx in (-1, 1) for sy in (-1, 1)], through=True,
            note="to the mirror block's back face: PATTERN EST. (the block was drawn from listing photos)")
    pc.setup("-Z", face=(2, 0.76), label="block face up: face", hold="vise")
    pc.setup("+Z", face=(2, t), outline=(2, -0.3), label="top up: face to 8, SM1 bore, cage holes, c'bores, outline")
    pc.changes += ["new in v2 (MK-22 in ft_model, not drawn there): the photodiode branch (MON4) mounts on the input "
                   "mirror block's back port through this plate"]
    return pc


# ====================================================================================================================
# MK-10 beam tubes and lens collar
# ====================================================================================================================
def beam_tube_len(L):
    """center section: from the window flange's top (the fab's cube ring is 12 tall, the model's 10) to the collar's floor
    ring (ft_model: cs_len = (lens_bot - 10) - (roof_out + 16))"""
    return (L["lens_bot"] - 10.0) - (L["roof_out"] + WR_H + 6.0)


def mk10_tube(which):
    """beam-tube center sections: 'long' = the box's (FT-1T3: Ø95 x Ø88, ft_model P['win_t3'] tube_or / tube_ir, from
    3-3/4 x 1/8 in. tube), 'short' = the cube's (round 3: Ø60.3 x Ø54)"""
    box_ = which == "long"
    L = L_BOX if box_ else L_CUBE
    if box_:
        hr = W3["window"][1] + 2.5                                      # the box ring's height (ft_model)
        ln = (L["lens_bot"] - 10.0) - (L["roof_out"] + hr + 6.0)
        ro, ri = mm(3.75) / 2, mm(3.75) / 2 - mm(0.125)                 # 95.25 x 3.18 wall: ID 88.9
        stock = "6061 round tube 3-3/4 x 0.125 in. wall (95.25 x 3.18; ID 88.9)"
        o_cl = 20.0
    else:
        ln = beam_tube_len(L)
        ro, ri = 30.16, 27.0
        stock = "6061 round tube 60.3 x 3.18 wall (2-3/8 x 0.125 in.; ID 54)"
        o_cl = 12.0
    split = P["tube_split"]["box" if box_ else "cube"]                 # the halves slide off along this axis
    sa = "y" if split == "x" else "x"                                   # the seams are on this axis
    pc = Piece("MK-10" + ("a" if box_ else "b"), "MK-10",
               "Beam tube center section, %s, Ø%.0f (%.1f long), split in two half-shells"
               % ("long (box)" if box_ else "short (cube)", 2 * ro, ln),
               material="6061-T6 tube %s" % ("3-3/4 x 0.125 in." if box_ else "2-3/8 x 0.125 in."), qty=1,
               route="saw + lathe + CNC mill + slitting saw", state="S2" if box_ else "FT-1V",
               stock=stock, stock_pn="6061 round tube (PN not read)", blank=blank_cyl(ro, -2.0, ln + 2.0),
               pos="part z 0 = bottom end on the window flange's spigot; the halves slide off along %s" % split)
    turned = ring(ro, ri, 0, ln)
    if box_:                                        # ft_model d82410f: a counterbore over the flange's Ø91 spigot
        cbr, cbd = W3["tube_cb"]
        turned = turned.cut(cyl(cbr, -1.0, cbd))
    pc.pre = turned
    pc.solid = turned
    zm = ln / 2
    dz = min(8.0, ln / 2 - 4.0)
    for sgn in (1, -1):
        ax = ("-" if sgn > 0 else "+") + sa
        pts = []
        for o in (-o_cl, o_cl):
            for z in (zm - dz, zm + dz):
                c = math.sqrt(ro ** 2 - o ** 2)
                pts.append((o, sgn * c, z) if sa == "y" else (sgn * c, o, z))
        pc.hole("A" if sgn > 0 else "B", "tap", "M3", pts, axis=ax, depth=4.5, thread="through the wall",
                note="toggle clamp across the %s%s seam (latch body on one half, catch on the other; bought)"
                % ("+" if sgn > 0 else "-", sa))
    pc.cam_solid = pc.solid
    kerf = box(-0.4, 0.4, -ro - 1, ro + 1, -1, ln + 1) if split == "x" else box(-ro - 1, ro + 1, -0.4, 0.4, -1, ln + 1)
    pc.cut(kerf)
    pc.lathe_op("saw, face both ends to %.1f +-0.2, deburr" % ln, 2 * face_min(2 * ro, 2 * ri) + 4.0)
    if box_:
        pc.lathe_op("bore the lower end Ø%.0f x %.1f deep for the flange's Ø%.0f spigot (boring bar)"
                    % (2 * cbr, cbd, 2 * W3["spigot_lo"][0]), 10.0)
    pc.manual.append(("slit both seams with a 0.8 mm slitting saw (tube in a fixture), deburr", 25.0 if not box_ else 35.0))
    pc.manual.append(("bond a 0.5 mm bare-aluminum light-baffle strip along the inside of one half's seams (not "
                      "black tape or foam: issue 451)", 10.0))
    pc.setup("+" + sa.upper(), label="+%s seam up in V-blocks: 4 x M3 for its toggle clamp" % sa, hold="V-blocks")
    pc.setup("-" + sa.upper(), label="-%s seam up: 4 x M3" % sa, hold="V-blocks")
    pc.tol += ["length %.1f +-0.2; ends square within 0.1 (it butts on the flange and the collar)" % ln,
               "the halves match at the seams within 0.2 (light-tight with the baffle strip)"]
    if box_:
        pc.tol += ["lower end's counterbore Ø%.1f +0.1/0 x %.1f +0.2/0, concentric with the bore within 0.1" % (2 * cbr, cbd)]
    if box_:
        pc.changes += ["FT-1T3 (new): the box's center section for the Ø100 window stack: ft_model's Ø95 x Ø88, from "
                       "3-3/4 x 1/8 in. tube as bought (ID 88.9: the collar's Ø87 spigot sits in it with 0.95 mm a "
                       "side, ft_model 0.5), %.1f long" % ln,
                       "d82410f (ft_model): the lower end counterbored Ø%.0f x %.1f over the flange's Ø%.0f x %.0f "
                       "spigot (0.5 mm a side and 0.5 mm over its top); the wall there is %.2f mm on the 95.25 tube "
                       "(ft_model 1.75 on Ø95). Turned before the tube is slit" % (2 * cbr, cbd, 2 * W3["spigot_lo"][0],
                                                                                 W3["spigot_lo"][1], ro - cbr),
                       "split lengthwise in two half-shells held by 2 toggle clamps, as round 3's"]
    else:
        pc.changes += ["v2: the beam tube's center section, split lengthwise into two half-shells held by 2 toggle "
                       "clamps; it seats over the window flange's spigot and the collar's (ft_model). %.1f long: "
                       "ft_model's %.1f less the fab's 2 mm taller window ring" % (ln, ln + 2.0),
                       "FT-1T3: the cube's only (FT-1V)"]
    pc.changes += ["issue 451: bare inside, not black-anodized. The tube's bore takes the melt pool's mirror return "
                   "(about 60 W averaged over the T3 bed, up to 270 W at one point, at 400 W) and, with an uncoated "
                   "cover slide, its ghost's focus (up to 567 kW/cm2); bare 6061 absorbs about a tenth of it, black "
                   "anodize most of it (both estimates; no 1070 nm data for either)"]
    pc.finish = "6061 as is, bare inside: do not black-anodize the bore (issue 451: back reflection)"
    return pc


def mk10_collar(which="box"):
    """the lens collar with the beam tube's upper spigot: the box's for the Ø88 tube (FT-1T3, MK-10c) or the cube's for
    the Ø54 one (round 3's, MK-10d)"""
    box_ = which == "box"
    L = L_BOX if box_ else L_CUBE
    lb = L["lens_bot"]
    if box_:
        tx, ty = TXB - LAX, TYB - LAY                # the tube's center from the lens axis: (0, 20)
        sp_r, sp_h = W3["spigot"]
    else:
        tx, ty = TXC - LAX, TYC - LAY                # (0, 6) in the cube
        sp_r, sp_h = SPIG_R, SPIG_H
    sp_w = SPIG_W
    ri, ro = P["lens_d"] / 2 + 0.7, 68.0
    H = 40.0                                         # floor 6 + collar 34 (ft_model)
    pc = Piece("MK-10c" if box_ else "MK-10d", "MK-10",
               "Lens collar with the tube's upper spigot Ø%.0f (%s)" % (2 * sp_r, "box" if box_ else "cube"),
               material="6061-T651", qty=1, route="CNC mill", state="S2" if box_ else "FT-1V",
               stock="1-3/4 in. 6061 plate (44.45), 140 x 140", stock_pn="1-3/4 in. 6061-T651 plate (PN not read)",
               blank=blank_box(-70, 70, -70, 70, -3.7, 40.75),
               pos="part (x, y) = from the lens axis; part z 0 = the floor's underside (world z %.1f); the spigot "
                   "hangs 3 below at (%.0f, %.0f)" % (lb - 10.0, tx, ty))
    # the tube's bore through the floor and the spigot: the spigot's own bore, or on the box (FT-1T3, the tube at y -10
    # since 1d1b944, 20 mm off the lens axis) small enough to stay inside the lens bore's floor (r ri - 0.6), so the
    # floor keeps a closed outline for the lens bore's Adaptive (a bore past it left a 206 cm3 pillar) and under the lens
    br = min(sp_r - sp_w, ri - math.hypot(tx, ty) - 0.6)
    body = cyl(ro, 0, H).cut(cyl(ri, 6.0, H + 1))
    body = body.fuse(ring(sp_r, br, -sp_h, 0.01, tx, ty)).clean()
    body = body.cut(cyl(br, -sp_h - 1, 7.0, tx, ty))
    pc.solid = body
    pc.features.append(dict(kind="adaptive", name="lens bore %.1f x 34 (adaptive, 3/4 in.)" % (2 * ri), axis="-z", tool=6,
                            probe=[0.0, -(ri - 8.0), 6.0], note="", z_top=None, use_outline=True))
    pc.boss("spigot %.0f x %.1f wall x %.0f, inside the center section's upper end" % (2 * sp_r, sp_w, sp_h),
            (tx, ty + sp_r - sp_w / 2, -sp_h), 0.0, axis="+z", tool=2)
    pc.bore("tube bore %.0f through the floor and the spigot" % (2 * br), br, tx, ty, -sp_h, 6.0, axis="+z", tool=2)
    pc.hole("A", "tap", "M3", [(ro, 0.0, z) for z in (11.0, 23.0)], axis="-x", depth=5.0, thread="4",
            note="beam-tube interlock switch D4NS-2CF (S5) on the +x side (est.)")
    wall_b = math.sqrt(ro ** 2 - 25.0 ** 2) - math.sqrt(ri ** 2 - 25.0 ** 2)
    pc.hole("B", "tap", "M4", [(math.sqrt(ro ** 2 - 25.0 ** 2), sy, 30.0) for sy in (-25.0, 25.0)], axis="-x",
            depth=round(wall_b + 1.0, 2), thread="through the wall", note="nylon-tip set screws onto the lens body")
    pc.setup("+Z", face=(2, H), outline=(2, 18.0), label="open end up: face to 40, outline to z 18, lens bore",
             hold="blank on parallels, toe clamps")
    pc.setup("-Z", face=(2, sp_h), outline=(2, -17.5), label="floor up: face to the spigot, the outline's rest, round "
             "the spigot, the %.0f bore" % (2 * (sp_r - sp_w)), hold="soft jaws in the lens bore (ID clamp)")
    pc.setup("+X", label="on its side: interlock-switch taps, two set screws", hold="vise, V-block")
    pc.tol += ["lens bore %.1f +0.3/0 (the LINOS lens is 119.8)" % (2 * ri), "spigot OD %.0f -0.10/0" % (2 * sp_r)]
    if box_:
        need = M.beam_need_r("FT-1", lb - 10.0, (TXB, TYB))
        pc.changes += ["FT-1T3 (new): the box's collar for the Ø88 tube: spigot Ø%.0f x %.1f wall x %.0f, %.0f mm off the "
                       "lens axis (ft_model)" % (2 * sp_r, sp_w, sp_h, ty),
                       "the floor and the spigot bored Ø%.0f, not ft_model's first Ø88 (Ø80 since 262e1da), which leaves the spigot hanging in air "
                       "(round 3 found the same on the Ø54), nor the spigot's Ø84: with the tube at y -10 (1d1b944) its "
                       "center is %.0f mm off the lens axis, and a Ø84 bore reaches r %.1f, past the lens bore's floor "
                       "(r %.1f): the floor would lose its closed outline under the lens. The beam needs r %.1f there"
                       % (2 * br, math.hypot(tx, ty), math.hypot(tx, ty) + sp_r - sp_w, ri, need),
                       "as round 3: bore %.1f for the LINOS lens, OD 136, 34 tall on a 6 mm floor, two nylon-tip M4 set "
                       "screws" % (2 * ri)]
    else:
        pc.changes += ["v2: bore 112 -> %.1f for the LINOS lens (119.8), OD 136, 34 tall on a 6 mm floor (ft_model); the "
                       "tube's upper spigot hangs under the floor, %.0f mm off the lens axis" % (2 * ri, ty),
                       "the floor bored 50, the spigot's bore (ft_model's 54 leaves the spigot hanging in air)",
                       "FT-1T3: the cube's own collar (FT-1V), with the spigot on the cube's tube center (round 3's served "
                       "the box's (0, 13)); the box's is MK-10c"]
    return pc


# ====================================================================================================================
# MK-11 slot nozzle and exhaust collector
# ====================================================================================================================
def mk11_nozzle():
    pc = Piece("MK-11a", "MK-11", "Slot nozzle 45 x 4", material="6061-T6511", qty=1, route="CNC mill", state="FT-0",
               stock="6061 bar 3/4 x 1-1/4 in. (19.05 x 31.75) sawn 65 long",
               stock_pn="6061 bar 3/4 x 1-1/4 in. (PN not read)",
               blank=blank_box(-32.5, 32.5, -54.5, -54.5 + 31.75, -3.5, 15.55),
               pos="part (x, y) = world (x, y); part z 0 = well-block top (powder plane)")
    H = 12.0
    body = box(-30.5, 30.5, -46, -27, 0, H)
    boss = box(-5.0, 5.0, -52.0, -45.5, 0.0, H)
    pc.solid = body.fuse(boss).clean()
    pc.pocket("plenum 45 x 10 x 8 (open below, closed by the block top)", rbox(-22.5, 22.5, -39, -29, -1, 8.0, 1.6),
              (0, -34.0, 8.0), axis="+z", tool=4)
    pc.opening("slot exit 45 x 4 through the 2 mm front wall", box(-22.5, 22.5, -29.5, -26.0, 2.0, 6.0),
               (0, -27.0, 9.0), -29.5, axis="-y", tool=4)
    pc.hole("A", "plain", "6.40", [(0.0, -52.0, 6.0)], axis="+y", depth=15.0,
            note="1/4 in. 316 feed tube (89785K824) bonded or pressed in")
    pc.hole("B", "cbore", "M3", [(sx, -33.5, H) for sx in (-27.0, 27.0)], through=True, note="to the well block")
    pc.setup("-Z", face=(2, 0.0), label="bottom up: face, plenum", hold="vise")
    pc.setup("+Z", face=(2, H), outline=(2, -0.3), label="top up: face to 12, outline with the boss, c'bores")
    pc.setup("+Y", label="front face up: slot exit (1/8 in. end mill)", hold="vise on the x ends")
    pc.setup("-Y", label="boss up: feed-tube hole", hold="vise on the x ends")
    pc.changes += ["6061 instead of 304 (machined block, argon at <= 200 C)", "12 mm tall (was 8) and 61 long (was 55): "
                   "room for a plenum, the 1/4 in. feed tube and two M3 screws",
                   "feed: a 6.4 mm socket in the model's Ø10 boss, tube bonded in; plenum sealed by the block top"]
    return pc


def mk11_collector():
    pc = Piece("MK-11b", "MK-11", "Exhaust collector", material="6061-T6511", qty=1, route="CNC mill", state="FT-0",
               stock="6061 bar 3/4 x 1-1/4 in. sawn 70 long", stock_pn="6061 bar 3/4 x 1-1/4 in. (PN not read)",
               blank=blank_box(-35.0, 35.0, 26.0, 26.0 + 31.75, -2.5, 16.55),
               pos="part (x, y) = world (x, y); part z 0 = well-block top")
    H = 14.0
    body = box(-33, 33, 27, 40, 0, H)
    boss = box(-8.0, 8.0, 39.5, 48.0, 0.0, H)
    pc.solid = body.fuse(boss).clean()
    pc.pocket("plenum 50 x 7 x 10 (open below)", rbox(-25, 25, 29.0, 36.0, -1, 10.0, 1.6), (0, 32.5, 10.0), axis="+z",
              tool=4)
    pc.opening("inlet window 50 x 6 through the 2 mm front wall", box(-25, 25, 26.0, 29.5, 2.0, 8.0),
               (0, 27.0, 11.0), 29.5, axis="+y", tool=4)
    pc.hole("A", "plain", "9.6", [(0.0, 48.0, 7.0)], axis="-y", depth=13.0,
            note="3/8 in. exhaust tube bonded in, then the hose to the HEPA")
    pc.hole("B", "cbore", "M3", [(sx, 33.5, H) for sx in (-29.5, 29.5)], through=True, note="to the well block")
    pc.setup("-Z", face=(2, 0.0), label="bottom up: face, plenum")
    pc.setup("+Z", face=(2, H), outline=(2, -0.3), label="top up: face to 14, outline with the boss, c'bores")
    pc.setup("-Y", label="front face up: inlet window")
    pc.setup("+Y", label="boss up: exhaust-tube hole")
    pc.changes += ["6061 instead of 304", "14 mm tall (was 10) and 66 long (was 60): plenum, a 3/8 in. outlet tube "
                   "and two M3 screws; the outlet's 9.6 bore halves the gas speed of a 1/8 NPT fitting"]
    return pc


# ====================================================================================================================
# MK-12 stage shield (sheet)
# ====================================================================================================================
def mk12(which="box"):
    """stage shield: the box's for FT-1's X-LSM150B (FT-1T3: 51 mm longer, MK-12) or the cube's for the X-LSM100B
    (round 3's, FT-1V: MK-12b)"""
    box_ = which == "box"
    if box_:
        yr, x0r, half, feet = RC150["y"], RC150["x0"], RC150["travel"] / 2, SHIELD_FOOT_X150
    else:
        yr, x0r, half, feet = P["rc_y"], P["rc_x0"], P["rc_travel"] / 2, SHIELD_FOOT_X
    ext = half - P["rc_travel"] / 2                                  # ft_model: 25.4 more each way on the X-LSM150B
    x0, x1 = x0r - 78.0 - ext, x0r + 88.0 + ext                      # ft_model
    y0, y1 = yr - 25.0, yr + 25.0
    sx0, sx1 = x0r - half - 22.0, x0r + half + 22.0
    t = 0.91
    pc = Piece("MK-12" if box_ else "MK-12b", "MK-12",
               "Stage shield, %s (%.0f long)" % ("X-LSM150B (box)" if box_ else "X-LSM100B (cube)", x1 - x0),
               material="304 sheet 0.036 in. (0.91)", qty=1,
               route="sheet: laser-cut and bent (SendCutSend)", state="FT-1" if box_ else "FT-1V",
               stock="SendCutSend 304 stainless, 0.036 in. class (their gauge list not read)",
               stock_pn="flat pattern out/dxf/%s.dxf" % ("MK-12" if box_ else "MK-12b"),
               pos="part (x, y) = world (x, y); part z 0 = deck top")
    z_top = P["rc_h"] + 8.0                         # ft_model: shield underside 8 over the carriage top (2 over the foot)
    top = box(x0, x1, y0, y1, z_top, z_top + t)
    # #349: square ends (the full-round ends narrowed the slot where the bracket's corners arrive at full travel) and
    # 14 wide (yr - 24 .. yr - 10): the bracket's foot-to-upright fillet (R6.5) rises through this plane to y yr - 12.2
    sly0, sly1 = yr - 24.0, yr - 10.0
    top = top.cut(box(sx0, sx1, sly0, sly1, z_top - 1, z_top + 2))
    skirt = box(x0, x1, y0 - 1.0, y0 - 1.0 + t, 0, z_top + t)
    foot = box(x0, x1, y0 - 11.0, y0 - 1.0, 0, t)
    s_ = top.fuse(skirt).fuse(foot)
    for x in feet:
        s_ = s_.cut(cyl(1.7, -1, 2, x, yr - 31.0))
    pc.solid = s_
    ba = bend_allowance(90, t=t, r=t)
    h_sk = z_top + t
    W = x1 - x0
    v_top = (y1 - y0) - t
    v_sk = h_sk - 2 * t
    pts = [(0, 0), (W, 0), (W, v_top + ba + v_sk + ba + 10.0 - t), (0, v_top + ba + v_sk + ba + 10.0 - t)]
    slot_v = (y1 - sly1) - t / 2
    pc.sheet = dict(thickness=t, k_factor=K_FACTOR, outline=[[round(a, 3), round(b, 3)] for a, b in pts],
                    slot=dict(u0=sx0 - x0, u1=sx1 - x0, v0=slot_v, v1=slot_v + (sly1 - sly0), ends="square"),
                    holes=[[x - x0, v_top + ba + v_sk + ba + 5.0, 3.4] for x in feet],
                    bends=[dict(line="top/skirt", v=round(v_top + ba / 2, 3), angle=90.0, inside_r=t,
                                allowance=round(ba, 3)),
                           dict(line="skirt/foot", v=round(v_top + ba + v_sk + ba / 2, 3), angle=90.0, inside_r=t,
                                allowance=round(ba, 3))])
    pc.tol += ["bends +-1 deg; slot 14 +-0.3 wide; holes +-0.2"]
    pc.changes += ["v2: %.0f x 50 top with a %.1f x 12 slot, a %.0f mm skirt (ft_model)" % (W, sx1 - sx0, h_sk),
                   "added: a 10 mm foot along the skirt with 3 x 3.4 holes to the deck (M3)", "slot ends full round (R6)",
                   "#349: the slot 14 wide (to yr - 10) with square ends: swept against fab's real bracket (MK-08e / "
                   "MK-28e), its R6.5 foot fillet rises through the shield to yr - 12.2 (0.14 clear of the old edge) and "
                   "its corners reached the R6 ends at full travel (0.6 mm3)"]
    if box_:
        pc.changes += ["FT-1T3: for the X-LSM150B at y %.0f: %.1f mm longer than the cube's, the slot %.1f mm longer "
                       "(ft_model)" % (yr, 2 * ext, 2 * ext)]
    else:
        pc.changes += ["FT-1T3: the cube's only (FT-1V keeps the X-LSM100B); the box's is MK-12"]
    pc.finish = "as supplied (2B)"
    return pc


# ====================================================================================================================
# MK-13, MK-14 cube plates (Ideal Vacuum P108171 blanks)
# ====================================================================================================================
def iv_blank(z_out_top=True):
    """the 12 in. blank as ft_model draws it: plate 301.8 square x (22.9 - 7.6) plus a 264 square x 7.6 boss. Part
    frame: centre of the plate, z 0 = the boss face (inside), outside face at z 22.9"""
    pw, pt, bs, op = P["cube_plate"], P["cube_plate_t"], P["cube_boss"], P["cube_open"] - 2.0
    return box(-pw / 2, pw / 2, -pw / 2, pw / 2, bs, pt).fuse(box(-op / 2, op / 2, -op / 2, op / 2, 0, bs))


def mk13():
    pt = P["cube_plate_t"]
    pc = Piece("MK-13", "MK-13", "Cube top plate (Ideal Vacuum P108171 blank: window ring, drop tube, camera port)",
               material="6061 (Ideal Vacuum blank)", qty=1, route="CNC mill + tilted setup", state="FT-1V",
               stock="Ideal Vacuum P108171 blank plate (E2)", stock_pn="Ideal Vacuum P108171 (parts.csv E2)",
               blank=blank_box(-150.9, 150.9, -150.9, 150.9, 0, pt), seal=True,
               pos="part z 0 = boss face (inside); part (x, y) = world (x, y) - (%.0f, %.0f)" % (XC, YC))
    s_ = iv_blank()
    pc.pre = s_
    pc.solid = s_
    wx, wy = (c - d for c, d in zip(M.window_centre("FT-1V"), (XC, YC)))
    dx, dy = (c - d for c, d in zip(DROP_C, (XC, YC)))
    cam = M.camera_geometry("FT-1V")
    cx, cy = cam["W"][0] - XC, cam["W"][1] - YC
    pc.pocket("spot face 104 x 0.3 for the window ring's O-ring (Ra 0.8)", cyl(52.0, pt - 0.3, pt + 1, wx, wy),
              (wx + 45.0, wy, pt - 0.3), tool=2)
    pc.bore("window bore 53", 26.5, wx, wy, pt, 0, tool=2)
    pc.hole("A", "tap", "M5", [(wx + c[0], wy + c[1], pt - 0.3) for c in [polar(BC_R, 45 * k) for k in range(8)]],
            depth=12.0, thread="10", note="window stack (blind: no leak path)")
    pc.hole("B", "tap", "M4", [(dx + c[0], dy + c[1], 0.0) for c in [polar(38.5, 22.5 + 90 * k) for k in range(4)]],
            axis="+z", depth=9.0, thread="7", note="cover-slide drop tube MK-02f, inside")
    pc.hole("C", "tap", "M3", [(cx + c[0], cy + c[1], pt) for c in [polar(21.5, 45 + 90 * k) for k in range(4)]],
            depth=8.0, thread="6", note="camera port block MK-19b (blind; issue 353: its holes are turned to match)")
    pc.manual.append(("camera bore 26 along the line of sight, %.1f deg from vertical: plate on a tilting table or sine "
                      "plate, helix-milled through (a tilted setup: 45 min to set up, 15 min to cut; estimate)"
                      % cam["tilt_deg"], 60.0))
    pc.cam_solid = pc.solid
    pc.cut(_tilted_bore(13.0, (cx, cy, pt), cam["u"]))
    pc.setup("+Z", label="outside face up: spot face, window bore, 8 x M5, 4 x M3", hold="toe clamps on the plate edge")
    pc.setup("-Z", label="boss face up: 4 x M4 for the drop tube", hold="toe clamps; the boss on parallels")
    pc.tol += ["spot face 104 x 0.3: flatness 0.02, Ra 0.4 um (window ring's AS568-140 seal)",
               "bore 53 +0.2/0, true position 0.2 to the plate centre; the plate's own O-ring face untouched",
               "camera bore: +-0.5 deg on its tilt (it only has to clear the camera's view cone)"]
    pc.changes += ["v2: window bore at the cube's window centre (%.0f, %.0f from the plate centre); a 26 camera bore "
                   "along the camera's line of sight (%.1f deg, a tilted setup: estimated, not programmed); 4 x M4 "
                   "inside for the cover-slide drop tube" % (wx, wy, cam["tilt_deg"]),
                   "kept from v1: 104 spot face for the ring's face seal, 8 x M5 blind"]
    return pc


def _tilted_bore(r, p, u, length=120.0):
    return M._place_axis(cq.Solid.makeCylinder(r, length, V(0, 0, -length / 2), V(0, 0, 1)), p, u)


def mk14():
    pt = P["cube_plate_t"]
    pc = Piece("MK-14", "MK-14", "Cube bottom plate (P108171 blank, bored for the rod gland)",
               material="6061 (Ideal Vacuum blank)", qty=1, route="CNC mill", state="FT-1V",
               stock="Ideal Vacuum P108171 blank plate (E2)", stock_pn="Ideal Vacuum P108171 (parts.csv E2)",
               blank=blank_box(-150.9, 150.9, -150.9, 150.9, 0, pt), seal=True,
               pos="part z 0 = boss face (inside, the deck sits on it); rod at part (x, y) = (-xc, -yc)")
    s_ = iv_blank()
    pc.pre = s_
    pc.solid = s_
    rx, ry = -XC, -YC
    g = P["gland_screw"]
    pc.bore("rod hole 20", 10.0, rx, ry, 0.0, pt, axis="+z", tool=3)
    pc.pocket("spot face 56 x 0.3 for the gland's AS568-031 (Ra 0.8)", cyl(28.0, pt - 0.3, pt + 1, rx, ry),
              (rx + 24.0, ry, pt - 0.3), axis="-z", tool=3)
    pc.hole("A", "clear", "M5", [(rx + sx, ry + sy, pt - 0.3) for sx in (-g, g) for sy in (-g, g)],
            through=True, note="gland screws into the deck, inside the gland's face seal")
    pc.hole("B", "tap", "M6", [(sx * 112.0, sy * 92.1, 0.0) for sx in (-1, 1) for sy in (-1, 1)], axis="+z", depth=12.0,
            thread="10", note="deck screws (blind), ft_model's (+-112, +-92.1)")
    pc.setup("+Z", label="outside face up: spot face, gland holes", hold="toe clamps on the plate edge")
    pc.setup("-Z", label="boss face up: rod hole, deck taps", hold="toe clamps; the boss on parallels")
    pc.tol += ["spot face 56 x 0.3: flatness 0.02, Ra 0.4 um", "holes A +-0.1 to the rod hole"]
    pc.changes += ["v2: the deck screws are 4 x M6 blind at (+-112, +-92.1) about the cube centre (v1 4 x M5 at the "
                   "corners); the gland holes stay inside the gland's face seal at (+-%.1f, +-%.1f)" % (g, g)]
    return pc


# ====================================================================================================================
# MK-15 stage bracket plate, riser, rod clamp
# ====================================================================================================================
RISER_TAPS = [(sx * 15.0, sy * 15.0) for sx in (-1, 1) for sy in (-1, 1)]     # plate to riser, M5 from below


def mk15_plate():
    h = 15.0
    ry = FR["ry"]
    y0, y1 = ry[0] - h, ry[1] + h                                  # ft_model: across both base rails
    pc = Piece("MK-15a", "MK-15", "Piston-stage bracket plate", material="6061-T651", qty=1, route="CNC mill",
               state="FT-1", stock="1/2 in. 6061-T651 plate, 190 x %.0f, faced to 10.0" % (y1 - y0 + 10),
               stock_pn="McMaster 89155K135 (second sheet)", blank=blank_box(-95, 95, y0 - 5, y1 + 5, -1.35, 11.35),
               pos="part (x, y) = world (x, y); part z 0 = underside, on the base rails (world z %.1f)"
                   % (P["bench_z"] + 2 * h))
    t = 10.0
    pc.solid = rbox(-90, 90, y0, y1, 0, t, 5.0)
    pc.hole("A", "clear", "M6", [(sx * 70.0, y, t) for sx in (-1, 1) for y in ry], through=True,
            note="M6 x 16 into drop-in T-nuts (5278N47) in the base rails (ft_model)")
    pc.hole("B", "cbore", "M5", [(x, y, 0.0) for x, y in RISER_TAPS], axis="+z", through=True,
            note="riser screws from below")
    pc.setup("-Z", face=(1, 1.35), label="bottom up: face, c'bores, drill through")
    pc.setup("+Z", face=(1, t), outline=(2, -0.3), label="top up: face to 10, outline", hold="screwed down through A")
    pc.changes += ["v2: 180 x %.1f across both base rails (ft_model; v1 190 x 270)" % (y1 - y0),
                   "added: 4 x M6 to the base rails at (+-70, rails), 4 x M5 c'bored for the riser"]
    return pc


def mk15_riser():
    import ft_vendor as VEN

    L = L_BOX
    base = (0 - P["sub_t"] - P["hp_t"] - L["rod_vis"]) - P["rod_end_z"] - P["vs_h"] - (0 - P["pz_bot"])
    h = base - (P["bench_z"] + 2 * 15.0 + 10.0)
    pc = Piece("MK-15b", "MK-15", "Piston-stage riser", material="6061-T651", qty=1, route="CNC mill", state="FT-1",
               stock="1 in. 6061 plate (25.4), 70 x 70, faced to %.1f" % h, stock_pn="1 in. 6061 plate (PN not read)",
               blank=blank_box(-35, 35, -35, 35, -2.5, 22.9),
               pos="part z 0 = underside, on the bracket plate (world z %.1f)" % (P["bench_z"] + 40.0))
    pc.solid = rbox(-32, 32, -32, 32, 0, h, 3.0)
    pc.hole("A", "tap", "M5", [(x, y, 0.0) for x, y in RISER_TAPS], axis="+z", depth=10.0, thread="8",
            note="from the bracket plate")
    pc.hole("B", "tap", "M6", [(x, y, h) for x, y in VEN.VSR["base_holes"]], depth=14.0, thread="12",
            note="X-VSR20A base: M6 clearance holes on a 50 mm square (Zaber STEP, ft_vendor.VSR base_holes)")
    pc.setup("+Z", face=(2, h), outline=(2, 4.0), label="top up: face to %.1f, outline to z 4, stage taps" % h,
             hold="vise on the blank's margins")
    pc.setup("-Z", face=(2, 0.0), outline=(2, -4.5), label="bottom up: face, the outline's last 4.5 mm, riser taps",
             hold="vise on the outline A cut")
    pc.changes += ["v2: 64 x 64 x %.1f under the X-VSR20A (ft_model; its 64 x 64 base face, from Zaber's STEP); the stage's "
                   "4 x M6 on a 50 mm square are now read, not estimated" % h]
    return pc


def mk15_clamp():
    """rod-end block (ft_model): 64 x 40 x 40 on the X-VSR20A platform; rod clamp with a 1.5 slit to +y and an M4 across
    it, a lead pocket open to -y under the rod, 4 x M6 c'bored into the platform's M6 grid, the AE face at +x"""
    bh = P["blk_h"]
    z_rod = 16.0                                     # ft_model: the rod bore from 16 up; the rod's end at rod_end_z
    pc = Piece("MK-15c", "MK-15", "Rod-end block: rod clamp, lead pocket, AE face", material="6061-T6511", qty=1,
               route="CNC mill + saw slit", state="FT-1",
               stock="6061 bar 1-3/4 x 2-3/4 in. (44.45 x 69.85) sawn 43 long",
               stock_pn="6061 bar 1-3/4 x 2-3/4 in. (PN not read)", blank=blank_box(-34.9, 34.9, -22.2, 22.2, -1.5, 41.5),
               pos="part z 0 = underside on the X-VSR20A platform; the rod on the z axis")
    pc.solid = box(-32, 32, -20, 20, 0, bh)
    pc.bore("rod bore 12.95", THROAT / 2, 0, 0, bh, z_rod, tool=3)
    # issue 486: 28 mm deep from the -y face, so the 1/4 in. end mill with 1-1/4 in. flutes (T10); T3's 1 in. flutes
    # left the last 2.6 mm to the shank (every-step video beat 2.0122)
    pc.pocket("lead pocket 16 x 28 x 12, open to -y", box(-8, 8, -21, 8, 4, z_rod), (0, 8.0, 10.0), axis="+y", tool=10)
    pc.hole("A", "cbore", "M6", [(sx * 25.0, sy * 12.5, bh) for sx in (-1, 1) for sy in (-1, 1)], through=True,
            note="M6 x 35 into the X-VSR20A platform's M6 grid (Zaber STEP)")
    pc.hole("B", "cbore", "M4", [(32.0, 12.0, 30.0)], axis="-x", through=True,
            note="clamp screw across the slit (ft_model); the far half tapped M4 by hand after drilling 3.3")
    ae = M.MOP.AE
    pc.hole("C", "tap", "M3", [(32.0, -2.0, 14.4 + ae["d"] / 2 + 0.5 + 3.2)], axis="-x", depth=8.0,
            note="the AE hold-down's screw (MK-15d), above the sensor (issue 353)")
    pc.cam_solid = pc.solid
    pc.cut(box(-0.75, 0.75, 0, 21, 20.0, bh + 1))
    pc.manual.append(("slit 1.5 wide from the bore to +y, z 20 to the top (slitting saw or bandsaw)", 10.0))
    pc.setup("+Z", face=(2, bh), outline=(2, 10.0), label="top up: face, outline to z 10, rod bore, c'bores",
             hold="vise on the blank's y faces, on parallels")
    pc.setup("-Z", face=(2, 0.0), outline=(2, -10.5), label="bottom up: face to 40, the outline's last 10.5 mm",
             hold="vise on the outline A cut")
    pc.setup("-Y", label="-y face up: lead pocket", hold="vise on the x ends")
    pc.setup("+X", label="+x (AE) face up: clamp-screw hole, the hold-down's M3 tap", hold="vise on the y faces")
    pc.tol += ["rod bore 12.95 +0.05/0, perpendicular to the base within 0.02 (the rod must run true in the gland)",
               "+x face flat within 0.02, Ra 1.6 (acoustic-emission sensor couplant)"]
    pc.changes += ["v2: the rod clamp becomes the rod-end block (ft_model): 64 x 40 x 40, a lead pocket open to -y for the "
                   "potted plug's pigtail, 4 x M6 into the stage's platform (read from Zaber's STEP), a flat AE face",
                   "kept from v1: rod bore 12.95 (model 12.8), the slit 1.5 wide sawn by hand",
                   "issue 353: an M3 tap in the AE face above the sensor for its hold-down (MK-15d), which no longer "
                   "sits on the top face (the top comes within 3 mm of the gland plate at the top of the stroke)",
                   "issue 486: the lead pocket is cut with T10, a 1/4 in. end mill with 1-1/4 in. (31.75) flutes: it is "
                   "28 mm deep from the -y face, past T3's 1 in. flutes"]
    return pc


def mk15_ae_hold_down():
    """MON5's hold-down (cad/vendor/monitoring/mon_parts.py ae_hold_down): a 10 wide strip of 0.080 in. 5052 bent twice
    into a bridge: a tab on MK-15c's AE face above the sensor (M3), a leg out over the sensor 0.5 under the block's top
    face, a leg down over the sensor's back with a nylon M4 thumbscrew in a nylon nut pressing it."""
    t = 2.03
    ae = M.MOP.AE
    y_top = P["blk_h"] - 14.4
    y0, y1 = ae["d"] / 2 + 0.5, y_top - 0.5
    hb = ae["h"] + 1.0
    pc = Piece("MK-15d", "MK-15", "AE sensor hold-down (MON5): bent sheet bridge over the sensor",
               material="5052-H32 aluminum sheet 0.080 in. (2.03)", qty=1,
               route="sheet: laser-cut and bent (SendCutSend)", state="FT-1",
               stock="SendCutSend 5052-H32, 0.080 in.", stock_pn="flat pattern out/dxf/MK-15d.dxf",
               pos="part frame = mon_parts.ae_hold_down's: z 0 on the AE face, the sensor's axis along +z, +y up")
    pc.solid = M.MOP.ae_hold_down(y_top)
    ba = bend_allowance(90, t=t, r=t)
    a = (y1 - y0) - t                                  # the tab, to the first bend
    b = (hb + 2.0) - 2 * t                             # the leg out
    c = (y1 + 6.0) - t                                 # the leg down
    v1, v2, v3 = a, a + ba + b, a + ba + b + ba + c
    pc.sheet = dict(thickness=t, k_factor=K_FACTOR, outline=[[-5.0, 0], [5.0, 0], [5.0, round(v3, 3)],
                                                             [-5.0, round(v3, 3)]],
                    holes=[[0.0, 3.2, 3.4], [0.0, round(v3 - 6.0, 3), 4.5]],
                    bends=[dict(line="tab/out", v=round(v1 + ba / 2, 3), angle=90.0, inside_r=t, allowance=round(ba, 3)),
                           dict(line="out/down", v=round(v2 + ba / 2, 3), angle=90.0, inside_r=t,
                                allowance=round(ba, 3))])
    pc.tol += ["bends +-1 deg; holes +-0.2"]
    pc.changes += ["new (issue 353): the AE sensor's hold-down. The model's earlier L lay on MK-15c's top face, which "
                   "comes within 3 mm of the rod gland plate at the top of the stroke, and left 1.0; this bridge is "
                   "screwed to the AE face and stays 0.5 under the top"]
    pc.finish = "as supplied"
    return pc


# ====================================================================================================================
# v2 pieces: MK-02f drop tube, MK-17b FT-0 lead bracket, MK-19b / MK-21a port blocks (camera and light ports;
# issue 353, in place of MK-19's flat rings), MK-20 camera foot
# and Scheimpflug wedges, MK-21c the cube plates' light-port bores, MK-23 deck clamps
# ====================================================================================================================
DROP_C = P["cs_c"]          # the fab centres the drop tube on the holder (0, -11); ft_model puts it at cs_drop_c (0, -16)


def mk02_drop():
    L = L_CUBE
    zs = L["dz"] + P["cs_z"]
    ln = round(L["roof_in"] - (zs + 10.0) - 2.1, 2)        # ft_model's length less 2.1: the box's holder fits it
    pc = Piece("MK-02f", "MK-02", "Cover-slide drop tube from the cube top plate (%.1f long, two flanges)" % ln,
               material="6061-T6511", qty=1, route="lathe + CNC mill", state="FT-1V",
               stock="6061 round bar 3-1/2 in. (88.9) sawn %.0f long" % (ln + 6), stock_pn="6061 round bar 3-1/2 in. (PN not read)",
               blank=blank_cyl(88.9 / 2, -3.0, ln + 3.0),
               pos="part z 0 = bottom flange's underside (the holder hangs from it); z %.1f = top flange's top, on MK-13's "
                   "boss face; axis at world (%.0f, %.0f)" % (ln, DROP_C[0], DROP_C[1]))
    tb = ring(32.0, 27.0, 0, ln).fuse(ring(44.0, 27.0, ln - 5.0, ln)).fuse(ring(38.0, 27.0, 0, 5.0)).clean()
    pc.pre = tb
    pc.solid = tb
    pc.hole("A", "clear", "M4", [(*polar(38.5, 22.5 + 90 * k), ln) for k in range(4)], depth=5.0, through=True,
            note="M4 x 12 up into MK-13's blind taps")
    pc.hole("B", "tap", "M4", [(*polar(30.0, a), 0.0) for a in (90, 180, 270)], axis="+z", depth=5.0, thread="through "
            "the flange", note="the cover-slide holder (its 3 x M4 at r 30)")
    pc.lathe_op("face, turn the flanges 88 and 76 and the tube 64 between them", face_min(88.9) + turn_min(88.9, 64.0, ln - 10))
    pc.lathe_op("drill 25, bore 54 through", drill_min(25.0, ln) + turn_min(25.0, 54.0, ln))
    pc.lathe_op("part off, face to length in a second op", part_min(88.9) + face_min(88.9, 54.0) + 3.0)
    pc.setup("-Z", label="bottom flange up: 3 x M4", hold="soft jaws on the tube")
    pc.setup("+Z", label="top flange up: 4 x 4.5", hold="soft jaws on the tube")
    pc.changes += ["new in v2 (ft_model MK-02, FT-1V): the cover-slide holder hangs %.0f mm under the cube's top plate "
                   "on this tube" % ln,
                   "centred on the holder (0, -11), not ft_model's (0, -16): there two of the holder's three screws "
                   "miss the tube's wall. The beam still clears: within 18 mm of (0, -11) at the plate and the holder",
                   "a bottom flange (76) for the holder's screws; made 2.1 mm shorter than drawn so the box's holder "
                   "(11.0 cover) fits"]
    return pc


def mk17_bracket():
    t = 2.03
    hw, ht, hv, hs = 40.0, 14.0, 60.0, 20.0           # width, top tab, upright, shelf (ft_model: 40 wide, 60 tall, 20)
    zb = L_BOX["gland_bot"]
    pc = Piece("MK-17b", "MK-17", "FT-0 lead terminal bracket under the gland (bent sheet)",
               material="5052-H32 aluminium sheet 0.080 in. (2.03)", qty=1,
               route="sheet: laser-cut and bent (SendCutSend)", state="FT-0",
               stock="SendCutSend 5052-H32, 0.080 in.", stock_pn="flat pattern out/dxf/MK-17b.dxf",
               pos="part (x, y) = world; part z 0 = the gland's underside (world z %.1f)" % zb)
    top = box(-hw / 2, hw / 2, -34.0, -34.0 + ht, -t, 0)
    up = box(-hw / 2, hw / 2, -34.0, -34.0 + t, -hv, 0)
    sh = box(-hw / 2, hw / 2, -34.0 - hs, -34.0 + t, -hv, -hv + t)
    s_ = top.fuse(up).fuse(sh)
    for x in (-12.0, 12.0):
        s_ = s_.cut(cyl(1.7, -5, 1, x, -25.0))
    s_ = s_.cut(box(-7.0, 7.0, -40, -28, -hv + 14.0, -hv + 26.0))
    for x in (-10.0, 10.0):
        s_ = s_.cut(cyl(1.7, -hv - 1, -hv + 3, x, -34.0 - hs / 2))
    pc.solid = s_
    ba = bend_allowance(90, t=t, r=t)
    v1 = ht - t
    v2 = v1 + ba + hv - 2 * t
    v3 = v2 + ba + hs - t
    pc.sheet = dict(thickness=t, k_factor=K_FACTOR, outline=[[-hw / 2, 0], [hw / 2, 0], [hw / 2, round(v3, 3)],
                                                             [-hw / 2, round(v3, 3)]],
                    holes=[[x, round(v1 - 9.0 + t, 3), 3.4] for x in (-12.0, 12.0)] +
                          [[x, round(v2 + ba + hs / 2 - t, 3), 3.4] for x in (-10.0, 10.0)],
                    slot=dict(u0=-7.0 + hw / 2 - hw / 2, u1=7.0, v0=round(v1 + ba + 34.0, 3), v1=round(v1 + ba + 46.0, 3)),
                    bends=[dict(line="tab/upright", v=round(v1 + ba / 2, 3), angle=90.0, inside_r=t, allowance=round(ba, 3)),
                           dict(line="upright/shelf", v=round(v2 + ba / 2, 3), angle=90.0, inside_r=t,
                                allowance=round(ba, 3))])
    pc.tol += ["bends +-1 deg; holes +-0.2"]
    pc.changes += ["new in v2 (ft_model MK-17, FT-0): a Z of 0.080 in. 5052 sheet: a tab under the gland (2 x M3 into "
                   "MK-07), a 60 mm upright with a 14 x 12 window for the pigtail, a 20 mm shelf for the terminal block. "
                   "ft_model's 4 mm L touches the gland only at an edge: the tab gives it screws"]
    pc.finish = "as supplied"
    return pc


def _tilted_port(pid, mk, name, qty, angles, blk_fn, stations_fn, boss_d, flange, groove_name, note, bar_in, collar):
    """MK-19b and MK-21a (issue 353): a flange on the enclosure's face and a boss bored along a line of sight, the
    window seat and an SM1 thread in the boss (cad/vendor/monitoring/mon_parts.py). Turned coaxially with the boss from
    round bar (the tilted flange inside a collar of Ø `collar`), then on a sine plate at the tilt for the flange's
    face, outline, face groove and 4 x M3. One piece per angle in `angles`."""
    a0 = angles[0]
    s_w, s_end = stations_fn(a0)
    bar = mm(bar_in)
    pc = Piece(pid, mk, name, material="6061-T6511, black anodized", qty=qty, route="lathe + sine plate on the mill",
               state="FT-0", seal=True, stock="6061 round bar %g in. (%.1f), 50 long each" % (bar_in, bar),
               stock_pn="6061 round bar %g in. (PN not read)" % bar_in, blank=blank_cyl(bar / 2, -16.0, s_end + 12.0),
               pos="part z 0 = the face on the enclosure (the boss's axis through its center, tilted %.1f deg)" % a0)
    pc.solid = blk_fn(a0)[0]
    L = s_end + 28.0
    for k, a in enumerate(angles):
        pc.lathe_op("%.1f deg: face, turn the Ø%g collar and the Ø%g boss, drill and bore 23 (22 for the light), bore "
                    "the seat 25.6 x 4.1, single-point the SM1 thread (1.035-40) inside, part off" % (a, collar, boss_d),
                    face_min(bar) + turn_min(bar, collar, L) + turn_min(collar, boss_d, s_end + 2.0)
                    + drill_min(12.0, L) + turn_min(12.0, 23.0, L) + turn_min(23.0, 26.3, 12.0) + 10.0 + part_min(bar))
    pc.manual.append(("on a sine plate at each piece's tilt (%s deg): face the flange plane, mill its outline (%s), "
                      "the %s face groove and 4 x M3 with c'bores for the heads (set-up 30 min, 25 min each); "
                      "estimate, not programmed" % (", ".join("%.1f" % a for a in angles), flange, groove_name),
                      30.0 + 25.0 * len(angles)))
    pc.tol += ["boss axis to the flange's face: the tilt +-0.25 deg (the sine plate's gauge blocks)",
               "seat floor flatness 0.02, square to the boss axis 0.05 (the cover slide and window rest on it)",
               "face (z 0): flatness 0.02, Ra 0.4 um (16 RMS) inside the groove"]
    pc.changes += [note]
    pc.finish = "black anodise (outside service), the face groove and seat masked"
    return pc


def mk19b_block():
    cb, cc = M.camera_geometry("FT-1", "t3"), M.camera_geometry("FT-1V")
    tb, tc = cb["tilt_deg"], cc["tilt_deg"]
    _, _, phase = M.MOP.mk19b_frame(cb)                     # the box's piece; the cube's holes match MK-13's taps C

    def blk(a):
        return M.MOP.mk19b_port_block(a, phase)

    return _tilted_port("MK-19b", "MK-19", "Camera port block: Ø50 flange, Ø30.5 boss bored Ø23 along the camera's axis, "
                        "window seat, SM1 thread for the FESH1000 (2: %.1f deg box door, %.1f deg cube)" % (tb, tc), 2,
                        (tb, tc), blk, M.MOP.mk19b_stations, 30.48, "Ø50", "AS568-028", bar_in=2.0, collar=50.5,
                        note="issue 353: replaces MK-19's flat ring at the camera port. Its level Ø20 aperture vignetted "
                        "FT-1T3's field with the 8 mm lens at %.1f deg; the bore along the axis clears every aperture by "
                        ">= 1.8 mm (cad/vendor/monitoring/out/optics.json). The FESH1000 sits in the port, so the port "
                        "blocks 1070 nm with the camera off it. The box's block is bored for the T3 view; the Ø40 "
                        "views look 2.5 deg off its axis. The boss is kept to an SM1 tube's wall (Ø30.5) and the "
                        "thread to the filter and its ring (5.6), so the beam tube's -x half-shell slides 56 mm out "
                        "before it meets the block; it leaves by turning 180 deg about the tube's axis once the +x half "
                        "is out, then sliding +x (cad/vendor/monitoring/out/tube_path.json)" % tb)


def mk21a_block():
    el = tuple(P["light_el"])
    return _tilted_port("MK-21a", "MK-21", "Light-port block: 46 x 46 x 6 flange, Ø36 boss bored Ø22 along the light's "
                        "axis, window seat, SM1 thread for the FESH1000 and the LED's SM1T2 (2: %g deg MON2, %g deg "
                        "MON3; the box's walls, then the cube's plates)" % el, 2, el, M.MOP.mk21a_light_block,
                        M.MOP.mk21a_stations, 36.0, "46 x 46", "AS568-026", bar_in=2.5, collar=62.0,
                        note="issue 353: replaces MK-19's flat ring at the light ports, so each light screws in on its axis "
                        "(MCWHL7 on an SM1T2, no condenser) behind a FESH1000")


def mk20_parts():
    """camera foot (turned) and the two Scheimpflug wedges (turned, C-mount threads, wedge face on a sine vise). The
    post and the right-angle clamp are bought (Thorlabs 12 mm post and post clamp class)."""
    ct = M.camera_geometry("FT-1", "t3")["scheimpflug_deg"]       # 8 mm lens on the T3 plate (FT-1T3)
    cb = M.camera_geometry("FT-1", "d40")["scheimpflug_deg"]      # 16 mm lens in the box: FT-0, the Ø40 and Ø25 swaps
    cc = M.camera_geometry("FT-1V")["scheimpflug_deg"]
    foot = Piece("MK-20a", "MK-20", "Camera post foot (bonded to the door or the top plate)", material="6061-T6511",
                 qty=1, route="lathe", state="FT-0", stock="6061 round bar 1-1/4 in. (31.75) sawn 12 long",
                 stock_pn="6061 round bar 1-1/4 in. (PN not read)", blank=blank_cyl(15.875, -1.0, 7.0),
                 pos="part z 0 = the face bonded to the enclosure")
    foot.solid = cyl(15.0, 0, 6.0).cut(cyl(2.5, 1.0, 7.0))
    foot.lathe_op("face, turn 30, drill 5.0 x 5, tap M6 (the post's thread), chamfer, part off",
                  face_min(31.75) + turn_min(31.75, 30.0, 8) + drill_min(5.0, 6) + 2.0 + part_min(31.75))
    foot.lathe_op("second op: face to 6.0, scuff the face for the epoxy", face_min(30.0) + 1.5)
    foot.changes += ["new in v2 (ft_model MK-20): a foot bonded with structural epoxy, so the door gets no more holes; "
                     "post (12 mm, M6) and right-angle clamp bought (Thorlabs class)"]
    wd = Piece("MK-20c", "MK-20", "Scheimpflug wedges, C-mount (3: %.1f deg T3, %.1f deg box, %.1f deg cube)"
               % (ct, cb, cc), material="6061-T6511, black anodized", qty=3, route="lathe + sine vise", state="FT-0",
               stock="6061 round bar 1-3/4 in. (44.45), 12 long each", stock_pn="6061 round bar 1-3/4 in. (PN not read)",
               blank=blank_cyl(22.2, -1.0, 9.0), pos="part z 0 = the lens side")
    w = cyl(19.0, 0, 6.0).cut(cyl(11.0, -1, 8.0))
    wd.solid = w.cut(box(-20, 20, -20, 20, 6.0 - 1.0, 9.0).rotate(V(0, 0, 6.0), V(1, 0, 6.0), -cb))
    wd.lathe_op("face, turn 38, bore 22, single-point the C-mount (1-32 UN) inside, each", face_min(44.45) +
                turn_min(44.45, 38.0, 8) + turn_min(22.0, 24.5, 6) + 12.0)
    wd.lathe_op("second op: the male C-mount thread on the other side, each", 12.0 + face_min(38.0))
    wd.manual.append(("wedge face on a sine vise: %.2f, %.2f and %.2f deg, a facing pass each (set-up 20 min, 5 min "
                      "each)" % (ct, cb, cc), 35.0))
    wd.changes += ["new in v2 (ft_model MK-20): the Scheimpflug angles from camera_geometry",
                   "FT-1T3: three wedges: %.2f deg (8 mm lens on the T3 plate, FT-1), %.2f deg (16 mm lens in the box: "
                   "FT-0 and the Ø40 and Ø25 swaps) and %.2f deg (cube, 25 mm). One batch in FT-0: the lathe work is "
                   "shared, so the T3 wedge is made with the others" % (ct, cb, cc)]
    # issue 486 (settled): these three angles are the ones to make, printed or turned. printed/ and flat/ had kept
    # 1.67, 3.39 and 2.34 from before the 7f43d8c9 merge (PR 364's integration) moved the cameras. The tolerance: an
    # angle off by d tips the sensor's edge (3.1 mm off axis on a 1.55 um-pixel, IMX477-class sensor) 3.1 tan(d) out of
    # the plane of focus: 11 um at 0.2 deg, inside the +-12 um depth of focus at f/4 with a one-pixel blur (estimate).
    # The lens's real entrance pupil (camera_geometry's pupil_s, 33-38 mm, against the 25 mm the angle assumes) moves
    # the angles 0.05-0.17 deg, also inside it
    wd.tol += ["wedge angle +-0.2 deg (%.2f, %.2f and %.2f): 0.2 deg puts the sensor's edge 11 um out of focus, inside "
               "the +-12 um depth of focus (estimate)" % (ct, cb, cc)]
    wd.notes += ["the solid drawn is the box's wedge (%.2f deg); the T3 (%.2f) and cube (%.2f) wedges differ only in the "
                 "face's angle: mark each wedge with its angle" % (cb, ct, cc)]
    wd.changes += ["issue 486 (settled): make the three wedges at camera_geometry's %.2f, %.2f and %.2f deg, +-0.2; "
                   "printed/README.md and flat/flat_a.py had kept 1.67, 3.39 and 2.34 from before the 7f43d8c9 merge "
                   "and now quote these" % (ct, cb, cc)]
    wd.finish = "black anodise (outside service), or black-out paint"
    return [foot, wd]


def mk21_cube():
    pt = P["cube_plate_t"]
    lg = M.light_geometry("FT-1V")
    pc = Piece("MK-21c", "MK-21", "Light-port bores in the cube's left plate and door (2 Ideal Vacuum E2 plates)",
               material="6061 (Ideal Vacuum plates)", qty=2, route="tilted setup on the mill", state="FT-1V", seal=True,
               stock="the cube's left plate and its door (parts.csv E2)", stock_pn="Ideal Vacuum (parts.csv E2)",
               pos="plate frame as MK-13: z 0 = the boss face (inside)")
    s_ = iv_blank()
    el = math.radians(P["light_el"][0])
    s_ = s_.cut(_tilted_bore(12.0, (-45.0, -35.8, pt), (0.0, -math.sin(el), math.cos(el))))
    pc.solid = s_
    pc.manual.append(("per plate: on a tilting table or sine plate at the light's elevation (%g deg left, %g deg door), "
                      "helix-mill a 24 bore through (45 min to set up, 15 min to cut), then 4 x M3 x 8 blind for the port "
                      "ring on the outside face (10 min); estimate, not programmed" % tuple(P["light_el"]), 2 * 70.0))
    pc.changes += ["new in v2 (ft_model MK-21): 24 bores along the raking lights' lines (left plate %g deg, door %g deg) "
                   "with a port ring (MK-19) on each; tilted, so estimated, not programmed" % tuple(P["light_el"])]
    pc.tol += ["bore direction +-0.5 deg; the port ring's face is the plate's own outside face (flat, O-ring land)"]
    return pc


def mk16():
    h = P["so_l"] + P["deck_t"] - 1.0
    pc = Piece("MK-16", "MK-16", "Overflow cup", material="6061-T6511", qty=1, route="CNC mill", state="FT-0",
               stock="6061 bar 1/2 x 2 in. (12.7 x 50.8) sawn 25 long", stock_pn="6061 bar 1/2 x 2 in. (PN not read)",
               blank=blank_box(19.15, 31.85, -25.4, 25.4, -1.5, h + 1.8),
               pos="part (x, y) = world (x, y); part z 0 = enclosure floor top")
    pc.solid = rbox(20.25, 30.75, -24.75, 24.75, 0, h, 1.0)
    pc.pocket("cup 7.5 x 46.5 x %.1f deep" % (h - 1.0), rbox(21.75, 29.25, -23.25, 23.25, 1.0, h + 1, 3.3),
              (25.5, 0, 1.0), tool=3)
    pc.setup("+Z", face=(2, h), outline=(2, -0.3), label="top up: face, outline, pocket")
    pc.setup("-Z", face=(2, 0.0), label="bottom up: face to height")
    pc.changes += ["6061 machined instead of 304 sheet: walls 1.5 (model 0.5), powder-tight corners, no welding; "
                   "outer 10.5 x 49.5 still fits the deck cut-out"]
    return pc


def mk18():
    deck_top = M.levels("S1")["under"] + P["deck_t"]
    ht = mm(0.125)
    h = -3.0 - deck_top - (ht - 3.0)
    stand = Piece("MK-18a", "MK-18", "Guide-laser target stand", material="6061-T6511", qty=1, route="CNC mill",
                  state="S1", stock="6061 square bar 2-1/2 in. (63.5) sawn 55 long",
                  stock_pn="6061 square bar 2-1/2 in. (PN not read)", blank=blank_box(-31.75, 31.75, -31.75, 31.75, -1.7, h + 1.7),
                  pos="part (x, y) = world; part z 0 = deck top in S1")
    stand.solid = box(-30, 30, -30, 30, 0, h)
    stand.hole("A", "clear", "M5", [(sx * 12.5, sy * 12.5, 0.0) for sx in (-1, 1) for sy in (-1, 1)], axis="+z",
               through=True, note="M5 x 20 down into the deck's gland taps")
    stand.hole("W", "plain", "10.0", [(sx * 12.5, sy * 12.5, h) for sx in (-1, 1) for sy in (-1, 1)], depth=h - 12.0 - 3.0,
               note="screw wells, 10 x D: peck; the M5 head sits on the drill point 12 above the base (washer)")
    stand.hole("B", "tap", "M3", [(sx * 24.0, sy * 24.0, h) for sx in (-1, 1) for sy in (-1, 1)], depth=8.0, thread="6",
               note="target plate")
    stand.setup("+Z", face=(2, h), outline=(2, 25.0), label="top up: face, outline to z 25, wells, M3",
                hold="vise on the bar's lower 25 mm")
    stand.setup("-Z", face=(2, 0.0), outline=(2, -25.5), label="bottom up: face to height, the outline's rest (25.5), "
                "holes A", hold="vise on the outline A cut")
    stand.tol += ["height %.2f +-0.05 (puts the target's top at the powder plane, z 0)" % h,
                  "top parallel to the base within 0.03"]
    stand.changes += ["height %.2f (model 51.6) for a 1/8 in. (3.18) target plate instead of 3.0" % h,
                      "added: 4 x M5 to the deck through deep wells, 4 x M3 for the target"]
    tg = Piece("MK-18b", "MK-18", "Target plate 80 x 80 x 1/8 in., black anodised", material="6061-T6 sheet 1/8 in.",
               qty=2, route="sheet: laser-cut (SendCutSend) or bandsaw + mill; anodise outside", state="S1",
               stock="1/8 in. 6061 sheet (SendCutSend stock)", stock_pn="flat pattern out/dxf/MK-18b.dxf",
               pos="part z 0 = underside on the stand")
    tg.solid = box(-40, 40, -40, 40, 0, ht)
    for sx in (-1, 1):
        for sy in (-1, 1):
            tg.solid = tg.solid.cut(cyl(1.7, -1, ht + 1, sx * 24.0, sy * 24.0)).cut(
                cq.Solid.makeCone(0.0, 3.6, 3.6, V(sx * 24.0, sy * 24.0, ht - 3.6 + 0.0), V(0, 0, 1)))
    tg.sheet = dict(thickness=ht, k_factor=None, outline=[[-40, -40], [40, -40], [40, 40], [-40, 40]],
                    holes=[[sx * 24.0, sy * 24.0, 3.4] for sx in (-1, 1) for sy in (-1, 1)], bends=[])
    tg.manual.append(("countersink 4 holes by hand (M3 flat head)", 6.0))
    tg.changes += ["two plates (one spare): the S1 checks mark them"]
    tg.finish = "black anodise (type II), outside service; not read"
    return [stand, tg]


# ====================================================================================================================
# ====================================================================================================================
# FT-1T3 (2026-12-09, PR 294 from PR 339's tensile-bars.md §10): MK-24 T3 well block (+ standoffs), MK-25 heater plate,
# MK-26 substrates, MK-27 nozzle and collector, MK-28 hopper set, MK-29 Ø25 set, MK-30 overflow cup. Part frames: world
# (x, y) (the Ø40's center at the origin, the T3 plate's center at T3['c']); z as stated per piece.
# ====================================================================================================================
EDM_BORE_USD = (250.0, 900.0)      # parts.csv F1e: wire EDM of the T3 bore alone, outside (estimate, not a shop's price)
EDM_LEAD_DAYS = (6, 16)             # fast_track.py's "T3 bore, wire EDM (outside)": working days, estimate
PEEK_T = 2.0                        # MK-27b/d: metric 2.0 mm PEEK sheet (ft_model T3["base_t"])
PACK_G = (0.05, 0.5)                # MK-27e's grooves: 0.05 mm a side over the pack's 3.0, 0.5 deep (roof and floor)
CLOTH_SRC = ("100 x 100 mesh 304, 0.0045 in. (0.114) wire, a 12 x 12 in. sheet: Motion SKU 11743702, list $15.40 "
             "(read 2026-12-09; TWP 100X100S0045 lists it from $10); spacers: 12 x 12 mesh 304, 0.023 in. wire, a 12 x "
             "12 in. sheet (TWP 12 mesh T304 .023, price not read)")
CLOTH_PN = "Motion 11743702 (100 mesh 304 .0045 wire, 12 x 12 in.); TWP 12 mesh T304 .023 wire"
PIN_SRC = ("4 mm x 12 mm dowel pin, 416 stainless, 4.004-4.012 (m6), pack of 10: Zoro Select (zoro.com G0851855), "
           "$8.99 (read 2026-12-09)")
PIN_PN = "Zoro Select 416 SS dowel pin 4 x 12 mm, pk 10 (G0851855)"
PEEK_SRC = ("one 2 x 150 x 150 mm virgin PEEK sheet makes both plates: BeePlastic web listing, $50.87 "
            "(read 2026-12-09, a listed price, not a quote)")
PEEK_PN = ("BeePlastic 'PEEK Sheet - CNC Machinable, Heat & Chemical Resistant Plastic Board', 2x150x150mm "
           "(beeplastic.com)")


NOZ_SCREW = (64.0, -30.5)          # the T3 nozzle's M2 into the block, outboard of the slot's ends (x 60): the Ø2.4
                                   # hole leaves 2.8 to the slot, its c'bore 1.3 to the body's end (x 67.5, 262e1da)
COL_SCREW = (64.5, 44.5)           # the collector's M2 into the block: the hole leaves 0.8 to the opening (x 62.5), the
                                   # c'bore 0.8 to the body's end (x 67.5); the tap 2.7 to the block's end (x 68)
NOZ_PLATE_SCREW = (64.25, -45.0)   # the nozzle's base plate, M2 from below, beyond the plenum's end (x 61): 2.45 a side
D25_DISC_R = 9.6                   # the Ø25 disc's M2 flat heads (ft_model screws_r 10.4: its Ø4.4 c'sink breaks out)
D25_FLAT = 19.75                   # the Ø25 sleeve flange's flat (ft_model 21): clears the fab's MK-16 (x 20.25) by 0.5


def t3_outline(z0, z1, grow=0.0):
    """the T3 plate's outline (112 x 51 R4.9, about T3['c']), grown by `grow`, as a solid from z0 to z1"""
    cx, cy = T3["c"]
    pl, pw = T3["plate"]
    return rbox(cx - pl / 2 - grow, cx + pl / 2 + grow, cy - pw / 2 - grow, cy + pw / 2 + grow, z0, z1,
                T3["plate_r"] + grow)


def mk24():
    """the T3 well block: 6061 136 x 91 x 40 (132 as first drawn); the 112.2 x 51.2 R5 bore and the 5 x 57 overflow slot by wire EDM (outside,
    PR 339 §10.2); everything else milled here. Part z 0 = block underside (world z -40, box)"""
    cx, cy = T3["c"]
    bw, bd, bh = T3["well"]
    bx, by = T3["bore"]
    pc = Piece("MK-24", "MK-24", "T3 well block %.0f x %.0f x %.0f (bore and overflow slot by wire EDM)" % (bw, bd, bh),
               material="6061-T6511", qty=1, route="CNC mill + wire EDM (outside service, estimate)", state="FT-1T3",
               stock="6061 bar 1-3/4 x 4 in. (44.45 x 101.6) sawn %.0f long" % (bw + 4),
               stock_pn="6061 rectangular bar 1-3/4 x 4 in. (PN not read)",
               blank=blank_box(cx - bw / 2 - 2, cx + bw / 2 + 2, cy - 50.8, cy + 50.8, -2.2, 42.25),
               pos="part (x, y) = world (x, y); part z 0 = block underside (world z -40, box); bore center at (%.1f, %.1f)"
                   % (cx, cy))
    pc.solid = box(cx - bw / 2, cx + bw / 2, cy - bd / 2, cy + bd / 2, 0, bh)
    xs = (T3["ovf_x"][0] + T3["ovf_x"][1]) / 2
    pc.hole("S", "plain", "5.0", [(cx, cy, bh)], through=True, note="wire start hole for the bore (EDM)")
    pc.hole("T", "plain", "3.4", [(xs, cy, bh)], through=True, note="wire start hole for the overflow slot (EDM)")
    hd, hdep = P["heater_hole"]
    zh = bh / 2
    pc.hole("A", "plain", "%.1f" % hd, [(cx - bw / 2, cy + yl, zh) for side, yl in T3["blk_heaters"] if side < 0],
            axis="+x", depth=hdep, note="block heaters from the -x end, Ø6 x 20 cartridges (24 V 50 W)")
    pc.hole("B", "plain", "%.1f" % hd, [(cx + bw / 2, cy + yl, zh) for side, yl in T3["blk_heaters"] if side > 0],
            axis="-x", depth=hdep, note="block heaters from the +x end")
    pc.hole("C", "plain", "2.0", [(cx - bw / 2, cy, bh - 8.0)], axis="+x", depth=8.0,
            note="block thermocouple, 1/16 in. sheath, 8 under the top (ft_model 1.6 x 9): its point stops 1.3 from the "
                 "bore")
    pc.hole("D", "tap", "M3", [(cx + a, cy + b, 0.0) for a, b in T3["so"]], axis="+z", depth=8.0, thread="6",
            note="Macor standoffs (MK-24s; screws from under the deck)")
    pc.hole("E", "tap", "M2", [(sx * NOZ_SCREW[0], NOZ_SCREW[1], bh) for sx in (-1, 1)], depth=6.0, thread="4",
            note="slot nozzle MK-27a")
    pc.hole("F", "tap", "M2", [(sx * COL_SCREW[0], COL_SCREW[1], bh) for sx in (-1, 1)], depth=6.0, thread="4",
            note="exhaust collector MK-27c (2.7 mm from the block's end face)")
    pc.setup("+Z", face=(1, bh), outline=(2, bh / 2 - 1.0), label="top up: face, outline to mid-height, the two wire "
             "start holes, the nozzle's and collector's M2", hold="vise on the blank's lower 20 mm")
    pc.setup("-Z", face=(1, 0.0), outline=(2, -(bh / 2 + 1.0)), label="bottom up: face to 40.00, outline, standoff taps",
             hold="vise on the outline A cut")
    pc.setup("-X", label="-x end up: two heater holes and the thermocouple hole", hold="vise on the faced y sides")
    pc.setup("+X", label="+x end up: two heater holes", hold="vise on the faced y sides")
    pc.cam_solid = pc.solid
    # outside: wire EDM of the bore and the overflow slot through the faced block, from the start holes
    pc.cut(rbox(cx - bx / 2, cx + bx / 2, cy - by / 2, cy + by / 2, -1, bh + 1, T3["bore_r"]))
    pc.cut(box(T3["ovf_x"][0], T3["ovf_x"][1], cy - T3["ovf_y"], cy + T3["ovf_y"], -1, bh + 1))
    per_b = 2 * (bx + by) - (8 - 2 * math.pi) * T3["bore_r"]
    per_s = 2 * (T3["ovf_x"][1] - T3["ovf_x"][0] + 2 * T3["ovf_y"])
    k = (per_b + per_s) / (2 * (112.2 + 34.2) - (8 - 2 * math.pi) * 5.0)        # against FT-1T's bore (PR 339 §4.1)
    edm_h = (round(3.0 * k, 1), round(5.0 * k, 1))
    k2 = (per_b + per_s) / per_b
    pc.outside = dict(what="wire EDM, outside: the %.1f x %.1f R%.0f bore (%.0f mm of path) and the %.0f x %.0f overflow "
                           "slot (%.0f mm) through 40 mm of 6061, rough and two skims" % (bx, by, T3["bore_r"], per_b,
                                                                                         T3["ovf_x"][1] - T3["ovf_x"][0],
                                                                                         2 * T3["ovf_y"], per_s),
                      wire_hours=edm_h, usd=(round(EDM_BORE_USD[0] * k2, -1), round(EDM_BORE_USD[1] * k2, -1)),
                      lead_days=EDM_LEAD_DAYS,
                      basis="estimate, no shop asked: wire time from PR 339 §4.1 (FT-1T's 112.2 x 34.2 bore, 3-5 h) "
                            "scaled by the cut length (x %.2f, same 40 mm); cost parts.csv F1e's $%.0f-%.0f for the bore "
                            "scaled by the cut area (x %.2f with the slot); lead time fast_track.py's %d-%d working days"
                            % (k, EDM_BORE_USD[0], EDM_BORE_USD[1], k2, EDM_LEAD_DAYS[0], EDM_LEAD_DAYS[1]))
    pc.manual.append(("pack, ship and receive the block for wire EDM; inspect the bore with gauge blocks and the T3 plate "
                      "(estimate)", 45.0))
    pc.tol += ["bore 112.20 x 51.20 +0.03/0, R5.0 corners, walls square to the top within 0.02 over 40, Ra 1.6 (wire "
               "EDM with two skims); the T3 plate (112.0 x 51.0) slides in it with 0.1 mm a side",
               "top face (powder plane): flatness 0.02, Ra 0.8; height 40.00 +-0.02; bore edge sharp (0.1 max)",
               "heater holes 6.10 +0.05/0"]
    pc.changes += ["new (FT-1T3, ft_model MK-24): %.0f x 91 x 40 6061 (262e1da; 132 as first drawn), the 112.2 x 51.2 "
                   "R5 bore 8.5 mm behind the Ø40's " % bw +
                   "center, four Ø6.1 x 21 heater holes from the end faces, a TC hole from -x, the overflow slot at +x",
                   "route: the bore and the 5 x 57 overflow slot by wire EDM, outside (PR 339 §10.2's route), from two "
                   "start holes drilled here. Milling them would need a 40 mm deep R5 pocket (a 3/8 in. cutter at 4.2 "
                   "x D, or 1/4 in. from both faces with a step at mid-height) and a 5 mm slot 40 deep beside a 1.9 mm "
                   "wall, for which this shop has no cutter. The EDM is about %.1f-%.1f h of wire time, $%.0f-%.0f "
                   "(parts.csv F1e covers the bore; the slot adds %.0f %% of cut), %d-%d working days out: estimates"
                   % (edm_h[0], edm_h[1], pc.outside["usd"][0], pc.outside["usd"][1], 100 * (k2 - 1),
                      EDM_LEAD_DAYS[0], EDM_LEAD_DAYS[1]),
                   "TC hole Ø2.0 x 8 (ft_model's first Ø1.6 was a press fit on the 1/16 in. sheath; Ø2 since 262e1da)",
                   "added: 4 x M3 for the standoffs, 2 x M2 for the nozzle at (+-%.1f, %.1f), outboard of the slot's "
                   "ends, 2 x M2 for the collector at (+-%.1f, %.1f). On the 132 block the collector's were 0.95 mm from "
                   "its ends; at 136 (262e1da) they have 2.7 mm" % (NOZ_SCREW[0], NOZ_SCREW[1], COL_SCREW[0], COL_SCREW[1]),
                   "the overflow slot (5 wide) is 1.9 mm from the bore's end: fine for EDM, too thin to mill"]
    mac = Piece("MK-24s", "MK-24", "Macor standoffs for the T3 block (4)", material="Macor (from H4's 5/16 in. rod)", qty=4,
                route="lathe (carbide, slow) or diamond saw + drill", state="FT-1T3",
                stock="McMaster 8489K75 Macor rod, 5/16 in. x 6 in. (parts.csv H4)", stock_pn="McMaster 8489K75",
                blank=blank_cyl(mm(5 / 16) / 2, -0.5, 13.2))
    mac.solid = ring(mm(5 / 16) / 2, T.CLEAR["M3"] / 2, 0, P["so_l"])
    mac.lathe_op("part off at 13.2 (slow feed, carbide; Macor dust: wet), each", 3.0)
    mac.lathe_op("face both ends to 12.70 +-0.02, each", 2.5)
    mac.lathe_op("drill 3.4 through (carbide, 0.02 mm/rev, pecking), each", 2.5)
    mac.tol += ["length 12.70 +-0.02 (four alike within 0.01, so the block sits level)"]
    mac.changes += ["new (FT-1T3): four more standoffs, as MK-03s, under the T3 block at (+-48, %.1f / %.1f)"
                    % (cy - 40, cy + 40)]
    mac.finish = "as cut; no chips left in the bore"
    return [pc, mac]


HP_RELIEF = (1.5, 5.0)       # #349: MK-25's relief along its +x end's underside (x in, z up), clear of MK-30


def mk25():
    """the T3 heater plate, 112 x 51 R4.9 x 24 6061: part (x, y) = world, z 0 = the plate's underside"""
    cx, cy = T3["c"]
    pl, pw = T3["plate"]
    H = T3["hp_t"]
    hd, hdep = P["heater_hole"]
    gw, gd = P["lead_groove"]
    sx0, sy0 = cx + T3["socket"][0], cy + T3["socket"][1]                   # the rod (0, 0)
    pc = Piece("MK-25", "MK-25", "T3 heater plate 112 x 51 x 24", material="6061-T6511", qty=1, route="CNC mill",
               state="FT-1T3", stock="6061 bar 1 x 2-1/4 in. (25.4 x 57.15) sawn 116 long",
               stock_pn="6061 rectangular bar 1 x 2-1/4 in. (PN not read)",
               blank=blank_box(cx - 58, cx + 58, cy - 28.575, cy + 28.575, -0.7, 24.7),
               pos="part (x, y) = world (x, y); part z 0 = plate underside (world z -30 at the start of a build)")
    pc.solid = t3_outline(0, H)
    pc.bore("rod socket %.2f x %.0f (helix)" % (SOCKET_D, P["socket"]), SOCKET_D / 2, sx0, sy0, 0.0, P["socket"],
            axis="+z", tool=3)
    pc.hole("A", "plain", "%.1f" % hd, [(cx + a, cy + b, 0.0) for a, b in T3["hp_heaters"]], axis="+z", depth=hdep,
            note="plate heaters, 4 x Ø6 x 20 cartridges (24 V 50 W), leads out of the bottom into the grooves")
    tcx, tcy = cx + T3["hp_tc"][0], cy + T3["hp_tc"][1]
    pc.hole("B", "plain", "2.0", [(tcx, tcy, 0.0)], axis="+z", depth=hdep,
            note="plate thermocouple, 1/16 in. sheath (ft_model 1.6), long-series drill")
    for k, (a, b) in enumerate(tuple(T3["hp_heaters"]) + (T3["hp_tc"],)):
        px, py = cx + a, cy + b
        ang = math.atan2(py - sy0, px - sx0)
        L = math.hypot(px - sx0, py - sy0)
        g = lead_groove_solid(SOCKET_D / 2 - 1.5, L, gw, gd, tool=LG_TOOL).rotate(V(0, 0, 0), V(0, 0, 1),
                                                                                 math.degrees(ang))
        pc.cut(g.translate(V(sx0, sy0, 0)))
        p0 = (sx0 + (SOCKET_D / 2 - 1.0) * math.cos(ang), sy0 + (SOCKET_D / 2 - 1.0) * math.sin(ang))
        p1 = (px, py)
        pc.features.append(dict(kind="custom_gcode", name="lead groove %d, %.0f x %.1f deep, socket to the %s hole"
                                % (k + 1, gw, gd, "heater" if k < 4 else "thermocouple"), axis="+z", tool=LG_TOOL,
                                late=True, gcode=groove_gcode((p0[0], -p0[1]), (p1[0], -p1[1]), gw, 0.0, -gd, LG_TOOL,
                                                              step=gd / 2, end_in=True)))
    pc.hole("C", "cbore", "M3", [(cx + a, cy + b, 0.0) for a, b in T3["sub_screws"]], axis="+z", through=True,
            note="M3 x 25 SHCS up into the substrate's taps")
    pc.hole("D", "press", "3.9", [(cx + a, cy + b, H) for a, b in T3["dowels"]], depth=5.0,
            note="Ø4 x 8 dowel pins (m6): drill 3.9, ream 4.0 H7 by hand, pins pressed in, 3 mm proud")
    pc.hole("E", "tap", "M3", [(sx0, cy - pw / 2, 5.0)], axis="+y", depth=round((sy0 - SOCKET_D / 2) - (cy - pw / 2) + 1.0, 2), thread="to the socket",
            note="M3 x 12 dog-point set screw into a 2.5 hole in the rod (as MK-04)")
    # #349: at the end of a 15 mm build (pz -15) the plate's underside is 4 mm below the block's, and its +x end ran
    # 0.7 mm into MK-30's inner wall (x 55.3; 125 mm3, exact boolean): a 1.5 x 5 relief along that end clears it by 0.8
    rx, rz = cx + pl / 2 - HP_RELIEF[0], HP_RELIEF[1]
    pc.cut(box(rx, cx + pl / 2 + 1.0, cy - pw / 2 - 1.0, cy + pw / 2 + 1.0, -1.0, rz))
    xr = rx + T.TOOLS[3]["d"] / 2
    pc.features.append(dict(kind="custom_gcode", name="relief along the +x end's underside, %.1f x %.0f (clears MK-30)"
                            % HP_RELIEF, axis="+z", tool=3,
                            gcode=groove_gcode((xr, -(cy - pw / 2 - 8.0)), (xr, -(cy + pw / 2 + 8.0)), T.TOOLS[3]["d"],
                                               0.0, -rz, 3)))
    pc.setup("-Z", face=(2, 0.7), label="bottom up: face, socket, heater and TC holes, c'bores, five lead grooves, "
             "the +x end's relief", hold="vise on the bar's sides")
    pc.setup("+Z", face=(2, H), outline=(2, -0.3), label="top up: face to 24.0, dowel holes, outline through",
             hold="screwed down through holes C to a fixture plate")
    pc.setup("-Y", label="front face up: the rod's set-screw tap", hold="vise on the x ends")
    pc.cam_solid = pc.solid
    zr = H - 7.0
    pc.cut(_rrect_groove(zr, P["rope"]))
    pc.manual.append(("rope groove 3 x 3 round the outline at z %.0f-%.0f: a 3/4 x 1/8 in. keyseat cutter, two radial "
                      "passes, in the +Z setup (programmed at the machine; estimate)" % (zr, zr + P["rope"]), 15.0))
    pc.manual.append(("ream the two dowel holes 4.0 H7 by hand and press the pins", 6.0))
    pc.tol += ["outline 112.00 x 51.00 0/-0.03, R4.9: with the block's 112.20 x 51.20 bore, 0.085-0.115 mm a side",
               "top face flatness 0.02; parallel to the bottom within 0.03; thickness 24.00 +-0.05",
               "rod socket %.2f +0.05/0 x 8.0; heater holes %.2f +0.05/0; dowel holes 4.0 H7" % (SOCKET_D, hd)]
    pc.changes += ["new (FT-1T3, ft_model MK-25): 112 x 51 R4.9 x 24 from 2-1/4 in. bar (PR 339 §10.2), four Ø6.1 x 21 "
                   "heater holes and a TC hole from below, five lead grooves to the rod socket on the Ø40's center",
                   "socket 12.95 (ft_model 12.8) and an M3 dog-point set screw from the front face, as MK-04; TC hole "
                   "2.0 (ft_model 1.6)",
                   "4 x M3 c'bored (ft_model 6 deep; here the ISO 4762 3.4) and 2 x Ø4 dowel holes, 5 deep, pins pressed",
                   "the rope groove goes round the outline 3 mm into the side: a keyseat cutter, not in the tool library, "
                   "so it is a hand-programmed step (estimate), not in the CAM model",
                   "#349: a %.1f x %.0f relief along the +x end's underside, one 1/4 in. pass per 0.5 mm from the bottom: "
                   "at the end of a 15 mm build the plate's end ran 0.7 mm into MK-30's inner wall (125 mm3); now 0.8 "
                   "clear" % HP_RELIEF]
    pc.finish = "6061 as machined; top face Ra 1.6"
    return pc


def _rrect_groove(z0, d):
    """the rope groove: a d x d ring round the T3 outline at z0 (ft_model _rrect_ring)"""
    return t3_outline(z0, z0 + d, grow=1.0).cut(t3_outline(z0 - 1, z0 + d + 1, grow=-d))


def mk26():
    """T3 substrates, 112 x 51 R4.9 x 6 6061: part (x, y) = world, z 0 = underside"""
    cx, cy = T3["c"]
    H = T3["sub_t"]
    pc = Piece("MK-26", "MK-26", "T3 substrates 112 x 51 x 6 (4)", material="6061-T6511", qty=4, route="CNC mill",
               state="FT-1T3", stock="6061 bar 3/8 x 2-1/4 in. (9.53 x 57.15) sawn 116 long each (2 ft for four)",
               stock_pn="6061 rectangular bar 3/8 x 2-1/4 in. (PN not read)",
               blank=blank_box(cx - 58, cx + 58, cy - 28.575, cy + 28.575, -1.75, 7.78),
               pos="part z 0 = underside, on the heater plate")
    pc.solid = t3_outline(0, H)
    pc.hole("A", "tap", "M3", [(cx + a, cy + b, 0.0) for a, b in T3["sub_screws"]], axis="+z", depth=5.0, thread="4",
            note="M3 x 25 from below through MK-25")
    pc.hole("B", "plain", "4.2", [(cx + a, cy + b, 0.0) for a, b in T3["dowels"]], axis="+z", depth=3.2,
            note="slip fit on MK-25's Ø4 dowels")
    pc.setup("-Z", face=(2, 1.75), label="bottom up: face, taps, dowel holes", hold="vise on the bar's sides, four "
             "in turn")
    pc.setup("+Z", face=(2, H), outline=(2, -0.3), label="top up: face to 6.00 (the powder face), outline through",
             hold="screwed from below through a fixture plate into holes A")
    pc.tol += ["outline 112.00 x 51.00 0/-0.03, R4.9 (it runs in the bore with the heater plate)",
               "thickness 6.00 +-0.03; top face flatness 0.02 (powder layer reference)", SUB_BLAST_TOL]
    pc.finish = SUB_BLAST_FINISH
    pc.changes += ["new (FT-1T3, ft_model MK-26): 112 x 51 R4.9 x 6 from 2-1/4 in. bar; 4 x M3 x 5 taps and 2 x Ø4 "
                   "dowel holes from below (4.2: a slip fit)",
                   "four a batch: each build's three bars stay on their substrate until they are cut off in their 3 mm "
                   "base (band saw here, or wire EDM outside: PR 339 §1.3), so the next builds need spares; the "
                   "substrate is skimmed and used again. Four cover about a week of builds at one a day while a set is "
                   "at the saw or the EDM (an estimate)", SUB_BLAST_CHANGE]
    return pc


def mk27():
    """T3 slot nozzle and exhaust collector (ft_model MK-27, t3_gas): machined 6061 bodies split at z 2 above the bed,
    each closed below by a 2.0 mm PEEK base plate (machined here), the thermal FE's insulating spacer between the bodies
    and the 200 C block. Part (x, y) = world; z above the powder plane."""
    g = M.t3_gas()
    n, c = g["noz"], g["col"]
    zs = 2.0                                           # the split: the bodies' undersides; the base plates are z 0..2
    out = []
    # ---- nozzle body ----
    nx0, nx1 = n["x"]
    ny0, ny1 = n["y"]
    nz1 = n["z"][1]
    pc = Piece("MK-27a", "MK-27", "T3 slot nozzle body %.0f x %.0f (120 x 4 slot, plenum, 30-hole distributor)"
               % (nx1 - nx0, n["y"][1] - n["y"][0]), material="6061-T6511", qty=1, route="CNC mill", state="FT-1T3",
               stock="6061 bar 1/2 x 1-1/2 in. (12.7 x 38.1) sawn %.0f long" % (nx1 - nx0 + 6),
               stock_pn="6061 bar 1/2 x 1-1/2 in. "
               "(PN not read)", blank=blank_box(nx0 - 3, nx1 + 3, ny0 - 9.6, ny0 - 9.6 + 38.1, zs - 0.35, zs + 12.35),
               pos="part (x, y) = world (x, y); part z = height above the powder plane; the body's underside at z 2 "
                   "on its base plate")
    feed_z = n["feed"]["z"]                             # z 8 (T3 noz_feed, as the fab drills it): the tube's
                                                        # socket keeps a wall above the split at z 2
    body = box(nx0, nx1, ny0, ny1, zs, zs + 12.0).fuse(box(-7.0, 7.0, ny0 - 8.0, ny0 + 0.01, zs, zs + 12.0))
    pc.solid = body.clean()
    sl = n["slot"]
    from shapely.geometry import box as sbox
    reg = sbox(sl["x"][0], -(sl["y"][1] + 4.0), sl["x"][1], -sl["y"][0])            # setup frame (-Z: y -> -y)
    pc.cut(box(sl["x"][0], sl["x"][1], sl["y"][0], sl["y"][1] + 1, zs - 1, sl["z"][1]))
    pc.features.append(dict(kind="custom_gcode", name="slot channel %.0f x %.0f x %.0f, open to the exit face (raster)"
                            % (sl["x"][1] - sl["x"][0], sl["y"][1] - sl["y"][0], sl["z"][1] - zs), axis="+z", tool=3,
                            gcode=raster_gcode(reg, -zs, -sl["z"][1], 3, step=1.0)))
    pl = n["plenum"]
    pc.pocket("plenum %.0f x 10 x 10 (from below, as ft_model draws it)" % (pl["x"][1] - pl["x"][0]),
              rbox(pl["x"][0], pl["x"][1], pl["y"] - pl["r"], pl["y"] + pl["r"], zs - 1, zs + 10.0, 3.3),
              (10.0, pl["y"], zs + 10.0), axis="+z", tool=3)     # probe clear of the pin's hole F at x 0
    ho = n["holes"]
    pc.hole("A", "plain", "1.5", [(x, ny1, ho["z"]) for x in ho["x"]], axis="-y", depth=round(ny1 - (pl["y"] + pl["r"]) + 1.0, 2),
            note="30 distributor holes Ø1.5 at 4 mm pitch, drilled from the exit face across the open channel "
                 "into the plenum")
    pc.hole("B", "plain", "9.6", [(0.0, ny0 - 8.0, feed_z)], axis="+y", depth=6.0,
            note="socket for the 3/8 in. feed tube (bonded)")
    pc.hole("C", "plain", "6.6", [(0.0, ny0 - 8.0, feed_z)], axis="+y", depth=round(8.0 + (pl["y"] - pl["r"] - ny0) + 1.0, 2),
            note="feed bore to the plenum (Ø6.6, T3 noz_feed)")
    pc.hole("D", "cbore", "M2", [(sx * NOZ_SCREW[0], NOZ_SCREW[1], zs + 12.0) for sx in (-1, 1)],
            through=True, note="M2 x 16 SHCS through the base plate into the block's taps")
    pc.hole("E", "tap", "M2", [(sx * NOZ_PLATE_SCREW[0], NOZ_PLATE_SCREW[1], zs) for sx in (-1, 1)], axis="+z", depth=6.0, thread="4",
            note="base plate screws from below")
    pn = n["pin"]                                       # MK-27f: the deflector pin, pressed from the top (T3 noz_pin)
    pc.hole("F", "press", "%.1f" % (2 * pn["r"] - 0.1), [(pn["x"], pn["y"], zs + 12.0)], through=True,
            note="Ø%g x %g dowel pin (m6, MK-27f) through the top wall into the plenum on the feed's axis: drill %.1f, "
                 "ream %g H7, press the pin in from the top until it bottoms on the base plate (flush at the top)"
                 % (2 * pn["r"], pn["z"][1] - pn["z"][0], 2 * pn["r"] - 0.1, 2 * pn["r"]))
    st = n["strip"]                                     # MK-27e: the screen pack across the channel
    gy0, gy1 = st["y"][0] - PACK_G[0], st["y"][1] + PACK_G[0]
    pc.cut(box(st["x"][0], st["x"][1], gy0, gy1, st["z"][1] - 0.01, st["z"][1] + PACK_G[1]))
    g = raster_gcode(sbox(st["x"][0], -gy1, st["x"][1], -gy0), -st["z"][1], -(st["z"][1] + PACK_G[1]), 8, step=0.6,
                     stepover=0.4)                      # starts below the face: go over its start clear of the part first
    g = ["G0 Z%.3f" % (-zs + 5.0), next(ln for ln in g if ln.startswith("G0 X"))] + g
    pc.features.append(dict(kind="custom_gcode", name="screen pack groove %.1f x %.1f deep in the channel's roof, "
                            "across the slot (raster, 2 mm cutter)" % (gy1 - gy0, PACK_G[1]), axis="+z", tool=8,
                            gcode=g))
    pc.setup("+Z", face=(2, zs + 12.0), outline=(2, zs - 0.3), label="top up: face to 14, outline with the feed boss, "
             "c'bores D, pin hole F", hold="vise on the bar's lower 3 mm")
    pc.setup("-Z", face=(2, -zs), label="underside up: face to z 2, plenum, slot channel (raster), the screen pack's "
             "roof groove, base-plate taps", hold="vise on the outline A cut")
    pc.setup("+Y", label="exit face up: 30 distributor holes Ø1.5", hold="vise on the x ends")
    pc.setup("-Y", label="boss face up: feed socket and bore", hold="vise on the x ends")
    pc.tol += ["slot channel height 4.00 +-0.05 (with the base plate on), straight along x within 0.05",
               "underside flatness 0.03 (it seals on the base plate with RTV)"]
    pc.changes += ["new (FT-1T3, ft_model MK-27): 6061, machined, not 304 (ft_model draws 6061 since 262e1da): argon at <= 200 C (as round 3's MK-11), and "
                   "6061 lets the plenum, the channel and 30 Ø1.5 holes be milled and drilled in four setups",
                   "split at z 2 (the slot's floor): the body takes the channel and the plenum from below, a 2.0 mm "
                   "PEEK base plate (MK-27b) closes them; RTV on the joint (ft_model draws this split since 262e1da)",
                   "%.0f long (x +-%.1f, 262e1da; 130 as first drawn), as the collector" % (nx1 - nx0, nx1),
                   "plenum 10 x 10 rectangular from below (first drawn as a Ø10 bore, 122 long, which no drill reaches "
                   "from one side; ft_model draws the 10 x 10 since 94e5d3f), web 2.5 to the channel",
                   "feed boss as a flat-sided 14 x 8 tab, the feed at z %.0f (1 mm over the first drawing; ft_model's "
                   "noz_feed since 94e5d3f): a Ø9.6 socket for the 3/8 in. tube needs a wall over the split" % feed_z,
                   "2 x M2 at x +-%.1f into the block, outboard of the slot's ends (x 60): the Ø2.4 holes leave 2.8 "
                   "mm to the slot, the c'bores 1.3 mm to the body's ends (on the 130 body they were 1.3 mm from the "
                   "slot); ft_model has no screws. 2 x M2 from below at x +-%.2f, beyond the plenum (x 61), hold the "
                   "base plate" % (NOZ_SCREW[0], NOZ_PLATE_SCREW[0]),
                   "the CFD's fix (analysis/out/cfd/ft1t3.md section 5): a Ø4 dowel pin in the plenum on the feed's axis "
                   "(hole F, MK-27f) and a strip of three 100 mesh 304 screens, 120 x 3 x 4, across the slot channel "
                   "4 mm after the web (MK-27e, bought, laid in from below before the base plate goes on)"]
    out.append(pc)
    # ---- collector body ----
    cx0, cx1 = c["x"]
    cy0, cy1 = c["y"]
    op_, mf, ch = c["opening"], c["manifold"], c["holes"]
    pt = c["ports"][1]
    pz = max(pt["z"], 8.5)                             # fab: z 8.5 (ft_model's first 7.5; 8.5 since 262e1da), so the
                                                       # bore keeps 1.7 mm over the split
    pcc = Piece("MK-27c", "MK-27", "T3 exhaust collector body 135 x 20 (125 x 6 opening, baffle, rear manifold, end ports)",
                material="6061-T6511", qty=1, route="CNC mill", state="FT-1T3",
                stock="6061 bar 5/8 x 1-1/4 in. (15.88 x 31.75) sawn 155 long", stock_pn="6061 bar 5/8 x 1-1/4 in. "
                "(PN not read)", blank=blank_box(-77.5, 77.5, cy0 - 4.0, cy0 - 4.0 + 31.75, zs - 1.44, zs + 14.44),
                pos="part (x, y) = world (x, y); part z = height above the powder plane; underside at z 2 on its base "
                    "plate")
    hb = zs + 13.0
    bod = box(cx0, cx1, cy0, cy1, zs, hb)
    for sgn in (-1, 1):
        bod = bod.fuse(box(min(sgn * cx1, sgn * pt["x"][1]), max(sgn * cx1, sgn * pt["x"][1]), pt["y"] - pt["boss_r"],
                           cy1, zs, hb))
    pcc.solid = bod.clean()
    reg = sbox(op_["x"][0], -op_["y"][1], op_["x"][1], -(op_["y"][0] - 4.0))
    pcc.cut(box(op_["x"][0], op_["x"][1], op_["y"][0] - 1, op_["y"][1], zs - 1, op_["z"][1]))
    pcc.features.append(dict(kind="custom_gcode", name="opening channel %.0f x %.0f x %.0f, open to the face (raster)"
                             % (op_["x"][1] - op_["x"][0], op_["y"][1] - op_["y"][0], op_["z"][1] - zs), axis="+z",
                             tool=3, gcode=raster_gcode(reg, -zs, -op_["z"][1], 3, step=1.0)))
    pcc.pocket("manifold %.0f x %.1f x %.1f (from below)" % (mf["x"][1] - mf["x"][0], mf["y"][1] - mf["y"][0],
                                                             mf["z"][1] - zs),
               rbox(mf["x"][0], mf["x"][1], mf["y"][0], mf["y"][1], zs - 1, mf["z"][1], 3.3),
               (0.0, (mf["y"][0] + mf["y"][1]) / 2, mf["z"][1]), axis="+z", tool=3)
    pcc.hole("A", "plain", "3.0", [(x, cy0, ch["z"]) for x in ch["x"]], axis="+y",
             depth=round(mf["y"][0] - cy0 + 1.0, 2), note="25 baffle holes Ø3 at 5 mm pitch, from the face across the "
                                                          "open channel into the manifold")
    pcc.hole("B", "plain", "9.6", [(pt["x"][1], pt["y"], pz)], axis="-x", depth=round(pt["x"][1] - mf["x"][1] + 1.0, 2),
             note="+x port into the manifold (ft_model Ø9.5 at z %.1f)" % pt["z"])
    pcc.hole("C", "plain", "9.6", [(-pt["x"][1], pt["y"], pz)], axis="+x", depth=round(pt["x"][1] - mf["x"][1] + 1.0, 2),
             note="-x port")
    pcc.hole("D", "cbore", "M2", [(sx * COL_SCREW[0], COL_SCREW[1], hb) for sx in (-1, 1)], through=True,
             note="M2 x 16 SHCS through the base plate into the block's taps: 0.8 mm from the opening")
    pcc.setup("+Z", face=(2, hb), outline=(2, zs - 0.3), label="top up: face to 15, outline with the port bosses, "
              "c'bores D", hold="vise on the bar's lower 2.5 mm")
    pcc.setup("-Z", face=(2, -zs), label="underside up: face to z 2, manifold, opening channel (raster)",
              hold="vise on the outline A cut")
    pcc.setup("-Y", label="face up: 25 baffle holes Ø3", hold="vise on the x ends")
    pcc.setup("+X", label="+x port up", hold="vise on the y sides")
    pcc.setup("-X", label="-x port up", hold="vise on the y sides")
    pcc.tol += ["opening height 6.00 +-0.05 with the base plate on", "underside flatness 0.03 (RTV to the base plate)"]
    pcc.changes += ["new (FT-1T3, ft_model MK-27): 6061, machined, split at z 2 like the nozzle, with a 2 mm base plate "
                    "(MK-27d); the manifold's floor is the base plate, so it is 11.5 tall (ft_model's first 12; 11.5 since 262e1da)",
                    "port bosses as flat-sided tabs 6 x %.0f x 13 from the split up, ports Ø9.6 (9.5) at z %.1f: 1.7 "
                    "mm of wall over the split and under the top (ft_model's first Ø16 round boss hung 0.5 below the "
                    "powder plane; ft_model draws the tabs and z 8.5 since 262e1da)" % (cy1 - pt["y"] + pt["boss_r"], pz),
                    "2 x M2 at x +-%.1f, between the 125 opening and the 135 body's ends: the Ø2.4 holes leave 0.8 mm to "
                    "the opening, the c'bores 0.8 mm to the ends, the block's taps 2.7 mm to its ends (the block is 136 "
                    "since 262e1da; on the 132 block the screws at x 64.25 left 0.95 mm)" % COL_SCREW[0],
                    "the opening's back corners R3.2 (1/4 in. cutter)"]
    out.append(pcc)
    # ---- base plates: 2.0 mm PEEK, machined here ----
    for pid, what, (x0_, x1_, y0_, y1_), holes in (
            ("MK-27b", "nozzle", (nx0, nx1, ny0, ny1),
             [(sx * NOZ_SCREW[0], NOZ_SCREW[1]) for sx in (-1, 1)] +
             [(sx * NOZ_PLATE_SCREW[0], NOZ_PLATE_SCREW[1]) for sx in (-1, 1)]),
            ("MK-27d", "collector", (cx0, cx1, cy0, cy1), [(sx * COL_SCREW[0], COL_SCREW[1]) for sx in (-1, 1)])):
        tp = PEEK_T
        bp = Piece(pid, "MK-27", "Base plate for the T3 %s, 2.0 mm PEEK (%.0f x %.0f)" % (what, x1_ - x0_, y1_ - y0_),
                   material="PEEK, unfilled, 2.0 mm extruded sheet", qty=1, route="CNC mill", state="FT-1T3",
                   stock="2.0 mm PEEK sheet, a %.0f x %.0f piece (%s)" % (x1_ - x0_ + 12, y1_ - y0_ + 12, PEEK_SRC),
                   stock_pn=PEEK_PN,
                   blank=blank_box(x0_ - 6, x1_ + 6, y0_ - 6, y1_ + 6, 0.0, tp),
                   pos="part (x, y) = world (x, y); part z 0 = underside, on the block top")
        bp.solid = box(x0_, x1_, y0_, y1_, 0, tp)
        if what == "nozzle":                          # the screen pack's floor groove (MK-27e)
            bp.cut(box(st["x"][0], st["x"][1], gy0, gy1, tp - PACK_G[1], tp + 0.01))
            bp.features.append(dict(kind="custom_gcode", name="screen pack groove %.1f x %.1f deep across the slot "
                                    "(raster, 2 mm cutter)" % (gy1 - gy0, PACK_G[1]), axis="-z", tool=8,
                                    gcode=raster_gcode(sbox(st["x"][0], gy0, st["x"][1], gy1), tp, tp - PACK_G[1], 8,
                                                       step=0.6, stepover=0.4)))
        bp.hole("A", "clear", "M2", [(x, y, tp) for x, y in holes], through=True,
                note="M2 screws: the %s's" % what + (" into the block, and the plate's own from below" if what == "nozzle"
                                                     else " into the block"))
        bp.setup("+Z", outline=(2, -0.3), label="on a sacrificial plate with double-sided tape (two screws through "
                 "holes A once drilled): drill A, %sthe outline through; the faces as bought"
                 % ("the screen pack's groove, " if what == "nozzle" else ""),
                 hold="double-sided tape on a faced sacrificial plate, then screws through A")
        bp.tol += ["thickness 2.00 +-0.05 as bought, not machined: the plate's top face is the floor of the %s's channel "
                   "(its %s height sits on it); measure the sheet before cutting" % (what, "slot" if what == "nozzle"
                                                                                 else "opening"),
                   "unfilled PEEK, sharp carbide, no coolant needed; deburr the edges by hand"]
        bp.manual.append(("bond to the %s body with RTV and its M2 screws; check the %s height with a pin gauge"
                          % (what, "slot" if what == "nozzle" else "opening"), 12.0))
        bp.changes += ["new (FT-1T3): closes the %s's milled channels from below" % what,
                       "2.0 mm PEEK, not 0.080 in. 6061: the thermal FE's insulating spacer between the 6061 body and "
                       "the 200 C block (analysis/out/fea/thermal_t3.md; ft_model base_t 2.0 since 262e1da). Machined "
                       "here or waterjet-cut, not laser-cut: a laser chars PEEK, and SendCutSend does not offer it. "
                       "Metric 2.0 mm sheet, because the channel's floor is the plate's top face"]
        if what == "collector":
            bp.changes += ["held by the two front M2 (clamped to the block) and RTV: no land for more screws (the "
                           "manifold runs to 2 mm from the body's ends)"]
        bp.finish = "as cut; edges deburred"
        out.append(bp)
    # ---- MK-27e: the screen pack (bought cloth, cut and stacked by hand) ----
    nsc, mesh, wd = st["screens"]
    pk = Piece("MK-27e", "MK-27", "T3 slot screen pack: %d x %.0f mesh 304 screens with 2 x 12 mesh spacers, 119.5 x 3.0 x "
               "5.0" % (nsc, mesh), material="304 woven wire cloth", qty=1, route="hand: cut from bought wire cloth",
               state="FT-1T3", stock=CLOTH_SRC, stock_pn=CLOTH_PN,
               pos="part (x, y) = world (x, y); z above the powder plane: the pack stands z %.1f-%.1f, %.1f mm into a "
                   "groove in the PEEK floor (MK-27b) and one in the nozzle's roof (MK-27a)"
                   % (zs - PACK_G[1], st["z"][1] + PACK_G[1], PACK_G[1]))
    pk.solid = box(-59.75, 59.75, st["y"][0], st["y"][1], zs - PACK_G[1], st["z"][1] + PACK_G[1])
    pk.manual.append(("cut 3 strips of the 100 mesh and 2 of the 12 mesh, 119.5 x 5.0, along the weave (shear, or a "
                      "knife on a plate); clip the corners 1 x 1 (the grooves' ends are R1); deburr", 25.0))
    pk.manual.append(("stack fine / coarse / fine / coarse / fine, lay the pack in the roof groove with the body upside "
                      "down, then the base plate", 10.0))
    pk.tol += ["pack 3.0 thick (3 x 0.23 + 2 x 1.17): a light push fit in the %.1f grooves" % (gy1 - gy0),
               "100 mesh: 0.0055 in. (0.14) openings, 30 % open; 12 mesh x 0.023 in.: 1.53 openings, 52 % open"]
    pk.changes += ["new (the CFD's fix, ft_model noz_strip, 94e5d3f): %d screens of %.0f mesh 304 (%.3f wire) across the "
                   "slot channel 4 mm after the web, y %.0f..%.0f" % (nsc, mesh, wd, st["y"][0], st["y"][1]),
                   "held at their spacing by two 12 mesh 304 spacers in one stack, which stands %.1f mm into a %.1f "
                   "x %.1f groove in the nozzle's roof (MK-27a, cut from below with the channel) and one in the PEEK "
                   "base plate (MK-27b), both cut with the 2 mm end mill: no frame, no bonding, nothing to machine at "
                   "0.2 mm" % (PACK_G[1], gy1 - gy0, PACK_G[1]),
                   "the CAD needs no pocket for the flow: the pack fills the two 0.5 mm grooves. The CFD's porous strip "
                   "should add the spacers' resistance (52 % open, 1.17 thick each)"]
    pk.finish = "as cut; degreased"
    out.append(pk)
    # ---- MK-27f: the deflector pin (bought) ----
    fp = Piece("MK-27f", "MK-27", "Deflector pin, Ø%g x %g dowel (m6) in the plenum on the feed's axis"
               % (2 * pn["r"], pn["z"][1] - pn["z"][0]), material="416 stainless dowel pin, hardened", qty=1,
               route="buy", state="FT-1T3", stock=PIN_SRC, stock_pn=PIN_PN,
               pos="part (x, y) = world (x, y); z above the powder plane")
    fp.solid = cyl(pn["r"], pn["z"][0], pn["z"][1], pn["x"], pn["y"])
    fp.buy = "a stock m6 dowel pin"
    fp.changes += ["new (the CFD's fix, ft_model noz_pin, 94e5d3f): pressed into MK-27a's hole F (reamed 4 H7) from the "
                   "top until it bottoms on the base plate, flush at the top"]
    out.append(fp)
    return out


def mk28():
    """T3 hopper set for the X-LSM150B (ft_model MK-28): bent 304 hopper walls (A with both end walls, B with rivet
    flanges), cord clamp on wall A, arm and carriage bracket"""
    hl, hw, hh = T3["hopper"]
    vz = T3["hopper_v"]
    xs_, zsl = 0.75, 1.0                        # the slit: 1.5 mm, its lips at z 1 (ft_model)
    zcs = vz + 6.0                              # the cord clamp's two M2 through wall A, 6 mm above the V's top
    out = []
    for half, ends in (("A", True), ("B", False)):
        pid = "MK-28" + ("a" if ends else "b")
        pc = Piece(pid, "MK-28", "T3 hopper wall %s (%s)" % (half, "with both end walls" if ends
                                                            else "with rivet flanges"),
                   material="304 sheet 0.031 in. (0.79)", qty=1, route="sheet: laser-cut and bent (SendCutSend)",
                   state="FT-1T3", stock="SendCutSend 304 stainless (0.030-0.031 in. gauge as listed by them)",
                   stock_pn="flat pattern out/dxf/%s.dxf" % pid,
                   pos="hopper frame: x across the hopper, y along the slit, z up from the powder plane")
        s = 1 if half == "B" else -1
        t_ = SHEET_T

        def xz_prism(pts, yc, half_len):
            if sum(x0 * z1 - x1 * z0 for (x0, z0), (x1, z1) in zip(pts, pts[1:] + pts[:1])) < 0:
                pts = pts[::-1]             # one winding for every face, so the fused shell is a proper solid
            return cq.Workplane("XZ", origin=(0, yc, 0)).polyline(pts).close().extrude(half_len, both=True).val()

        wall_pts = [(s * hl / 2, vz), (s * hl / 2, hh), (s * (hl / 2 - t_), hh), (s * (hl / 2 - t_), vz)]
        lf = lip_fold(hl, vz, xs_, zsl)                  # #413: the lip as the flat folds (it folded to a 0.4 mm slit)
        lip_pts = [(s * x, z) for x, z in (lf["o0"], lf["i0"], lf["i1"], lf["it"], lf["ot"], lf["o1"])]
        sh = [xz_prism(wall_pts, 0.0, hw / 2), xz_prism(lip_pts, 0.0, hw / 2)]
        if ends:
            prof = [(-hl / 2, hh), (hl / 2, hh), (hl / 2, vz), (xs_, zsl), (-xs_, zsl), (-hl / 2, vz)]
            for sy in (-1, 1):
                sh.append(xz_prism(prof, sy * (hw / 2 + t_ / 2), t_ / 2))
        else:
            for sy in (-1, 1):
                sh.append(box(hl / 2 - 5.0, hl / 2 - t_, sy * (hw / 2 - t_ / 2) - t_ / 2,
                              sy * (hw / 2 - t_ / 2) + t_ / 2, vz + 2.0, hh))
        pc.solid = cq.Compound.makeCompound(sh)        # the bent sheet's faces as touching plates (a fuse drops some)
        lip_ang = lf["angle"]                        # #413: lip_fold() (was atan2(hl/2 - xs, vz - zsl): 26.2 deg)
        h_wall = hh - vz
        ba90 = bend_allowance(90)
        r_in = SHEET_T                               # #349: as MK-08: the walls' flats less the end bends' radii
        hw_full = hw
        hw = hw_full - 2 * r_in if ends else hw_full - 2 * r_in - 2 * SHEET_T
        bends = [dict(line="V lip", angle=round(lip_ang, 1), inside_r=SHEET_T, allowance=round(bend_allowance(lip_ang), 3))]
        bends += [dict(line=("end" if ends else "flange") + " %sy" % sg, angle=90.0, inside_r=SHEET_T,
                       allowance=round(ba90, 3)) for sg in ("-", "+")]
        v_lip = -lf["flat"]                          # #413: was -(BA + hypot(...) - t), 0.2 mm longer
        holes = []
        if ends:
            # each end wall unfolds sideways (u beyond +-hw/2) and carries the V's trapezoid below the bend line's end
            e = hl - 2 * SHEET_T                     # end wall width, between the two walls
            ub = hw / 2 + ba90
            dz = vz - zsl                            # the V's height
            wa = hl / 2 - xs_ - SHEET_T - r_in       # where A's lip meets the slit, from the end bend's end (#349: - r)
            wb = e - (hl / 2 - xs_ - SHEET_T) - r_in
            u0, u1 = -ub - e, ub + e
            pts = [(-hw / 2, v_lip), (hw / 2, v_lip), (hw / 2, 0.0), (ub, 0.0), (ub + wa, -dz), (ub + wb, -dz),
                   (u1, 0.0), (u1, h_wall), (u0, h_wall), (u0, 0.0), (-ub - wb, -dz), (-ub - wa, -dz), (-ub, 0.0),
                   (-hw / 2, 0.0)]
            ue = ub + e / 2 - r_in                   # #349: onto the arm's M3 once bent
            holes += [(ue - 4.0, h_wall - 4.0, 3.4), (ue + 4.0, h_wall - 4.0, 3.4)]
            for uu in (-(ub + e - 4.08), ub + e - 4.08):  # #349: over B's flange holes (were 2.5: 1.58 off)
                holes += [(uu, 8.0, 2.5), (uu, h_wall - 10.0, 2.5)]
            holes += [(-20.0, zcs - vz, 2.4), (20.0, zcs - vz, 2.4)]          # cord-clamp screws (M2)
            note = ("end walls with the V's trapezoid in the flat pattern (its slanted edges meet the lips inside: seal "
                    "with RTV); arm screws on the +y end wall; cord-clamp M2 at z %.0f" % zcs)
        else:
            u0, u1 = -hw / 2 - ba90 - 4.2, hw / 2 + ba90 + 4.2
            pts = [(-hw / 2, v_lip), (hw / 2, v_lip), (hw / 2, 2.0), (u1, 2.0), (u1, h_wall), (u0, h_wall), (u0, 2.0),
                   (-hw / 2, 2.0)]
            for uu in (-(hw / 2 + ba90 + 2.5), hw / 2 + ba90 + 2.5):
                holes += [(uu, 8.0, 2.5), (uu, h_wall - 10.0, 2.5)]
            note = "flanges riveted to A's end walls"
        pc.sheet = dict(thickness=SHEET_T, k_factor=K_FACTOR, outline=[[round(a, 3), round(b, 3)] for a, b in pts],
                        holes=[[round(a, 3), round(b, 3), d] for a, b, d in holes], bends=bends, note=note)
        pc.manual.append(("rivet the two walls: 4 x 3/32 in. 304 blind rivets, seal the end seams and the V's edges "
                          "with RTV; set the slit to 1.5 with a shim", 35.0) if ends else ("deburr the slit's lip", 5.0))
        pc.tol += ["bend angles +-1 deg; slit 1.5 +-0.2 after riveting (shim to set)"]
        pc.changes += ["new (FT-1T3, ft_model MK-28): the 30 x 57 x 95 hopper (~125 cm3) as two bent 0.79 mm 304 walls "
                       "like MK-08's: vertical down to z %.0f, then the V's lip (%.1f deg) to the 1.5 mm slit at z 1"
                       % (vz, lip_ang)]
        if ends:
            pc.changes += ["the end walls' V parts are in the flat pattern (this V is 29 mm tall; MK-08a's 4 mm V has "
                           "them too since #413)", "2 x M2 holes for the cord clamp at z %.0f" % zcs]
        pc.changes += ["#349: flat pattern corrected after folding it at r = t: the wall's flat %.2f between the end bends "
                       "(was %.0f, which folds to %.2f inside)%s" % (
                           hw, hw_full, hw_full + 2 * r_in, "; the V trapezoids and arm-screw holes 0.79 toward A, rivet "
                           "holes 4.08 from the free edge (were 2.5: 1.58 off B's)" if ends else "; B's flanges now "
                           "nest inside A's end walls (they landed on them)")]
        pc.changes += ["#413: the lip's flat %.2f below the bend line, bent %.1f deg (was %.2f at 26.2), from lip_fold(): "
                       "the old flat left out the bend's arc and folds to a 0.4 mm slit (inner corners at x +-0.21, "
                       "flat/out/step/MK-28b.step before #413), not 1.5" % (lf["flat"], lip_ang,
                                                                              bend_allowance(math.degrees(math.atan2(
                                                                                  hl / 2 - xs_, vz - zsl)))
                                                                              + math.hypot(hl / 2 - xs_, vz - zsl)
                                                                              - SHEET_T)]
        hw = hw_full
        pc.finish = "as supplied (2B); deburr the slit edges"
        out.append(pc)
    # ---- cord clamp ----
    xw = -hl / 2                                # wall A's outside face
    zc1 = zcs + 6.0
    xc_ = -hl / 2 - 2.0                         # the cord's center (ft_model)
    pc = Piece("MK-28c", "MK-28", "T3 cord clamp (4 x 57 x %.1f, screwed to wall A above the V)" % (zc1 - 1.5),
               material="6061-T6511", qty=1, route="CNC mill", state="FT-1T3",
               stock="6061 bar 1/4 x 1-3/4 in. (6.35 x 44.45) sawn 61 long", stock_pn="6061 bar 1/4 x 1-3/4 in. "
               "(PN not read)", blank=blank_box(xw - 5.35, xw + 1.0, -30.5, 30.5, -1.0, 43.45),
               pos="hopper frame: x across (wall A's outside face at x %.0f), y along the slit, z 0 = the powder plane"
                   % xw)
    pc.solid = box(xw - 4.0, xw, -hw / 2, hw / 2, 1.5, zc1)
    pc.pocket("cord slot 3.2 x 1.6 along y", box(xc_ - 1.6, xc_ + 1.6, -hw / 2 - 1, hw / 2 + 1, 1.0, 3.1), (xc_, 0, 3.1),
              axis="+z", tool=5, kind="pocket", note="the cord sits half in it, bonded with RTV")
    pc.hole("A", "tap", "M2", [(xw, sy, zcs) for sy in (-20.0, 20.0)], axis="-x", depth=3.0, thread="2.5",
            note="M2 x 3 button heads through wall A from inside the hopper (2.2 into the 2.5 thread; #349: x 4 "
                 "bottomed out)")
    pc.setup("-X", face=(2, -(xw - 4.0)), outline=(2, -xw - 0.3), label="outer face up: face to 4.0, outline",
             hold="vise on the bar's z edges, on parallels")
    pc.setup("+X", face=(2, xw), label="wall face up: face to 4.00, 2 x M2", hold="vise on the outline")
    pc.setup("-Z", label="bottom edge up: cord slot", hold="vise on the 4 mm faces")
    pc.changes += ["new (FT-1T3, ft_model MK-28): ft_model's first clamp (x -19..-15, z 3-12) floated 9 mm from the V; here it "
                   "runs up wall A's outside to z %.0f and screws through the vertical wall with 2 x M2 at z %.0f, as "
                   "MK-08c does on the Ø40 hopper (ft_model draws it so since d82410f)" % (zc1, zcs),
                   "the cord at x %.0f, z 1.5 (ft_model), in a 3.2 x 1.6 slot along the bottom edge" % xc_]
    out.append(pc)
    # ---- arm ----
    yr = RC150["y"]
    hy = T3["c"][1]
    y0, y1 = hy + hw / 2 + SHEET_T, yr - 14.0     # #349: from the end wall's outside face (was its inside)
    pc = Piece("MK-28d", "MK-28", "T3 hopper arm (%.0f long)" % (y1 - y0), material="6061-T6511", qty=1,
               route="CNC mill", state="FT-1T3", stock="6061 bar 3/8 x 3/4 in. sawn %.0f long" % (y1 - y0 + 4),
               stock_pn="6061 bar 3/8 x 3/4 in. (PN not read)",
               blank=blank_box(-9.53, 9.53, y0 - 2, y1 + 2, -0.76, 8.77),
               pos="part (x, y) = hopper frame x, world y; z 0 = arm underside (powder plane + %.0f)" % (hh - 8))
    pc.solid = box(-8, 8, y0, y1, 0, 8)
    pc.hole("A", "cbore", "M3", [(0.0, y1 - 4.0, 8.0)], through=True,
            note="to the bracket's notch: M3 x 10 SHCS (4.6 under the head, 5.4 into the bracket's 6 of thread)")
    pc.hole("C", "tap", "M3", [(sx, y0, 4.0) for sx in (-4.0, 4.0)], axis="+y", depth=8.0, thread="6",
            note="hopper end wall: M3 x 6 button heads from inside the hopper (5.2 into the thread)")
    pc.setup("+Z", face=(2, 8.0), outline=(2, -0.3), label="top up: face, outline through, c'bore")
    pc.setup("-Z", face=(2, 0.0), label="bottom up: face to 8.0")
    pc.setup("-Y", label="hopper end up (vise): 2 x M3")
    pc.changes += ["new (FT-1T3, ft_model MK-28): as MK-08d, from the T3 hopper's end wall (y %.0f) to the upright's back "
                   "(y %.0f), at the hopper's top (z %.0f-%.0f)" % (y0, y1, hh - 8, hh)]
    out.append(pc)
    # ---- carriage bracket ----
    import ft_vendor as VEN
    z_car = L_BOX["deck_top"] + P["rc_h"]
    z_top = hh
    yf0, yf1 = yr - 22.0, yr + 18.0
    yw0, yw1 = yr - 22.0, yr - 14.0
    H = z_top - z_car
    pc = Piece("MK-28e", "MK-28", "T3 carriage bracket (L: 6 mm foot on the X-LSM150B carriage, 8 mm upright %.0f tall)"
               % H, material="6061-T6511", qty=1, route="CNC mill", state="FT-1T3",
               stock="6061 bar 1-3/4 x 6 in. (44.45 x 152.4) sawn 43 long", stock_pn="6061 bar 1-3/4 x 6 in. (PN not read)",
               blank=blank_box(-21.5, 21.5, yf0 - 2.2, yf0 - 2.2 + 44.45, z_car - 4.5, z_car - 4.5 + 152.4),
               pos="part (x, y, z) = hopper frame: x about the hopper center, y world, z from the powder plane")
    web = box(-20, 20, yw0, yw1, z_car, z_top)
    foot = box(-20, 20, yf0, yf1, z_car, z_car + 6.0)
    s = web.fuse(foot).clean()
    rf = 6.5
    s = s.fuse(box(-20, 20, yw1, yw1 + rf, z_car + 6.0, z_car + 6.0 + rf).cut(
        cylax(rf, (-21, yw1 + rf, z_car + 6.0 + rf), (1, 0, 0), 42)))
    pc.solid = s
    pc.pocket("arm notch 16 x 8", box(-8.05, 8.05, yw0 - 1, yw1 + 1, z_top - 8.0, z_top + 1), (5.0, yr - 18, z_top - 8.0),
              tool=3)
    pc.hole("A", "tap", "M3", [(0.0, yr - 18.0, z_top - 8.0)], depth=8.0, thread="6", note="arm screw")
    car = [(x, yr + y) for (x, y) in VEN.LSM150["car_m3"] if abs(x) == 15.0 and y in (5.0, 15.0)]
    pc.hole("B", "cbore", "M3", [(x, y, z_car + 6.0) for x, y in car], through=True,
            note="to the X-LSM150B carriage's M3 taps (Zaber STEP), the two rows 19-29 mm behind the upright, so the "
                 "holder passes beside the %.0f mm upright. M3 x 6 SHCS, no longer: 2.6 under the head, 3.4 into the "
                 "carriage's top plate, which is 3.7 thick on a solid block (#349: Zaber's drawing and STEP)" % H)
    pc.setup("+X", face=(2, 20.0), outline=(2, 0.0), label="L profile up (x up): face, outline of the L to x 0",
             hold="bar in the vise, 22 mm out")
    pc.setup("-X", face=(2, 20.0), outline=(2, -0.5), label="flip: face to 40.0 wide, the rest of the outline (20.5)",
             hold="vise on the outline A cut")
    pc.setup("+Z", label="foot down on parallels: arm notch, M3, c'bores (the holder beside the upright)",
             hold="vise on the upright's y faces")
    pc.changes += ["new (FT-1T3, ft_model MK-28): MK-08e's L for the X-LSM150B with the upright up to the T3 hopper's "
                   "top: %.1f tall (MK-08e 66.7)" % H,
                   "the foot's 4 x M3 on the carriage's rows at +5 and +15 (MK-08e: -5 and +15): a c'bore 6 mm off the "
                   "upright would need %.0f mm of reach" % (H - 6.0)]
    out.append(pc)
    return out


def mk29():
    """the Ø25 set (ft_model MK-29, D25): the sleeve in the Ø40 well, its Ø24.8 substrate discs and heater plate, and the
    outlet insert that shortens the Ø40 hopper's slot to 30 mm"""
    out = []
    so, si, sh = D25["sleeve"]
    fr, ft = 30.0, D25["flange"][1]                    # fab: Ø60 flange (ft_model's first Ø46; Ø60 since 262e1da)
    pc = Piece("MK-29a", "MK-29", "Ø25 sleeve in the Ø40 well (Ø39.8 x Ø25.00 H7 x 40, Ø60 flange with a flat)",
               material="6061-T6511", qty=1, route="lathe + CNC mill", state="FT-1T3",
               stock="6061 round bar 2-1/2 in. (63.5) sawn 50 long", stock_pn="6061 round bar 2-1/2 in. (PN not read)",
               blank=blank_cyl(31.75, -2.0, sh + ft + 2.0),
               pos="part z 0 = the flange's underside (world z -44 in the box); z %.0f = the sleeve's top, flush with the "
                   "block's" % (sh + ft))
    turned = cyl(fr, 0, ft).fuse(cyl(so / 2, ft - 0.01, ft + sh)).clean().cut(cyl(si / 2, -1, sh + ft + 1))
    pc.pre = turned
    flat = D25_FLAT
    pc.solid = turned.cut(box(flat, fr + 1, -fr - 1, fr + 1, -1, ft))
    pc.hole("A", "clear", "M3", [(*polar(D25_FL_R, a), 0.0) for a in D25_FL_A], axis="+z", depth=ft, through=True,
            note="M3 x 8 up into MK-03's taps (the flange under the Ø40 block)")
    pc.lathe_op("face, turn Ø39.80 x 40 and the Ø60 flange (from 63.5)", face_min(63.5) + turn_min(63.5, so, 41) +
                turn_min(63.5, 2 * fr, 5))
    pc.lathe_op("drill 22, bore Ø25.00 H7 through (boring bar)", drill_min(22.0, 46) + turn_min(22.0, si, 46) + 5.0)
    pc.lathe_op("part off, face the flange to 4.0 in soft jaws", part_min(63.5) + face_min(2 * fr) + 3.0)
    pc.setup("-Z", outline=(2, -ft - 0.3), label="flange up in soft jaws: the flat at x %.2f, 3 x M3 clearance"
             % flat, hold="soft jaws on the Ø39.8")
    pc.tol += ["OD 39.80 0/-0.025 (in the Ø40.000-40.025 bore); bore 25.000 +0.021/0 (H7), concentric within 0.02",
               "length to the flange 40.00 +-0.02 (flush with the block top)"]
    pc.changes += ["new (FT-1T3, ft_model MK-29): the sleeve with a bottom flange and a flat to clear the Ø40's "
                   "overflow cup",
                   "the flat at x %.2f, not ft_model's first 21: the fab's MK-16 is 10.5 wide (x 20.25..30.75; "
                   "ft_model's cup 21.5..29.5), and the flange shares its z range" % flat,
                   "flange Ø60 with 3 x M3 at r %.0f (%s deg), not ft_model's first Ø46 with r 21.5: there an M3 thread "
                   "in the block breaks into the Ø40 bore (r 20)" % (D25_FL_R, "/".join("%.0f" % a for a in D25_FL_A)),
                   "ft_model has drawn this flange, its flat and its screws since 262e1da"]
    out.append(pc)
    # substrate discs
    D, Hs = D25["plate_d"], P["sub_t"]
    pc = Piece("MK-29b", "MK-29", "Ø25 substrate discs (10)", material="6061-T6511", qty=10, route="lathe + CNC mill",
               state="FT-1T3", stock="6061 round bar 1 in. (25.4), one 100 mm length makes ten discs",
               stock_pn="6061 round bar 1 in. (PN not read)", blank=blank_cyl(12.7, -0.4, 6.4), pos="part z 0 = underside")
    turned = cyl(D / 2, 0, Hs)
    pc.pre = turned
    pc.solid = turned
    pc.hole("A", "csk", "M2", [(*polar(D25_DISC_R, 90 + 180 * k), Hs) for k in range(2)], through=True,
            note="M2 x 8 flat head ISO 10642 into MK-29c; heads 0.1-0.2 below the top")
    pc.lathe_op("turn 24.80 x 70 once for ten discs (from 25.4)", turn_min(25.4, D, 70) / 10)
    pc.lathe_op("face + chamfer + part off at 6.4, each", face_min(D) + part_min(D))
    pc.lathe_op("second op: face to 6.00 in soft jaws, each", face_min(D) + 1.5)
    pc.setup("+Z", label="top up, ten at a time in a fixture plate with ten 24.85 pockets", hold="fixture plate (as FX-1)")
    pc.tol += ["OD 24.80 0/-0.021; thickness 6.00 +-0.03; top face flatness 0.02", SUB_BLAST_TOL]
    pc.finish = SUB_BLAST_FINISH
    pc.changes += ["new (FT-1T3, ft_model MK-29): as MK-05 at Ø24.8; ten, as MK-05", SUB_BLAST_CHANGE,
                   "two M2 c'sunk at r %.1f, not ft_model's first r 10.4: there the Ø4.4 c'sink breaks out of the "
                   "Ø24.8 edge by 0.2 mm (ft_model has r %.1f since 262e1da)" % (D25_DISC_R, D25["screws_r"])]
    out.append(pc)
    # heater plate
    H = P["hp_t"]
    hd = P["heater_hole"][0]
    pc = Piece("MK-29c", "MK-29", "Ø25 heater plate (Ø24.8 x 24, one heater on the axis)", material="6061-T6511", qty=1,
               route="lathe + CNC mill", state="FT-1T3", stock="6061 round bar 1 in. (25.4) sawn 30 long",
               stock_pn="6061 round bar 1 in. (PN not read)", blank=blank_cyl(12.7, -3.0, H + 3.0),
               pos="part z 0 = plate underside")
    turned = cyl(D / 2, 0, H)
    rz0 = H - 7.0
    turned = turned.cut(ring(D / 2 + 1, D / 2 - P["rope"], rz0, rz0 + P["rope"]))
    turned = turned.cut(cyl(SOCKET_D / 2, -0.1, P["socket"]))
    turned = turned.cut(cyl(hd / 2, P["socket"] - 0.1, P["socket"] + 14.0))
    pc.pre = turned
    pc.solid = turned
    pc.hole("B", "plain", "1.7", [(4.5, 0.0, 0.0)], axis="+z", depth=P["socket"] + 12.0,
            note="thermocouple, 1/16 in. (1.59) sheath, up through the socket and 12 into its floor; inside the rod's "
                 "Ø10.9 bore (ft_model Ø1.6 at x 4.6)")
    pc.hole("C", "tap", "M2", [(*polar(D25_DISC_R, 90 + 180 * k), H) for k in range(2)], depth=3.0, thread="2.5",
            note="substrate screws; the rope groove is 0.5 mm under the drill point: do not deepen")
    pc.hole("D", "tap", "M3", [(D / 2, 0.0, 5.0)], axis="-x", depth=round(D / 2 - SOCKET_D / 2 + 1.0, 2),
            thread="to the socket", note="M3 dog-point set screw into the rod (as MK-04)")
    pc.lathe_op("face, turn 24.80 x 26 (from 25.4)", face_min(25.4) + turn_min(25.4, D, 26))
    pc.lathe_op("rope groove 3 x 3 (3 mm grooving tool)", 1.2 * 3 / (0.05 * 1000) * 3)
    pc.lathe_op("drill 12 + bore the rod socket 12.95 x 8; drill 6.1 x 14 on from its floor (the heater)",
                drill_min(12.0, 10) + turn_min(12.0, SOCKET_D, 8) + drill_min(6.1, 14))
    pc.lathe_op("part off; face to %.2f in a soft-jaw second op" % H, part_min(25.4) + face_min(D) + 3.0)
    pc.setup("-Z", label="bottom up in a 5C collet block: thermocouple hole", hold="5C collet block")
    pc.setup("+Z", label="top up in the collet block: 2 x M2", hold="5C collet block")
    pc.setup("+X", label="collet block on its side: the set-screw tap", hold="5C collet block, side")
    pc.tol += ["OD 24.80 0/-0.021 (with the sleeve's 25.000-25.021: 0.10-0.11 mm a side)",
               "top face flatness 0.02; length %.2f +-0.05; socket 12.95 +0.05/0 x 8" % H]
    pc.changes += ["new (FT-1T3, ft_model MK-29): Ø24.8 x 24, rope groove, rod socket, one Ø6.1 heater on the axis up "
                   "from the socket (its leads go straight down the rod), TC hole",
                   "TC hole 1.7 at x 4.5 (ft_model's first 1.6 at x 4.6; 1.7 at 4.5 since 262e1da): the sheath stays inside the rod's bore (r 5.46) "
                   "and 0.6 mm from the heater hole; set screw at z 5, as MK-04 and MK-25, so the three rods match",
                   "M2 taps at r %.1f (the disc's), 3.0 deep: they sit over the rope groove (r 9.4-12.4), which "
                   "leaves 0.5 mm under the drill point; M3 set screw for the rod, as MK-04" % D25_DISC_R]
    out.append(pc)
    # outlet insert for the Ø40 hopper
    hl, hw = P["hopper"][0], P["hopper"][1]
    iw = D25["insert_w"]
    lx = hl - 2 * SHEET_T - 0.4
    ly = hw / 2 - SHEET_T - iw / 2
    pc = Piece("MK-29d", "MK-29", "Hopper outlet inserts, 30 mm (2 blocks for the Ø40 hopper)", material="6061-T6511",
               qty=2, route="CNC mill", state="FT-1T3", stock="6061 bar 5/16 x 3/4 in. (7.94 x 19.05) sawn 22 long each",
               stock_pn="6061 bar 5/16 x 3/4 in. (PN not read)",
               blank=blank_box(-11.0, 11.0, -9.525, 9.525, -0.47, 7.47), pos="part z 0 = underside (powder plane + 7)")
    pc.solid = box(-lx / 2, lx / 2, -ly / 2, ly / 2, 0, 7.0)
    pc.setup("+Z", face=(2, 7.0), outline=(2, -0.3), label="top up: face, outline (both in one vise load)",
             hold="vise on a stop; saw off the tab")
    pc.manual.append(("bond the two blocks into the hopper's ends with RTV (removable)", 10.0))
    pc.changes += ["new (FT-1T3, ft_model MK-29): two %.1f x %.1f x 7 blocks at the Ø40 hopper's ends (MK-08), so it "
                   "doses only the middle %.0f mm onto the Ø24.8 plate. ft_model's MADE says the T3 hopper; its build() "
                   "puts them in the Ø40's (bed 'd25' uses MK-08), which is what is made" % (lx, ly, iw)]
    out.append(pc)
    return out


def mk30():
    """the T3 overflow cup under the block's +x slot (ft_model MK-30): 6061 machined, as MK-16"""
    cy = T3["c"][1]
    h = P["so_l"] + P["deck_t"] - 1.0
    xc_ = (T3["ovf_x"][0] + T3["ovf_x"][1]) / 2
    ow, ol = 10.4, 61.0                                  # outside, in the deck's 11 x 62 cut-out
    iw, il = 7.4, 58.0
    pc = Piece("MK-30", "MK-30", "T3 overflow cup (inside 7.4 x 58 x %.1f)" % (h - 1.0), material="6061-T6511", qty=1,
               route="CNC mill", state="FT-1T3", stock="6061 bar 1/2 x 2-1/2 in. (12.7 x 63.5) sawn 25 long",
               stock_pn="6061 bar 1/2 x 2-1/2 in. (PN not read)",
               blank=blank_box(xc_ - 6.35, xc_ + 6.35, cy - 31.75, cy + 31.75, -1.5, h + 1.8),
               pos="part (x, y) = world (x, y); part z 0 = enclosure floor top")
    pc.solid = rbox(xc_ - ow / 2, xc_ + ow / 2, cy - ol / 2, cy + ol / 2, 0, h, 1.0)
    pc.pocket("cup %.1f x %.0f x %.1f deep" % (iw, il, h - 1.0), rbox(xc_ - iw / 2, xc_ + iw / 2, cy - il / 2, cy + il / 2,
                                                                     1.0, h + 1, 3.3), (xc_, cy, 1.0), tool=3)
    pc.setup("+Z", face=(2, h), outline=(2, -0.3), label="top up: face, outline, pocket")
    pc.setup("-Z", face=(2, 0.0), label="bottom up: face to height")
    pc.changes += ["new (FT-1T3, ft_model MK-30): 6061 machined, not 304 sheet (as ft_model since 262e1da), as round 3's MK-16 (no welds, "
                   "powder-tight corners)",
                   "inside %.1f x %.0f, wider than the block's 5 x 57 slot, so a 1/4 in. cutter reaches the %.1f mm "
                   "depth; outside %.1f x %.0f, so the deck's T3 cut-out is 11 x 62 (ft_model's first 9 x 61; 11 x 62 since 262e1da)"
                   % (iw, il, h - 1.0, ow, ol)]
    return pc


def build_all():
    pcs = [mk01(), mk01_cube(), *mk02_box(), mk02_ring(), mk02_flange(), *mk02_holder(), mk02_drop(), *mk03(), mk04(),
           mk05(), mk06("box"), mk06("cube"), mk06("box", "t3"), mk06("box", "d25"), mk07(), *mk08_hopper(), mk08_clamp(), mk08_arm("box"), mk08_arm("cube"),
           mk08_bracket(), mk09_plate(), mk09_angles(), mk09_topflange(), *mk09_gussets(), mk09_farplate(),
           mk10_tube("long"), mk10_tube("short"), mk10_collar("box"), mk10_collar("cube"), mk11_nozzle(),
           mk11_collector(), mk12("box"), mk12("cube"), mk13(), mk14(), mk15_plate(), mk15_riser(), mk15_clamp(), mk15_ae_hold_down(), mk16(),
           mk17_buy(), mk17_bracket(), *mk18(), mk19b_block(), mk21a_block(), *mk20_parts(), mk21_cube(), mk22_cage(), mk22_adapter(),
           *mk24(), mk25(), mk26(), *mk27(), *mk28(), *mk29(), mk30()]
    return pcs


def bought_frame():
    """Bought frame and hardware parts the g3 frame and the v2 pieces need (not made here, no shop hours): T-slot cut to
    length (lengths from ft_model's frame arithmetic, frame()), brackets and fasteners (counts: this folder's estimate).
    Rows: (item, qty, size or length mm, where, source)."""
    f = FR
    h, hp = f["h"], f["hp"]
    ry, ux = f["ry"], f["ux"]
    d_len = math.hypot((ry[1] - hp) - (f["y_f"] + hp), (f["z_up_top"] - 30.0) - (f["z_rail_top"] + 30.0))
    d_ang = math.degrees(math.atan2((f["z_up_top"] - 30.0) - (f["z_rail_top"] + 30.0), (ry[1] - hp) - (f["y_f"] + hp)))
    piv_d = 22.5 / (((ry[1] - hp) - (f["y_f"] + hp)) / d_len) + 22.5   # a 14014's share of a brace: pivot 22.5 off
    piv_k = 22.5 * math.sqrt(2) + 22.5                                     # the face, the brace's end 22.5 beyond it
    rows = [
        ("T-slot 45 mm (80/20 45-4545), back posts", 2, round(f["z_up_top"] - f["z_rail_top"], 1), "on the support rails",
         "ft_model"),
        ("T-slot 45 mm (80/20 45-4545), front posts", 2, round(f["z_up_top"] - f["zb"] - M.FIX.FOOT["t"], 1),
         "on the 5/8 in. foot plates (B2, #409), %.0f in front of the front rail" % P["front_post_gap"], "ft_model"),
        ("T-slot 30 mm (80/20 30-3030), base and support rails (along x)", 4, 580.0, "under the box's mounting holes",
         "ft_model"),
        ("T-slot 30 mm, base cross members (along y)", 2, round(ry[1] - ry[0] - 2 * h, 1), "bench ends", "ft_model"),
        ("T-slot 30 mm, support posts", 4, round(f["z_rail_top"] - f["zb"] - 4 * h, 1), "base to support rails",
         "ft_model"),
        ("T-slot 30 mm, gantry cross-beams (back, front)", 2, round(ux[1] - ux[0] - 2 * hp, 1), "at the head flange",
         "ft_model"),
        ("T-slot 30 mm, side diagonals, square ends, M8 end tap each end, on 14014 pivots", 2,
         round(d_len - 2 * piv_d, 1), "front post top to back post base, %.1f deg; each pivot takes %.1f mm of the "
         "%.1f between the posts' faces" % (d_ang, piv_d, d_len), "ft_model (EFT.pivot_14014)"),
        ("T-slot 30 mm, knee braces, back, square ends, M8 end tap each end, on 14014 pivots", 2,
         round(P["knee"] * math.sqrt(2) - 2 * piv_k, 1), "back posts to the back beam, 45 deg",
         "ft_model (EFT.pivot_14014)"),
        ("45 degree supports, 30 series (80/20 30-2565), each with 2 M8 x 16 SHCS, 2 washers and 2 x 13025 T-nuts", 2,
         M.EFT.SUP45["C"], "front knee braces, front posts to the front beam: the centreline %.1f mm each way from "
         "the inside corner; too short a brace for two 14014s (it would leave %.1f mm of profile)"
         % (M.EFT.SUP45["kf"], M.EFT.SUP45["kf"] * math.sqrt(2) - 2 * piv_k), "ft_model (EFT.support_45)"),
        ("M8 slide-in T-nuts, 45 series (80/20 13049)", 2, "",
         "the supports' ends on the 45 front posts (the kits' 13025s fit the beam's 30 slot only)",
         "ft_model (EFT.support_45)"),
        ("2 hole pivot joints, 30 series (80/20 14014)", 8, "",
         "both ends of the side diagonals and the back knee braces", "ft_model (EFT.pivot_14014)"),
        ("end taps, 30 series, M8 x 1.25 (80/20 30-7059)", 8, "", "the pivoted braces' ends", "ft_model"),
        ("M8 x 25 SHCS (80/20 11-8525)", 8, "", "the pivots into the braces' end taps", "ft_model"),
        ("M6 SHCS and drop-in T-nut for the pivots", 8, "", "x 18 with a 13129 on the 45 posts (6); 80/20 75-3595 "
         "(x 16 with a 13117) on the back beam (2)", "ft_model"),
        ("inside corner brackets, 30 series (80/20 30-4302), with an M6 x 12 BHCS and a 13117 T-nut per leg (an "
         "M6 x 16 and a 13129 on a 45 post)", 26, "",
         "support posts, inner faces only: on the base rail, on the cross member's top, under the support rail (12); "
         "base cross members' ends (4); back posts, inside (2); cross-beams to the posts, top and bottom (8)",
         "ft_model (ef_parts.frame_brackets)"),
        ("front-post foot plates (B2, #409): 5/8 in. 6061-T651, 150 x 130, an M12 x 35 flat head (DIN 7991) into the "
         "post, 4 x M8 x 80 through the bench top with fender washers and nylon-insert nuts, 2 x 30-4302 on the post's "
         "side faces (13129 T-nuts, M6 x 16)", 2, "", "under the front posts, in place of round 3's L feet",
         "ft_model (ef_fixture.front_foot_plates)"),
        ("45 degree supports, 30 series (80/20 30-2565), base frame (B10, #409), each with 2 M8 x 16 SHCS, 2 washers and "
         "2 x 13025 T-nuts", 8, M.EFT.SUP45["C"], "two at each support post: one to the base rail, one to the cross "
         "member", "ft_model (ef_fixture.base_knee_supports)"),
        ("box mounting: M6 x 12 BHCS, Ø18 sealing washer, 13117 T-nut", 4, "",
         "through the box's back (Ø11.1 holes) into the support rails", "ft_model (ef_parts.box_mounting)"),
        ("drop-in T-nuts M6, 30 series (80/20 13117), frame", 50, "",
         "brackets (42), feet (4), box mounting (4); as also counted in the rows above", "ft_model"),
        ("drop-in T-nuts M6, 45 series (80/20 13129), frame", 10, "",
         "the brackets' legs on the 45 posts: cross-beams (8), back posts (2); with M6 x 16 BHCS", "ft_model"),
        ("drop-in T-nuts M6, 30 series, for MK-09c/d, MK-15a", 14, "", "the made parts on the frame",
         "a guess, not counted (the old row's 40 covered these and the frame together; #348's MK-22b adapter sits on "
         "the head's input plate, so its two are gone)"),
        ("drop-in T-nuts M5, 30 series", 16, "", "spares", "estimate"),
        ("toggle clamps (draw latches), small, stainless", 4, "", "two per beam-tube centre section (MK-10a, MK-10b)",
         "catalogue part, PN not read"),
        ("12 mm post (M6 / M4) and right-angle post clamp", 1, "", "camera post and arm (MK-20)", "Thorlabs class, "
         "PN not read"),
        ("M5 SHCS with bonded seals", 4, "M5 x 25", "gland to the deck through the box floor (MK-07)", "estimate"),
    ]
    return rows


def export_bought(path):
    import csv
    with open(path, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["item", "qty", "size_or_length_mm", "where", "source"])
        w.writerows(bought_frame())


def export_dxf(pc, path):
    """flat pattern outline and holes (cut layer only; bend lines go on the drawing, not in the cut file)"""
    import ezdxf
    doc = ezdxf.new("R2010")
    doc.units = ezdxf.units.MM
    msp = doc.modelspace()
    s = pc.sheet
    msp.add_lwpolyline([tuple(q) for q in s["outline"]], close=True)
    for x, y, d in s.get("holes", []):
        msp.add_circle((x, y), d / 2)
    if s.get("slot") and s["slot"].get("ends") == "square":
        sl = s["slot"]
        msp.add_lwpolyline([(sl["u0"], sl["v0"]), (sl["u1"], sl["v0"]), (sl["u1"], sl["v1"]), (sl["u0"], sl["v1"])],
                           close=True)
    elif s.get("slot"):
        sl = s["slot"]
        r = (sl["v1"] - sl["v0"]) / 2
        msp.add_line((sl["u0"] + r, sl["v0"]), (sl["u1"] - r, sl["v0"]))
        msp.add_line((sl["u0"] + r, sl["v1"]), (sl["u1"] - r, sl["v1"]))
        msp.add_arc((sl["u0"] + r, sl["v0"] + r), r, 90, 270)
        msp.add_arc((sl["u1"] - r, sl["v0"] + r), r, -90, 90)
    doc.saveas(str(path))


def export(pcs):
    import time
    (OUT / "dxf").mkdir(parents=True, exist_ok=True)
    for pc in pcs:
        if pc.sheet and pc.sheet.get("outline"):
            export_dxf(pc, OUT / "dxf" / (pc.pid + ".dxf"))
    (SCRATCH / "pieces").mkdir(parents=True, exist_ok=True)
    OUT.mkdir(exist_ok=True)
    recs = []
    for pc in pcs:
        rec = pc.record()
        if pc.solid is not None:
            cs = pc.cam_solid if pc.cam_solid is not None else pc.solid
            cs.exportBrep(str(SCRATCH / "pieces" / (pc.pid + ".brep")))
            pc.solid.exportBrep(str(SCRATCH / "pieces" / (pc.pid + "_draw.brep")))
            cq.exporters.export(cq.Workplane().add(cs), str(SCRATCH / "pieces" / (pc.pid + ".stl")),
                                tolerance=0.02, angularTolerance=0.1)
        start = pc.pre if pc.pre is not None else (blank_solid(pc.blank) if pc.blank else None)
        if start is not None:
            start.exportBrep(str(SCRATCH / "pieces" / (pc.pid + "_start.brep")))
            cq.exporters.export(cq.Workplane().add(start), str(SCRATCH / "pieces" / (pc.pid + "_start.stl")),
                                tolerance=0.02, angularTolerance=0.1)
            rec["start_volume_cm3"] = round(start.Volume() / 1000, 2)
        if pc.lathe_fill is not None:
            bb = pc.solid.BoundingBox()
            tgt = pc.solid.fuse(pc.lathe_fill.intersect(box(bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)))
            cq.exporters.export(cq.Workplane().add(tgt), str(SCRATCH / "pieces" / (pc.pid + "_target.stl")),
                                tolerance=0.02, angularTolerance=0.1)
            rec["has_target"] = True
        recs.append(rec)
    export_bought(OUT / "bought.csv")
    spec = dict(made=time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()), pieces=recs)
    (SCRATCH / "pieces.json").write_text(json.dumps(spec, indent=1))
    (OUT / "pieces.json").write_text(json.dumps(spec, indent=1))
    return recs


if __name__ == "__main__":
    import time
    t0 = time.time()
    pcs = build_all()
    for pc in pcs:
        v = pc.solid.Volume() / 1000 if pc.solid is not None else 0
        print("%-7s %-55s vol %7.2f cm3 holes %3d setups %d valid %s" % (pc.pid, pc.name[:55], v, pc.n_holes(),
                                                                         len(pc.setups), pc.solid.isValid()))
    recs = export(pcs)
    print("built and exported %d pieces in %.1f s" % (len(pcs), time.time() - t0))
