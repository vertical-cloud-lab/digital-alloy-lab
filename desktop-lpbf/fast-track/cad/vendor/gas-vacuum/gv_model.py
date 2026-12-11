"""Where the gas, vacuum and atmosphere-sensing parts go in each state of the fast-track model (issue #351).

ft_model.build() calls these in place of the envelopes and bare pipes it drew before. Every part is a GP from
gv_parts.py placed by its ports; every tube is bent at the radius of the bender that makes it (Swagelok MS-HTB-4T
14.2, -6T 23.9, -8 38.1 mm; bench top 55.9 for 3/4 in.) and keeps the straight length a tube fitting needs from its end
to the start of a bend (Swagelok: 20.6, 23.8, 30.2, 31.8 mm for 1/4, 3/8, 1/2, 3/4 in.); hoses keep their makers' minimum
bend radius. Each layout returns a Layout: the (name, shape, color, pid, sub) rows for ft_model's add(), the routes for
the bend check and the placed parts (with their wrench flats) for the wrench check (gv_checks.py).

The layout (world mm, ft_model's frame: +x the recoat direction, +y to the back, z 0 the powder plane in the box):
- Feed: the left wall takes a 3/8 in. bulkhead union at y -87.8, z 8. FT-1T3's 3/8 in. tube is bonded in MK-27a's
  Ø9.6 socket (as the fab drills it), runs back to y -87.8 on a 23.9 bend and straight to the bulkhead. The Ø40's
  1/4 in. tube (MK-11a) goes in through an SS-400-R-6 reducer. Outside, 3/8 in. tube to the gas panel.
- Exhaust (box): MK-27c's two end ports are Ø9.6 plain bores, so each takes a 3/8 in. stub bonded in, and an
  SS-810-6-6 union to 1/2 in. The right line runs straight to a 1/2 in. bulkhead in the right wall at the port's own
  axis (y 54.25, z 8.5). The left line can't reach the right wall: a 1/2 in. U-turn needs 76 mm and the carriage
  bracket's sweep (y 84-92 to x 96.5) leaves 23 mm behind the collector, so it turns back at x -170 and leaves through
  a 1/2 in. bulkhead in the back wall. Outside, both meet in the 3/4 in. union tee (two N2406-08-12 reducers) at
  (275, 260), clear of the right posts, the right diagonal brace and the T-slot rail; the tee's branch points down
  and carries the N2404-12-12 and the CB75 (flow down), and a 3/4 x 1/2 hex nipple puts the HEPA housing, lying on a
  cradle on the bench, straight on the CB75's outlet. G-06 (an OX-6) faces the HEPA's discharge. The AO 3000 sits on
  the bench behind the box and samples the CB75's 1/8 NPT tap through 1/4 in. PTFE and the trace-cell isolation valve
  (G-04).
- Argon: the gas panel stands on the bench's front-left (front face y -300, x -760..-380): FT-1's RMC-104 on its
  face, G-01 on the main line, G-02 and the needle valve in a bypass, G-03 (vent) teed in after them, G-07 on the face.
  3/8 in. tube from the panel past the front-left post to the left wall's bulkhead. The cylinders stand on the floor
  left of the bench in a strut rack: FT-1 two size 300s on the Harris header with the 25GX; FT-0 and FT-1V one with the
  78595A5 on its valve. An inert-gas hose to the panel.
- FT-1V: argon in and exhaust out through KF25 tube feedthroughs on the cube's right plate; the pump on the left plate
  through the 4123K45 valve and the 3497N23 bellows; the PVG-500 on a KF25-KF16 reducer; the two 9C-K25 on the back.
"""
from __future__ import annotations

import pathlib
import sys
from dataclasses import dataclass, field, replace

import cadquery as cq
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gv_core as G  # noqa: E402
import gv_parts as GP_  # noqa: E402
from gv_core import box, cyl, unit  # noqa: E402
from gv_core import fuse as fuse_  # noqa: E402

V = cq.Vector
TUBE_C = "#c5ccd3"               # 304 tube
HOSE_C = "#3a4048"
BEND_R = {0.25: 14.2, 0.375: 23.9, 0.5: 38.1, 0.75: 55.9}      # bender centerline radii
MIN_L = {0.25: 20.6, 0.375: 23.8, 0.5: 30.2, 0.75: 31.8}       # tube end to the start of a bend (tube fittings)
OD = {k: v["od"] for k, v in GP_.TUBE.items()}
D_STOP = {k: v["D"] for k, v in GP_.TUBE.items()}             # nut back face to the tube stop

# where the box's bulkheads go (world; the box is the same in S2, FT-0 and FT-1)
FEED = dict(y=-87.8, z=8.0, s=0.375)                           # left wall
EXH1 = dict(y=54.25, z=8.5, s=0.5)                             # right wall, on MK-27c's right port's axis
EXH2 = dict(x=-170.0, z=8.5, s=0.5)                            # back wall
TEE = dict(x=275.0, y=272.0, z=8.5)                            # outside: the 3/4 in. union tee (y: line 1's reducer
#                                                                 nut behind the back-right upright, room for a wrench)
RUN2_Y = 385.0                                                 # outside: the left line's run behind the box
AO_AT = (-60.0, 265.0)                                         # AO 3000 on the bench behind the box, front -y
# (#363's merge: 10 mm further back than #351's 255, so #352's well-block cable turns in front of its handle)
PANEL = dict(x0=-760.0, y=-300.0)                              # gas panel: front face at y -300, x -760..-380


# Contacts by design (ft_checks' JOINTS: a substring of each name and why): threads made up in their ports, stubs in
# their fittings, a tube's end bonded in a socket, and the bodies of one bought part.
JOINTS = [
    ("port stub, 3/8 in.", "Exhaust collector 125", "3/8 in. stub bonded in the collector's end port"),
    ("Argon feed tube", "Slot nozzle", "tube bonded in the nozzle's feed socket"),
    ("Exhaust hose to the HEPA", "Exhaust collector", "tube on the collector's back"),
    ("Exhaust hose to the HEPA", "Well block", "tube on the collector's back, flush with the block's"),
    ("Exhaust tee", "Exhaust tee", "reducer stubs in the tee's ports"),
    ("Exhaust male connector", "Exhaust check valve", "3/4 NPT made up"),
    ("Exhaust hex reducing nipple", "Exhaust check valve", "3/4 NPT made up"),
    ("Exhaust hex reducing nipple", "Exhaust HEPA housing", "1/2 NPT in the housing's inlet"),
    ("Exhaust HEPA housing", "Exhaust HEPA housing", "bodies of one part"),
    ("Exhaust HEPA housing", "Exhaust HEPA cradle", "housing resting in its V blocks (line contact)"),
    ("Trace sample: tap fitting", "Exhaust check valve", "1/8 NPT in the tap"),
    ("Trace sample: G-04's fittings", "Trace-cell isolation valve G-04", "1/4 NPT made up"),
    ("Trace-cell isolation valve G-04", "Trace-cell isolation valve G-04", "bodies of one part"),
    ("Trace sample line", "Trace sample: tap fitting", "tube in the fitting"),
    ("Trace sample line", "Trace sample: G-04's fittings", "tube in the fitting"),
    ("Trace sample: 1/4 in. 316 tube", "Trace O2 analyzer", "tube in the analyzer's inlet fitting"),
    ("Trace O2 analyzer", "Trace O2 analyzer", "bodies of one part"),
    ("percent O2 transmitter G-06", "percent O2 transmitter G-06", "bodies of one part"),
    ("percent O2 transmitter G-06", "OX-6 stand", "box screwed to its stand"),
    ("Room O2 monitor G-07", "Room O2 monitor G-07", "bodies of one part"),
    ("Room O2 monitor G-07", "Gas panel: 1/4 in. 6061 plate", "box screwed to the panel"),
    ("Gas panel: argon flowmeter", "Gas panel: argon flowmeter", "bodies of one part"),
    ("Gas panel: argon flowmeter", "Gas panel: RMC-104", "1/2 NPT made up in its ports"),
    ("Gas panel: argon flowmeter", "Gas panel: 1/4 in. 6061 plate", "flowmeter screwed to the panel's face"),
    ("G-01", "G-01", "the valve's bodies and its 1/4 NPT fittings"),
    ("G-02", "G-02", "the valve's bodies and its 1/4 NPT fittings"),
    ("G-03", "G-03", "the valve's bodies, its fitting and the breather"),
    ("needle valve", "needle valve", "the valve's bodies and its 1/4 NPT fittings"),
    ("Gas panel: inlet", "Gas panel: inlet", "1/4 NPT made up in the coupling"),
    ("Gas panel: valve brackets", "Gas panel: 1/4 in. 6061 plate", "screwed to the plate"),
    ("size 300 cylinder 1", "size 300 cylinder 1", "bodies of one part"),
    ("size 300 cylinder 2", "size 300 cylinder 2", "bodies of one part"),
    ("size 300 cylinder", "pigtail", "CGA 580 nut on the valve's outlet"),
    ("size 300 cylinder", "78595A5", "CGA 580 nut on the valve's outlet"),
    ("78595A5", "78595A5", "bodies of one part"),
    ("Harris two-cylinder header", "Harris two-cylinder header", "bodies of one part"),
    ("Harris two-cylinder header", "pigtail", "CGA 580 nut on the header's inlet"),
    ("Harris two-cylinder header", "header outlet adapter", "NPS thread in the header's outlet"),
    ("25GX", "25GX", "bodies of one part"),
    ("25GX", "header outlet adapter", "CGA 580 nut on the adapter"),
    ("Harris two-cylinder header", "cylinder rack", "header bracket bolted to the crossbar"),
    ("Argon feed line", "Gas panel", "tube in the panel's outlet fitting"),
    ("Argon feed line", "Argon feed bulkhead", "tube in the bulkhead"),
    ("bulkhead union", "Saginaw", "bulkhead through its hole in the box wall, shoulder and jam nut on the wall"),
    ("Argon feed reducer SS-400-R-6", "Argon feed bulkhead", "the reducer's stub in the bulkhead"),
    ("Exhaust bulkhead 2 capped", "Exhaust bulkhead union 2", "cap on the bulkhead's inner end"),
    ("Exhaust tee's line 2 port plugged", "Exhaust tee", "plug in the tee's port"),
    ("FT-1V", "FT-1V", "KF joints, threads and bodies of one part"),
    ("FT-1V", "KF-25 ports", "KF joint on the cube's port"),
    ("FT-1V", "Cube right plate", "feedthrough tube through the plate's port"),
    ("FT-1V", "Cube left plate", "feedthrough through the plate's port"),
    ("FT-1V", "Cube back plate", "feedthrough through the plate's port"),
    ("FT-1V", "Slot nozzle", "tube bonded in the nozzle's feed socket"),
    ("FT-1V", "Exhaust collector", "tube on the collector's back"),
    ("FT-1V", "Well block", "tube on the collector's back, flush with the block's"),
]


