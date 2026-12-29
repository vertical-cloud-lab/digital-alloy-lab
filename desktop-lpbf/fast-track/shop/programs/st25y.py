#!/usr/bin/env python3
"""ST-25Y programs for FT-1's turned pieces (issue 486): Haas lathe G-code, one program per chucking.

The shop plan (../README.md, "Turned pieces: the ST-25Y") moves 21 pieces to BYU's Haas ST-25Y mill-turn. This
script writes the programs for the ones the every-step video's chapter 2 shows as missing: the window ring and
retaining flange (MK-02a, MK-02b), the tube ends (MK-10a, MK-10b), the piston rods (MK-06a-d), the heater plate
with its M2 holes (MK-04), the rod gland (MK-07) and the port blocks (MK-19b, MK-21a). Dimensions come from
../../fab/parts.py and ../../cad/ft_model.py (imported, not copied); hole positions from /tmp/ft-fab/pieces.json,
which parts.py writes.

Conventions (each program's header repeats the ones it uses):
  - X is a diameter, Z0 is the finished front face of the chucking, X0 the spindle centerline (G54).
  - Turning feeds are per rev (G99), live-tool feeds per minute (G98). Constant surface speed (G96) is clamped by
    G50. Live tools run P<rpm> M133 and stop with M135; the C axis is clamped (M14) for every live cut and
    unclamped (M15) before it moves.
  - C angles: C+ is taken to turn the part counterclockwise seen from the turret (the right-hand rule about +Z).
    Every clocked feature of a piece is cut in one chucking, so a control that turns the other way mirrors the
    pattern, which none of these pieces cares about; the prove-out's graphics check settles it.
  - Y-axis milling uses G17 (axial tools) or G19 (radial tools) with straight moves only (no arcs), X still a
    diameter, and keeps |Y| <= 45 (the ST-25Y has +-51) by indexing C.
  - Canned cycles start from their R plane (the tool is positioned there first), so the return plane is the same
    whichever way the control reads it.
  - Haas 2025 lathe NGC operator's manual for every code used; where it was not confirmed (G76 inside, G195),
    the program says so in a comment.

Writes st25y/O2<mk><letter><op>_<piece>_OP<k>.nc, out/st25y.json (programs, tools, frames, for lathe_sim.py).
Every program is simulated by lathe_sim.py (the 2D turning, then 3D voxels for the live tools, against the piece's
STL); none has been run on the machine.
"""
from __future__ import annotations

import json
import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
FT = HERE.parents[1]
sys.path.insert(0, str(FT / "fab"))
sys.path.insert(0, str(FT / "cad"))
import parts as F  # noqa: E402  (constants and helpers only; parts.main() is not run)

P = F.P
M = F.M
SCR = pathlib.Path("/tmp/ft-fab")
OUT = HERE / "st25y"
OUTJ = HERE / "out"
SPEC = {p["pid"]: p for p in json.load(open(SCR / "pieces.json"))["pieces"]}
IN = 25.4
LIVE_MAX = 4000          # BMT65 live tools (Haas ST-25Y spec)
Y_MAX = 45.0             # kept inside the ST-25Y's +-51 mm Y travel
SPINDLE_MAX = 4000       # main spindle, ST-25Y (Haas spec); clamped lower per program with G50

# --- the turret's tools --------------------------------------------------------------------------------------------
# kind: od (turning, imaginary tip = programmed point, tip 3), bore (tip 2), groove_od / groove_id (reference = the
# insert's -Z corner), face_groove (axial grooving, reference = the insert's outer corner), thread_id, drill (on the
# axis, stationary), live_axial / live_radial (end mill "em", drill "dr", tap "tap", countersink "csk").
TOOLS = {
    "OD": dict(kind="od", rn=0.4, name="OD turn and face, DCGT 11T304 (55 deg, R0.4, polished for aluminum), 93 deg "
                                       "holder"),
    "ODS": dict(kind="od", rn=0.2, name="OD turn and face, DCMT 070202 (55 deg, R0.2), for 304 stainless tube"),
    "GR3": dict(kind="groove_od", w=3.0, name="OD groove and part-off blade, 3.0 mm insert"),
    "GR2S": dict(kind="groove_od", w=2.0, name="part-off blade, 2.0 mm insert, for 304 tube"),
    "SPOT": dict(kind="drill", d=10.0, pt=90.0, name="spot drill 10 mm, 90 deg (stationary, on the axis)"),
    "BORE8": dict(kind="bore", rn=0.2, bar=8.0, min_bore=10.0, name="boring bar 8 mm, min bore 10, CCGT 0602 R0.2"),
    "BORE16": dict(kind="bore", rn=0.4, bar=16.0, min_bore=20.0, name="boring bar 16 mm, min bore 20, CCGT 09T3 R0.4"),
    "BORE25": dict(kind="bore", rn=0.4, bar=25.0, min_bore=32.0, name="boring bar 25 mm, min bore 32, CCGT 09T3 R0.4"),
    "IDG3": dict(kind="groove_id", w=3.0, min_bore=12.0, name="internal grooving bar, 3.0 mm insert, min bore 12"),
    "FG2": dict(kind="face_groove", w=2.0, name="face grooving holder, 2.0 mm insert, curved for Ø44-60"),
    "THID": dict(kind="thread_id", name="internal threading bar, 60 deg partial-profile insert (40 TPI and finer), "
                                       "min bore 20"),
}


def drill_tool(d, live=None, pt=118.0):
    key = ("L%s" % live if live else "") + "DR%.2f" % d
    TOOLS.setdefault(key, dict(kind="live_" + live if live else "drill", sub="dr", d=d, pt=pt,
                               name="%.2f drill, %s" % (d, "live " + live if live else "stationary, on the axis")))
    return key


def tipl(d, pt=118.0):
    """a drill point's length (the model draws 118 deg points on blind holes)"""
    return d / 2 / math.tan(math.radians(pt / 2))


def live_tool(sub, d, live, name, **kw):
    key = "L%s%s%.2f" % (live, sub.upper(), d)
    TOOLS.setdefault(key, dict(kind="live_" + live, sub=sub, d=d, name=name + ", live " + live, **kw))
    return key


def fnum(v, nd=3):
    s = ("%." + str(nd) + "f") % v
    s = s.rstrip("0")
    if s.endswith("."):
        pass
    if s in ("-0.", "-0"):
        s = "0."
    return s if "." in s else s + "."


def cmt(s):
    s = s.upper().replace("(", "[").replace(")", "]")
    out, line = [], ""
    for wd in s.split():
        if len(line) + len(wd) + 1 > 70:
            out.append("(%s)" % line)
            line = wd
        else:
            line = (line + " " + wd).strip()
    if line:
        out.append("(%s)" % line)
    return out


