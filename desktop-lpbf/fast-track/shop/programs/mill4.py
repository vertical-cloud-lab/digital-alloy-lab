#!/usr/bin/env python3
"""Haas VF-4 programs with an indexed rotary (A axis), and a voxel check of each (issue 486).

Shared by rotary.py (the lens collars' radial holes, the beam tubes' M3s and seams, the port blocks' tilted flange
planes), box_holes.py (the box's holes) and fixtures.py (FX-1, the ten-disc program, and the slitting fixture).

The programs (Haas NGC mill, the same form as haas_post.py's):
  - `%`, an O number, a header of comments (piece, holding, G54, every tool), a safe-start block, `T.. M06`, the
    first XY with the spindle start, `G43 H.. Z..`, and the end `M09 M05`, `G53 G49 Z0.`, `G53 Y0.`, `M30`.
  - T1-T10 are fab/tools.py's numbers; every other tool takes a pocket from 11 up in the order the program first
    calls it (the VF-4's 20-pocket carousel; as haas_post.py's pocket_map).
  - The A axis only indexes: the brake is released (M11) before each index and applied (M10) after, and no cutting
    move turns A. G54's Y0 Z0 is the A axis's centerline when a program uses A.
  - A+ is taken to turn the piece by the right-hand rule about +X. Each rotary program says whether its piece is the
    same under A -> -A (all of them are), so a rotary that turns the other way cuts the same piece.
  - Canned cycles G81 (drill), G83 (peck drill), G84 (rigid tap: F = S x pitch), started from their R plane, G98.

The check (`simulate`): the motion comes only from the G-code text (`interp`), the tool shapes from the program's
tool table. A voxel grid in the piece's frame (the frame the rotary carries) holds the stock, the finished piece and
any fixture. For each tool at each A index, the cut is a height field in machine XY (a flat end mill's disc, a
drill's or spot drill's cone, a tap as its tap drill), and every voxel the tool and holder reach from above goes;
a slitting saw removes its 0.8 mm disc only, and its arbor collar and screw head must miss everything. Reported:
removed %, gouges (the piece's voxels removed, and how deep), material left outside the piece (and how thick),
rapids that pass through material present at the time, holder and arbor hits, and fixture cuts.
"""
from __future__ import annotations

import math
import pathlib
import re
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
FT = HERE.parents[1]
sys.path.insert(0, str(FT / "fab"))
sys.path.insert(0, str(FT.parent / "analysis" / "machining"))
sys.path.insert(0, str(HERE))
import tools as T  # noqa: E402
import haas_post as HP  # noqa: E402

IN = 25.4
RAPID = T.RAPID_MM_MIN
INDEX_S = 2.0          # seconds per A index with the brake (estimate: an HRT210 turns at about 410 deg/s; brake on/off)

# Tools the fab library doesn't have (keys are strings; the library's are ints). Speeds and feeds for 6061 are this
# folder's estimates from the makers' published ranges, not read off a page today.
EXTRA = {
    "TAP-M3": dict(name="M3 x 0.5 spiral-point plug tap, HSS-E, for through holes (rigid tap)", shape="tap",
                   d=2.5, major=3.0, pitch=0.5, rpm=1000, length=45.0, edge=10.0, chamfer=1.5),
    "TAP-M3B": dict(name="M3 x 0.5 spiral-flute bottoming tap, HSS-E, for blind holes (rigid tap)", shape="tap",
                    d=2.5, major=3.0, pitch=0.5, rpm=800, length=45.0, edge=10.0, chamfer=0.75),
    "TAP-M4": dict(name="M4 x 0.7 spiral-point plug tap, HSS-E, for through holes (rigid tap)", shape="tap",
                   d=3.3, major=4.0, pitch=0.7, rpm=800, length=50.0, edge=12.0, chamfer=2.1),
    "TAP-M5": dict(name="M5 x 0.8 spiral-point plug tap, HSS-E, for through holes (rigid tap)", shape="tap",
                   d=4.2, major=5.0, pitch=0.8, rpm=700, length=55.0, edge=14.0, chamfer=2.4),
    # 2-1/2 in. x 1/32 in. HSS slitting saw (kerf 0.794, the 0.8 mm kerf parts.py cuts), 1 in. hole, on a 1 in. shell-
    # type arbor: the arbor's collar (Ø38) sits on the blade, the arbor screw's head (Ø20 x 6) under it. 90 m/min.
    "SAW": dict(name="slitting saw 2-1/2 in. x 1/32 in. [D63.5 x 0.79], HSS, 72 teeth, 1 in. bore, on a 1 in. "
                     "arbor: collar D38 above the blade, screw head D20 x 6 below", shape="saw",
                d=63.5, w=0.794, teeth=72, rpm=450, ipt=0.0004, hub_d=38.0, nut_d=20.0, nut_h=6.0, length=70.0),
}
HOLDER_D = 50.0        # an ER32 collet chuck's nut / a 40-taper holder's nose (estimate), above the stick-out