LAST = []        # the layouts ft_model.build() drew last (ft_model._gv_add appends, build() clears; gv_checks.py reads)


@dataclass
class Layout:
    rows: list = field(default_factory=list)        # (name, shape, color, pid, sub)
    routes: list = field(default_factory=list)      # (name, Route)
    gps: list = field(default_factory=list)         # (name, GP placed)
    notes: list = field(default_factory=list)

    def part(self, label, gp, pid, sub="gas"):
        self.gps.append((label, gp))
        for nm, s, c in gp.parts(label):
            self.rows.append((nm, s, c, pid, sub))
        return gp

    def route(self, label, r, pid, color=TUBE_C, sub="gas"):
        self.routes.append((label, r))
        self.rows.append((label, r.shape, color, pid, sub))
        return r

    def add(self, other):
        self.rows += other.rows
        self.routes += other.routes
        self.gps += other.gps
        self.notes += other.notes
        return self


# --------------------------------------------------------------------------------------------------
# Small helpers
# --------------------------------------------------------------------------------------------------
def tube_end(port, s=None):
    """Where a tube's end sits when it is bottomed in a tube-fitting port (the port's face is the nut's back face)."""
    s = port.size if s is None else s
    return tuple(np.array(port.p) - np.array(port.d) * D_STOP[s])


def stub_into(gp, pname, port):
    """Place gp so that its stub (port pname, kind 'stub') is bottomed in a tube-fitting port."""
    s = gp.ports[pname].size
    return gp.at_port(pname, tube_end(port, s), tuple(-np.array(port.d)))


def npt_into(gp, pname, port, roll=0.0, up=(0, 0, 1)):
    """Place gp so that its male pipe thread (port pname) is made up in a female port (L1 + ~3 turns)."""
    e = GP_.npt_engage(port.size)
    p = tuple(np.array(port.p) - np.array(port.d) * e)
    return gp.at_port(pname, p, tuple(-np.array(port.d)), roll, up)


def face_to(gp, pname, port, roll=0.0, up=(0, 0, 1)):
    """Place gp with its port pname's face on port's face, facing it (CGA nuts, KF faces)."""
    return gp.at_port(pname, port.p, tuple(-np.array(port.d)), roll, up)


def tube(label, pts, s, lay, pid, check_ends=True):
    """A bent tube of size s through pts (the end points are tube ends inside their fittings)."""
    w = GP_.TUBE_WALL[s]
    r = G.bent_tube(pts, OD[s], w, BEND_R[s], label, min_straight=MIN_L[s] if check_ends else 0.0)
    return lay.route(label, r, pid)


def bulkhead(s, wall_p, out_d, panel_t=1.905):
    """A bulkhead union through a wall: wall_p the wall's inner face on the hole's axis, out_d the outward normal."""
    out_d = unit(out_d)
    up = (0, 0, 1) if abs(out_d[2]) < 0.9 else (1, 0, 0)
    g = GP_.bulkhead_union(s, panel_t)
    # local z = outward; local origin = the inner face
    zl = out_d
    xl = np.array(up, float) - zl * (np.array(up, float) @ zl)
    return g.placed(tuple(wall_p), tuple(unit(xl)), tuple(zl))


def box_hole_cuts(x0, x1, y1, t):
    """The box's bulkhead holes (S2 on): 3/8 in. feed in the left wall, 1/2 in. exhaust in the right and back walls,
    each the size Brennan's table gives for its bulkhead (Ø14.6, Ø19.5)."""
    hf, he = GP_.BULKHEAD[0.375]["hole"] / 2, GP_.BULKHEAD[0.5]["hole"] / 2
    return [cyl(hf, (x0 - t - 1, FEED["y"], FEED["z"]), (1, 0, 0), t + 2),
            cyl(he, (x1 - 1, EXH1["y"], EXH1["z"]), (1, 0, 0), t + 2),
            cyl(he, (EXH2["x"], y1 - 1, EXH2["z"]), (0, 1, 0), t + 2)]


def t3_feed_socket(zbed, y_face=-60.0, depth=6.0):
    """MK-27a's feed socket: Ø9.6 x 6 at the boss's face (fab setup MK-27a_D), for the 3/8 in. feed tube bonded in."""
    return cyl(4.8, (0.0, y_face - 1.0, zbed + 8.0), (0, 1, 0), depth + 1.0)


# --------------------------------------------------------------------------------------------------
# Inside the box: the bulkheads (all box states) and each bed's lines
# --------------------------------------------------------------------------------------------------
def box_bulkheads(x0, x1, y1, t):
    lay = Layout()
    bf = bulkhead(0.375, (x0, FEED["y"], FEED["z"]), (-1, 0, 0), t)
    lay.part("Argon feed bulkhead union, 3/8 in., left wall (Brennan N2700-LN-06-06-SS)", bf, "G3b")
    b1 = bulkhead(0.5, (x1, EXH1["y"], EXH1["z"]), (1, 0, 0), t)
    # #363 child 4: the inside nut sits 21 mm in from the wall, under the box's 31 mm top flange, where no open-end
    # wrench, stubby or crowfoot turns it (gv_checks, gv_probe: the wrench needs the nut 15 mm farther in, past the
    # flange's edge at x 143.5). So it is made up on the bench on the right exhaust line's 1/2 in. tube, the union out
    # of the wall; with the bed out the union goes in from inside, and only its locknut (outside, the body hex held
    # with a stubby) and the reducing union's 1/2 in. nut are turned in place.
    b1.hexes[0] = replace(b1.hexes[0], name="0.5 in. nut, inside (made up on the bench with the right exhaust line)")
    lay.part("Exhaust bulkhead union 1, 1/2 in., right wall (Brennan N2700-LN-08-08-SS)", b1, "G3b")
    b2 = bulkhead(0.5, (EXH2["x"], y1, EXH2["z"]), (0, 1, 0), t)
    lay.part("Exhaust bulkhead union 2, 1/2 in., back wall (Brennan N2700-LN-08-08-SS)", b2, "G3b")
    return lay, bf, b1, b2


def t3_inside(zbed, bf, b1, b2, col_x=73.5, col_y=54.25, col_z=8.5):
    """FT-1T3: the feed from MK-27a's socket to the left wall; both collector ports to their bulkheads."""
    lay = Layout()
    zf = zbed + 8.0
    yb = FEED["y"]
    p_in = tube_end(bf.ports["in"])
    tube("Argon feed tube to the nozzle, 3/8 in. x 0.035 304, bonded in MK-27a's socket", [
        (0.0, -54.0, zf), (0.0, yb, zf), p_in], 0.375, lay, "G3b", check_ends=False)
    zc = zbed + col_z
    for sgn, side in ((1, "right"), (-1, "left")):
        ru = GP_.reducing_union(0.5, 0.375)
        x_small = sgn * (col_x + 1.0)
        ru = ru.at_port("small", (x_small, col_y, zc), (-sgn, 0, 0))
        lay.part(f"Exhaust line, {side}: SS-810-6-6 reducing union, 3/8 x 1/2 in.", ru, "G3b")
        # named for the collector: bonded in, it comes out with the block (ft_checks' bed swap moves it)
        tube(f"Exhaust collector's {side} port stub, 3/8 in. x 0.035 304, bonded in MK-27c", [
            (sgn * (col_x - 6.0), col_y, zc), tube_end(ru.ports["small"])], 0.375, lay, "G3b", check_ends=False)
        if sgn > 0:
            tube("Exhaust line, right: 1/2 in. x 0.035 304 to bulkhead 1", [
                tube_end(ru.ports["big"]), tube_end(b1.ports["in"])], 0.5, lay, "G3b")
        else:
            p0 = tube_end(ru.ports["big"])
            p1 = tube_end(b2.ports["in"])
            tube("Exhaust line, left: 1/2 in. x 0.035 304, back to x -170 and to bulkhead 2", [
                p0, (EXH2["x"], col_y, zc), p1], 0.5, lay, "G3b")
    return lay