class Prog:
    """one chucking: G-code lines, the turret it uses, and the frame lathe_sim needs"""

    def __init__(self, onum, pid, op, nops, title, s, zf, hold, stock, z0_note, notes=()):
        self.onum, self.pid, self.op, self.nops, self.title = onum, pid, op, nops, title
        self.s, self.zf = s, zf
        self.hold, self.stock, self.z0_note, self.notes = hold, stock, z0_note, list(notes)
        self.body = []
        self.turret = {}         # station -> tool key, in order of first use
        self.blk = 10
        self.sec = 0
        self.cur = None
        self.live = False
        self.cool = False
        self.cclamp = False
        self.c = None

    # --- plumbing ---
    def w(self, *lines):
        self.body.extend(lines)

    def station(self, key):
        for k, v in self.turret.items():
            if v == key:
                return k
        k = len(self.turret) + 1
        assert k <= 12, "the ST-25Y's turret has 12 stations"
        self.turret[k] = key
        return k

    def tool(self, key, why, coolant=True):
        if self.cur is not None:
            self.end_tool()
        t = self.station(key)
        self.sec += 1
        self.cur = key
        self.w("", "N%d" % self.sec, *cmt("T%02d %s: %s" % (t, TOOLS[key]["name"], why)))
        self.w("T%02d%02d" % (t, t))
        self.cool_on = coolant
        return t

    def end_tool(self):
        if self.live:
            self.w("M135")
            self.live = False
        if self.cclamp:
            self.w("M15")
            self.cclamp = False
        if getattr(self, "caxis", False):
            self.w("M155")
            self.caxis = False
        if self.cool:
            self.w("M09")
            self.cool = False
        self.w("G53 X0. Y0.", "G53 Z0.", "M01")
        self.cur = None

    def coolant(self):
        if not self.cool and getattr(self, "cool_on", True):
            self.w("M08")
            self.cool = True

    def turn_start(self, vc, smax, x, z):
        """G96 CSS turning start: rapid to (x, z) from the tool-change position (X first, then Z)"""
        self.w("G50 S%d" % smax, "G99 G96 S%d M03" % vc, "G00 G54 X%s" % fnum(x), "Z%s" % fnum(z))
        self.coolant()

    def rpm_start(self, rpm, x, z):
        self.w("G99 G97 S%d M03" % rpm, "G00 G54 X%s" % fnum(x), "Z%s" % fnum(z))
        self.coolant()

    def live_start(self, rpm):
        rpm = min(int(rpm), LIVE_MAX)
        self.w("M05", "G98", "M154", "P%d M133" % rpm)
        self.live = True
        self.caxis = True
        self.coolant()
        return rpm

    def c_to(self, c):
        c = c % 360.0
        if self.cclamp:
            self.w("M15")
            self.cclamp = False
        self.w("G00 C%s" % fnum(c))
        self.w("M14")
        self.cclamp = True
        self.c = c

    # --- turning ---
    def face(self, z_from, z_to, x_out, x_in, doc=1.5, f=0.2, f_fin=0.1, fin=0.25):
        """facing passes toward the axis from z_from (the stock face) down to z_to"""
        levels = []
        z = z_from
        while z - z_to > fin + 1e-6:
            z = max(z - doc, z_to + fin)
            levels.append((z, f))
        levels.append((z_to, f_fin))
        for k, (z, ff) in enumerate(levels):
            # to the axis: rough passes run 1.6 mm past it, so the minor edge (32 deg) clears a full cut's pip
            xi = min(x_in, -3.2) if (x_in < 0 and k < len(levels) - 1) else x_in
            self.w("G00 X%s" % fnum(x_out), "Z%s" % fnum(z), "G01 X%s F%s" % (fnum(xi), fnum(ff)),
                   "G00 Z%s" % fnum(z + 1.0))
        self.w("G00 X%s" % fnum(x_out))

    def od_profile(self, pts, x_stock, z_start, d=1.5, u=0.3, w=0.05, f=0.25, f_fin=0.1):
        """G71 type I roughing and a G70 finish on an OD profile: pts [(X, Z)] from the front, X not decreasing as Z
        goes down; the last point should be at or past the stock's diameter"""
        x0 = x_stock + 2.0
        p, q = self.blk, self.blk + 10 * len(pts)
        self.blk = q + 10
        self.w("G00 X%s Z%s" % (fnum(x0), fnum(z_start)),
               "G71 P%d Q%d U%s W%s D%s F%s" % (p, q, fnum(u), fnum(w), fnum(d), fnum(f)))
        blocks = ["N%d G00 X%s" % (p, fnum(pts[0][0]))]
        n = p
        for (x, z) in pts[1:]:
            n += 10
            blocks.append("N%d G01 X%s Z%s" % (n, fnum(x), fnum(z)))
        n += 10
        blocks.append("N%d G01 X%s" % (n, fnum(x0)))
        assert n == q
        self.w(*blocks)
        self.w("G70 P%d Q%d F%s" % (p, q, fnum(f_fin)))
        self.w("G00 X%s Z%s" % (fnum(x0), fnum(z_start)))

    def bore_passes(self, x_from, x_to, z_bottom, z_start=2.0, doc=0.6, f=0.12, f_fin=0.06, x_back=None,
                    face_floor=True):
        """straight ID passes from x_from out to x_to, to z_bottom; the last at f_fin; the floor faced back to
        x_back (a step) when face_floor"""
        xb = x_back if x_back is not None else x_from - 0.4
        xs = []
        x = x_from
        while x_to - x > 0.2 + 1e-6:
            x = min(x + 2 * doc, x_to - 0.2)
            xs.append((x, f))
        xs.append((x_to, f_fin))
        for x, ff in xs:
            self.w("G00 X%s" % fnum(x), "Z%s" % fnum(z_start), "G01 Z%s F%s" % (fnum(z_bottom), fnum(ff)))
            if face_floor:
                self.w("G01 X%s" % fnum(xb))
            else:
                self.w("G01 X%s" % fnum(x - 0.4))
            self.w("G00 Z%s" % fnum(z_start))
        self.w("G00 X%s" % fnum(xb))

    def groove_od(self, z_left, width, x_bottom, x_top, w_tool, peck=1.0, f=0.05):
        """an OD groove from z_left (the groove's -Z wall) over width, down to x_bottom, with a w_tool blade"""
        zs = [z_left]
        zr = z_left + width - w_tool
        while zs[-1] < zr - 1e-6:
            zs.append(min(zs[-1] + 0.8 * w_tool, zr))
        for z in zs:
            self.w("G00 X%s" % fnum(x_top + 1.0), "Z%s" % fnum(z))
            x = x_top
            while x > x_bottom + 1e-6:
                x = max(x - 2 * peck, x_bottom)
                self.w("G01 X%s F%s" % (fnum(x), fnum(f)))
                if x > x_bottom:
                    self.w("G00 X%s" % fnum(x + 0.4))
                    self.w("G01 X%s F%s" % (fnum(x + 0.05), fnum(f * 3)))
            self.w("G04 P0.2", "G00 X%s" % fnum(x_top + 1.0))

    def groove_id(self, z_left, width, x_top, x_bore, w_tool, peck=0.6, f=0.03):
        zs = [z_left]
        zr = z_left + width - w_tool
        while zs[-1] < zr - 1e-6:
            zs.append(min(zs[-1] + 0.8 * w_tool, zr))
        for z in zs:
            self.w("G00 X%s" % fnum(x_bore - 0.6), "Z%s" % fnum(z))
            x = x_bore - 0.2
            while x < x_top - 1e-6:
                x = min(x + 2 * peck, x_top)
                self.w("G01 X%s F%s" % (fnum(x), fnum(f)))
            self.w("G04 P0.2", "G00 X%s" % fnum(x_bore - 0.6))

    def face_groove(self, z_bottom, x_in, x_out, w_tool, peck=0.4, f=0.03):
        """an axial groove in the front face between diameters x_in and x_out, depth to z_bottom; the tool's
        reference is its outer corner"""
        xs = [x_out]
        while xs[-1] - 2 * w_tool > x_in + 1e-6:
            xs.append(max(xs[-1] - 1.6 * w_tool, x_in + 2 * w_tool))
        for x in xs:
            self.w("G00 X%s" % fnum(x), "Z1.")
            z = 0.0
            while z > z_bottom + 1e-6:
                z = max(z - peck, z_bottom)
                self.w("G01 Z%s F%s" % (fnum(z), fnum(f)))
            self.w("G04 P0.2", "G00 Z1.")

    def drill_axis(self, z_tip, q=None, f=0.12, r=2.0):
        """stationary drill on the axis: G83 peck (or G81) from R to the tip's Z"""
        self.w("G00 X0. Z%s" % fnum(r))
        if q:
            self.w("G83 Z%s Q%s R%s F%s" % (fnum(z_tip), fnum(q), fnum(r), fnum(f)), "G80")
        else:
            self.w("G81 Z%s R%s F%s" % (fnum(z_tip), fnum(r), fnum(f)), "G80")

    def thread_id(self, x_major, z_end, pitch, x_minor, z_start=3.0, first=0.12):
        k = (x_major - x_minor) / 2
        self.w("G00 X%s Z%s" % (fnum(x_minor - 1.0), fnum(z_start)),
               *cmt("G76 inside: X = the major diameter, started below the minor; the manual shows the OD case, so "
                    "check the first pass on graphics"),
               "G76 X%s Z%s K%s D%s F%s A59" % (fnum(x_major), fnum(z_end), fnum(k), fnum(first), fnum(pitch, 4)),
               "G00 X%s" % fnum(x_minor - 1.0), "Z%s" % fnum(z_start + 2.0))

    def part_off(self, z_left, x_from, x_to, f=0.05, f_slow=0.03):
        self.w("G00 X%s" % fnum(x_from + 2.0), "Z%s" % fnum(z_left), "G01 X%s F%s" % (fnum(x_to + 4.0), fnum(f)),
               "G01 X%s F%s" % (fnum(x_to), fnum(f_slow)), "G00 X%s" % fnum(x_from + 2.0))

    # --- live tools ---
    def c_of(self, phi):
        """C that brings part angle phi (deg) to the +X side"""
        return (-self.s * phi) % 360.0

    def axial_holes(self, pts, z_top, z_bottom, cycle, q=None, f=100.0, r_clear=1.5, extra=""):
        """pts [(r, phi)]: axial holes from the front face (lathe z_top) to z_bottom (lathe); cycle G81/G83/G95"""
        rz = z_top + r_clear
        for (r, phi) in pts:
            self.c_to(self.c_of(phi))
            self.w("G00 X%s Z%s" % (fnum(2 * r), fnum(rz)))
            if cycle == "G83":
                self.w("G83 X%s Z%s Q%s R%s F%s" % (fnum(2 * r), fnum(z_bottom), fnum(q), fnum(rz), fnum(f, 1)))
            elif cycle == "G95":
                self.w("G95 X%s Z%s R%s F%s%s" % (fnum(2 * r), fnum(z_bottom), fnum(rz), fnum(f, 1), extra))
            else:
                self.w("G81 X%s Z%s R%s F%s" % (fnum(2 * r), fnum(z_bottom), fnum(rz), fnum(f, 1)))
            self.w("G80")

    def radial_holes(self, holes, cycle, q=None, f=80.0, extra=""):
        """holes [(phi_dir, z_lathe, y, x_start, x_bottom)]: radial along -X at lateral offset y, from x_start
        (diameter, the R plane) to x_bottom; phi_dir is the part angle the hole comes in from"""
        for (phi, z, y, xs, xb) in holes:
            self.c_to(self.c_of(phi))
            self.w("G00 Z%s" % fnum(z), "X%s Y%s" % (fnum(xs), fnum(y)))
            if cycle == "G243":
                self.w("G243 X%s Y%s Z%s Q%s R%s F%s" % (fnum(xb), fnum(y), fnum(z), fnum(q), fnum(xs), fnum(f, 1)))
            elif cycle == "G195":
                self.w("G195 X%s Y%s Z%s R%s F%s%s" % (fnum(xb), fnum(y), fnum(z), fnum(xs), fnum(f, 1), extra))
            else:
                self.w("G241 X%s Y%s Z%s R%s F%s" % (fnum(xb), fnum(y), fnum(z), fnum(xs), fnum(f, 1)))
            self.w("G80", "G00 Y0.")

    def ymill_axial(self, c, path_uv, z_levels, z_clear, f, f_plunge):
        """G17 Y-axis milling with an axial tool at index c: path_uv [(u, v)] in the lathe XY plane (u = X/2)"""
        self.c_to(c)
        self.w("G17")
        for z in z_levels:
            u0, v0 = path_uv[0]
            assert all(abs(v) <= Y_MAX + 1e-6 for _, v in path_uv), "Y past %.0f" % Y_MAX
            self.w("G00 X%s Y%s" % (fnum(2 * u0), fnum(v0)), "Z%s" % fnum(z_clear),
                   "G01 Z%s F%s" % (fnum(z), fnum(f_plunge, 1)))
            first = True
            for (u, v) in path_uv[1:]:
                self.w("G01 X%s Y%s%s" % (fnum(2 * u), fnum(v), (" F%s" % fnum(f, 1)) if first else ""))
                first = False
            self.w("G00 Z%s" % fnum(z_clear))
        self.w("G00 Y0.", "G18")

    def ymill_radial(self, c, path_vz, x_levels, x_clear, f, f_plunge):
        """G19 Y-axis milling with a radial tool at index c: path_vz [(v, Z)] in the lathe YZ plane, depth X levels
        (diameters)"""
        self.c_to(c)
        self.w("G19")
        for x in x_levels:
            v0, z0 = path_vz[0]
            self.w("G00 Z%s" % fnum(z0), "X%s Y%s" % (fnum(x_clear), fnum(v0)),
                   "G01 X%s F%s" % (fnum(x), fnum(f_plunge, 1)))
            first = True
            for (v, z) in path_vz[1:]:
                self.w("G01 Y%s Z%s%s" % (fnum(v), fnum(z), (" F%s" % fnum(f, 1)) if first else ""))
                first = False
            self.w("G00 X%s" % fnum(x_clear))
        self.w("G00 Y0.", "G18")

    def stop(self, why):
        self.end_tool()
        self.w(*cmt("M00: " + why), "M00")

    # --- out ---
    def text(self, run_min=None):
        if self.cur is not None:
            self.end_tool()
        while self.body and self.body[-1] in ("M01", ""):
            self.body.pop()
        hd = ["%", "O%05d (%s %s OP %d OF %d)" % (self.onum, self.pid, self.title.upper()[:40], self.op, self.nops)]
        hd += cmt("source: desktop-lpbf/fast-track/shop/programs/st25y.py (issue 486), Haas ST-25Y, NGC lathe; "
                  "simulated by lathe_sim.py, not yet run on the machine")
        hd += cmt("stock: " + self.stock)
        hd += cmt("hold: " + self.hold)
        hd += cmt("G54: X0 = spindle centerline; Z0 = " + self.z0_note)
        if run_min is not None:
            hd += cmt("run time about %.1f min (lathe_sim.py, cutting and rapids; tool changes not counted)" % run_min)
        for n in self.notes:
            hd += cmt(n)
        hd += ["(TURRET:)"]
        for k, key in self.turret.items():
            hd += cmt("T%02d = %s" % (k, TOOLS[key]["name"]))
        hd += ["G00 G18 G21 G40 G80 G99", "G53 X0. Y0.", "G53 Z0."]
        tail = ["M05", "M30", "%"]
        return "\n".join(hd + self.body + tail) + "\n"

    def spec(self):
        return dict(onum=self.onum, pid=self.pid, op=self.op, nops=self.nops, title=self.title, s=self.s, zf=self.zf,
                    turret={str(k): dict(key=v, **TOOLS[v]) for k, v in self.turret.items()},
                    hold=self.hold, stock=self.stock)