def tool(key):
    return T.TOOLS[key] if isinstance(key, int) else EXTRA[key]


def tool_feed(key, ipt=None):
    v = tool(key)
    if v["shape"] in ("drill", "chamfer"):
        return v["rpm"] * v["mm_rev"]
    if v["shape"] == "tap":
        return v["rpm"] * v["pitch"]
    if v["shape"] == "saw":
        return v["rpm"] * v["teeth"] * (ipt or v["ipt"]) * IN
    return v["rpm"] * v["flutes"] * (ipt or v["ipt"]) * IN


def tool_desc(key):
    v = tool(key)
    lib = ("LIBRARY T%d " % key) if isinstance(key, int) else ""
    s = "%s%s, D%.3f" % (lib, v["name"], v["d"])
    if v["shape"] != "saw":
        s += ", STICK-OUT %.0f" % v["length"]
        if v.get("edge"):
            s += ", FLUTES %.1f" % v["edge"]
    return s


def fnum(v, nd=4):
    return HP.fnum(v, nd)


# ----------------------------------------------------------------------------------------------------------------------
# the program writer
# ----------------------------------------------------------------------------------------------------------------------
class Prog:
    """one Haas mill program. Coordinates are machine-axis words in G54 (mm, degrees)."""

    def __init__(self, onum, name, title, machine="VF-4", header=(), uses_a=False):
        self.onum, self.name, self.title, self.machine = onum, name, title, machine
        self.header = list(header)
        self.uses_a = uses_a
        self.body = []
        self.tmap = {}            # tool key -> Haas number
        self.cur = None
        self.a = None
        self.nseq = 0
        self.ops = []

    # -- tools --------------------------------------------------------------------------------------------------------
    def hnum(self, key):
        if key not in self.tmap:
            if isinstance(key, int) and 1 <= key <= 10:
                self.tmap[key] = key
            else:
                used = set(self.tmap.values())
                n = 11
                while n in used:
                    n += 1
                if n > 20:
                    raise RuntimeError("more than 10 extra tools in one program")
                self.tmap[key] = n
        return self.tmap[key]

    def tool(self, key, x, y, z_clear, op="", rpm=None):
        """tool change, first XY with the spindle, then G43 to z_clear"""
        if self.cur is not None:
            self.body.append("M09")
        v = tool(key)
        h = self.hnum(key)
        self.nseq += 1
        self.body += HP.wrap_comment("N%d %s" % (self.nseq, tool_desc(key)))
        self.body.append("N%d T%d M06" % (self.nseq, h))
        if op:
            self.body += HP.wrap_comment("OP: " + op)
            self.ops.append(op)
        self.rpm = int(rpm or v["rpm"])
        self.body.append("M08")
        self.body.append("G00 G90 G54 X%s Y%s S%d M03" % (fnum(x), fnum(y), self.rpm))
        self.body.append("G43 H%d Z%s" % (h, fnum(z_clear)))
        self.cur = key
        self.z = z_clear

    def op(self, text):
        self.body += HP.wrap_comment("OP: " + text)
        self.ops.append(text)

    def comment(self, text):
        self.body += HP.wrap_comment(text)

    # -- the rotary ---------------------------------------------------------------------------------------------------
    def index(self, a, z_safe):
        """retract to z_safe, release the brake, index A, apply the brake"""
        if self.a is not None and abs(a - self.a) < 1e-9:
            return
        self.body.append("G00 Z%s" % fnum(z_safe))
        self.body.append("M11")
        self.body.append("G00 A%s" % fnum(a, 3))
        self.body.append("M10")
        self.a = a

    # -- motion -------------------------------------------------------------------------------------------------------
    def g0(self, x=None, y=None, z=None):
        w = [k + fnum(v) for k, v in (("X", x), ("Y", y), ("Z", z)) if v is not None]
        if w:
            self.body.append("G00 " + " ".join(w))

    def g1(self, x=None, y=None, z=None, f=None):
        w = [k + fnum(v) for k, v in (("X", x), ("Y", y), ("Z", z)) if v is not None]
        if f is not None:
            w.append("F" + fnum(f, 1))
        if w:
            self.body.append("G01 " + " ".join(w))

    def arc(self, x, y, i, j, cw=True, z=None, f=None):
        w = ["G02" if cw else "G03", "X" + fnum(x), "Y" + fnum(y)]
        if z is not None:
            w.append("Z" + fnum(z))
        w += ["I" + fnum(i), "J" + fnum(j)]
        if f is not None:
            w.append("F" + fnum(f, 1))
        self.body.append(" ".join(w))

    def drill(self, pts, r, zb, q=None, f=None, zi=None):
        """G81 or G83 at each (x, y): from the R plane r to zb; between holes the tool returns to zi (G98), or to
        the R plane if zi is None"""
        f = f or tool_feed(self.cur)
        self.body.append("G98")
        for k, (x, y) in enumerate(pts):
            if k == 0:
                self.body.append("G00 X%s Y%s" % (fnum(x), fnum(y)))
                self.body.append("G00 Z%s" % fnum(r if zi is None else zi))
                cyc = "G83" if q else "G81"
                s = "%s X%s Y%s Z%s R%s" % (cyc, fnum(x), fnum(y), fnum(zb), fnum(r))
                if q:
                    s += " Q%s" % fnum(q)
                self.body.append(s + " F%s" % fnum(f, 1))
            else:
                self.body.append("X%s Y%s" % (fnum(x), fnum(y)))
        self.body.append("G80")

    def tap(self, pts, r, zb, zi=None):
        """G84 rigid tap: F = S x pitch (feed per minute, G94)"""
        v = tool(self.cur)
        f = self.rpm * v["pitch"]
        self.body.append("G98")
        for k, (x, y) in enumerate(pts):
            if k == 0:
                self.body.append("G00 X%s Y%s" % (fnum(x), fnum(y)))
                self.body.append("G00 Z%s" % fnum(r if zi is None else zi))
                self.body.append("G84 X%s Y%s Z%s R%s F%s" % (fnum(x), fnum(y), fnum(zb), fnum(r), fnum(f, 2)))
            else:
                self.body.append("X%s Y%s" % (fnum(x), fnum(y)))
        self.body.append("G80")

    # -- output -------------------------------------------------------------------------------------------------------
    def text(self, date="2026-12-17"):
        head = ["%", "%s (%s)" % (self.onum, HP.clean_comment(self.title))]
        head += HP.wrap_comment("WRITTEN %s BY SHOP/PROGRAMS/%s. HAAS %s%s. SETTING 9 MUST BE MM. NOT PROVEN ON "
                                "A MACHINE: SIMULATED ONLY" % (date, self.writer if hasattr(self, "writer") else
                                                               "MILL4.PY", self.machine,
                                                               " WITH ITS ROTARY [A]" if self.uses_a else ""))
        for h in self.header:
            head += HP.wrap_comment(h)
        head.append("(TOOLS [HAAS NUMBER = POCKET]:)")
        for key, h in sorted(self.tmap.items(), key=lambda kv: kv[1]):
            head += HP.wrap_comment("T%d = %s" % (h, tool_desc(key)))
        head.append("G00 G17 G21 G40 G49 G80 G90 G94")
        tail = ["M09", "M05", "G53 G49 Z0."]
        if self.uses_a:
            tail += ["M11", "G00 A0.", "M10"]
        tail += ["G53 Y0.", "M30", "%"]
        return "\n".join(head + self.body + tail) + "\n"

    def tools_by_h(self):
        return {h: key for key, h in self.tmap.items()}