def d40_inside(zbed, bf, b1, b2):
    """FT-0 and FT-1's Ø40 (and Ø25) bed: MK-11's 1/4 in. feed through an SS-400-R-6 into the 3/8 in. bulkhead; the
    collector's 3/8 in. tube to an SS-810-6-6 and 1/2 in. tube to bulkhead 1; bulkhead 2 capped inside."""
    lay = Layout()
    rd = stub_into(GP_.tube_reducer_small(), "stub", bf.ports["in"])
    lay.part("Argon feed reducer SS-400-R-6, 1/4 in. tube x 3/8 in. stub, in the feed bulkhead", rd, "G3")
    pe = tube_end(rd.ports["nut"])
    zf = zbed + 4.0
    tube("Argon feed tube to the nozzle, 1/4 in. x 0.035 304 (MK-11a's socket)", [
        (0.0, -46.0, zf), (0.0, FEED["y"], zf), (-120.0, FEED["y"], pe[2]), pe], 0.25, lay, "G3", check_ends=False)
    zc = zbed + 5.0
    ru = GP_.reducing_union(0.5, 0.375).at_port("small", (92.0, EXH1["y"], EXH1["z"]), (-1, 0, 0))
    lay.part("Exhaust line: SS-810-6-6 reducing union, 3/8 x 1/2 in.", ru, "G3")
    tube("Exhaust hose to the HEPA: 3/8 in. x 0.035 304 tube from MK-11b's back to the union", [
        (0.0, 40.0, zc), (0.0, 70.0, zc), (40.0, 70.0, zc), (70.0, EXH1["y"], EXH1["z"]),
        tube_end(ru.ports["small"])], 0.375, lay, "G3", check_ends=False)
    tube("Exhaust line: 1/2 in. x 0.035 304 to bulkhead 1", [tube_end(ru.ports["big"]), tube_end(b1.ports["in"])],
         0.5, lay, "G3")
    cap = GP_.tube_cap(0.5).at_port("tube", b2.ports["in"].p, tuple(-np.array(b2.ports["in"].d)))
    lay.part("Exhaust bulkhead 2 capped inside (Swagelok SS-810-C)", cap, "G3")
    return lay


# --------------------------------------------------------------------------------------------------
# Outside the box: the exhaust tee, CB75, barb, hose and HEPA; the trace sample; the feed to the panel
# --------------------------------------------------------------------------------------------------
def tee_at(s, c, run_dir, branch_dir):
    """A union tee centered at c, its run along run_dir ('b' that way, 'a' the other), its branch along branch_dir."""
    z = unit(run_dir)
    y = unit(branch_dir)
    x = np.cross(y, z)
    if s in GP_.TEE_3:
        d = GP_.TEE_3[s]
        g = GP_.union_tee(s, Ax=d["Ax"], flats=d["flats"], E=d["E"])
    else:
        g = GP_.union_tee(s)
    return g.placed(tuple(c), tuple(x), tuple(z))


def box_exhaust_outside(zb, b1, b2, tee=None, line1_from=None):
    """Both lines to the 3/4 in. tee behind the box's right end, its branch down: N2404-12-12, the CB75 (flow down) and
    a 3/4 x 1/2 hex nipple into the HEPA housing, which lies on a cradle on the bench, its outlet toward -x. (No 1 in.
    hose: the CB75 to HEPA run is 30 mm, so the hose and its barbs drop out.) The AO 3000 samples the CB75's 1/8 NPT
    tap through G-04; the second OX-6 (G-06) watches the HEPA's discharge."""
    lay = Layout()
    T_ = tee or TEE
    zt = T_["z"]
    tee = tee_at(0.75, (T_["x"], T_["y"], zt), (0, 1, 0), (0, 0, -1))
    lay.part("Exhaust tee, 3/4 in. union tee (Brennan N2603-12-12-12-SS)", tee, "G3b")
    lay.notes.append("Assembly order (#363 child 4): the exhaust tee's three 3/4 in. nuts are made up, its body flats "
                     "held, before the electrical cables (XY2-100, +-15 V, laser interlock, well-block heater, fan) "
                     "are routed past it; with them in, no wrench reaches it (gv_checks.py, BEFORE_CABLES).")
    ra = stub_into(GP_.tube_reducer(0.5, 0.75), "stub", tee.ports["a"])
    lay.part("Exhaust tee reducer, 1/2 in. nut x 3/4 in. stub, line 1 (Brennan N2406-08-12-SS)", ra, "G3b")
    pa = tube_end(ra.ports["nut"])
    if line1_from is None:
        p1 = tube_end(b1.ports["out"])
        tube("Exhaust line 1 outside: 1/2 in. x 0.035 304, bulkhead 1 to the tee", [
            p1, (T_["x"], p1[1], zt), pa], 0.5, lay, "G3b")
    else:                                     # FT-1V: from the reducing union on the exhaust feedthrough
        p1 = tube_end(line1_from)
        tube("Exhaust line outside: 1/2 in. x 0.035 304, the cube's exhaust feedthrough to the tee (FT-1V)", [
            p1, (T_["x"], p1[1], zt), pa], 0.5, lay, "G3b")
    if b2 is not None:
        rb = stub_into(GP_.tube_reducer(0.5, 0.75), "stub", tee.ports["b"])
        lay.part("Exhaust tee reducer, 1/2 in. nut x 3/4 in. stub, line 2 (Brennan N2406-08-12-SS)", rb, "G3b")
        p2 = tube_end(b2.ports["out"])
        pb = tube_end(rb.ports["nut"])
        tube("Exhaust line 2 outside: 1/2 in. x 0.035 304, bulkhead 2 round the back to the tee", [
            p2, (p2[0], RUN2_Y, zt), (T_["x"], RUN2_Y, zt), pb], 0.5, lay, "G3b")
    else:
        lay.part("Exhaust tee's line 2 port plugged (Swagelok SS-1210-P), FT-1V", plug_in(tee.ports["b"]), "G3b")
    br = tee.ports["branch"]
    mc = GP_.male_connector(0.75, 0.75)
    mc = mc.at_port("tube", tuple(np.array(br.p) + np.array(br.d) * 6.0), tuple(-np.array(br.d)))
    lay.part("Exhaust male connector, 3/4 in. tube x 3/4 MNPT (Brennan N2404-12-12-SS)", mc, "G3b")
    tube("Exhaust tee's 3/4 in. x 0.065 304 stub to the male connector", [tube_end(br), tube_end(mc.ports["tube"])],
         0.75, lay, "G3b", check_ends=False)
    cb = npt_female_on(GP_.cb75(), "in", mc.ports["npt"], up=(0, -1, 0))          # its 1/8 NPT tap toward -x
    lay.part("Exhaust check valve, 3/4 FNPT, vertical, flow down (Control Devices CB75)", cb, "G3b")
    nip = GP_.hex_nipple(0.75, 0.5)
    nip = npt_into(nip, "big", cb.ports["out"])
    lay.part("Exhaust hex reducing nipple, 3/4 x 1/2 MNPT, brass (Parker 216P-12-8)", nip, "G4")
    he = npt_female_on(GP_.mcm_5169K72(), "in", nip.ports["small"], up=(0, 0, 1))   # lid +x, outlet -x
    lay.part("Exhaust HEPA housing and element, lying, outlet toward -x (McMaster 5169K72 + 9179K14)", he, "G4")
    cr = GP_.hepa_cradle(he, zb)
    lay.part("Exhaust HEPA cradle (made: 6061, a V on the bench)", cr, "G4")
    # the second OX-6 (G-06, percent O2 on the exhaust): on its 4 in. box on a stand, facing the HEPA's outlet
    po = he.ports["out"]
    ox_p = np.array(po.p) + np.array(po.d) * 41.0                       # the detector's face, 41 off the outlet
    ox = GP_.ox6().placed((ox_p[0] - 108.0, ox_p[1], zb + 10.0), xdir=(0, 1, 0), zdir=(0, 0, 1))
    lay.part("Exhaust percent O2 transmitter G-06, facing the HEPA's discharge (Macurco OX-6)", ox, "G6")
    xs = ox_p[0] - 108.0
    lay.part("OX-6 stand (made: 6061 angle on the bench)", G.GP("st", {"s": fuse_([
        box(xs - 6.0, xs, ox_p[1] - 55.0, ox_p[1] + 55.0, zb, zb + 130.0),
        box(xs - 6.0, xs + 108.0, ox_p[1] - 55.0, ox_p[1] + 55.0, zb, zb + 6.0)])}, {"s": GP_.ALU}), "G6")
    lay.notes.append("G-06's OX-6 is a diffusion sensor: facing the HEPA's discharge 41 mm off it reads exhaust diluted "
                     "by room air. It needs a flow cap or hood on its sensor (not identified).")
    # the trace sample: the tap -> SS-400-1-2 -> 1/4 in. PTFE tube -> G-04 (ASCO 8262) -> the AO 3000's inlet
    ax, ay = AO_AT
    ao = GP_.ao3000().placed((ax, ay, zb))
    lay.part("Trace O2 analyzer, Alpha Omega Series 3000 bench-top (G5)", ao, "G5")
    tp = cb.ports["tap"]
    tc = npt_into(GP_.male_connector(0.25, 0.125), "npt", tp)
    lay.part("Trace sample: tap fitting, 1/4 in. tube x 1/8 MNPT (Swagelok SS-400-1-2)", tc, "G7")
    ai = ao.ports["in"]
    v4 = GP_.asco_8262()
    v4 = v4.at_port("out", tuple(np.array(ai.p) + np.array(ai.d) * 55.0), tuple(-np.array(ai.d)), 0.0, (0, 0, 1))
    lay.part("Trace-cell isolation valve G-04, 24 VDC NC (ASCO 8262G022)", v4, "G7")
    m1 = npt_into(GP_.male_connector(0.25, 0.25), "npt", v4.ports["out"])
    m2 = npt_into(GP_.male_connector(0.25, 0.25), "npt", v4.ports["in"])
    lay.part("Trace sample: G-04's fittings, 1/4 in. tube x 1/4 MNPT (Brennan N2404-04-04-SS), out", m1, "G7")
    lay.part("Trace sample: G-04's fittings, 1/4 in. tube x 1/4 MNPT (Brennan N2404-04-04-SS), in", m2, "G7")
    tube("Trace sample: 1/4 in. 316 tube, G-04 to the analyzer's inlet", [tube_end(m1.ports["tube"]), tube_end(ai)],
         0.25, lay, "G7", check_ends=False)
    vb = v4.bodies["body"].BoundingBox()
    lay.part("Trace-cell valve stand (made: 3 mm 6061 angle)", G.GP("brk", {"b": fuse_([
        box(vb.xmin - 4.0, vb.xmax + 4.0, vb.ymin - 4.0, vb.ymax + 4.0, zb, zb + 3.0),
        box(vb.xmin - 4.0, vb.xmax + 4.0, vb.ymin - 4.0, vb.ymin - 1.0, zb, vb.zmin)])}, {"b": GP_.ALU}), "G7")
    a = np.array(tube_end(tc.ports["tube"]))
    b = np.array(tube_end(m2.ports["tube"]))
    zr = -20.0                                   # over the analyzer's top (z -33.8), under exhaust line 2 (z 2)
    xr = b[0] - 66.2                             # the run down to G-04, west of it
    pts = [a, (a[0] - 64.5, a[1], a[2]), (a[0] - 64.5, a[1], zr), (a[0] - 64.5, b[1], zr), (xr, b[1], zr),
           (xr, b[1], b[2]), b]
    hs = G.hose_bent([tuple(p) for p in pts], 6.35, 3.96, 30.0, 19.05, "Trace sample line")   # Altaflo's 3/4 in.
    lay.route("Trace sample line, 1/4 in. PTFE tube, CB75 tap to G-04", hs, "G7", "#e9e4d8")
    return lay, cb, he