def holes_of(pid, hid):
    for h in SPEC[pid]["holes"]:
        if h["id"] == hid:
            return h
    raise KeyError((pid, hid))


def feat(pid, kind, hid=None, name=None):
    for f in SPEC[pid]["features"]:
        if f["kind"] == kind and (hid is None or f.get("hid") == hid) and (name is None or name in f.get("name", "")):
            return f
    raise KeyError((pid, kind, hid, name))


def polar_of(p):
    return math.hypot(p[0], p[1]), math.degrees(math.atan2(p[1], p[0])) % 360.0


def onum(mk, letter, op):
    li = 0 if not letter else (" abcdefghij".index(letter) % 10)
    return int("2%02d%d%d" % (mk, li, op))


def rpm_for(d, vc):
    return min(LIVE_MAX, int(1000 * vc / (math.pi * d)))


# ==================================================================================================================
# MK-04 heater plate
# ==================================================================================================================
def mk04():
    pid = "MK-04"
    D, H = P["plate_d"], P["hp_t"]
    hd, hdep = P["heater_hole"]
    gw, gd = P["lead_groove"]
    sd, sdep = F.SOCKET_D, P["socket"]
    xs = 44.45
    rope_z0 = H - 7.0
    bar = "6061-T6511 round bar 1-3/4 in. (44.45), sawn 34 long (part z -3 to 31)"
    progs = []
    # op 1: bottom end out (part z 0 at Z0, s = -1); the chuck holds z 19-27
    p = Prog(onum(4, "", 1), pid, 1, 2, "heater plate, bottom end", -1, 0.0,
             "3-jaw hard jaws on the sawn blank's top 8 mm (part z 23-31), 26 mm out", bar,
             "the plate's underside (part z 0); part z = -Z",
             ["op 1: face the underside, OD 39.80 to z 18.0, drill and bore the rod socket, live: heater and "
              "thermocouple holes, the three lead grooves (Y axis), the radial M3 set-screw hole"])
    p.tool("OD", "face, OD 39.80")
    p.turn_start(300, 3000, xs + 2, 4.0)
    p.face(3.0, 0.0, xs + 2, -0.8)
    p.od_profile([(D, 1.0), (D, -18.0), (xs + 1.0, -18.0)], xs, 2.0, d=1.2, u=0.3)
    p.tool("SPOT", "spot the socket")
    p.rpm_start(1800, 0.0, 5.0)
    p.drill_axis(-2.5, f=0.08)
    k12 = drill_tool(12.0)
    p.tool(k12, "rod socket pilot, 8.0 full diameter")
    p.rpm_start(1600, 0.0, 5.0)
    p.drill_axis(-(sdep + 6.0 / math.tan(math.radians(59))), q=3.0, f=0.15)
    p.tool("BORE8", "rod socket 12.95 +0.05/0 x 8.0")
    p.turn_start(150, 3000, 11.0, 3.0)
    p.bore_passes(12.0, sd + 0.02, -sdep, doc=0.25, f=0.08, f_fin=0.05, x_back=11.6)
    # live: heater holes (from the underside), thermocouple hole
    pa = [polar_of(pt) for pt in holes_of(pid, "A")["pts"]]
    pb = [polar_of(pt) for pt in holes_of(pid, "B")["pts"]]
    k61 = drill_tool(hd, live="axial")
    p.tool(k61, "2 x %.1f x %.0f heater holes (r %.1f)" % (hd, hdep, P["heater_r"]))
    rpm = p.live_start(rpm_for(hd, 80))
    p.axial_holes(pa, 0.0, -(hdep + tipl(hd)), "G83", q=3.0, f=0.12 * rpm)
    k20 = drill_tool(2.0, live="axial", pt=130.0)
    p.tool(k20, "2.0 x 21 thermocouple hole (10 x D: parabolic carbide drill)")
    rpm = p.live_start(LIVE_MAX)
    p.axial_holes(pb, 0.0, -(hdep + tipl(2.0)), "G83", q=0.6, f=0.04 * rpm)
    # lead grooves: Y axis, an axial 1/4 in. end mill; each groove along +X at its own C, two passes 0.325 apart
    kem = live_tool("em", 6.35, "axial", "1/4 in. 3-flute carbide end mill, 19 flute")
    p.tool(kem, "three %.1f x %.1f lead grooves, socket to each hole (two passes of the 6.35 cutter)" % (gw, gd))
    rpm = p.live_start(LIVE_MAX)
    # the model's groove (parts.lead_groove_solid) ends at the hole's center with its far corners R3.175: the
    # cutter's center stops one radius short of it
    r0, r1 = sd / 2 - 1.0, P["heater_r"] - 6.35 / 2
    off = (gw - 6.35) / 2
    for a in (30.0, 150.0, 270.0):
        path = [(r0, off), (r1, off), (r1, -off), (r0, -off)]
        p.ymill_axial(p.c_of(a), path, [-gd / 2, -gd], 2.0, 0.03 * 3 * rpm, 0.01 * 3 * rpm)
    # radial M3 set screw at 90 deg, z 5: drill 2.5 to 13 deep, tap M3 x 9
    hD = holes_of(pid, "D")
    phi = F.MK04_SCREW_A
    zl = p.s * (hD["pts"][0][2] - p.zf)
    kdr = drill_tool(2.5, live="radial")
    p.tool(kdr, "radial M3 set-screw hole at %.0f deg, z %.0f: drill 2.5 x 13" % (phi, hD["pts"][0][2]))
    rpm = p.live_start(LIVE_MAX)
    p.radial_holes([(phi, zl, 0.0, D + 2.0, D - 2 * (13.0 + tipl(2.5)))], "G243", q=1.0, f=0.05 * rpm)
    ktap = live_tool("tap", 3.0, "radial", "M3 x 0.5 spiral-point tap", pitch=0.5, drill=2.5)
    p.tool(ktap, "tap M3 x 0.5, 9 deep (G195 radial rigid tap; the manual's syntax not confirmed: check graphics)")
    p.live_start(800)
    p.radial_holes([(phi, zl, 0.0, D + 2.0, D - 2 * 9.0)], "G195", f=0.5 * 800, extra=" S800")
    progs.append(p)
    # op 2: top end out (part z 24 at Z0, s = +1), soft jaws on the 39.80 OD
    p = Prog(onum(4, "", 2), pid, 2, 2, "heater plate, top end", +1, H,
             "soft jaws bored 39.80 for 12 mm (part z 1-13), the underside on the jaws' step", bar + "; after op 1",
             "the plate's top face (part z 24); part z = 24 + Z",
             ["op 2: face to 24.00 +-0.05, OD 39.80 from z 24 to 17.5 (meets op 1's inside the rope groove), the rope "
              "groove 3 x 3, live: 3 x M2 x 3.0 for the substrate"])
    p.tool("OD", "face to length, OD 39.80")
    p.turn_start(300, 3000, xs + 2, 4.0)
    p.face(7.0, 0.0, xs + 2, -0.8, f_fin=0.06)
    p.od_profile([(D, 1.0), (D, -(H - 17.5)), (xs + 1.0, -(H - 17.5))], xs, 2.0, d=1.2, u=0.3)
    p.tool("GR3", "rope groove 3 x 3 at z %.0f-%.0f" % (rope_z0, rope_z0 + 3))
    p.turn_start(150, 2500, D + 2, 2.0)
    p.groove_od(-(H - rope_z0), 3.0, D - 2 * P["rope"], D, 3.0, peck=0.75, f=0.05)
    hC = holes_of(pid, "C")
    pc = [polar_of(pt) for pt in hC["pts"]]
    k16 = drill_tool(1.6, live="axial", pt=130.0)
    p.tool(k16, "3 x M2 tap drill 1.6 x 3.5 at r 17.1 (0.5 above the rope groove: do not deepen)")
    rpm = p.live_start(LIVE_MAX)
    p.axial_holes(pc, 0.0, -(3.5 + tipl(1.6)), "G83", q=0.8, f=0.03 * rpm)
    kt2 = live_tool("tap", 2.0, "axial", "M2 x 0.4 spiral-point tap", pitch=0.4, drill=1.6)
    p.tool(kt2, "tap M2 x 0.4, 3.0 deep (G95 live rigid tap)")
    p.live_start(1000)
    p.axial_holes(pc, 0.0, -3.0, "G95", f=0.4 * 1000, extra=" S1000")
    progs.append(p)
    return progs