# ----------------------------------------------------------------------------------------------------------------------
# reading a program back
# ----------------------------------------------------------------------------------------------------------------------
WORD = re.compile(r"([A-Z])([-+]?\d*\.?\d+)")


def interp(text, chord=0.05):
    """moves of a program as the control runs them: list of dict(kind 'rapid'|'feed', t (Haas number), a (deg),
    p0, p1, f, spin (rpm)). G02/G03 in G17 are split into chords; canned cycles G81/G83/G84 expanded (G98)."""
    pos = [None, None, None]
    a, t, f, spin, motion, cyc, cdata = 0.0, None, None, 0, 0, None, {}
    moves = []
    brake = True

    def mv(kind, tgt):
        p0 = tuple(pos)
        moves.append(dict(kind=kind, t=t, a=a, p0=p0, p1=tuple(tgt), f=f if kind == "feed" else None, spin=spin))
        pos[:] = list(tgt)

    for raw in text.splitlines():
        code = re.sub(r"\([^)]*\)", "", raw).strip().upper()
        if not code or code.startswith("%") or code.startswith("O"):
            continue
        words = [(k, float(v)) for k, v in WORD.findall(code)]
        gs = [v for k, v in words if k == "G"]
        ms = [v for k, v in words if k == "M"]
        p = {k: v for k, v in words if k not in "GMNTOH"}
        if any(k == "T" for k, _ in words) and 6 in ms:
            t = int([v for k, v in words if k == "T"][0])
            if pos[2] is not None:
                pos[2] = 500.0          # the tool change leaves the spindle at the machine's Z home, far above
        if 11 in ms:
            brake = False
        if 10 in ms:
            brake = True
        if "S" in p:
            spin = p["S"]
        if 5 in ms:
            spin = 0
        if "F" in p:
            f = p["F"]
        if 53 in gs:
            continue
        newc = None
        for g in gs:
            if g in (0, 1, 2, 3):
                motion, cyc = int(g), None
            elif g in (81, 83, 84):
                newc = int(g)
            elif g == 80:
                cyc = None
        if "A" in p:
            if brake:
                raise ValueError("A moved with the brake applied: " + raw)
            if motion != 0:
                raise ValueError("A moved in a cutting move: " + raw)
            a = p["A"]
            continue
        if newc is not None:
            cyc = newc
            cdata = dict(init=pos[2])
        hx = any(k in p for k in "XYZ")
        if cyc is not None and hx:
            for k in ("R", "Q", "Z"):
                if k in p:
                    cdata[k] = p[k]
            x, y = p.get("X", pos[0]), p.get("Y", pos[1])
            r, zb, q = cdata["R"], cdata["Z"], cdata.get("Q") if cyc == 83 else None
            zc = max(cdata["init"], r) if cdata.get("init") is not None else r
            mv("rapid", [x, y, pos[2]])
            mv("rapid", [x, y, r])
            if q:
                d = r
                while d > zb + 1e-9:
                    n = max(d - q, zb)
                    mv("feed", [x, y, n])
                    d = n
                    if d > zb + 1e-9:
                        mv("rapid", [x, y, r])
                        mv("rapid", [x, y, d + 0.5])
            else:
                mv("feed", [x, y, zb])
            if cyc == 84:
                mv("feed", [x, y, r])          # the tap feeds out at the same pitch
            mv("rapid", [x, y, zc])
            continue
        if not hx:
            continue
        tgt = [p.get("X", pos[0]), p.get("Y", pos[1]), p.get("Z", pos[2])]
        if motion == 0:
            mv("rapid", tgt)
        elif motion == 1:
            mv("feed", tgt)
        else:
            cw = motion == 2
            cx, cy = pos[0] + p.get("I", 0.0), pos[1] + p.get("J", 0.0)
            r = math.hypot(pos[0] - cx, pos[1] - cy)
            a0 = math.atan2(pos[1] - cy, pos[0] - cx)
            a1 = math.atan2(tgt[1] - cy, tgt[0] - cx)
            da = (a0 - a1) if cw else (a1 - a0)
            while da <= 1e-9:
                da += 2 * math.pi
            n = max(4, int(math.ceil(r * da / chord)))
            z0 = pos[2]
            for k in range(1, n + 1):
                th = a0 - da * k / n if cw else a0 + da * k / n
                mv("feed", [cx + r * math.cos(th), cy + r * math.sin(th), z0 + (tgt[2] - z0) * k / n])
    return moves