def npt_female_on(gp, pname, male_port, up=(0, 0, 1)):
    """Place gp so that its female port pname takes a male thread (male_port: the pipe's end, facing out of the male
    part): the female's face sits L1 + ~3 turns back along the thread."""
    e = GP_.npt_engage(gp.ports[pname].size)
    m = np.array(male_port.d, float)
    return gp.at_port(pname, tuple(np.array(male_port.p) - m * e), tuple(-m), 0.0, up)


# --------------------------------------------------------------------------------------------------
# The gas panel (bench front left): FT-1's RMC-104 on its face; behind it G-01 (8077K237) with G-02 (ASCO 8262 and the
# 7833K76 needle valve) in parallel between two SS-600-3 tees, and G-03 (ASCO 8262, a breather on its inlet) teed in
# after them; the room's OX-6 (G-07) on the face. The same panel in every state with gas; the RMC-104 only on FT-1.
# --------------------------------------------------------------------------------------------------
PANEL_W, PANEL_H = 380.0, 460.0
YM = -219.7                       # the plumbing's plane behind the panel
ZM = 104.0                        # the main line (the RMC-104's outlet)
XT1, XT2, XT3 = -650.0, -470.0, -395.0
X_RMC = -720.0                    # the RMC-104 on the panel's face


def inline(gp, a_in, d, up=(0, 0, 1)):
    """Place a valve with female ports 'in' and 'out' so 'in' faces -d at a_in (its flow along d)."""
    return gp.at_port("in", tuple(a_in), tuple(-np.array(d, float)), 0.0, up)


def mconn(port, tube_s=0.375):
    """A male connector (tube_s tube x the port's NPT) made up in a female port; returns it."""
    return npt_into(GP_.male_connector(tube_s, port.size), "npt", port)


def hose_adapter(npt=0.5, nipple_d=14.29, key="b_male"):
    """Brass adapter, MNPT x a gas-hose male thread (B-size 9/16-18 or inert-gas 5/8-18): 'npt' (made up in a female
    port) at z 0 facing -z, the hose nipple's end 'hose' at z 40 facing +z. Drawn from the classes' usual proportions."""
    od = GP_.NPT[npt][0]
    thr = cyl(od / 2, (0, 0, 0), (0, 0, 1), 16.0)
    hx = G.hex_prism(22.2 if npt >= 0.5 else 17.5, 9.0, (0, 0, 16.0), (0, 0, 1))
    nip = cyl(nipple_d / 2, (0, 0, 25.0), (0, 0, 1), 15.0)
    s = fuse_([thr, hx, nip]).cut(cyl(2.5, (0, 0, -1), (0, 0, 1), 42.0))
    return G.GP(key, {"adapter": s}, {"adapter": GP_.BRASS},
                {"npt": G.Port((0, 0, 0), (0, 0, -1), "npt_m", npt), "hose": G.Port((0, 0, 40.0), (0, 0, 1), "hose_m",
                                                                                  nipple_d)})