# ==================================================================================================================
# MK-06a-d piston rods: 304 tube 12.70 x 0.89
# ==================================================================================================================
def mk06(pid):
    pc = SPEC[pid]
    ln = pc["bbox"][5]
    ro, ri = P["rod_od"] / 2, P["rod_od"] / 2 - P["rod_wall"]
    bed = {"MK-06a": "d40", "MK-06b": "d40", "MK-06c": "t3", "MK-06d": "d25"}[pid]
    rb = F.ROD_BED[bed]
    gw, gd = P["lead_groove"]
    z0n, z1n = ln - P["socket"] - F.ROD_NOTCH_BELOW, ln - P["socket"] + gd
    y_in = math.sqrt(ri ** 2 - (gw / 2) ** 2) - 0.3
    hA = holes_of(pid, "A")
    dz = hA["pts"][0][2]
    da = rb["dimple_a"]
    letter = pid[-1]
    stock = "seamless 304 tube 1/2 x 0.035 in. (12.70 x 0.89), sawn %.0f long (part z -2 to %.1f)" % (ln + 4, ln + 2)
    progs = []
    p = Prog(onum(6, letter, 1), pid, 1, 2, "piston rod, top end", +1, ln,
             "1/2 in. 5C collet (or a 1/2 in. collet chuck), 25 mm out, a plug in the bore under the collet",
             stock, "the rod's top end (part z %.2f); part z = %.2f + Z" % (ln, ln),
             ["op 1: face the top end, the 0.5 x 15 deg lead-in chamfer, live: %s the set-screw dimple at %g deg"
              % ("%d lead notches %.0f x %.1f through one wall at %s deg, " % (len(rb["notch_a"]), gw, z1n - z0n,
                                                                            "/".join("%g" % a for a in rb["notch_a"]))
                 if rb["notch_a"] else "", da)])
    p.tool("ODS", "face the top end, 0.5 x 15 deg lead-in chamfer")
    p.turn_start(120, 3000, 14.7, 4.0)
    p.face(2.0, 0.0, 14.7, 2 * ri - 1.0, doc=0.5, f=0.08, f_fin=0.05)
    cz = 0.5 / math.tan(math.radians(15))
    p.w("G00 X%s Z1." % fnum(2 * ro - 2 * 0.5 - 0.6), "G01 X%s Z0. F0.05" % fnum(2 * ro - 1.0),
        "G01 X%s Z%s" % (fnum(2 * ro + 0.1), fnum(-cz - 0.05 * cz)), "G00 X15.")
    if rb["notch_a"]:
        kem = live_tool("em", 3.0, "radial", "3 mm 2-flute carbide end mill (for stainless), 8 flute")
        p.tool(kem, "lead notches: %.0f wide x %.1f tall, flat to %.2f off the axis (through the wall)"
               % (gw, z1n - z0n, y_in))
        rpm = p.live_start(LIVE_MAX)
        rt = 1.5
        zl0, zl1 = p.s * (z0n + rt - p.zf), p.s * (z1n - rt - p.zf)
        v = gw / 2 - rt
        path = [(-v, zl0), (v, zl0), (v, zl0 + (zl1 - zl0) / 2), (-v, zl0 + (zl1 - zl0) / 2), (-v, zl1), (v, zl1),
                (v, zl0), (-v, zl0), (-v, zl1)]
        levels = []
        x = 2 * ro
        while x > 2 * y_in + 1e-6:
            x = max(x - 2 * 0.4, 2 * y_in)
            levels.append(x)
        for a in rb["notch_a"]:
            p.ymill_radial(p.c_of(a), path, levels, 2 * ro + 2.0, 0.008 * 2 * rpm, 0.004 * 2 * rpm)
    kdr = drill_tool(2.5, live="radial")
    p.tool(kdr, "set-screw dimple 2.5 x %.2f at %g deg, z %.2f (the plate's M3 dog point)" % (P["rod_wall"] + 0.3,
                                                                                             da, dz))
    rpm = p.live_start(rpm_for(2.5, 25))
    p.radial_holes([(da, p.s * (dz - p.zf), 0.0, 2 * ro + 2.0, 2 * (ro - P["rod_wall"] - 0.3))], "G241",
                   f=0.02 * rpm)
    progs.append(p)
    p = Prog(onum(6, letter, 2), pid, 2, 2, "piston rod, bottom end", -1, 0.0,
             "1/2 in. 5C collet, 25 mm out, the top end in (a plug in its bore)", stock + "; after op 1",
             "the rod's bottom end (part z 0); part z = -Z",
             ["op 2: face the bottom end to length %.1f +-0.1, break the edges 0.2" % ln,
              "then polish the gland zone (M00): 70 mm out with a live center in the bore, 1500 rpm, 320 then 600 "
              "grit to Ra 0.4 um"])
    p.tool("ODS", "face to length, 0.2 x 45 deg edge break")
    p.turn_start(120, 3000, 14.7, 4.0)
    p.face(2.0, 0.0, 14.7, 2 * ri - 1.0, doc=0.5, f=0.08, f_fin=0.05)
    p.w("G00 X%s Z1." % fnum(2 * ro - 2.0), "G01 X%s Z0. F0.05" % fnum(2 * ro - 0.4),
        "G01 X%s Z-0.3" % fnum(2 * ro + 0.2), "G00 X15.")
    p.stop("polish the gland zone: extend the rod to 70 mm out, live center in the bore, 1500 rpm, 320 then 600 "
           "grit on a flat stick to Ra 0.4 um, measure the OD (12.62-12.73)")
    progs.append(p)
    return progs