def run_minutes(moves):
    tmin = 0.0
    last_a, last_t = None, None
    for m in moves:
        if None in m["p0"] or None in m["p1"]:
            continue
        L = math.dist(m["p0"], m["p1"])
        tmin += L / (RAPID if m["kind"] == "rapid" else max(m["f"] or 1.0, 1e-6))
        if last_a is not None and m["a"] != last_a:
            tmin += INDEX_S / 60.0
        if last_t is not None and m["t"] != last_t:
            tmin += T.ALLOW["tool_change_s"] / 60.0
        last_a, last_t = m["a"], m["t"]
    return tmin


# ----------------------------------------------------------------------------------------------------------------------
# the voxel check
# ----------------------------------------------------------------------------------------------------------------------
class Grid:
    def __init__(self, lo, hi, h):
        self.lo, self.hi, self.h = np.array(lo, float), np.array(hi, float), float(h)
        self.n = np.ceil((self.hi - self.lo) / h).astype(int)
        self.c = [self.lo[k] + (np.arange(self.n[k]) + 0.5) * h for k in range(3)]

    def zeros(self):
        return np.zeros(tuple(self.n), bool)

    def coords(self):
        return np.meshgrid(*self.c, indexing="ij")


def rot_x(deg):
    a = math.radians(deg)
    return np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])


def profile(v, d):
    """height of the tool's surface above its tip at distance d from its axis (nan outside its radius)"""
    r = v["d"] / 2.0
    out = np.full(d.shape, np.nan)
    inside = d <= r + 1e-9
    if v["shape"] in ("drill", "chamfer"):
        ang = v.get("angle", 118.0)
        out[inside] = d[inside] / math.tan(math.radians(ang / 2))
    else:
        out[inside] = 0.0
    return out