def gas_panel(zb, rmc=True):
    lay = Layout()
    x0 = PANEL["x0"]
    yf = PANEL["y"]
    z_rmc0 = zb + 40.0
    holes = [(X_RMC - x0, ZM - zb, 30.0), (X_RMC - x0, z_rmc0 + 25.4 - zb, 30.0)] if rmc else []
    pl = GP_.gas_panel(PANEL_W, PANEL_H, holes=holes).placed((x0, yf, zb))
    lay.part("Gas panel: 1/4 in. 6061 plate on two angles (made)", pl, "G7")
    if rmc:
        rm = GP_.dwyer_rmc104().placed((X_RMC, yf, z_rmc0), xdir=(1, 0, 0), zdir=(0, -1, 0))
        lay.part("Gas panel: argon flowmeter, 40-400 SCFH air, 1/2 NPT back ports (Dwyer RMC-104)", rm, "G1b")
        m0 = mconn(rm.ports["out"])
        lay.part("Gas panel: RMC-104 outlet fitting, 3/8 in. tube x 1/2 MNPT (Swagelok SS-600-1-8)", m0, "G1b")
        ad = npt_into(hose_adapter(0.5, 14.29), "npt", rm.ports["in"])
        lay.part("Gas panel: RMC-104 inlet adapter, 1/2 MNPT x 9/16-18 B-size male (brass, class)", ad, "G1b")
        p_start = tube_end(m0.ports["tube"])
    else:
        # FT-0, FT-1V: the 78595A5 on the cylinder sets the flow; its hose lands on a 5/8-18 inert-gas male x 1/4 MNPT
        # adapter in a 1/4 NPT street elbow... drawn as the adapter in a bracketed 1/4 NPT coupling at the line's start
        cp = G.GP("cp", {"c": G.fuse([G.hex_prism(19.0, 30.0, (-760.0, YM, ZM), (1, 0, 0))]).cut(
            cyl(5.0, (-761.0, YM, ZM), (1, 0, 0), 32.0))}, {"c": GP_.BRASS},
                  {"a": G.Port((-760.0, YM, ZM), (-1, 0, 0), "npt_f", 0.25),
                   "b": G.Port((-730.0, YM, ZM), (1, 0, 0), "npt_f", 0.25)})
        lay.part("Gas panel: inlet coupling, 1/4 FNPT, on the valve bracket (brass, class)", cp, "G3")
        ad = npt_into(hose_adapter(0.25, 15.88, "ig_male"), "npt", cp.ports["a"])
        lay.part("Gas panel: inlet adapter, 1/4 MNPT x 5/8-18 inert-gas male (brass, class)", ad, "G3")
        m0 = mconn(cp.ports["b"])
        lay.part("Gas panel: inlet fitting, 3/8 in. tube x 1/4 MNPT (Brennan N2404-06-04-SS)", m0, "G3")
        p_start = tube_end(m0.ports["tube"])
    inlet_port = ad.ports["hose"]
    t1 = tee_at(0.375, (XT1, YM, ZM), (1, 0, 0), (0, 0, -1))
    t2 = tee_at(0.375, (XT2, YM, ZM), (1, 0, 0), (0, 0, -1))
    t3 = tee_at(0.375, (XT3, YM, ZM), (1, 0, 0), (0, 0, -1))
    for nm, t in (("1", t1), ("2", t2), ("3", t3)):
        lay.part(f"Gas panel: union tee {nm}, 3/8 in. (Swagelok SS-600-3)", t, "G7")
    pts0 = [p_start, (p_start[0], YM, p_start[2]), tube_end(t1.ports["a"])] if rmc else [p_start, tube_end(t1.ports["a"])]
    tube("Gas panel: 3/8 in. 304 tube, flowmeter to tee 1" if rmc else "Gas panel: 3/8 in. 304 tube, inlet to tee 1",
         pts0, 0.375, lay, "G7", check_ends=False)
    # G-01 on the main line, its coil up
    span = 23.37 + 16.51
    g1 = GP_.mcm_8077K237().at_port("in", ((XT1 + XT2) / 2 - span / 2, YM, ZM), (-1, 0, 0), 0.0, (0, 1, 0))
    lay.part("Gas panel: argon main valve G-01, 24 VDC NC, DIN plug (McMaster 8077K237)", g1, "G3b")
    a1, b1_ = mconn(g1.ports["in"]), mconn(g1.ports["out"])
    lay.part("Gas panel: G-01 fittings, 3/8 in. tube x 1/4 MNPT (Brennan N2404-06-04-SS), in", a1, "G3b")
    lay.part("Gas panel: G-01 fittings, 3/8 in. tube x 1/4 MNPT (Brennan N2404-06-04-SS), out", b1_, "G3b")
    tube("Gas panel: 3/8 in. 304 tube, tee 1 to G-01", [tube_end(t1.ports["b"]), tube_end(a1.ports["tube"])], 0.375, lay,
         "G7", check_ends=False)
    tube("Gas panel: 3/8 in. 304 tube, G-01 to tee 2", [tube_end(b1_.ports["tube"]), tube_end(t2.ports["a"])], 0.375, lay,
         "G7", check_ends=False)
    # G-02 bypass: tee 1's branch down -> needle valve (vertical, knob toward the plate) -> ASCO 8262 -> up to tee 2
    z_low = -80.0
    nv = inline(GP_.mcm_7833K76(), (XT1, YM, ZM - 75.0), (0, 0, -1), up=(1, 0, 0))
    lay.part("Gas panel: low-flow needle valve, 1/4 NPT (McMaster 7833K76)", nv, "G7")
    na, nb = mconn(nv.ports["in"]), mconn(nv.ports["out"])
    lay.part("Gas panel: needle valve fittings, 3/8 in. tube x 1/4 MNPT (Brennan N2404-06-04-SS), in", na, "G7")
    lay.part("Gas panel: needle valve fittings, 3/8 in. tube x 1/4 MNPT (Brennan N2404-06-04-SS), out", nb, "G7")
    tube("Gas panel: 3/8 in. 304 tube, tee 1 to the needle valve", [tube_end(t1.ports["branch"]), tube_end(na.ports["tube"])],
         0.375, lay, "G7", check_ends=False)
    g2 = GP_.asco_8262().at_port("in", (((XT1 + XT2) / 2 - 16.0), YM, z_low), (-1, 0, 0), 0.0, (0, 0, 1))
    lay.part("Gas panel: argon low-flow valve G-02, 24 VDC NC (ASCO 8262G022)", g2, "G7")
    c2a, c2b = mconn(g2.ports["in"]), mconn(g2.ports["out"])
    lay.part("Gas panel: G-02 fittings, 3/8 in. tube x 1/4 MNPT (Brennan N2404-06-04-SS), in", c2a, "G7")
    lay.part("Gas panel: G-02 fittings, 3/8 in. tube x 1/4 MNPT (Brennan N2404-06-04-SS), out", c2b, "G7")
    pn = tube_end(nb.ports["tube"])
    tube("Gas panel: 3/8 in. 304 tube, needle valve to G-02", [pn, (XT1, YM, z_low), tube_end(c2a.ports["tube"])], 0.375,
         lay, "G7", check_ends=False)
    pt2 = tube_end(t2.ports["branch"])
    tube("Gas panel: 3/8 in. 304 tube, G-02 to tee 2", [tube_end(c2b.ports["tube"]), (XT2, YM, z_low), pt2], 0.375, lay,
         "G7", check_ends=False)
    tube("Gas panel: 3/8 in. 304 tube, tee 2 to tee 3", [tube_end(t2.ports["b"]), tube_end(t3.ports["a"])], 0.375, lay,
         "G7", check_ends=False)
    # G-03 vent: hangs under tee 3, flow up, the coil toward -y (the plate: toward +y it reached into #357's 6U laser
    # chassis, and toward +x into FT-1V's feed line at x -330; #363's merge); a breather on its inlet, facing down
    g3 = GP_.asco_8262().at_port("out", (XT3, YM, -10.0), (0, 0, 1), 0.0, (0, -1, 0))
    lay.part("Gas panel: vent valve G-03, 24 VDC NC, air in through a breather (ASCO 8262G022)", g3, "G7")
    c3 = mconn(g3.ports["out"])
    lay.part("Gas panel: G-03 fitting, 3/8 in. tube x 1/4 MNPT (Brennan N2404-06-04-SS)", c3, "G7")
    br = npt_into(GP_.breather(), "npt", g3.ports["in"])
    lay.part("Gas panel: G-03's inlet breather, 1/4 NPT sintered bronze (Parker EM25)", br, "G7")
    tube("Gas panel: 3/8 in. 304 tube, tee 3 to G-03", [tube_end(t3.ports["branch"]), tube_end(c3.ports["tube"])], 0.375,
         lay, "G7", check_ends=False)
    # brackets: each valve on a 3 mm angle screwed to the plate's back (a shelf under it and a flange on the plate)
    brk = []
    for g in (g1, g2):
        bb = g.bodies["body"].BoundingBox() if "body" in g.bodies else g.shape().BoundingBox()
        brk.append(box(bb.xmin, bb.xmax, yf + 6.35, YM - 12.0, bb.zmin - 3.0, bb.zmin))
        brk.append(box(bb.xmin, bb.xmax, yf + 6.35, yf + 9.35, bb.zmin - 3.0, bb.zmin + 20.0))
    for g in (nv, g3):                       # vertical valves: a strap from the plate past the bonnet, a tab to the body
        bb = g.bodies["body"].BoundingBox() if "body" in g.bodies else g.shape().BoundingBox()
        fb = g.shape().BoundingBox()
        brk.append(box(fb.xmin - 3.0, fb.xmin, yf + 6.35, bb.ymax, bb.zmin, bb.zmax))
        brk.append(box(fb.xmin - 0.01, bb.xmin, bb.ymin, bb.ymax, bb.zmin, bb.zmin + 6.0))
    if not rmc:
        brk.append(box(-760.0, -730.0, yf + 6.35, YM - 9.5, ZM - 12.5, ZM - 9.5))
    lay.part("Gas panel: valve brackets, 3 mm 6061 angle (made)", G.GP("b", {"b": G.comp(brk)}, {"b": GP_.ALU_D}), "G7")
    # the room O2 monitor (G-07) on the panel's face
    ox = GP_.ox6().placed((-480.0, yf, zb + PANEL_H - 150.0), xdir=(1, 0, 0), zdir=(0, 0, 1))
    lay.part("Room O2 monitor G-07, on the gas panel's face (Macurco OX-6)", ox, "G6")
    outlet = t3.ports["b"]
    return lay, outlet, inlet_port


def feed_outside(outlet, bf):
    """3/8 in. tube from the panel's tee 3 to the left wall's bulkhead: past the front-left post at x -330."""
    lay = Layout()
    p0 = tube_end(outlet)
    p1 = tube_end(bf.ports["out"])
    xr = -330.0
    tube("Argon feed line, 3/8 in. x 0.035 304, gas panel to the box's left wall", [
        p0, (xr, p0[1], p0[2]), (xr, p0[1], p1[2]), (xr, p1[1], p1[2]), p1], 0.375, lay, "G3b", check_ends=False)
    return lay


# --------------------------------------------------------------------------------------------------
# Argon supply on the floor left of the bench: FT-1 two size-300 cylinders on a Harris two-valve header with 24 in.
# pigtails, the NPS-CGA 580 adapter and the 25GX; FT-0 and FT-1V one cylinder with the 78595A5. A welding-type hose
# (1/4 in. ID) to the panel.
# --------------------------------------------------------------------------------------------------
X_CYL = -1020.0
Y_CYL = (-250.0, 4.0)
FLOOR_DROP = 914.4                    # bench top 36 in. above the floor (estimate; the room isn't drawn)
STRUT = 41.3                          # 1-5/8 in. strut channel


def run(p0, d0, l0, waypoints, p1, d1, l1):
    """A route's corner points: out of port p0 along d0 for l0, through waypoints, into port p1 along -d1 from l1."""
    a, b = np.array(p0, float), np.array(p1, float)
    return [tuple(a), tuple(a + np.array(d0) * l0)] + [tuple(w) for w in waypoints] + [tuple(b + np.array(d1) * l1),
                                                                                      tuple(b)]