# ==================================================================================================================
# MK-10a/b beam tube center sections: face both ends (MK-10a's lower counterbore); holes and seams on the VF-4
# ==================================================================================================================
def mk10(pid):
    box_ = pid == "MK-10a"
    pc = SPEC[pid]
    ln = pc["bbox"][5]
    ro, ri = (mm_(3.75) / 2, mm_(3.75) / 2 - mm_(0.125)) if box_ else (30.16, 27.0)
    letter = pid[-1]
    stock = pc["stock"] + ", sawn %.1f long (part z -2 to %.1f)" % (ln + 4, ln + 2)
    jaws = "full-wrap soft jaws (or a split collar) bored %.2f for 20 mm, the thin wall: light grip" % (2 * ro)
    progs = []
    p = Prog(onum(10, letter, 1), pid, 1, 2, "beam tube, top end", +1, ln, jaws + " on the lower end", stock,
             "the tube's top end (part z %.2f); part z = %.2f + Z" % (ln, ln),
             ["op 1: face the top end square (0.1); the M3 holes and both seams are cut on the VF-4 with the tube on "
              "the rotary (slit.py), in one setup, so they line up"])
    p.tool("OD", "face the top end")
    p.turn_start(250, 1800, 2 * ro + 2, 4.0)
    p.face(2.0, 0.0, 2 * ro + 2, 2 * ri - 1.5, doc=1.0, f=0.15, f_fin=0.08)
    progs.append(p)
    p = Prog(onum(10, letter, 2), pid, 2, 2, "beam tube, bottom end", -1, 0.0, jaws + " on the top end", stock +
             "; after op 1", "the tube's bottom end (part z 0); part z = -Z",
             ["op 2: face the bottom end to length %.1f +-0.2%s" % (ln, ", bore the Ø92 x 3.5 counterbore over the "
                                                                    "flange's Ø91 spigot" if box_ else "")])
    p.tool("OD", "face to length")
    p.turn_start(250, 1800, 2 * ro + 2, 4.0)
    p.face(2.0, 0.0, 2 * ro + 2, 2 * ri - 1.5, doc=1.0, f=0.15, f_fin=0.08)
    if box_:
        cbr, cbd = P["win_t3"]["tube_cb"]
        p.tool("BORE25", "counterbore Ø%.1f +0.1/0 x %.1f +0.2/0" % (2 * cbr, cbd))
        p.turn_start(200, 1500, 2 * ri - 1.0, 3.0)
        p.bore_passes(2 * ri, 2 * cbr + 0.05, -(cbd + 0.1), doc=0.5, f=0.12, f_fin=0.06, x_back=2 * ri - 0.6)
    progs.append(p)
    return progs


def mm_(v):
    return v * IN


# ==================================================================================================================
# MK-02a window ring (box): from 5 in. bar
# ==================================================================================================================
def mk02a():
    pid = "MK-02a"
    W3 = P["win_t3"]
    ro, ri = W3["ring_or"], W3["ring_ir"]
    wd, wt = W3["window"]
    hr = wt + 2.5
    rs = wd / 2 + 0.25
    xs = 5.0 * IN
    stock = "6061-T6511 round bar 5 in. (127.0), sawn 16 long (part z -7 to 9)"
    progs = []
    p = Prog(onum(2, "a", 1), pid, 1, 2, "window ring, top", +1, hr,
             "3-jaw hard jaws on the slug's bottom 5 mm (part z -7 to -2)", stock,
             "the ring's top face (part z %.1f); part z = %.1f + Z" % (hr, hr),
             ["op 1: face the top, OD 120, drill and bore the Ø90 aperture, the Ø100.5 x 5.5 window seat (floor "
              "flatness 0.02, Ra 0.8), live: 8 x Ø3.4 through at r 55, part off 0.3 long"])
    p.tool("OD", "face, OD 120")
    p.turn_start(300, 1500, xs + 2, 4.0)
    p.face(1.5, 0.0, xs + 2, -0.8)
    p.od_profile([(2 * ro, 1.0), (2 * ro, -(hr + 4.0)), (xs + 1.0, -(hr + 4.0))], xs, 2.0, d=1.5, u=0.3)
    p.tool("SPOT", "spot")
    p.rpm_start(1200, 0.0, 5.0)
    p.drill_axis(-3.0, f=0.08)
    k25 = drill_tool(25.0)
    p.tool(k25, "pilot 25 through")
    p.rpm_start(700, 0.0, 5.0)
    p.drill_axis(-(hr + 4.0 + 12.5 / math.tan(math.radians(59))), q=6.0, f=0.18)
    p.tool("BORE16", "aperture Ø90 through, seat Ø100.5 +0.10/0 x 5.5 (floor at z 2.0)")
    p.turn_start(250, 2000, 24.0, 3.0)
    p.bore_passes(25.0, 2 * ri, -(hr + 4.0), doc=1.25, f=0.18, f_fin=0.08, x_back=2 * ri - 0.6, face_floor=False)
    p.bore_passes(2 * ri, 2 * rs + 0.04, -(hr - 2.0), doc=1.25, f=0.15, f_fin=0.05, x_back=2 * ri - 0.6)
    k34 = drill_tool(3.4, live="axial")
    p.tool(k34, "8 x Ø3.4 (M3 clearance) through at r %.0f" % F.STK_R)
    rpm = p.live_start(LIVE_MAX)
    pts = [polar_of(pt) for pt in holes_of(pid, "A")["pts"]]
    p.axial_holes(pts, 0.0, -(hr + 0.8), "G83", q=2.0, f=0.06 * rpm)
    p.tool("GR3", "part off at z -0.3 (op 2 faces it)")
    p.turn_start(120, 1200, xs, 2.0)
    p.part_off(-(hr + 0.3 + 3.0), 2 * ro, 2 * ri - 1.0)
    progs.append(p)
    p = Prog(onum(2, "a", 2), pid, 2, 2, "window ring, base", -1, 0.0,
             "soft jaws bored 120.0 for 4 mm (part z 3.5-7.5), the top on the jaws' step", stock + "; after op 1",
             "the ring's base (part z 0); part z = -Z",
             ["op 2: face the base (the gasket face, flatness 0.05)"])
    p.tool("OD", "face the base")
    p.turn_start(300, 1500, 2 * ro + 2, 3.0)
    p.face(0.3, 0.0, 2 * ro + 2, 2 * ri - 1.0, doc=0.3, f=0.15, f_fin=0.08)
    progs.append(p)
    return progs


# ==================================================================================================================
# MK-02b window retaining flange (box): from 5 in. bar; the bore and spigot about the tube's center, 3.5 mm off
# ==================================================================================================================
def circle_pts(cx, cy, r, n=None, a0=0.0, a1=360.0):
    n = n or max(24, int(abs(a1 - a0) / 360.0 * 2 * math.pi * r / 1.2))       # 1.2 mm chords: 0.004 mm off
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)),
             cy + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


def quarter_paths(p, pts_xy):
    """split a closed part-frame path (x, y) into four index C settings (each point taken at the C that brings its
    polar angle nearest +X), returning [(c, [(u, v)])] with |v| <= Y_MAX"""
    out = []
    closed = math.dist(pts_xy[0], pts_xy[-1]) < 1e-6
    n = len(pts_xy) - (1 if closed else 0)
    for q in range(4):
        a_lo, a_hi = -45.0 + 90 * q - 3.0, 45.0 + 90 * q + 3.0
        sel = []
        for i in range(n):
            x, y = pts_xy[i]
            a = math.degrees(math.atan2(y, x)) % 360.0
            d = (a - (a_lo + a_hi) / 2 + 180.0) % 360.0 - 180.0
            if abs(d) <= (a_hi - a_lo) / 2:
                sel.append(i)
        # contiguous runs of the path (a closed path's run may wrap past its start): one cut each, never a chord
        runs = []
        for i in sel:
            if runs and i == runs[-1][-1] + 1:
                runs[-1].append(i)
            else:
                runs.append([i])
        if closed and len(runs) > 1 and runs[0][0] == 0 and runs[-1][-1] == n - 1:
            runs[0] = runs.pop() + runs[0]
        mid = 90.0 * q
        c = p.c_of(mid)
        ang = math.radians(c)
        for run in runs:
            if len(run) < 2:
                continue
            uv = []
            for i in run:
                xx, yy = pts_xy[i][0], p.s * pts_xy[i][1]
                uv.append((xx * math.cos(ang) - yy * math.sin(ang), xx * math.sin(ang) + yy * math.cos(ang)))
            out.append((c, uv))
    return out