class HField:
    """lowest tool-tip surface over a machine-XY grid"""

    def __init__(self, x0, x1, y0, y1, h):
        self.x0, self.y0, self.h = x0, y0, h
        self.nx, self.ny = int(math.ceil((x1 - x0) / h)) + 1, int(math.ceil((y1 - y0) / h)) + 1
        self.H = np.full((self.nx, self.ny), np.inf)
        self.xs = x0 + np.arange(self.nx) * h
        self.ys = y0 + np.arange(self.ny) * h

    def stamp_seg(self, p0, p1, v, r_extra=0.0, dz=0.0):
        """the tool's surface swept along a straight move (split where z changes)"""
        r = v["d"] / 2.0 + r_extra
        z0, z1 = p0[2], p1[2]
        if abs(z1 - z0) > 1e-9 and math.hypot(p1[0] - p0[0], p1[1] - p0[1]) > 1e-9:
            n = max(2, int(math.ceil(max(abs(z1 - z0) / (self.h / 4), math.dist(p0[:2], p1[:2]) / self.h))))
            for k in range(n):
                a = [p0[i] + (p1[i] - p0[i]) * k / n for i in range(3)]
                b = [p0[i] + (p1[i] - p0[i]) * (k + 1) / n for i in range(3)]
                zz = min(a[2], b[2])
                self.stamp_seg((a[0], a[1], zz), (b[0], b[1], zz), v, r_extra, dz)
            return
        z = min(z0, z1) + dz
        xa, xb = min(p0[0], p1[0]) - r, max(p0[0], p1[0]) + r
        ya, yb = min(p0[1], p1[1]) - r, max(p0[1], p1[1]) + r
        i0, i1 = max(0, int(math.floor((xa - self.x0) / self.h))), min(self.nx, int(math.ceil((xb - self.x0) / self.h)) + 1)
        j0, j1 = max(0, int(math.floor((ya - self.y0) / self.h))), min(self.ny, int(math.ceil((yb - self.y0) / self.h)) + 1)
        if i0 >= i1 or j0 >= j1:
            return
        X, Y = np.meshgrid(self.xs[i0:i1], self.ys[j0:j1], indexing="ij")
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        L2 = dx * dx + dy * dy
        if L2 < 1e-12:
            d = np.hypot(X - p0[0], Y - p0[1])
        else:
            tt = np.clip(((X - p0[0]) * dx + (Y - p0[1]) * dy) / L2, 0, 1)
            d = np.hypot(X - (p0[0] + tt * dx), Y - (p0[1] + tt * dy))
        if r_extra:
            vv = dict(v, d=v["d"] + 2 * r_extra, shape="endmill")
        else:
            vv = v
        pr = profile(vv, d)
        zz = np.where(np.isnan(pr), np.inf, z + pr)
        sub = self.H[i0:i1, j0:j1]
        np.minimum(sub, zz, out=sub)

    def at(self, qx, qy):
        i = np.clip(np.round((qx - self.x0) / self.h).astype(int), 0, self.nx - 1)
        j = np.clip(np.round((qy - self.y0) / self.h).astype(int), 0, self.ny - 1)
        inside = (qx >= self.x0 - self.h) & (qx <= self.x0 + (self.nx) * self.h) & \
                 (qy >= self.y0 - self.h) & (qy <= self.y0 + (self.ny) * self.h)
        return np.where(inside, self.H[i, j], np.inf)


def batches(moves):
    """consecutive runs of the same kind, tool and A index"""
    out, cur = [], None
    for m in moves:
        if None in m["p0"] or None in m["p1"]:
            continue
        key = (m["kind"], m["t"], m["a"])
        if cur is None or cur[0] != key:
            cur = (key, [])
            out.append(cur)
        cur[1].append(m)
    return out