def supply(zb, two=True, inlet_port=None):
    """The cylinders stand on the floor left of the bench in a strut rack (posts behind them, a chain bar, and on FT-1
    a crossbar that carries the header). Returns (layout, regulator outlet port)."""
    lay = Layout()
    zf = zb - FLOOR_DROP
    cyls = []
    for k, yc in enumerate(Y_CYL if two else Y_CYL[:1]):
        c = GP_.cylinder_300().placed((X_CYL, yc, zf), xdir=(-1, 0, 0))          # valve outlet toward -x
        lay.part(f"Argon supply: size 300 cylinder {k + 1}, UHP argon, CGA 580 valve", c, "G2" if k == 0 else "G2b")
        cyls.append(c)
    xp1 = X_CYL - 140.0
    xp0 = xp1 - STRUT
    ya = min(Y_CYL) - 140.0
    yb = (max(Y_CYL) if two else Y_CYL[0]) + 140.0
    xh = xp1 + 70.0                     # the header's bracket bears on the crossbar's front
    zh = zf + 1445.0 + 330.0
    ztop = zh + 60.0 if two else zf + 1000.0
    rk = [box(xp0, xp1, ya - STRUT, ya, zf, ztop), box(xp0, xp1, yb, yb + STRUT, zf, ztop),
          box(xp0, X_CYL + 120.0, ya - STRUT, ya, zf, zf + STRUT), box(xp0, X_CYL + 120.0, yb, yb + STRUT, zf, zf + STRUT),
          box(xp0, xp1, ya, yb, zf + 910.0, zf + 910.0 + STRUT)]
    if two:
        rk.append(box(xp0, xp1, ya, yb, zh - 20.0, zh + 21.3))
    lay.part("Argon supply: cylinder rack, 1-5/8 in. strut channel, chain at 2/3 height (class)",
             G.GP("r", {"r": G.comp(rk)}, {"r": GP_.DARK}), "G2")
    if two:
        # the header above the cylinders: its pipe along y, valve handwheels toward +x (the room), the pigtails' inlets
        # facing down; each pigtail leaves its cylinder's valve toward the rack, rises behind the crossbar's level and
        # comes back over to the inlet
        hd = GP_.harris_header_2().placed((xh, Y_CYL[0], zh), xdir=(0, 1, 0), zdir=(1, 0, 0))
        lay.part("Argon supply: Harris two-cylinder header, 1/2 in. brass (9103309)", hd, "G2b")
        for k, c in enumerate(cyls):
            co = c.ports["outlet"]
            e1 = face_to(GP_.cga580_end(check=True), "valve", co)
            e2 = face_to(GP_.cga580_end(), "valve", hd.ports[f"v{k + 1}"])
            lay.part(f"Argon supply: pigtail {k + 1} ends, CGA 580, check valve at the cylinder (Harris 9103361)",
                     G.GP("e", {"a": e1.bodies["end"], "b": e2.bodies["end"]}, {"a": GP_.BRASS, "b": GP_.BRASS}), "G2b")
            a, b = np.array(e1.ports["hose"].p), np.array(e2.ports["hose"].p)
            xb = xp0 - 40.0
            zr = b[2] - 90.0
            pts = [a, (xb, a[1], a[2]), (xb, a[1], zr), (b[0], a[1], zr), b]
            hs = G.hose_bent([tuple(q) for q in pts], 12.0, 6.4, 76.0, 76.0, f"pigtail {k + 1}")
            lay.route(f"Argon supply: pigtail {k + 1}, 24 in. stainless-braided PTFE (Harris 9103361)", hs, "G2b",
                      "#9aa3ab")
        ad = face_to(GP_.nps_cga580_adapter(), "nps", hd.ports["outlet"])
        lay.part("Argon supply: header outlet adapter, 1.00-11.5 NPS to CGA 580 (not identified)", ad, "G2b")
        rg = face_to(GP_.harris_25gx(), "inlet", ad.ports["cga"], up=(0, 0, 1))
        lay.part("Argon supply: regulator, 0-145 psig, CGA 580 (Harris 25GX-145-580)", rg, "G1b")
        reg_out = rg.ports["outlet"]
    else:
        c = cyls[0]
        rg = face_to(GP_.mcm_78595A5(), "inlet", c.ports["outlet"], up=(0, -1, 0))
        lay.part("Argon supply: flowmeter regulator, 0-70 SCFH, CGA 580 (McMaster 78595A5)", rg, "G1")
        reg_out = rg.ports["outlet"]
    if inlet_port is not None:
        a, b = np.array(reg_out.p), np.array(inlet_port.p)
        if two:     # down from the 25GX, over the cylinders at z 380, down beside the bench, behind the panel to the RMC
            wp = [(a[0], -190.0, 380.0), (-840.0, -190.0, 380.0), (-840.0, -190.0, b[2])]
            pts = run(a, reg_out.d, a[2] - 380.0, wp, b, inlet_port.d, -190.0 - b[1])
        else:       # back from the 78595A5, up over it, across to the bench's front-left corner, down, in behind the panel
            wp = [(a[0] - 64.0, a[1], 450.0), (-880.0, -330.0, 450.0), (-880.0, -330.0, b[2]), (-880.0, b[1], b[2])]
            pts = [tuple(a), (a[0] - 64.0, a[1], a[2])] + wp + [tuple(b)]
        hs = G.hose_bent(pts, 13.0, 6.35, 55.0, 50.0, "supply hose")
        lay.route("Argon supply: hose to the gas panel, 1/4 in. ID inert-gas hose (class)", hs, "G1b", HOSE_C)
    return lay, reg_out


# --------------------------------------------------------------------------------------------------
# FT-1V: the 12 in. cube. Argon in and exhaust out through KF25 tube feedthroughs on the right plate, set at the lines'
# own axes: the feed at (y -72, zbed + 4), clear of the door; the exhaust at (y 41.5, zbed + 6), between the hopper's
# sweep (y <= 23) and the X-LSM100B carriage plate's (y 60-68), so MK-11b takes its outlet on its +x end here (a tube
# off its back can't turn in the 20 mm before the carriage plate). The pump train on the left plate's first port, the
# PVG-500 on the second, the two 9C-K25 on the back.
# --------------------------------------------------------------------------------------------------
def cube_right_ports(zbed):
    """(y, z) of the right plate's two KF25 ports: argon in, exhaust out."""
    return (-72.0, zbed + 4.0), (41.5, zbed + 6.0)


def cube_left_ports(yc, cz):
    """(y, z) of the left plate's two KF25 ports: the pump (y 40) and the gauge (y -40), both at z 0. At ft_model's
    (y 70 and 140, z 43) the valve and the gauge hit the gantry's left diagonal brace (y 93-129 at z 43) and the
    back-left upright; MON2's light comes in at y 0 above z 67."""
    return (yc - 5.0, cz - 103.0), (yc - 85.0, cz - 103.0)


def union_straight(s):
    d = {0.25: dict(A=40.9, E=4.8, af=12.7), 0.375: dict(A=45.0, E=7.1, af=15.9)}[s]
    g = GP_.reducing_union(s, s, A=d["A"], E=d["E"], body_af=d["af"])
    return g


def on_tube_end(gp, pname, tp):
    """Place gp's tube port pname on a tube end (a Port of kind tube_end: p at the end, d out of the tube)."""
    D = GP_.TUBE[tp.size]["D"]
    p = np.array(tp.p) - np.array(tp.d) * D
    return gp.at_port(pname, tuple(p), tuple(-np.array(tp.d)))


def kf_joint(lay, label, port, wing=(0, 0, 1), pid="E3"):
    ring, clamp = GP_.kf25_joint(port.p, port.d, wing)
    lay.part(f"{label}: KF25 centering ring", ring, pid)
    lay.part(f"{label}: KF25 wing-nut clamp", clamp, pid)


def plug_in(port, s=0.75):
    """A tube-fitting plug (Swagelok SS-1210-P class) in a port: its stem to the tube stop, its head outside the nut."""
    t = GP_.TUBE[s]
    p, d = np.array(port.p), np.array(port.d)
    stem = cyl(t["od"] / 2, tuple(p - d * t["D"]), tuple(d), t["D"])
    head = G.hex_prism(t["nut_af"], 10.0, tuple(p), tuple(d))
    return G.GP("plug", {"plug": fuse_([stem, head])}, {"plug": GP_.SS}, {}, [])


IV_KF25_NPT = dict(pn="P101972", L=40.65, hex_af=23.70, hex0=8.06, hex1=17.94, bore=9.78, neck=21.46)   # its STEP


def iv_kf25_npt_half():
    """Ideal Vacuum P101972, KF25 to 1/2 in. NPT male (A: its STEP's section; the thread drawn as its cone): the KF face
    at z 0 facing -z, the 1/2 NPT male's end at z 40.65 facing +z."""
    k = IV_KF25_NPT
    fl = GP_.iv_kf25_flange(hub_r=k["neck"] / 2, rim=2.6, taper_deg=15.0, fo=39.88).rotate(V(0, 0, 0), V(1, 0, 0), 180)
    neck = cyl(k["neck"] / 2, (0, 0, 4.0), (0, 0, 1), k["hex0"] - 3.0)
    hx = G.hex_prism(k["hex_af"], k["hex1"] - k["hex0"], (0, 0, k["hex0"]), (0, 0, 1), rot=30.0)    # clocked as drawn
    neck2 = cyl(21.97 / 2, (0, 0, k["hex1"] - 0.5), (0, 0, 1), 22.51 - k["hex1"] + 1.0)
    thr = G.cone(20.52 / 2, 19.39 / 2, (0, 0, 22.51), (0, 0, 1), k["L"] - 22.51)     # at the pitch Ø (major 21.97-20.84)
    s_ = fuse_([fl, neck, hx, neck2, thr])
    rec = cyl(26.16 / 2, (0, 0, -1.0), (0, 0, 1), 1.0 + 2.62)
    return s_.cut(rec).cut(cyl(k["bore"] / 2, (0, 0, -2.0), (0, 0, 1), k["L"] + 4.0))


def kf25_flare_adapter():
    """The pump's intake to KF25, three bought parts made up on the bench (B): Parker 664FHD-6-4 (3/8 SAE 45 deg female
    flare x 1/4 MNPT: 13/16 hex, 1.28 in. long), Parker 208P-8-4 (1/2 x 1/4 FNPT reducer coupling: 1-1/16 hex, 1.28
    in.) and Ideal Vacuum P101972 (KF25 x 1/2 MNPT, 40.65). Frame: the female flare's seat at z 0 ('flare', facing -z)
    on the pump's male flare, its 5/8-18 thread 11.2 down over it; the KF25 face at z 70.65 facing +z ('kf')."""
    t_fl, t14, e14, e12 = 11.2, 13.0, GP_.npt_engage(0.25), GP_.npt_engage(0.5)
    L664, L208 = 32.51, 32.51
    z_hex1 = L664 - t_fl - t14                                    # 664FHD: hex from -11.2 to 8.3, 1/4 MNPT to 21.3
    f664 = fuse_([G.hex_prism(20.64, z_hex1 + t_fl, (0, 0, -t_fl), (0, 0, 1)),
                  G.cone(GP_.NPT[0.25][0] / 2, GP_.NPT[0.25][0] / 2 - t14 / 32.0, (0, 0, z_hex1), (0, 0, 1), t14)])
    f664 = f664.cut(cyl(8.13, (0, 0, -t_fl - 1.0), (0, 0, 1), t_fl + 1.0)).cut(cyl(8.76 / 2, (0, 0, -1.0), (0, 0, 1), 40.0))
    z208 = L664 - t_fl - e14                                      # 208P: its 1/4 end's face
    f208 = G.hex_prism(26.99, L208, (0, 0, z208), (0, 0, 1)).cut(cyl(11.2 / 2, (0, 0, z208 - 1), (0, 0, 1), L208 + 2))
    f208 = f208.cut(cyl(GP_.NPT[0.25][0] / 2, (0, 0, z208 - 1.0), (0, 0, 1), e14 + 2.0)).cut(
        cyl(GP_.NPT[0.5][0] / 2, (0, 0, z208 + L208 - e12 - 1.0), (0, 0, 1), e12 + 2.0))       # the female threads
    z972 = z208 + L208 - e12                                      # P101972's NPT end
    iv = iv_kf25_npt_half().rotate(V(0, 0, 0), V(1, 0, 0), 180).translate(V(0, 0, z972 + IV_KF25_NPT["L"]))
    zk = z972 + IV_KF25_NPT["L"]
    return G.GP("kf25_flare", {"flare": f664, "coupling": f208, "kf": iv},
                {"flare": GP_.BRASS, "coupling": GP_.BRASS, "kf": GP_.SS},
                {"flare": G.Port((0, 0, 0), (0, 0, -1), "flare_f", 0.375), "kf": G.Port((0, 0, zk), (0, 0, 1), "kf", 25)},
                [G.Hex("664FHD hex (turned onto the pump's flare, the chain made up)", (0, 0, (z_hex1 - t_fl) / 2),
                       (0, 0, 1), 20.64, z_hex1 + t_fl),
                 G.Hex("208P hex (made up on the bench)", (0, 0, z208 + L208 / 2), (0, 0, 1), 26.99, L208),
                 G.Hex("P101972 hex (made up on the bench)", (0, 0, zk - (IV_KF25_NPT["hex0"] + IV_KF25_NPT["hex1"]) / 2),
                       (0, 0, 1), IV_KF25_NPT["hex_af"], IV_KF25_NPT["hex1"] - IV_KF25_NPT["hex0"])])