def mk02b():
    pid = "MK-02b"
    W3 = P["win_t3"]
    ro = W3["ring_or"]
    t = 6.0
    sp_r, sp_h = W3["spigot_lo"]
    fl_ir = W3["flange_ir"]
    sx, sy = F.TXB - F.WX, F.TYB - F.WY
    rs = W3["window"][0] / 2 + 0.25
    ecc = math.hypot(sx, sy)
    xs = 5.0 * IN
    top = t + sp_h
    stock = "6061-T6511 round bar 5 in. (127.0), sawn 18 long (part z -7 to 11)"
    progs = []
    p = Prog(onum(2, "b", 1), pid, 1, 2, "retaining flange, top", +1, top,
             "3-jaw hard jaws on the slug's bottom 5 mm (part z -7 to -2)", stock,
             "the spigot's top (part z %.1f); part z = %.1f + Z" % (top, top),
             ["op 1: face the spigot top, OD 120, the flange top at z 6 outside Ø%.0f, a Ø%.0f bore through (the "
              "largest circle inside the Ø%.0f bore %.1f mm off), live: the Ø%.0f bore and the Ø%.0f spigot about the "
              "tube's center by Y-axis milling at four C indexes, 8 x M3 countersunk holes at r %.0f, part off 0.3 "
              "long" % (2 * (sp_r + ecc), 2 * (fl_ir - ecc), 2 * fl_ir, ecc, 2 * fl_ir, 2 * sp_r, F.STK_R)])
    p.tool("OD", "face, OD 120, the flange's top outside the spigot")
    p.turn_start(300, 1500, xs + 2, 4.0)
    p.face(2.0, 0.0, xs + 2, -0.8)
    p.od_profile([(2 * (sp_r + ecc) + 0.6, 1.0), (2 * (sp_r + ecc) + 0.6, -sp_h), (2 * ro, -sp_h),
                  (2 * ro, -(top + 4.0)), (xs + 1.0, -(top + 4.0))], xs, 2.0, d=1.5, u=0.3)
    p.tool("SPOT", "spot")
    p.rpm_start(1200, 0.0, 5.0)
    p.drill_axis(-3.0, f=0.08)
    k25 = drill_tool(25.0)
    p.tool(k25, "pilot 25 through")
    p.rpm_start(700, 0.0, 5.0)
    p.drill_axis(-(top + 4.0 + 12.5 / math.tan(math.radians(59))), q=6.0, f=0.18)
    p.tool("BORE16", "concentric bore Ø%.1f through" % (2 * (fl_ir - ecc)))
    p.turn_start(250, 2000, 24.0, 3.0)
    p.bore_passes(25.0, 2 * (fl_ir - ecc) - 0.2, -(top + 4.0), doc=1.25, f=0.18, f_fin=0.1, face_floor=False)
    kem = live_tool("em", 6.35, "axial", "1/4 in. 3-flute carbide end mill, 19 flute")
    p.tool(kem, "the Ø%.0f bore and the Ø%.0f x 1.5 wall spigot about the tube's center (%.1f, %.1f)"
           % (2 * fl_ir, 2 * sp_r, sx, sy))
    rpm = p.live_start(LIVE_MAX)
    rt = 3.175
    fz = 0.035 * 3 * rpm
    # the bore: the cutter's centre on r = fl_ir - rt about the tube's centre (finish), after one pass 2.5 inside
    for rr, zlev in ((fl_ir - rt - 2.5, [-3.0, -6.0, -(top + 0.5)]), (fl_ir - rt, [-3.0, -6.0, -(top + 0.5)])):
        for c, uv in quarter_paths(p, circle_pts(sx, sy, rr)):
            p.ymill_axial(c, uv, zlev, 1.0, fz, fz / 3)
    # round the spigot: down to the flange top (z 6) between the spigot and the turned Ø(2(sp_r+ecc))
    for rr in (sp_r + rt + 4.0, sp_r + rt):
        for c, uv in quarter_paths(p, circle_pts(sx, sy, rr)):
            p.ymill_axial(c, uv, [-1.5, -sp_h], 1.0, fz, fz / 3)
    k34 = drill_tool(3.4, live="axial")
    p.tool(k34, "8 x Ø3.4 through at r %.0f about the window's center" % F.STK_R)
    rpm = p.live_start(LIVE_MAX)
    pts = [polar_of(pt) for pt in holes_of(pid, "A")["pts"]]
    p.axial_holes(pts, -sp_h, -(top + 0.8), "G83", q=2.0, f=0.06 * rpm)
    kcs = live_tool("csk", 10.0, "axial", "90 deg countersink 10 mm, 3-flute", ang=90.0)
    p.tool(kcs, "countersink 8 x 90 deg to Ø6.9 (M3 ISO 10642 flush)")
    rpm = p.live_start(2000)
    p.axial_holes(pts, -sp_h, -sp_h - 6.9 / 2, "G81", f=0.05 * rpm)
    p.tool("GR3", "part off at z -0.3 (op 2 faces it)")
    p.turn_start(120, 1200, xs, 2.0)
    p.part_off(-(top + 0.3 + 3.0), 2 * ro, 2 * (fl_ir - ecc) - 1.0)
    progs.append(p)
    p = Prog(onum(2, "b", 2), pid, 2, 2, "retaining flange, underside", -1, 0.0,
             "soft jaws bored 120.0 for 4 mm (part z 2-6), the flange's top on the jaws' step", stock +
             "; after op 1", "the flange's underside (part z 0); part z = -Z",
             ["op 2: face the underside, the window recess Ø%.1f x 0.70 +0.05/0 (concentric with the OD)" % (2 * rs)])
    p.tool("OD", "face the underside")
    p.turn_start(300, 1500, 2 * ro + 2, 3.0)
    p.face(0.3, 0.0, 2 * ro + 2, 2 * (fl_ir - ecc) - 1.0, doc=0.3, f=0.15, f_fin=0.08)
    p.tool("BORE16", "window recess Ø%.1f x 0.70" % (2 * rs))
    p.turn_start(250, 2000, 2 * (fl_ir - ecc) - 1.0, 2.0)
    p.w("G00 X%s" % fnum(2 * (fl_ir + ecc) + 1.0))
    for x, ff in ((2 * rs - 0.4, 0.12), (2 * rs + 0.02, 0.05)):
        p.w("G00 X%s Z1." % fnum(x), "G01 Z-0.72 F%s" % fnum(ff), "G01 X%s" % fnum(2 * (fl_ir + ecc) + 0.6),
            "G00 Z1.")
    progs.append(p)
    return progs


# ==================================================================================================================
# MK-07 rod gland: from a 3-1/2 in. bar slug; the 60 x 60 outline on the Y axis
# ==================================================================================================================
def rounded_square(a, rc, off, n_arc=10):
    """tool-centre path round an a x a square with corner radius rc, offset by off; closed, starting mid +x side"""
    h = a / 2 - rc
    pts = [(a / 2 + off, 0.0)]
    corners = [(h, h, 0.0), (-h, h, 90.0), (-h, -h, 180.0), (h, -h, 270.0)]
    for (cx, cy, a0) in corners:
        for k in range(n_arc + 1):
            ang = math.radians(a0 + 90.0 * k / n_arc)
            pts.append((cx + (rc + off) * math.cos(ang), cy + (rc + off) * math.sin(ang)))
    pts.append((a / 2 + off, 0.0))
    return pts