def simulate(text, tools_by_h, grid, start, target, mount, fixture=None, expect=None, rapid_shrink=None,
             moves=None):
    """cut `start` (bool grid in the piece's frame) with the program; compare with `target`.
    mount(P, a) -> machine coordinates (N x 3) of piece-frame points P (N x 3) with A at a degrees.
    tools_by_h: Haas number -> tool key. fixture: bool grid (carried by the rotary like the piece).
    Rapids are checked with each tool's own shape shrunk by one voxel, against the material present at the time."""
    from scipy import ndimage
    h = grid.h
    if moves is None:
        moves = interp(text)
    fix_g = fixture if fixture is not None else np.zeros(tuple(grid.n), bool)
    solid0 = start | fix_g
    ii = np.nonzero(solid0)
    flat0 = np.ravel_multi_index(ii, tuple(grid.n))
    P0 = np.stack([grid.c[k][ii[k]] for k in range(3)], 1)
    del ii
    is_mat = start.ravel()[flat0]
    is_fix = fix_g.ravel()[flat0]
    alive = np.ones(len(flat0), bool)
    cutv = np.zeros(len(flat0), bool)
    rapid_hits, holder_hits, saw_hits = [], [], []
    rshrink = h if rapid_shrink is None else rapid_shrink
    qcache = {}

    for (kind, t, a), mvs in batches(moves):
        key = tools_by_h[t]
        v = tool(key)
        if a not in qcache:
            qcache[a] = mount(P0, a)
        Qa = qcache[a]
        pts = np.array([m["p0"] for m in mvs] + [m["p1"] for m in mvs], float)
        reach_r = max(v["d"] / 2.0, HOLDER_D / 2.0 if v["shape"] != "saw" else v["d"] / 2.0) + 2 * h + 1.0
        box = (Qa[:, 0] >= pts[:, 0].min() - reach_r) & (Qa[:, 0] <= pts[:, 0].max() + reach_r) & \
              (Qa[:, 1] >= pts[:, 1].min() - reach_r) & (Qa[:, 1] <= pts[:, 1].max() + reach_r)
        if v["shape"] == "saw":
            box &= (Qa[:, 2] >= pts[:, 2].min() - v["nut_h"] - 2 * h)
        else:
            box &= (Qa[:, 2] >= pts[:, 2].min() - 2 * h)
        sel = np.flatnonzero(alive & box)
        if sel.size == 0:
            continue
        Q = Qa[sel]
        x0, x1 = Q[:, 0].min() - 2, Q[:, 0].max() + 2
        y0, y1 = Q[:, 1].min() - 2, Q[:, 1].max() + 2
        if v["shape"] == "saw":
            hit_cut, hit_hub, hit_nut = saw_pass(mvs, v, Q, h)
            if kind == "rapid":
                hit = hit_cut | hit_hub | hit_nut
                if hit.any():
                    rapid_hits.append(dict(tool=t, a=a, voxels=int(hit.sum()),
                                           at=[round(c, 2) for c in mvs[0]["p0"]]))
                continue
            cut = sel[hit_cut]
            if (hit_hub | hit_nut).any():
                saw_hits.append(dict(tool=t, a=a, voxels=int((hit_hub | hit_nut).sum()),
                                     hub=int(hit_hub.sum()), nut=int(hit_nut.sum())))
        else:
            hf = HField(x0, x1, y0, y1, h / 2)
            vr = dict(v, d=max(v["d"] - 2 * rshrink, 0.05)) if kind == "rapid" else v
            for m in mvs:
                hf.stamp_seg(m["p0"], m["p1"], vr)
            reach = Q[:, 2] >= hf.at(Q[:, 0], Q[:, 1]) + (rshrink if kind == "rapid" else 0.0)
            if kind == "rapid":
                if reach.any():
                    rapid_hits.append(dict(tool=t, a=a, voxels=int(reach.sum()),
                                           at=[round(c, 2) for c in mvs[0]["p0"]]))
                continue
            cut = sel[reach]
            # the holder: a HOLDER_D disc from the stick-out up, along the same moves
            hh = HField(x0, x1, y0, y1, h)
            for m in mvs:
                hh.stamp_seg(m["p0"], m["p1"], dict(v, d=HOLDER_D, shape="endmill"), dz=v["length"])
            hhit = Q[:, 2] >= hh.at(Q[:, 0], Q[:, 1]) + h
            if hhit.any():
                holder_hits.append(dict(tool=t, a=a, voxels=int(hhit.sum())))
        cutv[cut] = True
        alive[cut] = False

    removed = np.zeros(int(np.prod(grid.n)), bool)
    removed[flat0[cutv & is_mat]] = True
    fixcut = int((cutv & is_fix).sum())
    mat = start.ravel() & ~removed
    start_f, target_f = start.ravel(), target.ravel()
    vox = h ** 3 / 1000.0
    gouge = (removed & target_f).reshape(grid.n)
    left = (mat & ~target_f).reshape(grid.n)
    gd = ndimage.distance_transform_edt(gouge, sampling=h) if gouge.any() else np.zeros(1)
    ld = ndimage.distance_transform_edt(left, sampling=h) if left.any() else np.zeros(1)
    deep_g = gouge & (gd > 1.01 * h) if gouge.any() else gouge
    thick_l = left & (ld > 1.01 * h) if left.any() else left
    to_remove = start_f & ~target_f
    res = dict(res_mm=round(h, 3), box=[round(float(c), 2) for c in list(grid.lo) + list(grid.hi)],
               removed_pct=round(100.0 * (removed & to_remove).sum() / max(to_remove.sum(), 1), 1),
               to_remove_cm3=round(float(to_remove.sum() * vox), 4),
               gouge_cm3=round(float(gouge.sum() * vox), 4), gouge_deep_cm3=round(float(deep_g.sum() * vox), 4),
               gouge_max_mm=round(float(gd.max()), 2), left_cm3=round(float(left.sum() * vox), 4),
               left_thick_cm3=round(float(thick_l.sum() * vox), 4), left_max_mm=round(float(ld.max()), 2),
               rapid_hits=rapid_hits, holder_hits=holder_hits, saw_arbor_hits=saw_hits,
               fixture_cut_cm3=round(fixcut * vox, 4), run_min=round(run_minutes(moves), 2),
               expect=expect or "")
    res["gouge_at"] = clusters(deep_g, grid, gd)
    res["left_at"] = clusters(thick_l, grid, ld)
    final = mat.reshape(grid.n)
    return res, final, moves