def cube_inside(zbed, xs_r):
    """Inside the cube: the feed tube from MK-11a's socket to a union on feedthrough A's inner end; the exhaust from
    MK-11b's +x end boss to a union on feedthrough B's. xs_r: the right plate's KF25 flange faces (x)."""
    lay = Layout()
    (yA, zA), (yB, zB) = cube_right_ports(zbed)
    fa = GP_.kf25_blank_feedthrough(0.25, stub_out=25.0, stub_in=xs_r - 75.7)    # inner end at x 75.7: the union's
    # nuts sit clear of the frame's lip, where a wrench can swing (gv_checks.py)
    fa = fa.at_port("kf", (xs_r, yA, zA), (-1, 0, 0))
    lay.part("FT-1V argon feedthrough, KF25 blank with a 1/4 in. tube welded through (class)", fa, "E5")
    ua = on_tube_end(union_straight(0.25), "big", fa.ports["vac"])
    lay.part("FT-1V argon feed union inside the cube, 1/4 in. (Swagelok SS-400-6)", ua, "G3")
    zf = zbed + 4.0
    tube("Argon feed tube to the nozzle, 1/4 in. x 0.035 304 (MK-11a's socket), FT-1V", [
        (0.0, -46.0, zf), (0.0, yA, zf), tube_end(ua.ports["small"])], 0.25, lay, "G3", check_ends=False)
    fb = GP_.kf25_blank_feedthrough(0.375, stub_out=32.6, stub_in=xs_r - 87.2)    # air end where it was (#363)
    fb = fb.at_port("kf", (xs_r, yB, zB), (-1, 0, 0))
    lay.part("FT-1V exhaust feedthrough, KF25 blank with a 3/8 in. tube welded through (class)", fb, "E5")
    ub = on_tube_end(union_straight(0.375), "big", fb.ports["vac"])
    lay.part("FT-1V exhaust union inside the cube, 3/8 in. (Swagelok SS-600-6)", ub, "G3")
    boss = box(30.0, 36.0, yB - 7.0, yB + 7.0, zbed, zbed + 12.0).cut(cyl(3.6, (29.0, yB, zB), (1, 0, 0), 8.0))
    lay.part("Exhaust collector's +x outlet boss, FT-1V (MK-11b for the cube: its outlet on the end)",
             G.GP("bo", {"b": boss}, {"b": GP_.SS}), "MK-11")
    tube("Exhaust hose to the HEPA: 3/8 in. x 0.035 304 from MK-11b's end boss to the union, FT-1V", [
        (36.0, yB, zB), tube_end(ub.ports["small"])], 0.375, lay, "G3", check_ends=False)
    return lay, fa, fb


VALVE_UP, VALVE_LEVER = (-1, 0, 0), "+x"     # FT-1V's 4123K45, standing on the elbow: its stem toward -x (over the
                                             # laser), its lever up along the outlet (#363)
PUMP_RUN_Z = 380.0                           # FT-1V bellows: its run over the laser to the pump (#363)


def cube_outside(zb, zbed, fa, fb, xs_l, ys_b, kf_left, kf_back, panel_outlet):
    """Outside the cube: the feed from the panel (3/8 in., under the door's swing) to feedthrough A; the exhaust from
    feedthrough B to the 3/4 in. tee (line 2's port plugged), the CB75 and the HEPA; the pump train, gauge and the
    electrical feedthroughs."""
    lay = Layout()
    for lab, port in (("FT-1V argon feedthrough", fa.ports["kf"]), ("FT-1V exhaust feedthrough", fb.ports["kf"])):
        kf_joint(lay, lab, G.Port(port.p, tuple(-np.array(port.d)), "kf", 25), wing=(0, 0, 1))
    # feed: SS-600-6-4 on the air end, the 3/8 in. line from the panel
    ra = on_tube_end(GP_.reducing_union(0.375, 0.25, A=43.2, E=4.8, body_af=15.9), "small", fa.ports["air"])
    lay.part("FT-1V argon feed: reducing union on the feedthrough, 3/8 x 1/4 in. (Swagelok SS-600-6-4)", ra, "G3b")
    p0 = tube_end(panel_outlet)
    pe = tube_end(ra.ports["big"])
    xr, yr, zr = 290.0, -219.7, -60.0
    tube("Argon feed line, 3/8 in. x 0.035 304, gas panel to the cube, under the door's swing (FT-1V)", [
        p0, (-330.0, p0[1], p0[2]), (-330.0, yr, zr), (xr, yr, zr), (xr, pe[1], zr), (xr, pe[1], pe[2]), pe],
        0.375, lay, "G3b", check_ends=False)
    # exhaust: SS-810-6-6 on the air end, 1/2 in. to the tee at x 290, z = the port's
    rb = on_tube_end(GP_.reducing_union(0.5, 0.375), "small", fb.ports["air"])
    lay.part("FT-1V exhaust: reducing union on the feedthrough, 3/8 x 1/2 in. (Swagelok SS-810-6-6)", rb, "G3b")
    ex, cb, he = box_exhaust_outside(zb, None, None, tee=dict(x=xr, y=TEE["y"], z=fb.ports["air"].p[2]),
                                     line1_from=rb.ports["big"])
    lay.add(ex)
    # the pump train on the left plate's first port: KF25 joint, 4123K45, joint, 3497N23 bellows, the flare adapter, pump
    (y1_, z1_), (y2_, z2_) = kf_left
    p1 = G.Port((xs_l, y1_, z1_), (-1, 0, 0), "kf", 25)
    kf_joint(lay, "FT-1V pump nipple on the left plate", p1)
    # #363: a 3 in. nipple takes the line out past the gantry's left frame (x -310 to -265), a KF25 elbow turns it up
    # before the laser's chassis (its right end x -372.4, its top z -6.6; #357's 6U chassis), and the valve stands on
    # the elbow, so neither the valve nor the bellows crosses the laser (the 4 in. nipple's line ran through its top)
    nip = face_to(GP_.kf25_nipple(76.2), "a", p1, up=(0, 0, 1))
    lay.part("FT-1V pump line: KF25 full nipple, 3 in. (class)", nip, "E3")
    # #363 child 4: the clamp's wing nut toward the front; up, it sat under the valve's clamp and no hand reached it
    kf_joint(lay, "FT-1V pump elbow on the nipple", nip.ports["b"], wing=(0, -1, 0))
    el = face_to(GP_.kf25_elbow(), "a", nip.ports["b"], up=(0, 0, 1))
    lay.part("FT-1V pump line: KF25 90 deg elbow, turning up (class)", el, "E3")
    kf_joint(lay, "FT-1V pump valve on the elbow", el.ports["b"], wing=(0, 1, 0))
    va = face_to(GP_.mcm_4123K45(VALVE_LEVER), "a", el.ports["b"], up=VALVE_UP)
    lay.part("FT-1V pump isolation valve, KF25, lever (McMaster 4123K45)", va, "E3")
    kf_joint(lay, "FT-1V pump valve to the bellows", va.ports["b"], wing=(0, 1, 0))
    zf = zb - FLOOR_DROP
    pu = GP_.mcm_4396K21()
    ip = pu.ports["intake"].p
    x_in = -1155.0
    pu = pu.placed((x_in - ip[0], y1_ - ip[1], zf))
    lay.part("FT-1V rotary-vane pump on the floor, 1/2 hp, 3/8 in. flare intake (McMaster 4396K21)", pu, "E3")
    ad = face_to(kf25_flare_adapter(), "flare", pu.ports["intake"], up=(1, 0, 0))
    lay.part("FT-1V pump intake adapter, 3/8 in. flare to KF25 (class)", ad, "E3")
    kf_joint(lay, "FT-1V bellows on the pump", ad.ports["kf"], wing=(0, 1, 0))    # #363 child 4: the adapter is
    # 17 mm shorter, so a wing toward the handle (-y) put the hand on it; +y, +x and -x are free (gv_checks.py)
    fa_ = face_to(GP_.kf25_stub(12.7), "kf", va.ports["b"])
    fb_ = face_to(GP_.kf25_stub(12.7), "kf", ad.ports["kf"])
    lay.part("FT-1V bellows hose ends, KF25 (McMaster 3497N23)", G.GP("bf", {"a": fa_.bodies["stub"],
                                                                         "b": fb_.bodies["stub"]},
                                                                   {"a": GP_.SS, "b": GP_.SS}), "E3")
    a, b = np.array(fa_.ports["tube"].p), np.array(fb_.ports["tube"].p)
    hs = G.hose_bent([tuple(a), (a[0], a[1], PUMP_RUN_Z), (x_in, a[1], PUMP_RUN_Z), tuple(b)], 36.5, 25.4, 190.5,
                     190.5, "bellows")                       # #363: up from the valve, over the laser, down to the pump
    lay.route("FT-1V bellows hose, KF25, 1 in. ID, 304 (McMaster 3497N23), length set by the route", hs, "E3", GP_.SS)
    lay.notes.append(f"FT-1V's bellows runs {hs.length / 25.4:.0f} in. from the valve up, over the laser and the "
                     "bench's left edge, down to the pump on the floor; 3497N23 is 24 in. (McMaster's page), so the drawn run needs a longer "
                     "one, or the pump nearer the cube.")
    # the gauge on the second port: KF25-KF16 reducer, KF16 joint, PVG-500
    p2 = G.Port((xs_l, y2_, z2_), (-1, 0, 0), "kf", 25)
    kf_joint(lay, "FT-1V gauge reducer on the left plate", p2)
    rd = face_to(GP_.kf25_kf16_reducer(), "kf25", p2, up=(0, 0, 1))
    lay.part("FT-1V gauge reducer, KF25 to KF16 (Ideal Vacuum P101227)", rd, "E3")
    j16 = GP_.kf16_joint(rd.ports["kf16"].p, rd.ports["kf16"].d)
    lay.part("FT-1V gauge KF16 joint, ring and clamp", j16, "E3")
    gg = face_to(GP_.pvg500(), "kf16", rd.ports["kf16"], up=(0, 0, 1))
    lay.part("FT-1V Pirani gauge, KF16, RJ45 (Ideal Vacuum PVG-500)", gg, "E3")
    # the two electrical feedthroughs on the back
    for k, (xb_, zb_) in enumerate(kf_back):
        pb = G.Port((xb_, ys_b, zb_), (0, 1, 0), "kf", 25)
        kf_joint(lay, f"FT-1V electrical feedthrough {k + 1}", pb, wing=(-1.0 if k == 0 else 1.0, 0, 0))  # up: the fan
        ag = face_to(GP_.accuglass_9ck25(), "kf", pb, up=(0, 0, 1))
        lay.part(f"FT-1V electrical feedthrough {k + 1}, 9-pin on KF25 (Accu-Glass 9C-K25)", ag, "E5")
    return lay