def mk07():
    pid = "MK-07"
    a, t = 60.0, P["gland_t"]
    gdia, gw = F.gland_dims()
    land = (t - 2 * gw) / 3
    th = F.THROAT
    oid, _ = F.AS568["-031"]
    g0 = F.mm(oid) * F.FACE_ID_FACTOR / 2
    g1 = g0 + F.mm(sum(F.GLANDS["face_070"]["G"]) / 2)
    gdep = F.mm(sum(F.GLANDS["face_070"]["L"]) / 2)
    xs = 3.5 * IN
    xturn = 2 * ((a / 2 - 3.0) * math.sqrt(2) + 3.0) + 0.4
    stock = "6061-T6511 round bar 3-1/2 in. (88.9), sawn 34 long (part z -20 to 14)"
    progs = []
    p = Prog(onum(7, "", 1), pid, 1, 2, "rod gland, top", +1, t, "3-jaw hard jaws on the slug's bottom 10 mm "
             "(part z -20 to -10)", stock, "the gland's top face (part z %.1f); part z = %.1f + Z" % (t, t),
             ["op 1: face the top (Ra 0.4: the last pass at 0.04/rev), OD %.1f, the face O-ring groove (AS568-031), "
              "drill and bore the throat 12.95 through, two AS568-112 rod grooves Ø%.2f x %.2f, the throat's top "
              "chamfer, live: 4 x Ø5.5 through (M5, c'bored from below in op 2), the 60 x 60 R3 outline on the Y axis "
              "to z -0.5, part off 0.3 long" % (xturn, gdia, gw)])
    p.tool("OD", "face the top, OD %.1f (the outline's R3 corners)" % xturn)
    p.turn_start(300, 2000, xs + 2, 4.0)
    p.face(2.0, 0.0, xs + 2, -0.8, f_fin=0.04)
    p.od_profile([(xturn, 1.0), (xturn, -(t + 4.5)), (xs + 1.0, -(t + 4.5))], xs, 2.0, d=1.5, u=0.3)
    p.tool("FG2", "face O-ring groove Ø%.2f-%.2f x %.2f deep (AS568-031)" % (2 * g0, 2 * g1, gdep))
    p.turn_start(120, 1500, 2 * g1, 2.0)
    p.face_groove(-gdep, 2 * g0, 2 * g1, 2.0)
    p.tool("SPOT", "spot")
    p.rpm_start(1800, 0.0, 5.0)
    p.drill_axis(-2.5, f=0.08)
    k12 = drill_tool(12.0)
    p.tool(k12, "throat pilot 12 through")
    p.rpm_start(1600, 0.0, 5.0)
    p.drill_axis(-(t + 4.0 + 6.0 / math.tan(math.radians(59))), q=4.0, f=0.15)
    p.tool("BORE8", "throat 12.95 +0.05/0 through, 0.5 x 20 deg lead-in at the top")
    p.turn_start(150, 3000, 11.0, 3.0)
    p.bore_passes(12.0, th + 0.02, -(t + 1.0), doc=0.25, f=0.08, f_fin=0.05, face_floor=False)
    cz = 0.5 / math.tan(math.radians(20))
    p.w("G00 X%s Z1." % fnum(th + 1.0 + 0.6), "G01 X%s Z0. F0.05" % fnum(th + 1.0),
        "G01 X%s Z%s" % (fnum(th - 0.05), fnum(-cz - 0.05)), "G00 X%s" % fnum(th - 1.0), "Z2.")
    p.tool("IDG3", "two rod grooves Ø%.2f +0.05/0 x %.2f +0.13/0 (AS568-112), 2 plunges each" % (gdia, gw))
    p.turn_start(80, 2000, th - 1.2, 3.0)
    for k in range(2):
        zlo = land + k * (gw + land)
        p.groove_id(-(t - zlo), gw + 0.03, gdia + 0.02, th, 3.0, peck=0.5, f=0.03)
    p.w("G00 Z3.")
    k55 = drill_tool(5.5, live="axial")
    p.tool(k55, "4 x Ø5.5 through (M5 at +-12.5, c'bored from below in op 2)")
    rpm = p.live_start(rpm_for(5.5, 90))
    pts = [polar_of(pt) for pt in holes_of(pid, "A")["pts"]]
    p.axial_holes(pts, 0.0, -(t + 0.8 + 1.7), "G83", q=3.0, f=0.12 * rpm)
    kem = live_tool("em", 9.525, "axial", "3/8 in. 3-flute carbide end mill, 22 flute")
    p.tool(kem, "60 x 60 outline, R3 corners, to z -0.5 (three radial passes, 4.5 deep steps)")
    rpm = p.live_start(LIVE_MAX)
    rt = 9.525 / 2
    for off in (rt + 7.0, rt + 3.5, rt):
        path = rounded_square(a, 3.0, off)
        for c, uv in quarter_paths(p, path):
            p.ymill_axial(c, uv, [-4.5, -9.0, -(t + 0.5)], 1.0, 0.04 * 3 * rpm, 0.015 * 3 * rpm)
    p.tool("GR3", "part off at z -0.3 (op 2 faces it)")
    p.turn_start(120, 1500, xturn, 2.0)
    p.part_off(-(t + 0.3 + 3.0), xturn, th - 1.0)
    progs.append(p)
    p = Prog(onum(7, "", 2), pid, 2, 2, "rod gland, bottom", -1, 0.0,
             "soft jaws with a 60.05 x 60.05 pocket 6 deep milled in them on this machine (Y axis), the top face on "
             "the pocket's floor; the pocket's sides clock the part", stock + "; after op 1",
             "the gland's bottom face (part z 0); part z = -Z",
             ["op 2: face to 12.0, the throat's bottom chamfer, live: 4 x M5 c'bores Ø9.5 x 5.5, 2 x M3 x 5 (tap drill "
              "2.5 x 6)"])
    p.tool("OD", "face to 12.00")
    p.turn_start(300, 2000, xturn + 2, 3.0)
    p.face(0.3, 0.0, xturn + 2, th - 1.0, doc=0.3, f=0.12, f_fin=0.06)
    p.tool("BORE8", "throat's bottom lead-in 0.5 x 20 deg")
    p.turn_start(150, 3000, th - 1.0, 2.0)
    p.w("G00 X%s Z1." % fnum(th + 1.0 + 0.6), "G01 X%s Z0. F0.05" % fnum(th + 1.0),
        "G01 X%s Z%s" % (fnum(th - 0.05), fnum(-cz - 0.05)), "G00 X%s" % fnum(th - 1.0), "Z2.")
    hA = holes_of(pid, "A")
    ptsA = [polar_of(pt) for pt in hA["pts"]]
    kcb = live_tool("em", 9.5, "axial", "9.5 mm (M5 c'bore) 2-flute end mill, flat")
    p.tool(kcb, "4 x M5 c'bores Ø9.5 x 5.5 deep (plunge)")
    rpm = p.live_start(rpm_for(9.5, 100))
    p.axial_holes(ptsA, 0.0, -5.5, "G83", q=1.5, f=0.03 * 2 * rpm)
    hB = holes_of(pid, "B")
    ptsB = [polar_of(pt) for pt in hB["pts"]]
    k25 = drill_tool(2.5, live="axial")
    p.tool(k25, "2 x M3 tap drill 2.5 x 6.0 at (+-12, -25)")
    rpm = p.live_start(LIVE_MAX)
    p.axial_holes(ptsB, 0.0, -(6.0 + tipl(2.5)), "G83", q=1.0, f=0.05 * rpm)
    kt3 = live_tool("tap", 3.0, "axial", "M3 x 0.5 spiral-point tap", pitch=0.5, drill=2.5)
    p.tool(kt3, "tap M3 x 0.5, 5 deep (G95 live rigid tap)")
    p.live_start(800)
    p.axial_holes(ptsB, 0.0, -5.0, "G95", f=0.5 * 800, extra=" S800")
    progs.append(p)
    return progs


# ==================================================================================================================
# MK-19b / MK-21a port blocks: turned along the boss's axis; the flange plane on the VF-4 (rotary.py)
# ==================================================================================================================
def port_turned(pid, tilt):
    """the turned body along the boss axis (s = the boss frame's z): collar, boss, bore, seat, thread, and the
    smallest collar that holds the whole tilted flange"""
    MOP = M.MOP
    e = math.radians(tilt)
    if pid == "MK-19b":
        d = MOP.MK19B
        s_w, s_end = MOP.mk19b_stations(tilt)
        boss_d, bore, seat, seat_l = 2 * d["boss_r"], d["bore"], d["seat"], d["seat_l"]
        t = d["plate_t"]
        corners = [(25.0 * math.cos(math.radians(k)), 25.0 * math.sin(math.radians(k))) for k in range(0, 360, 2)]
    else:
        d = MOP.MK21
        s_w, s_end = MOP.mk21a_stations(tilt)
        boss_d, bore, seat, seat_l = 2 * d["boss_r"], d["bore"], d["seat"][0], d["seat"][1]
        t = d["plate_t"]
        w = d["w"] / 2
        corners = [(sx * w, sy * w) for sx in (-1, 1) for sy in (-1, 1)]
    ax = (0.0, math.sin(e), math.cos(e))
    rmax, smin, smax = 0.0, 1e9, -1e9
    for (x, y) in corners:
        for z in (0.0, t):
            sp = x * ax[0] + y * ax[1] + z * ax[2]
            r = math.sqrt(max(0.0, x * x + y * y + z * z - sp * sp))
            rmax, smin, smax = max(rmax, r), min(smin, sp), max(smax, sp)
    return dict(s_w=s_w, s_end=s_end, boss_d=boss_d, bore=bore, seat=seat, seat_l=seat_l, rmax=rmax, smin=smin,
                smax=smax, t=t, thread=M.MOP.SM1["thread"])


def port(pid, tilt, op_letter_digit):
    g = port_turned(pid, tilt)
    collar_plan = 50.5 if pid == "MK-19b" else 62.0
    collar = math.ceil((2 * g["rmax"] + 0.5) * 2) / 2
    bar_in = min(b for b in (2.0, 2.25, 2.5, 2.75, 3.0, 3.25) if b * IN >= collar + 1.5)
    xs = bar_in * IN
    s_lo = g["smin"] - 1.0               # the collar's bottom (s): below the flange's lowest point
    s_c1 = g["smax"] + 1.0               # the collar's top
    s_end = g["s_end"]
    L = s_end - s_lo
    mk = 19 if pid == "MK-19b" else 21
    stock = "6061-T6511 round bar %g in. (%.2f), sawn %.0f long" % (bar_in, xs, L + 14)
    p = Prog(onum(mk, "b" if pid == "MK-19b" else "a", op_letter_digit), pid, 1, 1,
             "port block %.1f deg" % tilt, +1, s_end, "3-jaw hard jaws on the bar's end, %.0f mm out" % (L + 5),
             stock, "the boss's end face, on the boss's axis (s %.2f along it from the enclosure face's crossing); "
                    "s = %.2f + Z" % (s_end, s_end),
             ["turned body for the %.1f deg block: collar Ø%.1f (the tilted flange reaches r %.2f from the axis; the "
              "plan's Ø%.1f collar clips it), boss Ø%.2f, bore Ø%.0f, seat Ø%.2f x %.1f, SM1 thread 1.035-40 inside, "
              "part off; the flange plane, outline, face groove and 4 x M3 go to the VF-4 (rotary.py)"
              % (tilt, collar, g["rmax"], collar_plan, g["boss_d"], g["bore"], g["seat"], g["seat_l"])])
    p.tool("OD", "face the end, boss Ø%.2f, collar Ø%.1f" % (g["boss_d"], collar))
    p.turn_start(300, 3000, xs + 2, 4.0)
    p.face(2.0, 0.0, xs + 2, -0.8)
    zc1 = s_c1 - s_end
    zlo = s_lo - s_end
    p.od_profile([(g["boss_d"], 1.0), (g["boss_d"], zc1), (collar, zc1), (collar, zlo - 4.0), (xs + 1.0, zlo - 4.0)],
                 xs, 2.0, d=1.5, u=0.3)
    p.tool("SPOT", "spot")
    p.rpm_start(1800, 0.0, 5.0)
    p.drill_axis(-2.5, f=0.08)
    kd = drill_tool(20.0)
    p.tool(kd, "pilot 20 through")
    p.rpm_start(800, 0.0, 5.0)
    p.drill_axis(zlo - 4.0 - 10.0 / math.tan(math.radians(59)), q=6.0, f=0.15)
    p.tool("BORE16", "bore Ø%.0f through, seat Ø%.2f x %.1f (floor flat 0.02, square 0.05)" % (g["bore"], g["seat"],
                                                                                            g["seat_l"]))
    p.turn_start(200, 3000, 19.0, 3.0)
    p.bore_passes(20.0, g["bore"], zlo - 4.0, doc=0.75, f=0.15, f_fin=0.08, face_floor=False)
    zs = g["s_w"] - s_end
    p.bore_passes(g["bore"], g["seat"], zs, doc=0.75, f=0.12, f_fin=0.05, x_back=g["bore"] - 0.6)
    p.tool("THID", "SM1 thread 1.035-40 UNS inside, %.1f long to the seat" % (s_end - g["s_w"] - g["seat_l"]))
    p.rpm_start(800, g["seat"] - 1.0, 3.0)
    p.thread_id(g["thread"] + 0.04, zs + g["seat_l"] + 0.3, IN / 40, g["seat"])
    p.tool("GR3", "part off below the collar")
    p.turn_start(120, 2000, collar, 2.0)
    p.part_off(zlo - 1.0 - 3.0, collar, g["bore"] - 1.0)
    p.extra = dict(tilt=tilt, collar=collar, collar_plan=collar_plan, bar_in=bar_in, s_lo=s_lo, s_c1=s_c1, **g)
    return [p]