def saw_pass(mvs, v, Q, h):
    """voxels a slitting saw's blade cuts, and those its arbor collar (above) and screw head (below) touch, over a
    run of moves at one A index. The programmed point is the blade's lower face on the arbor's axis."""
    R, w = v["d"] / 2.0, v["w"]
    rh, rn, nh = v["hub_d"] / 2.0, v["nut_d"] / 2.0, v["nut_h"]
    cut = np.zeros(len(Q), bool)
    hub = np.zeros(len(Q), bool)
    nut = np.zeros(len(Q), bool)
    for m in mvs:
        p0, p1 = m["p0"], m["p1"]
        if abs(p0[2] - p1[2]) > 1e-6:
            # a saw only moves in XY while cutting; a Z move with the blade in material is a crash: count it as hub
            zlo, zhi = min(p0[2], p1[2]), max(p0[2], p1[2]) + w
            d = np.hypot(Q[:, 0] - p0[0], Q[:, 1] - p0[1])
            near = (d <= R) & (Q[:, 2] >= zlo - nh) & (Q[:, 2] <= zhi)
            hub |= near
            continue
        z = p0[2]
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        L2 = dx * dx + dy * dy
        if L2 < 1e-12:
            d = np.hypot(Q[:, 0] - p0[0], Q[:, 1] - p0[1])
        else:
            tt = np.clip(((Q[:, 0] - p0[0]) * dx + (Q[:, 1] - p0[1]) * dy) / L2, 0, 1)
            d = np.hypot(Q[:, 0] - (p0[0] + tt * dx), Q[:, 1] - (p0[1] + tt * dy))
        zq = Q[:, 2]
        cut |= (d <= R) & (zq >= z - 1e-9) & (zq <= z + w + 1e-9)
        hub |= (d <= rh - h) & (zq > z + w + h)
        nut |= (d <= rn - h) & (zq < z - h) & (zq >= z - nh)
    return cut, hub, nut


def clusters(mask, g, depth, n=6):
    from scipy import ndimage
    if not mask.any():
        return []
    lab, k = ndimage.label(mask)
    sizes = ndimage.sum(mask, lab, range(1, k + 1))
    objs = ndimage.find_objects(lab)
    out = []
    for i in np.argsort(sizes)[::-1][:n]:
        sl = objs[i]
        bb = [round(float(g.c[a][sl[a].start]), 2) for a in range(3)] + \
             [round(float(g.c[a][sl[a].stop - 1]), 2) for a in range(3)]
        out.append(dict(cm3=round(float(sizes[i]) * g.h ** 3 / 1000, 4), bbox=bb,
                        max_mm=round(float(depth[lab == i + 1].max()), 2)))
    return out


# ----------------------------------------------------------------------------------------------------------------------
# shapes on the grid (piece frame)
# ----------------------------------------------------------------------------------------------------------------------
def stl_mask(path, grid):
    import camotics_sim as CS
    return CS.voxelize(CS.read_stl(str(path)), grid)


def cyl_mask(grid, p0, u, r, length, X=None):
    """voxels within r of the segment p0 -> p0 + u * length"""
    if X is None:
        X = grid.coords()
    u = np.asarray(u, float) / np.linalg.norm(u)
    dx, dy, dz = X[0] - p0[0], X[1] - p0[1], X[2] - p0[2]
    s = dx * u[0] + dy * u[1] + dz * u[2]
    px, py, pz = dx - s * u[0], dy - s * u[1], dz - s * u[2]
    return (s >= 0) & (s <= length) & (px * px + py * py + pz * pz <= r * r)


def cone_mask(grid, apex, u, r, angle, X=None):
    """a drill point: the cone of half-angle angle/2 from apex back along -u, to radius r"""
    if X is None:
        X = grid.coords()
    u = np.asarray(u, float) / np.linalg.norm(u)
    dx, dy, dz = X[0] - apex[0], X[1] - apex[1], X[2] - apex[2]
    s = -(dx * u[0] + dy * u[1] + dz * u[2])               # distance back from the apex
    px, py, pz = dx + s * u[0], dy + s * u[1], dz + s * u[2]
    rr = np.sqrt(px * px + py * py + pz * pz)
    return (s >= 0) & (rr <= np.minimum(r, s * math.tan(math.radians(angle / 2))))