# --------------------------------------------------------------------------------------------------
# Everything outside the enclosure for a state (ft_model.build calls this once)
# --------------------------------------------------------------------------------------------------
def outside(state, zb, zbed, box_=None, cube_=None):
    """FT-0 and FT-1 (box_ = the box's inner faces x0, x1, y1 and wall t): the bulkheads, the feed line, the exhaust
    train; FT-1V (cube_: xs_r, xs_l, ys_b, kf_left, kf_back): the cube's feedthroughs, lines and vacuum train. Every
    state with gas: the panel (the RMC-104 on FT-1 only) and the argon supply (FT-1 the two-cylinder header)."""
    lay = Layout()
    two = state == "FT-1"
    pn, outlet, inlet = gas_panel(zb, rmc=two)
    lay.add(pn)
    sp, _ = supply(zb, two=two, inlet_port=inlet)
    lay.add(sp)
    if box_ is not None:
        bl, bf, b1, b2 = box_bulkheads(*box_)
        lay.add(bl)
        lay.add(feed_outside(outlet, bf))
        ex, _, _ = box_exhaust_outside(zb, b1, b2)
        lay.add(ex)
    else:
        _, fa, fb = cube_inside(zbed, cube_["xs_r"])
        lay.add(cube_outside(zb, zbed, fa, fb, cube_["xs_l"], cube_["ys_b"], cube_["kf_left"], cube_["kf_back"],
                             outlet))
    return lay


# --------------------------------------------------------------------------------------------------
# Sources of the parts drawn in this file (gv_parts.py has the rest); FIDELITY.md is written from these
# --------------------------------------------------------------------------------------------------
GP_.src("swagelok_more", vendor="Swagelok", pn="SS-600-3, SS-400-3 tees; SS-600-1-8, SS-400-1-2 male connectors; "
        "SS-400-6, SS-600-6 unions; SS-600-6-4 reducing union; SS-1210-P plug", grade="B", read="2026-12-10",
        url="https://www.swagelok.com/downloads/webcatalogs/en/MS-01-140.pdf", price="not read",
        dims="MS-01-140 pp. 17, 29, 40: tee Ax 30.5 / 26.9, flats 15.9 / 12.7; SS-600-1-8 A 46.2, SS-400-1-2 A 32.8; union "
             "A 40.9 / 45.0. Estimated: SS-600-6-4's A (43.2), the unions' body hexes (one size under the nut), the plug "
             "(a stem and a nut-size head)", license="catalog tables (facts); no vendor CAD used")
GP_.src("tubing", vendor="any (304 and 316 seamless, ASTM A269)", pn="1/4, 3/8, 1/2 x 0.035 in.; 3/4 x 0.065 in.",
        grade="B", read="2026-12-10", url="https://www.swagelok.com/downloads/webcatalogs/EN/MS-13-43.PDF",
        price="parts.csv G3b", dims="bent at the centerline radius of the bender that makes each size (Swagelok "
        "MS-HTB-4T 14.2, MS-HTB-6T 23.9, MS-HTB-8 38.1 mm; 3/4 in. on a bench bender at 55.9) with the straight a tube "
        "fitting needs between the tube's end and a bend (MS-13-43: 20.6, 23.8, 30.2, 31.8 mm)", license="facts")
GP_.src("ptfe_sample_line", vendor="Pexco (Altaflo 100 PTFE)", pn="100-0250-047, 1/4 in. OD x 0.047 in. wall PTFE tube "
        "(trace sample)", grade="B", read="2026-12-11",
        url="https://www.pexco.com/wp-content/uploads/2025/09/Altaflo-Fluoropolymer-Tubing_productcatalog_Nov2025.pdf",
        price="parts.csv G5", dims="Pexco's table: OD 0.250 +-0.005 in. (6.35), wall 0.047 +-0.005 (1.19), ID 0.156 "
        "(3.96), bend radius 3/4 in. (19.05), 360 psi; laid at 30 mm. Parker Parflex 101-0250047 (Catalog 4660 p. B-60) "
        "is the same size with a 0.625 in. (15.9) minimum", license="facts")
GP_.src("hose_adapters", vendor="(class: Western Enterprises, Harris)", pn="1/2 MNPT x 9/16-18 B-size male; 1/4 MNPT x "
        "5/8-18 inert-gas male; 1/4 FNPT coupling", grade="D", read="2026-12-10", url="", price="not read",
        dims="CGA B-size and inert-gas threads (9/16-18, 5/8-18 RH) from CGA V-1 practice; body proportions estimated",
        license="")
GP_.src("supply_hose", vendor="(class)", pn="1/4 in. ID inert-gas hose, B-size or 5/8-18 ends", grade="D",
        read="2026-12-10", url="", price="not read", dims="13 OD, laid at a 55 mm bend radius (50 minimum, est.)",
        license="")
GP_.src("cylinder_rack", vendor="(class: two-cylinder strut stand)", pn="1-5/8 in. strut, chain, header crossbar",
        grade="D", read="2026-12-10", url="", price="not read", dims="the room isn't drawn: the floor is taken 36 in. "
        "under the bench top; the rack's posts behind the cylinders carry the chain and the header", license="")
GP_.src("kf25_flare_adapter", vendor="Parker; Ideal Vacuum", pn="664FHD-6-4 (3/8 SAE 45 deg female flare x 1/4 MNPT) + "
        "208P-8-4 (1/2 x 1/4 FNPT reducer coupling) + P101972 (KF25 x 1/2 MNPT)", grade="B", read="2026-12-11",
        url="https://www.idealvac.com/files/cad/P101972.step ; https://www.wilson-company.com/images/document/FSC/"
            "3501E-H.pdf ; https://www.wilson-company.com/images/document/FSC/3501E-J.pdf", price="not read",
        dims="Parker Catalog 3501E p. H10 (664FHD-6-4: 5/8-18 female flare, 13/16 hex, L 1.28 in., flow .345; use a "
        "2GF flare gasket) and p. J6 (208P-8-4: 1-1/16 hex, L 1.28, flow .441); P101972 from its STEP (IoU in "
        "gv_verify.py; 40.65 long, 15/16 hex, KF25 Ø39.9 with the recess Ø26.16 x 2.62). Made up with B1.20.1's "
        "engagements (1/4: 10.2, 1/2: 13.6), the female flare's seat 70.65 below the KF face (it was 88). The 664FHD's "
        "hex length and the flare's 11.2 thread depth are SAE J513 practice, not Parker's table (+-3)",
        license="facts; the STEP is fetched, not committed")
GP_.src("made_brackets", vendor="made", pn="gas-panel valve brackets, OX-6 stand, trace-cell valve stand, MK-11b's end "
        "boss (FT-1V)", grade="made", read="2026-12-10", url="", price="shop stock", dims="drawn here", license="ours")