# ==================================================================================================================
# MK-05 / MK-29b substrate discs, ten from one bar, with their M2 countersunk holes (the route had left them out)
# ==================================================================================================================
def discs(pid):
    pc = SPEC[pid]
    D = round(2 * pc["bbox"][1], 2)
    t = pc["bbox"][5]
    big = pid == "MK-05"
    bar = 1.75 * IN if big else 1.0 * IN
    mk, letter = (5, "") if big else (29, "b")
    pts = [polar_of(pt) for pt in holes_of(pid, "A")["pts"]]
    stock = "6061-T6511 round bar %s (%.2f), 110 long: ten discs" % ("1-3/4 in." if big else "1 in.", bar)
    n = len(pts)
    progs = []
    p = Prog(onum(mk, letter, 1), pid, 1, 3, "discs: the bar's OD, once per bar", +1, t,
             "3-jaw hard jaws on the bar, 80 mm out", stock, "the bar's faced end = the first disc's top "
             "(part z %.1f); part z = %.1f + Z" % (t, t),
             ["op 1a, once per bar: face the end, turn Ø%.2f 0/-0.02 x 72 for ten discs" % D])
    p.tool("OD", "face, OD %.2f x 72" % D)
    p.turn_start(300, 3000, bar + 2, 4.0)
    p.face(2.0, 0.0, bar + 2, -0.8)
    p.od_profile([(D, 1.0), (D, -72.0), (bar + 1.0, -72.0)], bar, 2.0, d=1.0, u=0.2)
    progs.append(p)
    p = Prog(onum(mk, letter, 2), pid, 2, 3, "disc: face, M2 c'sinks, part off (x10)", +1, t,
             "3-jaw hard jaws on the turned bar; before each run pull the bar out against a stop at Z+0.5",
             stock + "; after op 1a", "the disc's top face (part z %.1f); part z = %.1f + Z" % (t, t),
             ["op 1b, run ten times: face the top (the powder reference: flatness 0.02), %d x M2 clearance 2.4 "
              "through with 90 deg c'sinks to 4.4, part off 6.4 long; break the edges 0.2-0.5 by hand, glass-bead "
              "blast the top after op 2 (issue 451)" % n])
    p.tool("OD", "face the top")
    p.turn_start(300, 3000, D + 2, 3.0)
    p.face(0.5, 0.0, D + 2, -0.8, doc=0.5, f=0.12, f_fin=0.06)
    k24 = drill_tool(2.4, live="axial")
    p.tool(k24, "%d x 2.4 through (M2 clearance)" % n)
    rpm = p.live_start(LIVE_MAX)
    p.axial_holes(pts, 0.0, -(t + 0.4 + 1.0 + tipl(2.4)), "G83", q=1.5, f=0.05 * rpm)
    kcs = live_tool("csk", 6.0, "axial", "90 deg countersink 6 mm, 3-flute", ang=90.0)
    p.tool(kcs, "c'sinks to Ø4.4 (M2 ISO 10642 heads 0.1-0.2 under the top)")
    rpm = p.live_start(3000)
    p.axial_holes(pts, 0.0, -2.2, "G81", f=0.04 * rpm)
    p.tool("GR3", "part off 6.4 long (op 2 faces the bottom to %.2f)" % t)
    p.turn_start(120, 2500, D, 2.0)
    p.part_off(-(t + 0.4 + 3.0), D, -1.0)
    progs.append(p)
    p = Prog(onum(mk, letter, 3), pid, 3, 3, "disc: face the bottom to 6.00 (x10)", -1, 0.0,
             "soft jaws bored %.2f for 4 mm, the top face on the jaws' step (a paper shim keeps it unmarked)" % D,
             stock + "; after op 1b", "the disc's bottom (part z 0); part z = -Z",
             ["op 2, run ten times: face the bottom to 6.00 +-0.03 (parallel to the top within 0.02)"])
    p.tool("OD", "face to %.2f" % t)
    p.turn_start(300, 3000, D + 2, 2.0)
    p.face(0.4, 0.0, D + 2, -0.8, doc=0.4, f=0.12, f_fin=0.06)
    progs.append(p)
    return progs


# ==================================================================================================================
def build():
    progs = []
    progs += mk02a()
    progs += mk02b()
    progs += mk04()
    progs += discs("MK-05")
    for pid in ("MK-06a", "MK-06b", "MK-06c", "MK-06d"):
        progs += mk06(pid)
    progs += mk07()
    for pid in ("MK-10a", "MK-10b"):
        progs += mk10(pid)
    cb, cc = M.camera_geometry("FT-1", "t3"), M.camera_geometry("FT-1V")
    progs += port("MK-19b", cb["tilt_deg"], 1)
    progs += port("MK-19b", cc["tilt_deg"], 2)
    for k, el in enumerate(P["light_el"]):
        progs += port("MK-21a", el, k + 1)
    progs += discs("MK-29b")
    return progs


TGT = pathlib.Path("/tmp/st25y/targets")


def export_targets(progs):
    """the full solids lathe_sim compares with: parts.py's _draw.brep (every notch and seam; its .stl is the CAM
    model), and each port block at each of its angles (parts.py draws only the first)"""
    import cadquery as cq
    TGT.mkdir(parents=True, exist_ok=True)
    done = set()
    cb = M.camera_geometry("FT-1", "t3")
    _, _, phase = M.MOP.mk19b_frame(cb)
    for p in progs:
        key = p.pid + ("@%.1f" % p.extra["tilt"] if hasattr(p, "extra") else "")
        if key in done:
            continue
        done.add(key)
        if hasattr(p, "extra"):
            t = p.extra["tilt"]
            solid = M.MOP.mk19b_port_block(t, phase)[0] if p.pid == "MK-19b" else M.MOP.mk21a_light_block(t)[0]
        else:
            solid = cq.importers.importBrep(str(SCR / "pieces" / (p.pid + "_draw.brep"))).val()
        cq.exporters.export(cq.Workplane().add(solid), str(TGT / (key + ".stl")), tolerance=0.01,
                            angularTolerance=0.1)


def main():
    import lathe_sim as LS
    progs = build()
    export_targets(progs)
    OUT.mkdir(exist_ok=True)
    OUTJ.mkdir(exist_ok=True)
    for old in OUT.glob("O2*.nc"):
        old.unlink()
    specs = []
    for p in progs:
        text = p.text()
        tmin = LS.run_minutes(text, p.spec())
        text = p.text(run_min=tmin)
        name = "O%05d_%s_OP%d.nc" % (p.onum, p.pid, p.op)
        (OUT / name).write_text(text)
        sp = p.spec()
        sp.update(file="st25y/" + name, run_min=round(tmin, 2), lines=text.count("\n"))
        if hasattr(p, "extra"):
            sp["port"] = {k: (round(v, 3) if isinstance(v, float) else v) for k, v in p.extra.items()}
        specs.append(sp)
        print("%s  %-7s op %d/%d  %6.1f min  %5d lines  %s" % (name, p.pid, p.op, p.nops, tmin, sp["lines"],
                                                                 ", ".join("T%s %s" % (k, v["key"])
                                                                           for k, v in sp["turret"].items())))
    (OUTJ / "st25y.json").write_text(json.dumps(dict(programs=specs), indent=1))


if __name__ == "__main__":
    main()