# ----------------------------------------------------------------------------------------------------------------------
# backplots
# ----------------------------------------------------------------------------------------------------------------------
def backplot(path, title, moves, grid, final, target, mount, gouge=None, fixture=None, unroll=None, top_axis=2):
    """the program's moves in machine coordinates (one color per A index) beside the result in the piece's frame:
    unrolled (phi along, z up) for a round piece's wall unroll = (r_in, r_out), or seen along the piece's top_axis"""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axs = plt.subplots(1, 3, figsize=(16, 5.2), gridspec_kw=dict(width_ratios=[1.2, 0.8, 1.3]))
    a_vals = sorted({m["a"] for m in moves})
    cmap = plt.get_cmap("tab10")
    for ax, view in zip(axs[:2], ("xy", "yz")):
        i, j = (0, 1) if view == "xy" else (1, 2)
        for m in moves:
            if None in m["p0"] or None in m["p1"] or max(m["p0"][2], m["p1"][2]) >= 400.0:
                continue
            col = cmap(a_vals.index(m["a"]) % 10)
            ax.plot([m["p0"][i], m["p1"][i]], [m["p0"][j], m["p1"][j]], ls=":" if m["kind"] == "rapid" else "-",
                    lw=0.5 if m["kind"] == "rapid" else 1.2, color=col if m["kind"] == "feed" else "0.6")
        ax.set_aspect("equal")
        ax.set_xlabel("machine %s (mm)" % "XYZ"[i])
        ax.set_ylabel("machine %s (mm)" % "XYZ"[j])
        ax.set_title("toolpath, %s view (G54; solid feed, dotted rapid;\ntool changes at Z home not drawn)"
                     % view.upper(), fontsize=9)
    for k, a in enumerate(a_vals):
        axs[0].plot([], [], color=cmap(k % 10), label="A %g" % a)
    axs[0].legend(fontsize=7, loc="best")
    ax = axs[2]
    deep = None
    if gouge is not None and gouge.any():
        from scipy import ndimage
        gd = ndimage.distance_transform_edt(gouge, sampling=grid.h)
        deep = gouge & (gd > 1.01 * grid.h)
    left = final & ~target
    if unroll:
        ri, ro = unroll
        X = grid.coords()
        rr = np.hypot(X[0], X[1])
        band = (rr >= ri - grid.h) & (rr <= ro + grid.h)
        ph = np.degrees(np.arctan2(X[1], X[0]))
        nb = int(360 / max(grid.h / ro * 180 / math.pi, 0.25))
        zb = np.clip(((X[2] - grid.lo[2]) / grid.h).astype(int), 0, grid.n[2] - 1)
        pb = np.clip(((ph + 180.0) / 360.0 * nb).astype(int), 0, nb - 1)
        img = np.zeros((grid.n[2], nb, 3))
        tgt = np.zeros((grid.n[2], nb), bool)
        fin = np.zeros((grid.n[2], nb), bool)
        lf = np.zeros((grid.n[2], nb), bool)
        tgt[zb[band & target], pb[band & target]] = True
        fin[zb[band & final], pb[band & final]] = True
        lf[zb[band & left], pb[band & left]] = True
        img[fin] = (0.75, 0.75, 0.78)
        img[lf] = (0.95, 0.6, 0.2)
        if deep is not None:
            dg = np.zeros((grid.n[2], nb), bool)
            dg[zb[band & deep], pb[band & deep]] = True
            img[dg] = (0.9, 0.1, 0.1)
        ax.imshow(img[::-1], extent=[-180, 180, grid.lo[2], grid.hi[2]], aspect="auto")
        ax.set_xlabel("phi (deg, from the piece's +x toward +y)")
        ax.set_ylabel("piece z (mm)")
        ax.set_title("result: the wall r %.1f-%.1f unrolled\n(gray metal, orange left, red gouge deeper than a voxel)"
                     % (ri, ro), fontsize=9)
    else:
        proj = lambda m: m.any(axis=top_axis).T
        ii = [k for k in range(3) if k != top_axis]
        img = np.zeros((grid.n[ii[1]], grid.n[ii[0]], 3))
        if fixture is not None:
            img[proj(fixture)] = (0.6, 0.75, 0.95)
        img[proj(final)] = (0.75, 0.75, 0.78)
        img[proj(left)] = (0.95, 0.6, 0.2)
        if deep is not None:
            img[proj(deep)] = (0.9, 0.1, 0.1)
        ax.imshow(img[::-1], extent=[grid.lo[ii[0]], grid.hi[ii[0]], grid.lo[ii[1]], grid.hi[ii[1]]])
        ax.set_xlabel("piece %s (mm)" % "xyz"[ii[0]])
        ax.set_ylabel("piece %s (mm)" % "xyz"[ii[1]])
        ax.set_title("result seen along the piece's %s\n(gray piece, blue fixture, orange left, red gouge)"
                     % "xyz"[top_axis], fontsize=9)
    fig.suptitle(title, fontsize=10)
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)
