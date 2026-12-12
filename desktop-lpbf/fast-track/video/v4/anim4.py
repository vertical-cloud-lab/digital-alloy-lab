"""Version 4 of the fast-track progression video (#363): the assembly, drawn step by step from procedure.yaml.

    python anim4.py plan [N ...]         # the timeline of chapters N (default all) -> out/timeline.json
    python anim4.py stills N [k]         # k stills spread over chapter N -> $FT_VIDEO/stills/chN-*.png
    python anim4.py render N             # chapter N -> $FT_VIDEO/ch/chN.mp4

Every chapter is generated from the procedure's steps, in its order, after check_procedure.gate() passes:

  * boxes arrive see-through, on their mock-schedule days, with their parts inside; OSH Cut's flat parts are picked
    up in Spanish Fork on their ship day (Sterling's follow-up of 2026-12-12), not shipped;
  * each box is cut open, the packing comes out, and each part is set on a staging table; fasteners stay in bags;
  * each part is carried from its staging place to the machine: lifted, carried, lowered along a clear approach;
  * a table build (a module) is first laid out exploded on the assembly table, put together part by part with its
    fasteners, then carried to the machine as one;
  * every fastener goes in on screen with its tool: a T-nut drops into the slot and turns 90 degrees; a screw is
    started by hand, then driven with the hex key, driver or wrench, turning as it advances. The first of each kind
    in a chapter is shown in full, the rest faster, none skipped;
  * cables, hoses and tubes are laid from one end to the other;
  * the camera is a person's at the bench: about eye height, close to the work, held still for each shot and cut
    between shots; whatever is between it and the work is drawn see-through;
  * the step is named on screen, and the panel says what the part is, who makes it, why it sits there, the tool and
    the fasteners, with the date and the spend from the mock order schedule.
"""
from __future__ import annotations

import bisect
import collections
import csv
import datetime as dt
import json
import math
import os
import re
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import units4 as U  # noqa: E402

FT = U.FT
OUT = HERE / "out"
SCR = U.SCRATCH
FPS = 30
W3, H3, WP = 1440, 1080, 480
import ft_model as M  # noqa: E402

BENCH_Z = float(M.P["bench_z"])
FLOOR_Z = BENCH_Z - 914.4
TABLE_H = 760.0
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
STAGES = ["S1", "S2", "FT-0", "FT-1", "FT-1T3", "FT-1V"]
PREV = {"S1": None, "S2": "S1", "FT-0": "S2", "FT-1": "FT-0", "FT-1T3": "FT-1", "FT-1V": "FT-1T3"}

CHAPTERS = [
    dict(n=0, title="Day 0: the orders go out", stage=None),
    dict(n=1, title="S1: the boxes arrive and are unpacked", stage="S1", part="arrive"),
    dict(n=2, title="S1: the frame, from bare extrusion", stage="S1", part="frame"),
    dict(n=3, title="S1: the laser, the cabinet and the optics", stage="S1", part="rest"),
    dict(n=4, title="S2: the box closed around the beam", stage="S2", part="all"),
    dict(n=5, title="FT-0: the cassette, the gas and the first tracks", stage="FT-0", part="all"),
    dict(n=6, title="FT-1: the piston, the recoater and the first coupons", stage="FT-1", part="all"),
    dict(n=7, title="FT-1T3: the three-bar plate", stage="FT-1T3", part="all"),
    dict(n=8, title="FT-1V: the same cassette in a vacuum cube", stage="FT-1V", part="all"),
    dict(n=9, title="Milestones, and what the fast track cost", stage=None),
]
FRAME_SECTIONS = ("frame", "level")

# room layout (mm): the bench is x -860..640, y -360..430; the argon stand and the pump reach x -1354 on the left
TABLES = dict(A=(1000.0, 2830.0, -760.0, 0.0), B=(1000.0, 2830.0, 200.0, 960.0), W=(-2450.0, -1230.0, -1900.0, -1140.0))
FLOOR_STAGE = (1000.0, 2830.0, 1100.0, 2250.0)            # big parts stand on the floor behind table B
DROP = (3050.0, 4300.0, -2300.0, 2300.0)                  # where the boxes are delivered (and the pickup set down)
SHELF = np.array([4300.0, 2300.0, FLOOR_Z + 1200.0])      # where parts not in a stage go back to

# timing (s)
V_CARRY = 1100.0
T_CARRY = (1.0, 2.4)
T_HOLD = 0.5
SCREW_FULL = dict(fly=0.6, start=0.9, tool=0.5, drive=1.6, out=0.5)
SCREW_FAST = dict(fly=0.22, start=0.18, tool=0.12, drive=0.4, out=0.12)
TNUT_FULL = dict(drop=0.7, turn=0.6)
TNUT_FAST = dict(drop=0.25, turn=0.2)
SHELF_TOP = FLOOR_Z + 165.0     # the staging tables' lower shelf (table_mesh)
SHELF_CLEAR = TABLE_H - 30.0 - 165.0 - 40.0   # what fits under the top, with a hand's room
SHOT_MIN = 6.0
SHOT_MAX = 26.0


from anim4_text import us_spelling  # noqa: E402  (shared with procedure_md.py and qa_order.py)


# ------------------------------------------------------------------------------------------------ poses and tracks
def rot_matrix(axis, deg):
    a = np.asarray(axis, float)
    a = a / (np.linalg.norm(a) + 1e-12)
    th = math.radians(deg)
    c, s = math.cos(th), math.sin(th)
    x, y, z = a
    return np.array([[c + x * x * (1 - c), x * y * (1 - c) - z * s, x * z * (1 - c) + y * s],
                     [y * x * (1 - c) + z * s, c + y * y * (1 - c), y * z * (1 - c) - x * s],
                     [z * x * (1 - c) - y * s, z * y * (1 - c) + x * s, c + z * z * (1 - c)]])


def ease(s):
    s = min(max(s, 0.0), 1.0)
    return s * s * (3 - 2 * s)


def poly_at(P, e):
    P = np.asarray(P, float)
    if len(P) == 1:
        return P[0].copy()
    seg = np.linalg.norm(np.diff(P, axis=0), axis=1)
    L = float(seg.sum())
    if L < 1e-9:
        return P[-1].copy()
    target, acc = e * L, 0.0
    for i, l in enumerate(seg):
        if acc + l >= target - 1e-9:
            f = (target - acc) / max(l, 1e-9)
            return P[i] + (P[i + 1] - P[i]) * f
        acc += l
    return P[-1].copy()


def _touch(a, b, tol=3.0):
    return bool(np.all(a[0] <= b[1] + tol) and np.all(a[1] >= b[0] - tol))


def settle_group(offs, boxes, z0, tol=40.0):
    """Set down, in place, the clusters of touching pieces of a staged group that don't reach its base z0: each
    cluster drops until one of its pieces rests on another piece of the group, or on z0. offs: {name: offset};
    boxes: {name: (lo, hi)} before the offset."""
    bx = {n: [np.asarray(b[0], float) + offs[n], np.asarray(b[1], float) + offs[n]] for n, b in boxes.items()}
    names = list(bx)
    comp, k = {}, 0
    for n in names:                                   # clusters of touching pieces
        if n in comp:
            continue
        stack = [n]
        comp[n] = k
        while stack:
            m = stack.pop()
            for o in names:
                if o not in comp and _touch(bx[m], bx[o]):
                    comp[o] = k
                    stack.append(o)
        k += 1
    clusters = sorted(({n for n in names if comp[n] == c} for c in range(k)), key=lambda c: min(bx[n][0][2] for n in c))
    for c in clusters:
        if min(bx[n][0][2] for n in c) - z0 < tol:
            continue
        gap = 1e9
        for n in c:
            lo, hi = bx[n]
            under = [bx[o][1][2] for o in names if o not in c and bx[o][1][2] <= lo[2] + 3.0
                     and bx[o][0][0] < hi[0] and bx[o][1][0] > lo[0] and bx[o][0][1] < hi[1] and bx[o][1][1] > lo[1]]
            gap = min(gap, lo[2] - max([z0] + under))
        dz = np.array([0.0, 0.0, -gap])
        for n in c:
            offs[n] = offs[n] + dz
            bx[n] = [bx[n][0] + dz, bx[n][1] + dz]
    return offs


class Track:
    """An item's pose over a chapter: an offset (mm) and a turn (deg) about the item's own axis through its center,
    moved by segments; shown from `show` (None: from the start) until `hide` (None: to the end)."""

    def __init__(self, off0=(0, 0, 0), deg0=0.0, show=None):
        self.segs = []
        self.t0s = []
        self.off0 = np.asarray(off0, float)
        self.deg0 = float(deg0)
        self.show = show
        self.hide = None
        self.lay = None          # (t0, t1): a line laid from one end
        self.op = []             # (t0, t1, op0, op1): opacity ramps (boxes, packing)

    def move(self, t0, t1, path, deg=None, ease_=True):
        """path: offsets the item passes through (the first is where it is at t0); deg: (deg0, deg1) or None."""
        self.segs.append((t0, t1, np.asarray(path, float), deg, ease_))
        self.segs.sort(key=lambda s: s[0])
        self.t0s = [s[0] for s in self.segs]

    def last_t(self):
        return max([s[1] for s in self.segs] + [self.show or 0.0] + [o[1] for o in self.op]
                   + ([self.lay[1]] if self.lay else []))

    def busy(self, t0, t1):
        """does anything about it change in [t0, t1)?"""
        for s in self.segs:
            if s[0] < t1 and s[1] > t0:
                return True
        for o in self.op:
            if o[0] < t1 and o[1] > t0:
                return True
        if self.lay and self.lay[0] < t1 and self.lay[1] > t0:
            return True
        for x in (self.show, self.hide):
            if x is not None and t0 < x < t1:
                return True
        return False

    def state(self, t):
        """-> (visible, offset, deg)"""
        if self.show is not None and t < self.show:
            return False, self.off0, self.deg0
        if self.hide is not None and t >= self.hide:
            return False, self.off0, self.deg0
        if not self.segs:
            return True, self.off0, self.deg0
        k = bisect.bisect_right(self.t0s, t) - 1
        if k < 0:
            s = self.segs[0]
            return True, s[2][0], (s[3][0] if s[3] else self.deg0)
        t0, t1, P, deg, ez = self.segs[k]
        if t >= t1:
            return True, P[-1], (deg[1] if deg else self._deg_before(k))
        s = (t - t0) / max(t1 - t0, 1e-9)
        e = ease(s) if ez else s
        off = poly_at(P, e)
        d = (deg[0] + (deg[1] - deg[0]) * s) if deg else self._deg_before(k)
        return True, off, d

    def _deg_before(self, k):
        for j in range(k - 1, -1, -1):
            if self.segs[j][3]:
                return self.segs[j][3][1]
        return self.deg0

    def end_off(self):
        return self.segs[-1][2][-1] if self.segs else self.off0

    def opacity(self, t, base):
        val = base
        for t0, t1, a, b in sorted(self.op):
            if t >= t1:
                val = b
            elif t >= t0:
                return a + (b - a) * (t - t0) / max(t1 - t0, 1e-9)
        return val

    def lay_frac(self, t):
        if self.lay is None:
            return 1.0
        t0, t1 = self.lay
        return min(max((t - t0) / max(t1 - t0, 1e-9), 0.0), 1.0)


# ------------------------------------------------------------------------------------------------ data
def procedure():
    return yaml.safe_load(open(HERE / "procedure.yaml"))["steps"]


def _date(s):
    return dt.date.fromisoformat(s.strip()[:10])


def day_txt(d):
    return f"{d:%a %b} {d.day}, {d.year}"


def money(v):
    v = float(v)
    if v < 250:
        return "under $250"
    return f"${int(round(v / 500.0) * 500):,}"


def flat_ids():
    """MK ids OSH Cut cuts (flat/README.md): '(OSH Cut)' in the row."""
    out = set()
    for line in open(FT / "flat" / "README.md"):
        m = re.match(r"\| (MK-\d+)[a-z]? ", line)
        if m and "(OSH Cut)" in line:
            out.add(m.group(1))
    return out


def boxes():
    """orders/out/boxes.csv, plus OSH Cut's flat set picked up in Spanish Fork (ordered Mon Dec 14 at Priority Rush:
    ready on its ship day, Wed Dec 16, no transit; Standard would be Fri Dec 18), plus the shop's machined parts."""
    rows = list(csv.DictReader(open(FT / "orders" / "out" / "boxes.csv")))
    for r in rows:
        r["pickup"] = ""
    rows.append(dict(n="osh", vendor="OSH Cut, Spanish Fork (picked up)", channel="PCard", order_date="2026-12-14",
                     out_date="2026-12-14", ship_date="2026-12-16", arrival_date="2026-12-16", arrival_late="2026-12-18",
                     first_stage="S1", stages="S1 S2 FT-0 FT-1 FT-1T3", ids="MK-flat",
                     items="the flat set: laser-cut, bent, tapped and countersunk plates (flat/README.md)",
                     cost_low="1576", cost_high="2286", cost="$1,500-2,500", pickup="1"))
    rows.append(dict(n="shop", vendor="The shop: machined parts", channel="shop", order_date="2026-12-14",
                     out_date="2026-12-14", ship_date="2026-12-18", arrival_date="2026-12-18", arrival_late="2026-12-18",
                     first_stage="S1", stages="S1 S2 FT-0 FT-1 FT-1T3 FT-1V", ids="MK-machined",
                     items="parts that stay machined (flat/README.md)", cost_low="0", cost_high="0", cost="stock",
                     pickup="shop"))
    for r in rows:
        r["arr"] = _date(r["arrival_date"])
        r["ids_l"] = r["ids"].split()
        try:
            r["mid"] = (float(r["cost_low"] or 0) + float(r["cost_high"] or 0)) / 2
        except ValueError:
            r["mid"] = 0.0
    return rows


BOXES = boxes()
BOX = {r["n"]: r for r in BOXES}
STAGE_ROWS = {r["stage"]: r for r in csv.DictReader(open(FT / "orders" / "out" / "stages.csv"))}
FLAT = flat_ids()
DAY0 = min(_date(r["order_date"]) for r in BOXES)


def stage_start(st):
    return _date(STAGE_ROWS[st]["start"])


def box_of(u):
    pid = (u.get("pid") or "").strip()
    if not pid:
        return None
    if pid.startswith("MK-"):
        return "osh" if pid.split()[0] in FLAT else "shop"
    for r in BOXES:
        if pid in r["ids_l"] or any(pid.startswith(i + " ") for i in r["ids_l"]):
            return r["n"]
    return None


# ------------------------------------------------------------------------------------------------ meshes
def _box(x0, x1, y0, y1, z0, z1):
    V = np.array([[x0, y0, z0], [x1, y0, z0], [x1, y1, z0], [x0, y1, z0],
                  [x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]], np.float32)
    F = np.array([[0, 2, 1], [0, 3, 2], [4, 5, 6], [4, 6, 7], [0, 1, 5], [0, 5, 4], [1, 2, 6], [1, 6, 5],
                  [2, 3, 7], [2, 7, 6], [3, 0, 4], [3, 4, 7]], np.int32)
    return V, F


def _merge(ms):
    Vs, Fs, n = [], [], 0
    for V, F in ms:
        Vs.append(np.asarray(V, np.float32))
        Fs.append(np.asarray(F, np.int32) + n)
        n += len(V)
    return np.vstack(Vs), np.vstack(Fs)


def table_mesh(x0, x1, y0, y1, h=TABLE_H):
    z1 = FLOOR_Z + h
    parts = [_box(x0, x1, y0, y1, z1 - 30, z1)]
    for x in (x0 + 40, x1 - 40):
        for y in (y0 + 40, y1 - 40):
            parts.append(_box(x - 20, x + 20, y - 20, y + 20, FLOOR_Z, z1 - 30))
    parts.append(_box(x0 + 40, x1 - 40, y0 + 40, y1 - 40, FLOOR_Z + 150, FLOOR_Z + 165))
    return _merge(parts)


def room_items():
    out = []
    V, F = _box(-2600, 5200, -2400, 2400, FLOOR_Z - 20, FLOOR_Z)
    out.append(dict(name="Room: floor", V=V, F=F, color="#d9dcdf", kind="room"))
    V, F = _box(-2600, 5200, 2400, 2420, FLOOR_Z, FLOOR_Z + 2700)
    out.append(dict(name="Room: back wall", V=V, F=F, color="#eef0f2", kind="room"))
    V, F = _box(-2620, -2600, -2400, 2420, FLOOR_Z, FLOOR_Z + 2700)
    out.append(dict(name="Room: left wall", V=V, F=F, color="#e6e9ec", kind="room"))
    legs = []
    for x in (-830, 610):
        for y in (-330, 400):
            legs.append(_box(x - 25, x + 25, y - 25, y + 25, FLOOR_Z, BENCH_Z - 40))
    V, F = _merge(legs)
    out.append(dict(name="Room: bench legs", V=V, F=F, color="#6d7378", kind="room"))
    for k, (x0, x1, y0, y1) in TABLES.items():
        V, F = table_mesh(x0, x1, y0, y1)
        out.append(dict(name=f"Room: {'assembly' if k == 'W' else 'staging'} table {k}", V=V, F=F,
                        color="#b9a37b" if k != "W" else "#a8916a", kind="room"))
    return out


def tool_mesh(kind, size=4.0):
    """[(V, F, color)] of a hand tool in its own frame: tip at the origin, working axis along +z (out of the work)."""
    import pyvista as pv
    parts = []
    if kind == "hexkey":
        r = max(size, 1.5) / 1.6
        L1, L2 = 55.0 + 9 * size, 22.0 + 4 * size
        parts = [(pv.Cylinder(center=(0, 0, L1 / 2), direction=(0, 0, 1), radius=r, height=L1, resolution=6), "#30343b"),
                 (pv.Cylinder(center=(L2 / 2, 0, L1), direction=(1, 0, 0), radius=r, height=L2, resolution=6), "#30343b")]
    elif kind == "driver":
        parts = [(pv.Cylinder(center=(0, 0, 45), direction=(0, 0, 1), radius=2.8, height=90, resolution=10), "#a7adb3"),
                 (pv.Cylinder(center=(0, 0, 140), direction=(0, 0, 1), radius=14, height=100, resolution=14), "#c0392b")]
    elif kind == "wrench":
        s = max(size, 4.0)
        parts = [(pv.Cylinder(center=(0, 0, 4), direction=(0, 0, 1), radius=s * 1.25, height=8, resolution=12), "#a7adb3"),
                 (pv.Box(bounds=(-4.5, 4.5, s, s + 12 * s + 60, 0, 7)), "#a7adb3")]
    elif kind == "torque":
        parts = [(pv.Cylinder(center=(0, 0, 9), direction=(0, 0, 1), radius=13, height=18, resolution=14), "#5d6670"),
                 (pv.Box(bounds=(-6, 6, 0, 330, 11, 23)), "#5d6670"), (pv.Box(bounds=(-9, 9, 240, 330, 8, 26)), "#1f2328")]
    elif kind == "cutter":
        parts = [(pv.Box(bounds=(-9, 9, -6, 6, 0, 110)), "#f1c40f"), (pv.Box(bounds=(-1, 1, -4, 4, -14, 0)), "#bdc3c7")]
    elif kind == "level":
        parts = [(pv.Box(bounds=(-305, 305, -14, 14, 0, 62)), "#f1c40f"), (pv.Box(bounds=(-32, 32, -15, 15, 22, 42)), "#27ae60")]
    elif kind == "square":
        parts = [(pv.Box(bounds=(0, 305, -1.5, 1.5, 0, 30)), "#b2bec3"), (pv.Box(bounds=(0, 6, -1.5, 1.5, 0, 205)), "#b2bec3")]
    elif kind == "tape":
        parts = [(pv.Box(bounds=(-36, 36, -36, 36, 0, 30)), "#e67e22"), (pv.Box(bounds=(36, 1000, -9, 9, 0, 1.2)), "#f1c40f")]
    elif kind == "riveter":
        parts = [(pv.Cylinder(center=(0, 0, 40), direction=(0, 0, 1), radius=7, height=80), "#7f8c8d"),
                 (pv.Box(bounds=(-6, 6, 0, 160, 70, 86)), "#c0392b")]
    out = []
    for m, c in parts:
        m = m.triangulate()
        out.append((np.asarray(m.points, np.float32), np.asarray(m.faces).reshape(-1, 4)[:, 1:].astype(np.int32), c))
    return out


def tool_of(tool):
    t = (tool or "").lower()
    if "torque" in t:
        return "torque", 6.0
    if "hex key" in t:
        m = re.search(r"([\d.]+) mm", t)
        if m:
            return "hexkey", float(m.group(1))
        m = re.search(r"(\d+)/(\d+) in", t)
        return "hexkey", (25.4 * int(m.group(1)) / int(m.group(2))) if m else 4.0
    if "phillips" in t or "driver" in t or "#2" in t:
        return "driver", 5.0
    if "wrench" in t or "socket" in t or "spanner" in t:
        m = re.search(r"([\d.]+) mm", t)
        m2 = re.search(r"(\d+)/(\d+) in", t)
        return "wrench", (float(m.group(1)) / 2 if m else (25.4 * int(m2.group(1)) / int(m2.group(2)) / 2 if m2 else 7.0))
    if "riveter" in t or "rivet" in t:
        return "riveter", 3.0
    return None, 0.0


def frame_from_axis(a):
    """3x3 whose columns are a right-handed frame with its z along a."""
    a = np.asarray(a, float)
    a = a / (np.linalg.norm(a) + 1e-12)
    ref = np.array([0, 0, 1.0]) if abs(a[2]) < 0.9 else np.array([1.0, 0, 0])
    x = np.cross(ref, a)
    x /= np.linalg.norm(x) + 1e-12
    y = np.cross(a, x)
    return np.c_[x, y, a]


# ------------------------------------------------------------------------------------------------ items
GRAY = np.array([0.62, 0.64, 0.66])


def hex_rgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)])


class Item:
    """Anything drawn: a model unit, a room part, a box, a bag, packing. Its pose comes from its track (None: static)."""

    def __init__(self, name, V, F, color, kind, opacity=1.0, unit=None, axis=None, label=None):
        self.name = name
        self.V = np.asarray(V, np.float32)
        self.F = np.asarray(F, np.int32)
        self.color = color
        self.rgb = hex_rgb(color) if isinstance(color, str) else np.asarray(color, float)
        self.kind = kind
        self.opacity = opacity
        self.unit = unit
        self.lo = self.V.min(0).astype(float)
        self.hi = self.V.max(0).astype(float)
        self.c = (self.lo + self.hi) / 2
        self.axis = axis                   # turning axis (screws, T-nuts, members laid down) or None
        self.track = None
        self.label = label or name
        self.lay_order = None              # per-face reveal order (lines)
        self.mute = 0.5                    # how far toward gray when it is not the work

    def matrix(self, off, deg):
        Mx = np.eye(4)
        if self.axis is not None and abs(deg) > 1e-6:
            R = rot_matrix(self.axis, deg)
            Mx[:3, :3] = R
            Mx[:3, 3] = self.c + off - R @ self.c
        else:
            Mx[:3, 3] = off
        return Mx

    def world_box(self, off=None, deg=0.0):
        off = np.zeros(3) if off is None else np.asarray(off)
        if self.axis is not None and abs(deg) > 1e-6:
            Mx = self.matrix(off, deg)
            P = np.array([[x, y, z] for x in (self.lo[0], self.hi[0]) for y in (self.lo[1], self.hi[1])
                          for z in (self.lo[2], self.hi[2])])
            W = P @ Mx[:3, :3].T + Mx[:3, 3]
            return W.min(0), W.max(0)
        return self.lo + off, self.hi + off


CACHE_STATIC = os.environ.get("FT_CACHE_STATIC", "1") == "1"   # draw each shot's static scene once (layered)
SIMPLIFY_ABOVE = 4000          # triangles: bigger meshes are simplified for the software renderer (1.8M -> ~0.6M in
                               # FT-1V, mostly the heater leads' tubes), which is triangle-bound


def simplify(V, F, kind):
    """A mesh over SIMPLIFY_ABOVE triangles, decimated (quadric): lines to ~15 %, parts to ~40 %, never below the
    threshold. Deterministic, so every chapter draws the same mesh."""
    n = len(F)
    if n <= SIMPLIFY_ABOVE:
        return V, F
    import pyvista as pv
    keep = max(SIMPLIFY_ABOVE / n, 0.15 if kind == "line" else 0.4)
    try:
        m = pv.PolyData(np.asarray(V, np.float32), faces_vtk(np.asarray(F))).clean(tolerance=1e-6)
        m = pv.PolyData(m.points, m.faces)          # polygons only: clean() turns slivers into lines
        if not m.is_all_triangles:
            m = m.triangulate()
        d = m.decimate(max(0.0, 1.0 - keep * n / max(m.n_cells, 1)))
        F2 = np.asarray(d.faces).reshape(-1, 4)[:, 1:].astype(np.int32)
        V2 = np.asarray(d.points, np.float32)
        if len(F2) < 50:
            return V, F
        return V2, F2
    except Exception:
        return V, F


def line_order(V, F):
    """Each face's place along a line (0 at one end, 1 at the other): graph distance from the end farthest from the
    centroid, over the mesh's edges."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import dijkstra
    n = len(V)
    e = np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]])
    w = np.linalg.norm(V[e[:, 0]] - V[e[:, 1]], axis=1) + 1e-6
    G = coo_matrix((w, (e[:, 0], e[:, 1])), shape=(n, n)).tocsr()
    G = G.maximum(G.T)
    c = V.mean(0)
    a = int(np.argmax(np.linalg.norm(V - c, axis=1)))
    d = dijkstra(G, directed=False, indices=a)
    if not np.isfinite(d).any():
        d = np.linalg.norm(V - V[a], axis=1)
    fin = np.isfinite(d)
    if (~fin).any():                                # pieces not joined to the first: by straight distance
        d[~fin] = np.linalg.norm(V[~fin] - V[a], axis=1) + (d[fin].max() if fin.any() else 0)
    fd = d[F].max(1)
    return (fd - fd.min()) / max(fd.max() - fd.min(), 1e-9)


# ------------------------------------------------------------------------------------------------ packing
def shelf_pack(sizes, width, gap=25.0):
    """sizes: [(dx, dy)] -> ([(x, y)] lower-left corners, total depth): rows along x, each row as deep as its deepest."""
    out, x, y, row = [], 0.0, 0.0, 0.0
    for dx, dy in sizes:
        if x > 0 and x + dx > width:
            y += row + gap
            x, row = 0.0, 0.0
        out.append((x, y))
        x += dx + gap
        row = max(row, dy)
    return out, y + row


# ------------------------------------------------------------------------------------------------ the chapter build
def nice_title(t):
    """A step title for the screen: long parentheses and cut-off tails dropped."""
    t = us_spelling(str(t))
    t = re.sub(r"\s*\([^()]*…$", "", t)
    t = re.sub(r"\s*\([^()]{28,}\)", "", t)
    if t.endswith("…"):
        cut = re.sub(r":\s*[^:]*…$", "", t)
        t = cut if len(cut) >= 28 else t
    return t.rstrip(" :…")


def short(s, n=70):
    s = us_spelling(str(s))
    return s if len(s) <= n else s[: n - 1] + "…"


def base_name(name):
    return re.sub(r"\s*\[\d+(/\d+)?\]$", "", name)


class Build:
    """One chapter's timeline: items with tracks, events (each a procedure step with its time and where it happens),
    shots (a held camera each) and captions."""

    def __init__(self, ch):
        self.ch = ch
        self.n = ch["n"]
        self.stage = ch.get("stage")
        self.t = 0.0
        self.items = collections.OrderedDict()
        self.events = []
        self.shots = []
        self.tools = []                     # (t0, t1, kind, size, tip0, tip1, axis, deg0, deg1)
        self.cards = []                     # (t0, t1, title, lines): full-frame text cards over the 3D
        self.overlays = []                  # (t0, t1, png path)
        self.seen_kind = set()
        self.placed = {}                    # name -> (lo, hi) of units in place on the machine (for approach checks)
        self.cur_shot = None
        self.coils = {}
        self.closeups = []                  # (t0, t1, kind) rendered by closeup frames instead of the 3D scene
        for it in room_items():
            self.add_item(Item(it["name"], it["V"], it["F"], it["color"], "room"))

    # -------------------------------------------------------------------------------- items
    def add_item(self, it):
        self.items[it.name] = it
        return it

    def unit_item(self, u, prefix=""):
        V, F = simplify(u["V"], u["F"], u["kind"])
        it = Item(prefix + u["name"], V, F, u["color"], u["kind"], opacity=u.get("opacity", 1.0) or 1.0,
                  unit=u)
        if u["kind"] == "fastener" and u.get("axis") is not None:
            it.axis = np.asarray(u["axis"], float)
        if u["kind"] == "member":
            ext = it.hi - it.lo
            if ext[2] > 1.4 * max(ext[0], ext[1]) and ext[2] > 250:
                it.axis = np.array([0.0, 1.0, 0.0])       # carried and staged lying down, stood up as it goes in
                it.lie = 90.0
        return self.add_item(it)

    def coil_for(self, it):
        """A coil standing in for a cable or hose until it is laid: a flat torus about as big as its length allows."""
        import pyvista as pv
        L = float(np.linalg.norm(it.hi - it.lo))
        R = min(max(L / 14.0, 40.0), 160.0)
        m = pv.ParametricTorus(ringradius=R, crosssectionradius=min(max(R / 6, 6.0), 22.0), u_res=24, v_res=8,
                               w_res=2).triangulate()
        V = np.asarray(m.points, np.float32)
        F = np.asarray(m.faces).reshape(-1, 4)[:, 1:].astype(np.int32)
        V[:, 2] -= V[:, 2].min()
        cit = self.add_item(Item("Coil: " + it.name, V, F, it.color, "coil"))
        cit.size = np.array([2 * R + 2 * R / 6, 2 * R + 2 * R / 6, R / 3 + 4])
        return cit

    # -------------------------------------------------------------------------------- time and shots
    def zone_of(self, lo, hi):
        c = (lo + hi) / 2
        if c[0] < -1200 and c[1] < -900:
            return "table"
        if c[0] > 900:
            return "staging"
        return "machine"

    def prepare(self, roi, zone=None, kind="", cut=False):
        """Before a step is scheduled: does it fit the shot on screen? If not, the shot is closed (held at least
        SHOT_MIN) and the step starts after it, in a new shot."""
        lo, hi = np.asarray(roi[0], float), np.asarray(roi[1], float)
        zone = zone or self.zone_of(lo, hi)
        s = self.cur_shot
        if s is not None:
            lo2, hi2 = np.minimum(s["lo"], lo), np.maximum(s["hi"], hi)
            d_old = np.linalg.norm(s["hi"] - s["lo"])
            d_new = np.linalg.norm(hi2 - lo2)
            d_ev = np.linalg.norm(hi - lo)
            small_ok = d_ev >= 0.28 * d_new or kind in ("remove", "title")
            fits = (zone == s["zone"] and d_new <= max(1.5 * d_old, 420.0) and small_ok
                    and self.t - s["t0"] <= SHOT_MAX and not cut)
            if not fits:
                self._close_shot()
        self.pending_zone = zone
        return zone

    def event(self, step, t0, t1, roi, zone=None, focus=(), **kw):
        lo, hi = roi
        zone = zone or getattr(self, "pending_zone", None) or self.zone_of(lo, hi)
        ev = dict(step=step, t0=t0, t1=t1, lo=np.asarray(lo, float), hi=np.asarray(hi, float), zone=zone,
                  focus=list(focus), **kw)
        self._shot_add(ev)
        self.events.append(ev)
        self.pending_zone = None
        return ev

    def _shot_add(self, ev):
        s = self.cur_shot
        if s is not None:
            s["lo"], s["hi"] = np.minimum(s["lo"], ev["lo"]), np.maximum(s["hi"], ev["hi"])
            s["t1"] = max(s["t1"], ev["t1"])
            s["events"].append(ev)
            return
        if self.shots and self.shots[-1]["t1"] < ev["t0"]:
            self.shots[-1]["t1"] = ev["t0"]
        self.cur_shot = dict(t0=ev["t0"], t1=ev["t1"], lo=ev["lo"].copy(), hi=ev["hi"].copy(), zone=ev["zone"],
                             events=[ev], cam=ev.get("cam"))
        self.shots.append(self.cur_shot)

    def _shot_add_old(self, ev):
        s = self.cur_shot
        if s is not None:
            lo = np.minimum(s["lo"], ev["lo"])
            hi = np.maximum(s["hi"], ev["hi"])
            d_old = np.linalg.norm(s["hi"] - s["lo"])
            d_new = np.linalg.norm(hi - lo)
            d_ev = np.linalg.norm(ev["hi"] - ev["lo"])
            small_ok = d_ev >= 0.28 * d_new or ev["step"].get("kind") in ("remove", "title")
            fits = (ev["zone"] == s["zone"] and d_new <= max(1.5 * d_old, 420.0) and small_ok
                    and ev["t1"] - s["t0"] <= SHOT_MAX and not ev.get("cut"))
            if fits:
                s["lo"], s["hi"] = lo, hi
                s["t1"] = max(s["t1"], ev["t1"])
                s["events"].append(ev)
                return
            self._close_shot()
        if self.shots and self.shots[-1]["t1"] < ev["t0"]:
            self.shots[-1]["t1"] = ev["t0"]
        self.cur_shot = dict(t0=ev["t0"], t1=ev["t1"], lo=ev["lo"].copy(), hi=ev["hi"].copy(), zone=ev["zone"],
                             events=[ev], cam=ev.get("cam"))
        self.shots.append(self.cur_shot)

    def _close_shot(self):
        s = self.cur_shot
        if s is None:
            return
        s["t1"] = max(s["t1"], self.t)
        if s["t1"] - s["t0"] < SHOT_MIN:          # a held shot is at least SHOT_MIN: wait on the finished work
            s["t1"] = s["t0"] + SHOT_MIN
        self.t = max(self.t, s["t1"])
        self.cur_shot = None

    def wait(self, dt_):
        self.t += dt_
        if self.cur_shot is not None:
            self.cur_shot["t1"] = max(self.cur_shot["t1"], self.t)

    def cut(self):
        self._close_shot()
        if self.shots:
            self.t = max(self.t, self.shots[-1]["t1"])

    # -------------------------------------------------------------------------------- geometry helpers
    def placed_arrays(self, exclude=()):
        names = [n for n in self.placed if n not in exclude]
        if not names:
            return np.zeros((0, 3)), np.zeros((0, 3))
        lo = np.array([self.placed[n][0] for n in names])
        hi = np.array([self.placed[n][1] for n in names])
        return lo, hi

    def approach(self, lo, hi, exclude=()):
        """(direction, length) to bring a box [lo, hi] in to its place: the first clear way out of the machine from
        up, front, right, left, back; else the longest clear one."""
        L0, H0 = self.placed_arrays(exclude)
        if len(L0):
            ext_lo, ext_hi = L0.min(0), H0.max(0)
        else:
            ext_lo, ext_hi = lo, hi
        shrink = np.minimum((hi - lo) * 0.25, 2.0)
        a, b = lo + shrink, hi - shrink
        best = None
        for d in ((0, 0, 1.0), (0, -1.0, 0), (1.0, 0, 0), (-1.0, 0, 0), (0, 1.0, 0)):
            d = np.array(d)
            block = None
            for L in np.arange(20.0, 1700.0, 20.0):
                lo2, hi2 = a + d * L, b + d * L
                if len(L0) and np.any(np.all((lo2 < H0) & (hi2 > L0), axis=1)):
                    block = L
                    break
                if np.any(lo2 > ext_hi + 40) or np.any(hi2 < ext_lo - 40):
                    break
            if block is None:
                return d, float(min(max(L + 60.0, 160.0), 900.0)), True
            if best is None or block > best[1]:
                best = (d, block)
        d, L = best
        return d, float(max(L - 20.0, 40.0)), False

    # -------------------------------------------------------------------------------- motions
    def carry(self, names, t0, to_off=None, approach=None, deg_to=0.0, speed=1.0, approach_len=None):
        """Move items from where their tracks leave them to `to_off` (default: their place), through a lift, a carry
        and a final approach along `approach` (a direction) -> the end time."""
        its = [self.items[n] for n in names]
        offs = [it.track.end_off() if it.track else np.zeros(3) for it in its]
        lo = np.min([it.lo for it in its], 0)
        hi = np.max([it.hi for it in its], 0)
        start = offs[0]
        to = np.zeros(3) if to_off is None else np.asarray(to_off, float)
        if approach is None:
            d, L, clear = self.approach(lo + to, hi + to, exclude=set(names))
        else:
            d, L = np.asarray(approach, float), (approach_len or 150.0)
        P_app = to + d * L
        lift = start + np.array([0, 0, 160.0])
        pre = [start, lift]
        tk = getattr(self, "under", {}).get(names[0])
        if tk and np.allclose(start, self.stage_off.get(names[0], start + 1.0)):
            dy, dz = self.shelf_exit(tk, lo + start, hi + start)
            pre = [start, start + np.array([0, dy, 0]), start + np.array([0, dy, dz])]
            lift = pre[-1]
        zc = max(lift[2], P_app[2])
        W = np.array([P_app[0], P_app[1], zc])
        path1 = pre + [W, P_app]
        L1 = sum(np.linalg.norm(np.diff(np.array(path1), axis=0), axis=1))
        T1 = min(max(L1 / V_CARRY, T_CARRY[0]), T_CARRY[1]) / speed
        T2 = min(max(L / 260.0, 0.45), 1.3) / speed
        for it, off in zip(its, offs):
            rel = off - start
            deg = None
            d0 = it.track.state(t0)[2] if it.track else 0.0
            if it.axis is not None and it.unit is not None and it.unit["kind"] == "member" and abs(d0 - deg_to) > 1e-3:
                deg = (d0, deg_to)
            it.track.move(t0, t0 + T1, [p + rel for p in path1], deg=deg)
            # to its own place (pieces from different places come together there), or, set down elsewhere, as carried
            it.track.move(t0 + T1, t0 + T1 + T2, [P_app + rel, to + (rel if to_off is not None else 0.0)])
        return t0 + T1 + T2

    def roi_of(self, names, off=None):
        its = [self.items[n] for n in names if n in self.items]
        if not its:
            return np.zeros(3), np.zeros(3)
        off = np.zeros(3) if off is None else off
        return np.min([it.lo for it in its], 0) + off, np.max([it.hi for it in its], 0) + off

    # -------------------------------------------------------------------------------- the stage's scene at its start
    def setup_stage(self, steps):
        """Units kept from the stage before stand in place; units the stage drops are in place until removed; new
        units wait in their boxes or on the staging tables; units that move start where they were."""
        st, pv_ = self.stage, PREV[self.stage]
        cur = {u["name"]: u for u in U.load(st)}
        prev = {u["name"]: u for u in U.load(pv_)} if pv_ else {}
        self.cur_units = cur
        self.removed, self.moved, self.new = set(), set(), set()
        for n, u in cur.items():
            if n in prev and U.same_place(prev[n], u):
                it = self.unit_item(u)
                self.placed[n] = (it.lo, it.hi)
            elif n in prev:
                it = self.unit_item(u)
                it.track = Track(off0=prev[n]["c"] - u["c"])
                self.moved.add(n)
                self.placed[n] = (it.lo + it.track.off0, it.hi + it.track.off0)
            else:
                it = self.unit_item(u)
                self.new.add(n)
        for n, u in prev.items():
            if n not in cur:
                it = self.unit_item(u, prefix="")
                it.track = Track()
                self.removed.add(n)
                self.placed[n] = (it.lo, it.hi)
        for n in self.new:
            if self.items[n].unit["kind"] == "context":
                self.placed[n] = (self.items[n].lo, self.items[n].hi)
                self.new.discard(n) if False else None
        # which box each new unit comes in; units whose box is not unpacked in this stage are already on the tables
        unpack_rows = []
        for s_ in steps:
            if s_["kind"] == "unpack":
                r = self.row_of_unpack(s_)
                if r is not None:
                    unpack_rows.append(r["n"])
        self.box_units = collections.defaultdict(list)
        self.on_table0 = []
        for n in sorted(self.new):
            u = self.items[n].unit
            if u["kind"] == "context":
                continue
            b = box_of(u)
            if b in unpack_rows:
                self.box_units[b].append(n)
            else:
                self.on_table0.append(n)
        self.layout_staging()

    def row_of_unpack(self, s_):
        title = s_["title"]
        if "OSH Cut" in title:
            return BOX["osh"]
        m = re.match(r"Unpack: (.*) \(([^)]*)\)$", title)
        if not m:
            return None
        vendor, ids = m.group(1), m.group(2)
        for r in BOXES:
            if r["vendor"] == vendor and r["ids"] == ids:
                return r
        return None

    def groups_for_staging(self, names):
        """[(key, [names])]: a bought device's pieces together; a fastener part's pieces in one bag."""
        g = collections.OrderedDict()
        for n in names:
            u = self.items[n].unit
            if u["kind"] == "fastener":
                key = "bag:" + u["part"]
            else:
                key = u["device"]
            g.setdefault(key, []).append(n)
        return list(g.items())

    def group_size(self, key, names):
        its = [self.items[n] for n in names]
        if len(its) == 1 and its[0].kind == "line":
            c = self.coils.get(its[0].name) or self.coil_for(its[0])
            self.coils[its[0].name] = c
            return c.size
        if key.startswith("bag:"):
            k = len(its)
            ext = np.max([it.hi - it.lo for it in its], 0)
            p = float(max(ext.max(), 6.0)) + 3.0
            cols = int(math.ceil(math.sqrt(k)))
            rows = int(math.ceil(k / cols))
            return np.array([cols * p + 20, rows * p + 20, max(ext.min(), 6.0) + 14])
        lo = np.min([it.world_box(deg=getattr(it, "lie", 0.0))[0] for it in its], 0)
        hi = np.max([it.world_box(deg=getattr(it, "lie", 0.0))[1] for it in its], 0)
        return hi - lo

    def put_group(self, key, names, corner, z0, track_t=None):
        """Offsets for a group set down with its lower-left-bottom corner at `corner` (x, y) and bottom at z0; a bag
        is drawn round fasteners. -> {name: offset}"""
        its = [self.items[n] for n in names]
        offs = {}
        if key.startswith("bag:"):
            k = len(its)
            ext = np.max([it.hi - it.lo for it in its], 0)
            p = float(max(ext.max(), 6.0)) + 3.0
            cols = int(math.ceil(math.sqrt(k)))
            for i, it in enumerate(its):
                cx = corner[0] + 10 + p * (i % cols) + p / 2
                cy = corner[1] + 10 + p * (i // cols) + p / 2
                offs[it.name] = np.array([cx, cy, z0 + 7 + (it.hi[2] - it.lo[2]) / 2]) - it.c
            return offs
        if len(its) == 1 and its[0].kind == "line":
            c = self.coils[its[0].name]
            o = np.array([corner[0] - c.lo[0], corner[1] - c.lo[1], z0 - c.lo[2]])
            offs[its[0].name] = o                      # the coil's offset; the line itself waits hidden
            return offs
        lo = np.min([it.world_box(deg=getattr(it, "lie", 0.0))[0] for it in its], 0)
        for it in its:
            offs[it.name] = np.array([corner[0] - lo[0], corner[1] - lo[1], z0 - lo[2]])
        # pieces that nothing of their group holds up (a stand's bracket and panel kept at their assembled height
        # while its uprights are staged on their own, a hose's far end) are set down together on what is under them,
        # or on the table, shelf or floor
        settle_group(offs, {it.name: it.world_box(deg=getattr(it, "lie", 0.0)) for it in its}, z0)
        return offs

    def layout_staging(self):
        """Every new unit's place on the staging tables (or the floor behind them, if big): -> self.stage_off."""
        names = [n for n in sorted(self.new) if self.items[n].unit["kind"] != "context"]
        groups = self.groups_for_staging(names)
        table, floor = [], []
        for key, ns in groups:
            sz = self.group_size(key, ns)
            big = sz[0] * sz[1] * sz[2] > 2.0e7 or sz[2] > 450 or max(sz[0], sz[1]) > 1700
            (floor if big else table).append((key, ns, sz))
        table.sort(key=lambda g: -g[2][1])
        self.stage_off = {}
        self.group_of = {}
        self.bags = {}
        # tables A then B, rows along x; what does not fit goes on a second layer
        spots = []
        for tk in ("A", "B"):
            x0, x1, y0, y1 = TABLES[tk]
            spots.append((x0 + 30, x1 - 30, y0 + 30, y1 - 30, FLOOR_Z + TABLE_H))
        self.under = {}                                  # name or bag key -> the table whose lower shelf it is on
        rest = list(table)
        for layer in (0, 1):                             # the table tops, then the shelves under them
            for k_spot, (x0, x1, y0, y1, z) in enumerate(spots):
                if not rest:
                    break
                tk = ("A", "B")[k_spot]
                if layer == 1:
                    tx0, tx1, ty0, ty1 = TABLES[tk]
                    x0, x1, y0, y1, z = tx0 + 50, tx1 - 50, ty0 + 50, ty1 - 50, SHELF_TOP
                nxt = []
                pos, depth = shelf_pack([(g[2][0], g[2][1]) for g in rest], x1 - x0)
                for g, (px, py) in zip(rest, pos):
                    if py + g[2][1] > (y1 - y0) or g[2][0] > (x1 - x0) or (layer == 1 and g[2][2] > SHELF_CLEAR):
                        nxt.append(g)
                        continue
                    self._place_group(g, (x0 + px, y0 + py), z)
                    if layer == 1:
                        self.under[g[0]] = tk
                        for nm in g[1]:
                            self.under[nm] = tk
                rest = nxt
        floor += [(k, ns, sz) for k, ns, sz in rest]
        x0, x1, y0, y1 = FLOOR_STAGE
        pos, depth = shelf_pack([(g[2][0], g[2][1]) for g in floor], x1 - x0, gap=60.0)
        for g, (px, py) in zip(floor, pos):
            self._place_group(g, (x0 + px, y0 + py), FLOOR_Z)

    def shelf_exit(self, tk, lo_w, hi_w):
        """(dy, dz) to take a part off table tk's lower shelf: slide it out sideways clear of the table (A: to the
        front; B: into the gap between A and B when it fits, else to the back), then lift it over the table top."""
        x0, x1, y0, y1 = TABLES[tk]
        if tk == "A":
            dy = (y0 - 60.0) - hi_w[1]
        elif hi_w[1] - lo_w[1] <= 150.0:
            dy = (y0 - 20.0) - hi_w[1]
        else:
            dy = (y1 + 60.0) - lo_w[1]
        dz = (FLOOR_Z + TABLE_H + 160.0) - lo_w[2]
        return dy, dz

    def _place_group(self, g, corner, z0):
        key, ns, sz = g
        offs = self.put_group(key, ns, corner, z0)
        for n, o in offs.items():
            self.stage_off[n] = o
            self.group_of[n] = key
        if key.startswith("bag:"):
            V, F = _box(corner[0], corner[0] + sz[0], corner[1], corner[1] + sz[1], z0, z0 + sz[2])
            bag = self.add_item(Item(f"Bag: {key[4:]}", V, F, "#dfe6e9", "bag", opacity=0.35))
            bag.track = Track()
            self.bags[key] = bag

    # -------------------------------------------------------------------------------- boxes
    def make_box(self, r, names, where):
        """A see-through box round `names` (their packed offsets inside it): -> (box item, {name: offset in box})."""
        groups = self.groups_for_staging(names)
        sizes = [self.group_size(k, ns) for k, ns in groups]
        W = max(380.0, max(s[0] for s in sizes) + 40.0) if sizes else 380.0
        W = min(max(W, 380.0), 1900.0)
        pos, depth = shelf_pack([(s[0], s[1]) for s in sizes], W - 40.0, gap=15.0)
        H = max([s[2] for s in sizes] + [120.0]) + 40.0
        L, D = W, depth + 40.0
        x, y, z0 = where
        offs = {}
        for (k, ns), (px, py), sz in zip(groups, pos, sizes):
            o = self.put_group(k, ns, (x + 20 + px, y + 20 + py), z0 + 15)
            for nm, oo in o.items():
                offs["Coil: " + nm if nm in self.coils else nm] = oo
            if k.startswith("bag:") and k not in self.bags:
                V, F = _box(0, sz[0], 0, sz[1], 0, sz[2])
                bag = self.add_item(Item(f"Bag: {k[4:]}", V, F, "#dfe6e9", "bag", opacity=0.35))
                bag.track = Track()
                self.bags[k] = bag
        V, F = _box(x, x + L, y, y + D, z0, z0 + H)
        box = self.add_item(Item(f"Box: {r['vendor']} ({r['ids']})", V, F, "#c8a165", "box", opacity=0.22))
        V2, F2 = _box(x - 1, x + L + 1, y + D / 2 - 25, y + D / 2 + 25, z0 + H, z0 + H + 1.5)
        tape = self.add_item(Item(f"Tape: {r['vendor']} ({r['ids']})", V2, F2, "#8d6e63", "box", opacity=0.9))
        return box, tape, offs, (L, D, H)

    # -------------------------------------------------------------------------------- arrivals and unpacking
    def arrive_boxes(self, rows, date_of_t):
        """Boxes delivered (or picked up) into the delivery zone on their days; -> {row n: (box, tape, offs)}."""
        x0, x1, y0, y1 = DROP
        out = {}
        cx, cy = x0 + 40, y0 + 40
        colw = 0.0
        for r in rows:
            names = self.box_units.get(r["n"], [])
            if not names:
                continue
            groups = self.groups_for_staging(names)
            sizes = [self.group_size(k, ns) for k, ns in groups]
            W = min(max(380.0, max(s[0] for s in sizes) + 40.0), 1900.0)
            pos, depth = shelf_pack([(s_[0], s_[1]) for s_ in sizes], W - 40.0, gap=15.0)
            D = depth + 40.0
            if cy + D > y1:
                cx += colw + 80
                cy, colw = y0 + 40, 0.0
            box, tape, offs, (L, D, H) = self.make_box(r, names, (cx, cy, FLOOR_Z))
            out[r["n"]] = (box, tape, offs, np.array([cx, cy, FLOOR_Z]), np.array([L, D, H]))
            cy += D + 80
            colw = max(colw, L)
        return out

    def show_box(self, n, t0, dur=1.2):
        """The box (with its parts) slides in from beyond the room's right side to its place."""
        box, tape, offs, at, size = self.boxes[n]
        come = np.array([900.0, 0, 0])
        for it in (box, tape):
            it.track = it.track or Track()
            it.track.show = t0
            it.track.move(t0, t0 + dur, [come, np.zeros(3)])
        for nm, o in offs.items():
            it = self.items[nm]
            it.track = Track(off0=o + come, deg0=getattr(it, "lie", 0.0), show=t0)
            it.track.move(t0, t0 + dur, [o + come, o])
            if nm.startswith("Coil: "):
                self.items[nm[6:]].track = Track(show=1e9)
        for key, bag in self.bags.items():
            ns = [nm for nm in offs if self.group_of.get(nm) == key]
            if ns:
                d = offs[ns[0]] - self.stage_off[ns[0]]
                bag.track = Track(off0=d + come, show=t0)
                bag.track.move(t0, t0 + dur, [d + come, d])
        return t0 + dur

    def unpack(self, step):
        r = self.row_of_unpack(step)
        if r is None or r["n"] not in self.boxes:
            return self.note(step, 1.5)
        box, tape, offs, at, size = self.boxes[r["n"]]
        lo_ = np.minimum(at, np.array([TABLES["A"][0], TABLES["A"][2], FLOOR_Z]))
        hi_ = np.maximum(at + size, np.array([TABLES["B"][1], TABLES["B"][3], FLOOR_Z + TABLE_H + 300]))
        self.prepare((lo_, hi_), zone="staging", kind="unpack")
        t0 = self.t
        # the cutter along the tape, the tape off, the packing out
        y_t = at[1] + size[1] / 2
        p0 = np.array([at[0] - 10, y_t, at[2] + size[2] + 2])
        p1 = np.array([at[0] + size[0] + 10, y_t, at[2] + size[2] + 2])
        self.tools.append((t0, t0 + 1.1, "cutter", 0, p0, p1, np.array([0, 0, 1.0]), 0.0, 0.0))
        tape.track.op.append((t0 + 0.9, t0 + 1.3, 0.9, 0.0))
        t = t0 + 1.3
        # packing paper out first
        for k in range(2):
            V, F = self.paper((at[0] + size[0] * (0.3 + 0.4 * k), at[1] + size[1] / 2, at[2] + size[2] * 0.7), 60)
            pk = self.add_item(Item(f"Packing {r['n']}-{k}", V, F, "#ecf0f1", "pack"))
            pk.track = Track(show=t0)
            pk.track.move(t + 0.25 * k, t + 0.25 * k + 0.8, [np.zeros(3), np.array([0, 0, 350.0]), np.array([600, 600, 500.0])])
            pk.track.hide = t + 0.25 * k + 0.8
        t += 0.7
        # each part (a device, or a bag of fasteners) out of the box onto its staging place
        groups = []
        for nm in offs:
            key = self.group_of.get(nm.replace("Coil: ", "", 1), nm)
            if groups and groups[-1][0] == key:
                groups[-1][1].append(nm)
            else:
                groups.append((key, [nm]))
        for i, (key, ns) in enumerate(groups):
            dur = 1.1 if i < 3 else 0.7
            gap = 0.9 if i < 3 else 0.28
            for nm in ns:
                it = self.items[nm]
                a, b = offs[nm], self.stage_off[nm.replace("Coil: ", "", 1)]
                mid = np.maximum(a, b) + np.array([0, 0, 260.0])
                mid[:2] = (a[:2] + b[:2]) / 2
                tk = self.under.get(nm.replace("Coil: ", "", 1))
                if tk:
                    dy, dz = self.shelf_exit(tk, it.lo + b, it.hi + b)
                    zt = max(mid[2], b[2] + dz)
                    it.track.move(t, t + dur * 1.3, [a, np.array([a[0], a[1], zt]), np.array([b[0], b[1] + dy, zt]),
                                                     np.array([b[0], b[1] + dy, b[2]]), b])
                    continue
                it.track.move(t, t + dur, [a, np.array([a[0], a[1], mid[2]]), np.array([b[0], b[1], mid[2]]), b])
            if key in self.bags:
                bag = self.bags[key]
                d0 = bag.track.end_off()
                tk = self.under.get(key)
                if tk:
                    dy, dz = self.shelf_exit(tk, bag.lo, bag.hi)
                    H = max(260.0, dz)
                    bag.track.move(t, t + dur * 1.3, [d0, d0 + np.array([0, 0, H]), np.array([0, dy, H]),
                                                      np.array([0, dy, 0]), np.zeros(3)])
                else:
                    bag.track.move(t, t + dur, [d0, d0 + np.array([0, 0, 260.0]), np.array([0, 0, 260.0]),
                                                np.zeros(3)])
            t += gap
        t += 0.6
        box.track.op.append((t, t + 0.5, box.opacity, 0.0))
        box.track.hide = t + 0.5
        tape.track.hide = t + 0.5
        t += 0.6
        lo = np.minimum(at, np.array([TABLES["A"][0], TABLES["A"][2], FLOOR_Z]))
        hi = np.maximum(at + size, np.array([TABLES["B"][1], TABLES["B"][3], FLOOR_Z + TABLE_H + 300]))
        self.event(step, t0, t, (lo, hi), zone="staging", focus=list(offs), date=r["arrival_date"],
                   note=f"{len(groups)} parts and bags out of the box onto the staging tables")
        self.t = t

    def paper(self, at, r):
        import pyvista as pv
        m = pv.Icosphere(radius=r, nsub=1, center=at)
        rng = np.random.default_rng(int(abs(at[0] + at[1])) % 1000)
        P = np.asarray(m.points) * 1.0
        P += rng.normal(0, r * 0.18, P.shape)
        return P.astype(np.float32), np.asarray(m.faces).reshape(-1, 4)[:, 1:].astype(np.int32)

    def note(self, step, dur, roi=None, zone="machine"):
        """A step with nothing to move: its caption over a held view."""
        if roi is None:
            roi = self.machine_roi()
        self.prepare(roi, zone=zone, kind=step.get("kind", ""), cut=True)
        t0 = self.t
        self.event(step, t0, t0 + dur, roi, zone=zone)
        self.t = t0 + dur
        return self.t

    def machine_roi(self):
        if not self.placed:
            return np.array([-860, -360, BENCH_Z]), np.array([640, 430, BENCH_Z + 900])
        L, H = self.placed_arrays()
        keep = (H[:, 2] > BENCH_Z - 5) & (L[:, 0] > -1400)
        return L[keep].min(0), H[keep].max(0)

    # -------------------------------------------------------------------------------- placing
    def unit_names(self, step):
        return [n for n in step.get("units", []) if n in self.items]

    def place(self, step, to_off=None, module_off=None):
        names = self.unit_names(step)
        if not names:
            return self.note(step, 1.2)
        off_ = np.zeros(3) if to_off is None else np.asarray(to_off)
        self.prepare(self.pad(*self.roi_of(names, off_)), kind="place")
        t0 = self.t
        key = base_name(step.get("device", "") or names[0])
        speed = 2.2 if key in self.seen_kind else 1.0
        self.seen_kind.add(key)
        for n in names:
            it = self.items[n]
            if it.track is None:
                it.track = Track(off0=self.stage_off.get(n, np.zeros(3)), deg0=getattr(it, "lie", 0.0))
        t1 = self.carry(names, t0, to_off=to_off, speed=speed)
        t1 += T_HOLD
        off = np.zeros(3) if to_off is None else np.asarray(to_off)
        lo, hi = self.roi_of(names, off)
        for n in names:
            if to_off is None:
                self.placed[n] = (self.items[n].lo, self.items[n].hi)
        self.event(step, t0, t1, self.pad(lo, hi), focus=names)
        self.t = t1
        return t1

    def pad(self, lo, hi, m=None):
        ext = hi - lo
        m = m if m is not None else max(60.0, 0.25 * float(ext.max()))
        return lo - m, hi + m

    def lay(self, step):
        names = self.unit_names(step)
        if not names:
            return self.note(step, 1.2)
        self.prepare(self.pad(*self.roi_of(names), 80.0), kind="lay")
        t0 = self.t
        dur = 2.6 if "lay" not in self.seen_kind else 1.6
        self.seen_kind.add("lay")
        for n in names:
            it = self.items[n]
            it.track = it.track or Track()
            it.track.off0 = np.zeros(3)
            it.track.show = t0
            it.track.lay = (t0, t0 + dur)
            c = self.coils.get(n)
            if c is not None and c.track is not None:
                o = c.track.end_off()
                c.track.move(t0, t0 + 0.5, [o, o + np.array([0, 0, 120.0])])
                c.track.hide = t0 + 0.5
            if it.track.segs and np.linalg.norm(it.track.end_off()) > 1.0:
                # staged as part of a group, not as a coil: a line is laid where it goes, a fitting carried there
                self.lay_fixed = getattr(self, "lay_fixed", []) + [n]
                if it.kind == "line":
                    it.track.move(t0, t0 + 1e-3, [np.zeros(3), np.zeros(3)])
                else:
                    self.carry([n], t0, speed=2.0)
            if it.lay_order is None:
                it.lay_order = line_order(it.V, it.F)
            self.placed[n] = (it.lo, it.hi)
        lo, hi = self.roi_of(names)
        self.event(step, t0, t0 + dur + T_HOLD, self.pad(lo, hi, 80.0), focus=names)
        self.t = t0 + dur + T_HOLD

    def remove(self, step):
        names = self.unit_names(step)
        if not names:
            return self.note(step, 0.8)
        self.prepare(self.pad(*self.roi_of(names)), kind="remove")
        t0 = self.t
        t = t0
        for i, n in enumerate(names):
            it = self.items[n]
            it.track = it.track or Track()
            o = it.track.end_off()
            up = o + np.array([0, 0, 180.0])
            away = SHELF - it.c
            it.track.move(t, t + 0.9, [o, up, away])
            it.track.hide = t + 0.9
            self.placed.pop(n, None)
            t += 0.12 if len(names) > 3 else 0.3
        t1 = t + 0.9
        lo, hi = self.roi_of(names)
        self.event(step, t0, t1, self.pad(lo, hi), focus=names)
        self.t = t1

    def move(self, step):
        names = self.unit_names(step)
        if not names:
            return self.note(step, 0.8)
        its_ = [self.items[n] for n in names]
        o0_ = its_[0].track.off0 if its_[0].track is not None else np.zeros(3)
        lo_, hi_ = self.roi_of(names)
        self.prepare(self.pad(np.minimum(lo_, lo_ + o0_), np.maximum(hi_, hi_ + o0_)), kind="move")
        t0 = self.t
        for n in names:
            it = self.items[n]
            it.track = it.track or Track()
        key = base_name(names[0])
        t1 = self.carry(names, t0, speed=2.2 if key in self.seen_kind else 1.3) + T_HOLD
        self.seen_kind.add(key)
        for n in names:
            self.placed[n] = (self.items[n].lo, self.items[n].hi)
        its = [self.items[n] for n in names]
        o0 = its[0].track.off0
        lo = np.minimum(np.min([i.lo for i in its], 0), np.min([i.lo for i in its], 0) + o0)
        hi = np.maximum(np.max([i.hi for i in its], 0), np.max([i.hi for i in its], 0) + o0)
        self.event(step, t0, t1, self.pad(lo, hi), focus=names)
        self.t = t1

    # -------------------------------------------------------------------------------- fasteners
    def fasten(self, step, base=None):
        """Every fastener of the step in turn: from its bag to its hole, started by hand, driven with the tool."""
        names = self.unit_names(step)
        if not names:
            return self.note(step, 1.0)
        base = np.zeros(3) if base is None else np.asarray(base, float)
        self.prepare(self.fasten_roi(step, names, base), kind="fasten")
        t0 = self.t
        t = t0
        tool = step.get("tool", "") or ""
        tk, size = tool_of(tool)
        for n in names:
            it = self.items[n]
            u = it.unit
            fk = u.get("fkind", "screw")
            ftype = (step.get("fasteners") or {}).get("type", fk)
            first = (fk, ftype) not in self.seen_kind
            self.seen_kind.add((fk, ftype))
            ph = SCREW_FULL if first else SCREW_FAST
            ax = np.asarray(u.get("axis", (0, 0, 1)), float)
            flen = float(u.get("flen", 10.0) or 10.0)
            it.track = it.track or Track(off0=self.stage_off.get(n, np.zeros(3)))
            src = it.track.end_off()
            above = base + ax * (flen + 45.0)
            entry = base + ax * (flen * 0.7)
            # carried from the bag (shown from the bag only for the first; the rest are already in hand)
            tab = getattr(self, "under", {}).get(n)
            if first and tab and np.allclose(src, self.stage_off.get(n, src + 1.0)):
                dy, dz = self.shelf_exit(tab, it.lo + src, it.hi + src)       # off the lower shelf: out, then up
                it.track.move(t, t + ph["fly"] * 1.5, [src, src + np.array([0, dy, 0]), src + np.array([0, dy, dz]),
                                                       above])
                t += ph["fly"] * 0.5
            elif first:
                it.track.move(t, t + ph["fly"], [src, src + np.array([0, 0, 200.0]), above])
            else:
                it.track.move(t, t + ph["fly"], [above + np.array([0, 0, 40.0]), above])
                it.track.show = t
            t += ph["fly"]
            if fk == "washer":
                it.track.move(t, t + ph["start"] + ph["drive"] * 0.4, [above, base])
                t += ph["start"] + ph["drive"] * 0.4
                continue
            if fk in ("tnut",):
                it.track.move(t, t + ph["drive"], [above, base])
                t += ph["drive"]
                continue
            turns_hand = 1.5 if first else 0.5
            it.track.move(t, t + ph["start"], [above, entry], deg=(0.0, 360.0 * turns_hand))
            t += ph["start"]
            d0 = 360.0 * turns_hand
            if tk and tk != "riveter":
                head = it.unit["head"] + base if it.unit.get("head") is not None else it.c + base + ax * flen / 2
                head_e = head + (entry - base)
                self.tools.append((t, t + ph["tool"], tk, size, head_e + ax * 160.0, head_e, ax, 0.0, 0.0))
                t += ph["tool"]
                turns = max(2.0, 4.0 * ph["drive"]) if first else 2.0
                it.track.move(t, t + ph["drive"], [entry, base], deg=(d0, d0 + 360.0 * turns), ease_=False)
                self.tools.append((t, t + ph["drive"], tk, size, head_e, head, ax, 0.0, 360.0 * turns))
                t += ph["drive"]
                self.tools.append((t, t + ph["out"], tk, size, head, head + ax * 160.0, ax, 0.0, 0.0))
                t += ph["out"] * 0.6
            elif tk == "riveter":
                it.track.move(t, t + ph["drive"], [entry, base])
                self.tools.append((t, t + ph["drive"], "riveter", 3.0, it.c + base + ax * 5, it.c + base, ax, 0, 0))
                t += ph["drive"]
            else:
                it.track.move(t, t + ph["drive"], [entry, base], deg=(d0, d0 + 720.0))
                t += ph["drive"]
            if base is not None and not np.any(base):
                self.placed[n] = (it.lo, it.hi)
        t += T_HOLD
        self.event(step, t0, t, self.fasten_roi(step, names, base), focus=names)
        self.t = t

    def fasten_roi(self, step, names, base):
        lo, hi = self.roi_of(names, base)
        sup = [s_ for s_ in step.get("support", []) if s_ in self.items]
        if sup:
            slo, shi = self.roi_of(sup, base)
            ext = np.minimum(shi - slo, 400.0)
            c = (slo + shi) / 2
            lo, hi = np.minimum(lo, c - ext / 2), np.maximum(hi, c + ext / 2)
        return self.pad(lo, hi, 70.0)

    def tnut(self, step, base=None):
        names = self.unit_names(step)
        if not names:
            return self.note(step, 1.0)
        base = np.zeros(3) if base is None else np.asarray(base, float)
        lo_, hi_ = self.roi_of(names, base)
        c_ = (lo_ + hi_) / 2
        self.prepare(self.pad(np.minimum(lo_, c_ - 150), np.maximum(hi_, c_ + 150), 60.0), kind="tnut")
        t0 = self.t
        t = t0
        sup = [s_ for s_ in step.get("support", []) if s_ in self.items]
        sc = np.mean([self.items[s_].c for s_ in sup], 0) if sup else None
        for n in names:
            it = self.items[n]
            first = "tnut" not in self.seen_kind
            self.seen_kind.add("tnut")
            ph = TNUT_FULL if first else TNUT_FAST
            ax = np.asarray(it.unit.get("axis", (0, 0, 1)), float)
            ext = it.hi - it.lo
            if np.argmin(ext) is not None:
                thin = np.eye(3)[int(np.argmin(ext))]
                ax = thin if abs(np.dot(thin, ax)) < 0.5 else ax
            if sc is not None and np.dot(it.c - sc, ax) < 0:
                ax = -ax
            it.track = it.track or Track(off0=self.stage_off.get(n, np.zeros(3)))
            it.axis = ax
            above = base + ax * 40.0
            it.track.show = t
            it.track.move(t, t + ph["drop"], [above + ax * 30.0, base], deg=(90.0, 90.0))
            it.track.move(t + ph["drop"], t + ph["drop"] + ph["turn"], [base, base], deg=(90.0, 0.0))
            t += ph["drop"] + ph["turn"]
            self.placed[n] = (it.lo, it.hi)
        t += T_HOLD
        lo, hi = self.roi_of(names, base)
        if sup:
            slo, shi = self.roi_of(sup, base)
            c = (lo + hi) / 2
            lo, hi = np.minimum(lo, c - 150), np.maximum(hi, c + 150)
        self.event(step, t0, t, self.pad(lo, hi, 60.0), focus=names)
        self.t = t

    # -------------------------------------------------------------------------------- table builds
    TABLE_C = np.array([-1840.0, -1520.0])

    def module_start(self, step, steps):
        m = step.get("module")
        names = self.unit_names(step)
        if not names:
            return self.note(step, 1.0)
        its = [self.items[n] for n in names]
        lo = np.min([it.lo for it in its], 0)
        hi = np.max([it.hi for it in its], 0)
        c = (lo + hi) / 2
        O = np.array([self.TABLE_C[0] - c[0], self.TABLE_C[1] - c[1], FLOOR_Z + TABLE_H + 2 - lo[2]])
        # the build order: the module-part steps that follow
        order = []
        for s_ in steps:
            if s_.get("module") == m and s_["kind"] == "module-part":
                order.append([n for n in s_["units"] if n in self.items])
        rank = {}
        for k, ns in enumerate(order):
            for n in ns:
                rank[n] = k
        E = {}
        for n in names:
            it = self.items[n]
            k = rank.get(n, len(order))
            lat = it.c - c
            lat[2] = 0.0
            E[n] = np.array([0, 0, 45.0 + 40.0 * k]) + 0.6 * lat
        self.modules = getattr(self, "modules", {})
        self.modules[m] = dict(O=O, E=E, names=set(names), lo=lo, hi=hi)
        elo_ = np.min([self.items[n].lo + O + E[n] for n in names], 0)
        ehi_ = np.max([self.items[n].hi + O + E[n] for n in names], 0)
        self.prepare(self.pad(np.minimum(elo_, lo + O), np.maximum(ehi_, hi + O), 60.0), zone="table", cut=True)
        t0 = self.t
        t = t0
        for i, n in enumerate(sorted(names, key=lambda n: rank.get(n, 99))):
            it = self.items[n]
            if it.track is None:
                it.track = Track(off0=self.stage_off.get(n, np.zeros(3)), deg0=getattr(it, "lie", 0.0))
            a = it.track.end_off()
            b = O + E[n]
            up = max(a[2] + it.c[2], b[2] + it.c[2]) + 200 - it.c[2]
            tab = getattr(self, "under", {}).get(n)
            pre = [a]
            if tab and np.allclose(a, self.stage_off.get(n, a + 1.0)):     # off the lower shelf: out, then up
                dy, dz = self.shelf_exit(tab, it.lo + a, it.hi + a)
                pre = [a, a + np.array([0, dy, 0])]
                a = pre[-1]
                up = max(up, a[2] + dz)
            it.track.move(t, t + (1.5 if len(pre) > 1 else 1.1),
                          pre + [np.array([a[0], a[1], up]), np.array([b[0], b[1], up]), b],
                          deg=(it.track.state(t)[2], 0.0) if getattr(it, "lie", 0.0) else None)
            t += 0.35
        t += 1.1 + 1.0
        elo = np.min([self.items[n].lo + O + E[n] for n in names], 0)
        ehi = np.max([self.items[n].hi + O + E[n] for n in names], 0)
        self.event(step, t0, t, self.pad(np.minimum(elo, lo + O), np.maximum(ehi, hi + O), 60.0), zone="table",
                   focus=names, cut=True)
        self.t = t

    def module_part(self, step):
        m = step.get("module")
        mod = getattr(self, "modules", {}).get(m)
        names = self.unit_names(step)
        if mod is None or not names:
            return self.note(step, 1.0)
        self.prepare(self.pad(mod["lo"] + mod["O"], mod["hi"] + mod["O"], 70.0), zone="table", kind="module-part")
        t0 = self.t
        key = base_name(names[0])
        dur = 1.2 if key not in self.seen_kind else 0.8
        self.seen_kind.add(key)
        for n in names:
            it = self.items[n]
            a = it.track.end_off()
            b = mod["O"]
            it.track.move(t0, t0 + dur, [a, b + np.array([0, 0, 25.0]) if a[2] > b[2] + 25 else a, b])
        t1 = t0 + dur + 0.5
        lo, hi = mod["lo"] + mod["O"], mod["hi"] + mod["O"]
        self.event(step, t0, t1, self.pad(lo, hi, 70.0), zone="table", focus=names)
        self.t = t1

    def module_fasten(self, step):
        m = step.get("module")
        mod = getattr(self, "modules", {}).get(m)
        base = mod["O"] if mod else None
        if mod:
            for n in self.unit_names(step):
                mod["names"].add(n)
        return self.fasten(step, base=base)

    def install(self, step):
        m = step.get("module")
        mod = getattr(self, "modules", {}).get(m)
        names = self.unit_names(step)
        if mod is None or not names:
            return self.place(step)
        self.prepare(self.pad(*self.roi_of(names)), kind="install", cut=True)
        t0 = self.t
        for n in names:
            it = self.items[n]
            if it.track is None:
                it.track = Track(off0=mod["O"])
        t1 = self.carry(names, t0, speed=0.85) + 0.8
        for n in names:
            self.placed[n] = (self.items[n].lo, self.items[n].hi)
        lo, hi = self.roi_of(names)
        self.event(step, t0, t1, self.pad(lo, hi), focus=names, cut=True)
        self.t = t1

    # -------------------------------------------------------------------------------- checks with tools
    def base_rails(self):
        ns = [n for n in self.items if n.startswith("T-slot base and support rails")]
        return ns

    def square(self, step):
        ns = self.base_rails()
        if not ns:
            return self.note(step, 3.0)
        lo, hi = self.roi_of(ns)
        self.prepare(self.pad(lo, hi, 120.0), cut=True)
        z = hi[2] + 2
        a, b = np.array([lo[0], lo[1], z]), np.array([hi[0], hi[1], z])
        c, d = np.array([hi[0], lo[1], z]), np.array([lo[0], hi[1], z])
        t0 = self.t
        self.tools.append((t0 + 0.3, t0 + 2.3, "tape", 0, a, a, (b - a), 0.0, 0.0))
        self.tools.append((t0 + 2.6, t0 + 4.6, "tape", 0, c, c, (d - c), 0.0, 0.0))
        self.tools.append((t0 + 4.9, t0 + 6.4, "square", 0, a + np.array([2, 2, 0]), a + np.array([2, 2, 0]),
                           np.array([1.0, 0, 0]), 0.0, 0.0))
        t1 = t0 + 6.8
        self.event(step, t0, t1, self.pad(lo, hi, 120.0), focus=ns, cut=True,
                   note=f"diagonals {np.linalg.norm(b - a):.0f} mm and {np.linalg.norm(d - c):.0f} mm in the model")
        self.t = t1

    def level(self, step):
        ns = self.base_rails()
        if not ns:
            return self.note(step, 3.0)
        lo, hi = self.roi_of(ns)
        self.prepare(self.pad(lo, hi, 120.0), cut=True)
        z = hi[2] + 1
        t0 = self.t
        y1, y2 = lo[1] + 15, hi[1] - 15
        xm = (lo[0] + hi[0]) / 2
        self.tools.append((t0 + 0.3, t0 + 2.4, "level", 0, np.array([xm, y1, z]), np.array([xm, y1, z]),
                           np.array([1.0, 0, 0]), 0.0, 0.0))
        self.tools.append((t0 + 2.7, t0 + 4.8, "level", 0, np.array([xm, y2, z]), np.array([xm, y2, z]),
                           np.array([1.0, 0, 0]), 0.0, 0.0))
        self.tools.append((t0 + 5.1, t0 + 7.0, "level", 0, np.array([lo[0] + 15, (lo[1] + hi[1]) / 2, z]),
                           np.array([lo[0] + 15, (lo[1] + hi[1]) / 2, z]), np.array([0, 1.0, 0]), 0.0, 0.0))
        t1 = t0 + 7.4
        self.event(step, t0, t1, self.pad(lo, hi, 120.0), focus=ns, cut=True)
        self.t = t1

    def hold_point(self, step):
        lo, hi = self.machine_roi()
        self.prepare((lo, hi), cut=True)
        t0 = self.t
        t1 = t0 + 6.0
        self.event(step, t0, t1, (lo, hi), focus=[], cut=True, card=True)
        self.t = t1

    def takeoff(self, step):
        names = self.unit_names(step)
        self.prepare(self.pad(*self.roi_of(names), 120.0), kind="takeoff")
        t0 = self.t
        for n in names:
            it = self.items[n]
            it.track = it.track or Track()
            ax = np.asarray(it.unit.get("axis", (0, 0, 1)), float) if it.unit else np.array([0, 0, 1.0])
            o = it.track.end_off()
            it.track.move(t0, t0 + 1.0, [o, o + ax * 50 + np.array([0, -150.0, 60.0])])
        lo, hi = self.roi_of(names)
        self.event(step, t0, t0 + 1.4, self.pad(lo, hi, 120.0), focus=names)
        self.t = t0 + 1.4

    def refit(self, step):
        names = self.unit_names(step)
        self.prepare(self.pad(*self.roi_of(names), 120.0), kind="refit")
        t0 = self.t
        for n in names:
            it = self.items[n]
            o = it.track.end_off() if it.track else np.zeros(3)
            it.track = it.track or Track()
            it.track.move(t0, t0 + 1.0, [o, np.zeros(3)])
        lo, hi = self.roi_of(names)
        self.event(step, t0, t0 + 1.4, self.pad(lo, hi, 120.0), focus=names)
        self.t = t0 + 1.4

    # -------------------------------------------------------------------------------- a step done off screen
    def instant(self, step):
        """A step of an earlier chapter of the same stage: its end state, without the motion."""
        k = step["kind"]
        for n in step.get("units", []):
            it = self.items.get(n)
            if it is None:
                continue
            if k == "remove":
                it.track = Track()
                it.track.hide = 0.0
                self.placed.pop(n, None)
            elif k in ("place", "install", "fasten", "module-fasten", "tnut", "lay", "move", "refit"):
                it.track = None
                c = self.coils.get(n)
                if c is not None:
                    c.track = Track()
                    c.track.hide = 0.0
                if it.axis is not None and it.unit and it.unit["kind"] == "member":
                    it.axis = None
                self.placed[n] = (it.lo, it.hi)

    # -------------------------------------------------------------------------------- one step
    def do(self, step, steps):
        k = step["kind"]
        if k == "unpack":
            return self.unpack(step)
        if k == "pickup":
            return self.note(step, 3.0, roi=(np.array([DROP[0], DROP[2], FLOOR_Z]),
                                              np.array([DROP[1], DROP[3], FLOOR_Z + 900])), zone="staging")
        if k == "remove":
            return self.remove(step)
        if k == "move":
            return self.move(step)
        if k == "place":
            return self.place(step)
        if k == "lay":
            return self.lay(step)
        if k == "tnut":
            return self.tnut(step)
        if k == "fasten":
            return self.fasten(step)
        if k == "module-start":
            return self.module_start(step, steps)
        if k == "module-part":
            return self.module_part(step)
        if k == "module-fasten":
            return self.module_fasten(step)
        if k == "install":
            return self.install(step)
        if k == "square":
            return self.square(step)
        if k == "level":
            return self.level(step)
        if k == "check":
            return self.hold_point(step)
        if k == "takeoff":
            return self.takeoff(step)
        if k == "refit":
            return self.refit(step)
        return self.note(step, 1.0)


# ------------------------------------------------------------------------------------------------ chapters
def chapter_steps(ch, steps):
    """-> (earlier steps of the same stage, this chapter's steps)"""
    st = ch["stage"]
    ss = [s for s in steps if s["stage"] == st]
    if ch.get("part") == "all":
        return [], ss
    unpack = [s for s in ss if s["section"] == "unpack" or s["kind"] in ("unpack", "pickup")]
    rest = [s for s in ss if s not in unpack]
    frame = []
    for s in rest:
        if s["section"] in FRAME_SECTIONS or (frame and s["section"] == "level"):
            frame.append(s)
        else:
            break
    if ch["part"] == "arrive":
        return [], unpack
    if ch["part"] == "frame":
        return unpack, frame
    return unpack + frame, rest[len(frame):]


def build(n, upto=None):
    ch = CHAPTERS[n]
    B = Build(ch)
    if ch["stage"] is None:
        return B
    steps = procedure()
    before, mine = chapter_steps(ch, steps)
    if upto:
        mine = mine[:upto]
    B.steps = mine
    B.setup_stage([s for s in steps if s["stage"] == ch["stage"]])
    # units start on the staging tables (or in their boxes, which arrive in this chapter)
    for nme in B.new:
        it = B.items[nme]
        if it.unit["kind"] == "context":
            continue
        if it.kind == "line" and nme in B.coils:
            it.track = Track(show=1e9)
            B.coils[nme].track = Track(off0=B.stage_off.get(nme, np.zeros(3)))
            continue
        it.track = Track(off0=B.stage_off.get(nme, np.zeros(3)), deg0=getattr(it, "lie", 0.0))
    rows = []
    for s in mine:
        if s["kind"] == "unpack":
            r = B.row_of_unpack(s)
            if r is not None and r["n"] in B.box_units:
                rows.append(r)
    B.boxes = B.arrive_boxes(rows, None) if rows else {}
    for b in B.bags.values():
        b.track = b.track or Track()
    # bags of fasteners not in a box this chapter, and every unit before its box shows up, are already placed
    for s in before:
        B.instant(s)
    # the chapter's title over the machine as it stands
    t0 = 0.0
    lo, hi = B.machine_roi()
    B.event(dict(id="", kind="title", title=ch["title"], stage=ch["stage"], section=""), 0.0, 4.0, (lo, hi),
            zone="machine", focus=[], cut=True, card=True)
    B.t = 4.0
    B.cut()
    if B.boxes:
        # the boxes come in on their days: date order; each is opened when it arrives (see-through till then)
        for s in mine:
            if s["kind"] in ("unpack", "pickup"):
                r = BOX["osh"] if s["kind"] == "pickup" else B.row_of_unpack(s)
                if r is not None and r["n"] in B.boxes:
                    box, tape, offs, at, size = B.boxes[r["n"]]
                    B.prepare((at - np.array([400, 400, 0]), at + size + np.array([400, 400, 500])), zone="staging",
                              kind="arrive")
                    t1 = B.show_box(r["n"], B.t)
                    B.event(dict(s, kind="arrive", title=("Picked up: " if s["kind"] == "pickup" else "Arrives: ")
                                 + r["vendor"], date=r["arrival_date"]), B.t, t1 + 0.6,
                            (at - np.array([400, 400, 0]), at + size + np.array([400, 400, 500])), zone="staging",
                            focus=list(offs), date=r["arrival_date"])
                    B.t = t1 + 0.6
                if s["kind"] == "unpack":
                    B.do(s, mine)
            # (pickup steps are shown by the box's arrival)
        rest = [s for s in mine if s["kind"] not in ("unpack", "pickup")]
    else:
        rest = mine
    for s in rest:
        B.do(s, mine)
    B.cut()
    for it in B.items.values():
        if it.track is not None:
            it.track.segs.sort(key=lambda s_: s_[0])
            it.track.t0s = [s_[0] for s_ in it.track.segs]
    B.T = max([B.t] + [s_["t1"] for s_ in B.shots])
    return B


# ------------------------------------------------------------------------------------------------ cameras
FOV = 30.0
EYE_MAX = FLOOR_Z + 1850.0                   # no higher than a tall person's eyes, except the overviews


def camera_for(shot):
    lo, hi = np.asarray(shot["lo"], float), np.asarray(shot["hi"], float)
    c = (lo + hi) / 2
    R = max(0.5 * float(np.linalg.norm(hi - lo)), 150.0)
    zone = shot["zone"]
    if zone == "staging":
        az, el = -78.0, 26.0
    elif zone == "table":
        az, el = -62.0, 33.0
    else:
        az = -106.0 if c[0] < 300 else -72.0
        el = 22.0
        if c[1] > 250:
            az, el = -96.0, 34.0
        if c[2] < BENCH_Z - 150:
            el = 28.0
    D = R / math.sin(math.radians(FOV / 2)) * 1.05
    a, e = math.radians(az), math.radians(el)
    pos = c + D * np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)])
    if D < 3000 and pos[2] > EYE_MAX:
        pos[2] = EYE_MAX
    return pos, c


def seg_box_hits(p, qs, lo, hi):
    """for each segment p->q (q in qs) and each box [lo, hi] (n boxes): does the segment cross the box? -> (n,) bool"""
    hit = np.zeros(len(lo), bool)
    for q in qs:
        d = q - p
        inv = 1.0 / np.where(np.abs(d) < 1e-9, 1e-9, d)
        t1 = (lo - p) * inv
        t2 = (hi - p) * inv
        tmin = np.max(np.minimum(t1, t2), axis=1)
        tmax = np.min(np.maximum(t1, t2), axis=1)
        hit |= (tmax >= np.maximum(tmin, 0.0)) & (tmin <= 0.97)
    return hit


# ------------------------------------------------------------------------------------------------ the panel
_FONTS = {}


def font(sz, bold=False):
    k = (sz, bold)
    if k not in _FONTS:
        from PIL import ImageFont
        _FONTS[k] = ImageFont.truetype(BOLD if bold else FONT, sz)
    return _FONTS[k]


def wrap(draw, text, fnt, width):
    words, lines, cur = str(text).split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=fnt) <= width:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


FLOATS = None
STEPS_ALL = None


def floats_ids():
    global FLOATS
    if FLOATS is None:
        try:
            F = json.load(open(OUT / "check.json"))["findings"]
            FLOATS = {x.split(" ")[0] for x in F.get("floats", [])}
        except Exception:
            FLOATS = set()
    return FLOATS


MILESTONE = {"S1": "2026-12-28", "S2": "2027-01-07", "FT-0": "2027-01-08", "FT-1": "2027-01-15", "FT-1T3": "2027-01-20",
             "FT-1V": "2027-02-05"}


def date_at(B, ev, t):
    """The calendar panel's day at t: never before the stage starts (a box that came earlier is opened on the stage's
    days; its own day is in the panel's "why"), and never earlier than a day already shown in the chapter."""
    d = _date_raw(B, ev, t)
    if B.stage is None:
        return d
    lo = stage_start(B.stage) if B.ch.get("part") != "arrive" else DAY0
    rm = getattr(B, "_date_rm", None)
    if rm is None:
        rm, cur = [], lo
        for e in sorted(B.events, key=lambda e: e["t0"]):
            cur = max(cur, _date_raw(B, e, e["t0"]))
            rm.append((e["t0"], cur))
        B._date_rm = rm
        B._date_rm_t = [x[0] for x in rm]
    k = bisect.bisect_right(B._date_rm_t, t) - 1
    return max(d, lo, rm[k][1] if k >= 0 else lo)


def _date_raw(B, ev, t):
    if ev and ev.get("date"):
        return _date(ev["date"])
    st = B.stage
    if st is None:
        return DAY0
    a = stage_start(st)
    b = _date(MILESTONE.get(st, STAGE_ROWS[st]["start"]))
    if B.ch.get("part") == "arrive":
        # an unpack with no box drawn still has its own arrival day; anything else carries the last box's day
        m = re.search(r"arrived (\d{4}-\d{2}-\d{2})", str(((ev or {}).get("step") or {}).get("why") or ""))
        if m:
            return _date(m.group(1))
        dated = [e for e in B.events if e.get("date")]
        if dated:
            prev = [e for e in dated if e["t0"] <= t]
            return _date((prev[-1] if prev else dated[0])["date"])
        return a
    f = min(max(t / max(B.T, 1.0), 0.0), 1.0)
    if B.ch.get("part") == "frame":
        f *= 0.35
    elif B.ch.get("part") == "rest":
        f = 0.35 + 0.65 * f
    return a + dt.timedelta(days=int(round(f * (b - a).days)))


def spend_by(d):
    tot = sum(r["mid"] for r in BOXES if r["arr"] <= d)
    n = sum(1 for r in BOXES if r["arr"] <= d)
    return tot, n


def maker_line(step):
    pid = step.get("pid") or ""
    src = step.get("source") or ""
    if pid.startswith("MK-"):
        return f"ours: {pid} (cad/ft_model.py)" + (" · cut by OSH Cut" if pid.split()[0] in FLAT else " · machined")
    if pid:
        return f"parts.csv {pid}" + (f" · {src}" if src and "parts.csv" not in src else "")
    return src


def panel(B, ev, t, k_ev):
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (WP, H3), (24, 28, 34))
    d = ImageDraw.Draw(im)
    x, y, Wt = 24, 22, WP - 48
    d.text((x, y), "Desktop LPBF fast track · v4", font=font(17), fill=(150, 160, 172))
    y += 28
    for ln in wrap(d, f"{B.n}. {B.ch['title']}", font(23, True), Wt):
        d.text((x, y), ln, font=font(23, True), fill=(236, 240, 244))
        y += 30
    y += 8
    day = date_at(B, ev, t)
    tot, nb = spend_by(day)
    wk = (day - DAY0).days // 7 + 1
    d.text((x, y), f"{day_txt(day)}  ·  week {wk}", font=font(19, True), fill=(241, 196, 15))
    y += 28
    d.text((x, y), f"Arrived so far: {nb} box{'' if nb == 1 else 'es'}, about {money(tot)}", font=font(17), fill=(200, 208, 216))
    y += 24
    d.text((x, y), "(mid of each quote, rounded to $500)", font=font(14), fill=(140, 150, 160))
    y += 30
    d.line((x, y, x + Wt, y), fill=(60, 68, 78), width=2)
    y += 14
    s = ev["step"] if ev else {}
    if s.get("id"):
        sec = s.get("section", "")
        nst = len(B.steps) if getattr(B, "steps", None) else 0
        d.text((x, y), f"Step {s['id']}  ·  {sec}", font=font(17), fill=(150, 200, 255))
        y += 24
        if nst:
            frac = (k_ev + 1) / max(len(B.events), 1)
            d.rectangle((x, y, x + Wt, y + 6), fill=(50, 58, 68))
            d.rectangle((x, y, x + int(Wt * frac), y + 6), fill=(52, 152, 219))
            y += 16
    title = nice_title(s.get("title", ""))
    for ln in wrap(d, title, font(20, True), Wt)[:4]:
        d.text((x, y), ln, font=font(20, True), fill=(255, 255, 255))
        y += 27
    y += 6
    what = us_spelling(s.get("what", "") or "")
    if what and s.get("kind") not in ("title",):
        d.text((x, y), "What it is", font=font(15, True), fill=(150, 160, 172))
        y += 21
        for ln in wrap(d, what, font(18), Wt)[:4]:
            d.text((x, y), ln, font=font(18), fill=(230, 234, 238))
            y += 24
        ml = maker_line(s)
        if ml:
            for ln in wrap(d, us_spelling(ml), font(15), Wt)[:2]:
                d.text((x, y), ln, font=font(15), fill=(170, 180, 190))
                y += 20
        y += 6
    why = us_spelling(s.get("why", "") or "")
    if why:
        d.text((x, y), "Why it is there" if s.get("kind") in ("place", "module-part", "install", "lay", "move") else "Why",
               font=font(15, True), fill=(150, 160, 172))
        y += 21
        for ln in wrap(d, why, font(18), Wt)[:6]:
            d.text((x, y), ln, font=font(18), fill=(230, 234, 238))
            y += 24
        y += 6
    sup = [short(base_name(x), 46) for x in s.get("support", []) if x != "assembly table"][:3]
    if sup and s.get("kind") in ("place", "install", "move", "lay"):
        d.text((x, y), "Held by", font=font(15, True), fill=(150, 160, 172))
        y += 21
        for sp in sup:
            for ln in wrap(d, sp, font(16), Wt)[:2]:
                d.text((x, y), ln, font=font(16), fill=(210, 216, 222))
                y += 21
        y += 4
    if s.get("id") in floats_ids():
        for ln in wrap(d, "Open item: nothing in the model holds this part up yet (check.json, floats)", font(16, True), Wt):
            d.text((x, y), ln, font=font(16, True), fill=(231, 76, 60))
            y += 22
        y += 4
    tool = s.get("tool", "")
    fs = s.get("fasteners") or {}
    if tool and tool != "hand" or fs:
        d.text((x, y), "Tool and fasteners", font=font(15, True), fill=(150, 160, 172))
        y += 21
        if tool:
            for ln in wrap(d, f"Tool: {tool}", font(17), Wt)[:2]:
                d.text((x, y), ln, font=font(17), fill=(241, 196, 15))
                y += 23
        if fs:
            txt = f"{fs.get('count', '')} x {fs.get('type', '')}"
            if fs.get("torque"):
                txt += f", {fs['torque']}"
            for ln in wrap(d, txt, font(17), Wt)[:3]:
                d.text((x, y), ln, font=font(17), fill=(230, 234, 238))
                y += 23
            if fs.get("source"):
                for ln in wrap(d, f"source: {fs['source']}", font(14), Wt)[:2]:
                    d.text((x, y), ln, font=font(14), fill=(140, 150, 160))
                    y += 19
        y += 4
    url = s.get("url") or ""
    if url and y < H3 - 120:
        for ln in wrap(d, f"see {url}", font(14), Wt)[:2]:
            d.text((x, y), ln, font=font(14), fill=(140, 150, 160))
            y += 19
    if ev and ev.get("note") and y < H3 - 90:
        for ln in wrap(d, us_spelling(ev["note"]), font(15), Wt)[:3]:
            d.text((x, y), ln, font=font(15), fill=(190, 200, 210))
            y += 20
    d.text((x, H3 - 40), "Procedure: video/v4/PROCEDURE.md (generated, checked)", font=font(13), fill=(120, 130, 140))
    return im


def lower_third(im, text, sub=None):
    from PIL import ImageDraw
    d = ImageDraw.Draw(im, "RGBA")
    f = font(28, True)
    lines = wrap(d, us_spelling(text), f, W3 - 80)[:2]
    h = 18 + 36 * len(lines) + (30 if sub else 0)
    d.rectangle((0, H3 - h - 20, W3, H3 - 20), fill=(15, 18, 22, 190))
    yy = H3 - h - 10
    for ln in lines:
        d.text((30, yy), ln, font=f, fill=(255, 255, 255, 255))
        yy += 36
    if sub:
        d.text((30, yy), us_spelling(sub), font=font(20), fill=(210, 216, 222, 255))


def card(im, title, lines):
    from PIL import ImageDraw
    d = ImageDraw.Draw(im, "RGBA")
    f1, f2 = font(36, True), font(24)
    tl = wrap(d, us_spelling(title), f1, W3 - 240)
    bl = []
    for ln in lines:
        bl += wrap(d, us_spelling(ln), f2, W3 - 240)
    h = 60 + 46 * len(tl) + 34 * len(bl)
    y0 = (H3 - h) // 2 - 60
    d.rounded_rectangle((90, y0, W3 - 90, y0 + h), radius=18, fill=(15, 18, 22, 205))
    y = y0 + 30
    for ln in tl:
        d.text((120, y), ln, font=f1, fill=(255, 255, 255, 255))
        y += 46
    y += 8
    for ln in bl:
        d.text((120, y), ln, font=f2, fill=(220, 226, 232, 255))
        y += 34


# ------------------------------------------------------------------------------------------------ rendering
def mix_gray(rgb, f):
    return rgb * (1 - f) + GRAY * f


def faces_vtk(F):
    F = np.asarray(F, np.int64)
    return np.hstack([np.full((len(F), 1), 3, np.int64), F]).ravel()


class Renderer:
    def __init__(self, B):
        import pyvista as pv
        self.pv = pv
        self.B = B
        for attempt in range(8):     # the X connection sometimes fails under load ("bad X server connection"): retry
            pl = pv.Plotter(off_screen=True, window_size=(W3, H3))
            pl.ren_win.SetMultiSamples(0)
            pl.set_background("#f3f5f8", top="#cbd3dc")
            try:
                pl.render()          # the GL context first, on an empty scene (a first render of a full scene crashed)
                img = pl.screenshot(return_img=True)
                if img is None or img.shape[0] != H3:
                    raise RuntimeError("no image")
                break
            except Exception as e:
                print(f"render window attempt {attempt + 1} failed: {type(e).__name__}; retrying", flush=True)
                try:
                    pl.close()
                except Exception:
                    pass
                time.sleep(2 + 2 * attempt)
        try:
            pl.enable_anti_aliasing("fxaa")
        except Exception:
            pass
        self.pl = pl
        self.actors = []
        self.dyn = []
        self.tool_actors = {}
        self.poly = {}
        self.ev_t0 = [e["t0"] for e in B.events]
        self.panel_cache = {}
        self.last_key = None
        self.last_img = None

    def item_poly(self, it):
        p = self.poly.get(it.name)
        if p is None:
            p = self.pv.PolyData(it.V.astype(np.float32), faces_vtk(it.F))
            self.poly[it.name] = p
        return p

    def clear(self):
        for a in self.actors:
            self.pl.remove_actor(a, render=False)
        self.actors, self.dyn = [], []
        for a in self.tool_actors.values():
            self.pl.remove_actor(a[0], render=False)
        self.tool_actors = {}

    def merged(self, parts, opacity):
        """parts: [(V world, F, rgb)] -> one actor with per-vertex colors"""
        if not parts:
            return None
        Vs, Fs, Cs, n = [], [], [], 0
        for V, F, rgb in parts:
            Vs.append(V)
            Fs.append(F + n)
            Cs.append(np.tile((np.clip(rgb, 0, 1) * 255).astype(np.uint8), (len(V), 1)))
            n += len(V)
        m = self.pv.PolyData(np.vstack(Vs).astype(np.float32), faces_vtk(np.vstack(Fs)))
        m["rgb"] = np.vstack(Cs)
        a = self.pl.add_mesh(m, scalars="rgb", rgb=True, opacity=opacity, show_scalar_bar=False, smooth_shading=False,
                             lighting=True, render=False)
        self.actors.append(a)
        return a

    def setup_shot(self, shot):
        B = self.B
        self.clear()
        pos, focal = camera_for(shot)
        cam = self.pl.camera
        cam.position = tuple(pos)
        cam.focal_point = tuple(focal)
        cam.up = (0.0, 0.0, 1.0)
        cam.view_angle = FOV
        t0, t1 = shot["t0"], shot["t1"]
        focus = set()
        for ev in shot["events"]:
            focus.update(ev.get("focus", []))
        dyn, stat = [], []
        for it in B.items.values():
            if it.track is not None and (it.track.busy(t0, t1 + 1e-6) or it.name in focus and it.track.segs):
                dyn.append(it)
            else:
                vis, off, deg = (True, np.zeros(3), 0.0) if it.track is None else it.track.state(t0)
                if vis:
                    stat.append((it, off, deg))
        # what is between the eye and the work: see-through
        lo_s, hi_s = np.asarray(shot["lo"], float), np.asarray(shot["hi"], float)
        c = (lo_s + hi_s) / 2
        pts = [c] + [c + 0.6 * (np.array([x, y, z]) - c) for x in (lo_s[0], hi_s[0]) for y in (lo_s[1], hi_s[1])
                     for z in (lo_s[2], hi_s[2])]
        for n in list(focus)[:30]:
            if n in B.items:
                pts.append(B.items[n].c)
        cand = [(i, it, off, deg) for i, (it, off, deg) in enumerate(stat)
                if it.kind not in ("room", "context") and it.name not in focus]
        ghost = set()
        if cand:
            lo = np.array([it.world_box(off, deg)[0] for _, it, off, deg in cand])
            hi = np.array([it.world_box(off, deg)[1] for _, it, off, deg in cand])
            hit = seg_box_hits(pos, pts, lo - 2, hi + 2)
            for (i, it, off, deg), h in zip(cand, hit):
                if h:
                    ghost.add(it.name)
        opaque, ghosts, trans = [], [], []
        for it, off, deg in stat:
            Mx = it.matrix(off, deg)
            V = it.V @ Mx[:3, :3].T.astype(np.float32) + Mx[:3, 3].astype(np.float32)
            if it.kind == "room":
                rgb = it.rgb
            elif it.name in self.B.placed or it.kind == "context":
                rgb = mix_gray(it.rgb, 0.5)
            else:
                rgb = mix_gray(it.rgb, 0.3)
            if it.name in ghost:
                ghosts.append((V, it.F, mix_gray(it.rgb, 0.3)))
            elif it.opacity < 0.99 or it.kind in ("box", "bag"):
                op = it.track.opacity(t0, it.opacity) if it.track else it.opacity
                if op > 0.01:
                    trans.append((V, it.F, rgb, op))
            else:
                opaque.append((V, it.F, rgb))
        self.merged(opaque, 1.0)
        self.merged(ghosts, 0.16)
        by_op = collections.defaultdict(list)
        for V, F, rgb, op in trans:
            by_op[round(op, 2)].append((V, F, rgb))
        for op, ps in by_op.items():
            self.merged(ps, op)
        self.static_actors = list(self.actors)
        self.static_img, self.static_z = None, None
        for it in dyn:
            p = self.item_poly(it)
            a = self.pl.add_mesh(p, color=it.rgb, opacity=it.opacity, smooth_shading=False, render=False)
            self.actors.append(a)
            self.dyn.append((it, a))
        for seg in B.tools:
            if seg[0] < t1 and seg[1] > t0:
                key = (seg[2], round(float(seg[3]), 1))
                if key not in self.tool_actors:
                    parts = tool_mesh(seg[2], seg[3])
                    Vs, Fs, Cs, n = [], [], [], 0
                    for V, F, col in parts:
                        Vs.append(V)
                        Fs.append(F + n)
                        Cs.append(np.tile((hex_rgb(col) * 255).astype(np.uint8), (len(V), 1)))
                        n += len(V)
                    m = self.pv.PolyData(np.vstack(Vs), faces_vtk(np.vstack(Fs)))
                    m["rgb"] = np.vstack(Cs)
                    a = self.pl.add_mesh(m, scalars="rgb", rgb=True, show_scalar_bar=False, render=False)
                    a.SetVisibility(False)
                    self.tool_actors[key] = (a, [])
                self.tool_actors[key][1].append(seg)
        self.pl.reset_camera_clipping_range()
        self.last_key = None

    def frame3d(self, t):
        key = []
        for it, a in self.dyn:
            vis, off, deg = it.track.state(t)
            op = it.track.opacity(t, it.opacity)
            if op <= 0.01:
                vis = False
            frac = it.track.lay_frac(t) if it.lay_order is not None and it.track.lay else 1.0
            lvl = int(round(frac * 40))
            key.append((vis, tuple(np.round(off, 2)), round(deg, 1), round(op, 2), lvl))
            a.SetVisibility(bool(vis))
            if vis:
                a.user_matrix = it.matrix(off, deg)
                a.prop.opacity = op
                if it.lay_order is not None and it.track.lay:
                    k = f"{it.name}@{lvl}"
                    p = self.poly.get(k)
                    if p is None:
                        keep = it.lay_order <= lvl / 40.0 + 1e-9
                        F = it.F[keep] if keep.any() else it.F[:1]
                        p = self.pv.PolyData(it.V.astype(np.float32), faces_vtk(F))
                        self.poly[k] = p
                    a.mapper.dataset = p
        for kk, (a, segs) in self.tool_actors.items():
            act = None
            for sg in segs:
                if sg[0] <= t < sg[1]:
                    act = sg
                    break
            if act is None:
                a.SetVisibility(False)
                key.append(None)
                continue
            t0, t1, kind, size, p0, p1, ax, d0, d1 = act
            s = (t - t0) / max(t1 - t0, 1e-9)
            p = np.asarray(p0) + (np.asarray(p1) - np.asarray(p0)) * ease(s)
            deg = d0 + (d1 - d0) * s
            if kind in ("tape", "level", "square"):
                xd = np.asarray(ax, float)
                xd[2] = 0
                xd /= np.linalg.norm(xd) + 1e-12
                z = np.array([0, 0, 1.0])
                R = np.c_[xd, np.cross(z, xd), z]
            else:
                R = frame_from_axis(ax) @ rot_matrix((0, 0, 1), deg)
            Mx = np.eye(4)
            Mx[:3, :3] = R
            Mx[:3, 3] = p
            a.user_matrix = Mx
            a.SetVisibility(True)
            key.append((kind, tuple(np.round(p, 1)), round(deg, 1)))
        key = tuple(key)
        if key == self.last_key and self.last_img is not None:
            return self.last_img
        img = self.layered() if CACHE_STATIC else None
        if img is None:
            for a in self.static_actors:
                a.SetVisibility(True)
            self.pl.render()
            img = self.pl.screenshot(return_img=True)
        self.last_key, self.last_img = key, img
        return img

    def depth(self):
        return self.pl.get_image_depth(fill_value=-1e12, reset_camera_clipping_range=False)

    def layered(self):
        """The shot's camera is fixed: the static scene is drawn once per shot (with its depth), and each frame draws
        only what moves (parts and tools), composited over it by depth. See-through movers (windows, boxes, bags, a
        fading part) are drawn opaque on their own, back faces then front faces, and blended over what is behind them
        at their own opacity, as VTK blends translucent surfaces."""
        dyn = [a for it, a in self.dyn]
        movers = dyn + [a for a, segs in self.tool_actors.values()]
        ren = self.pl.renderer
        if self.static_img is None:
            vis = [(a, a.GetVisibility()) for a in movers]
            for a in movers:
                a.SetVisibility(False)
            for a in self.static_actors:
                a.SetVisibility(True)
            self.pl.render()
            self.static_img = np.array(self.pl.screenshot(return_img=True))
            self.static_z = self.depth()
            for a, v in vis:
                a.SetVisibility(v)
        shown = [a for a in movers if a.GetVisibility()]
        if not shown:
            return self.static_img
        trans = [a for a in dyn if a.GetVisibility() and a.prop.opacity < 0.99]
        tid = set(id(a) for a in trans)
        opaque = [a for a in shown if id(a) not in tid]
        for a in self.static_actors:
            a.SetVisibility(False)
        fx = ren.GetUseFXAA()
        ren.SetUseFXAA(False)
        out = self.static_img.copy()
        zc = self.static_z
        if opaque:
            for a in trans:
                a.SetVisibility(False)
            self.pl.render()
            dimg = self.pl.screenshot(return_img=True)
            dz = self.depth()
            m = dz > zc + 1e-6                        # depth is -distance: nearer is larger
            out[m] = dimg[m]
            zc = np.where(m, dz, zc)
        if trans:
            for a in opaque:
                a.SetVisibility(False)
            groups = collections.defaultdict(list)
            for a in trans:
                groups[round(float(a.prop.opacity), 2)].append(a)
                a.SetVisibility(False)
            for op, acts in sorted(groups.items()):
                for a in acts:
                    a.SetVisibility(True)
                    a.prop.opacity = 1.0
                for front_cull in (True, False):         # the far faces first, then the near ones
                    for a in acts:
                        a.prop.SetFrontfaceCulling(front_cull)
                        a.prop.SetBackfaceCulling(not front_cull)
                    self.pl.render()
                    timg = self.pl.screenshot(return_img=True)
                    tz = self.depth()
                    m = tz > zc + 1e-6
                    if m.any():
                        out[m] = (op * timg[m].astype(np.float32) + (1.0 - op) * out[m].astype(np.float32)
                                  + 0.5).astype(np.uint8)
                for a in acts:
                    a.prop.SetFrontfaceCulling(False)
                    a.prop.SetBackfaceCulling(False)
                    a.prop.opacity = op
                    a.SetVisibility(False)
            for a in shown:
                a.SetVisibility(True)
        ren.SetUseFXAA(fx)
        return out

    def event_at(self, t):
        k = bisect.bisect_right(self.ev_t0, t) - 1
        return max(k, 0)

    def compose(self, img3, t):
        from PIL import Image
        B = self.B
        k = self.event_at(t)
        ev = B.events[k] if B.events else None
        day = date_at(B, ev, t)
        pk = (k, day)
        if pk not in self.panel_cache:
            if len(self.panel_cache) > 50:
                self.panel_cache.clear()
            self.panel_cache[pk] = panel(B, ev, t, k)
        im3 = Image.fromarray(img3[:, :, :3])
        if ev:
            s = ev["step"]
            if ev.get("card"):
                if s.get("kind") == "title":
                    card(im3, s["title"], [f"Stage {B.stage}: {day_txt(stage_start(B.stage))}" if B.stage else ""])
                else:
                    card(im3, s["title"], [f"Tools: {s.get('tool', '')}", s.get("why", "")])
            else:
                sub = None
                if ev.get("note"):
                    sub = ev["note"]
                elif s.get("what") and s.get("kind") in ("place", "module-part", "install", "lay"):
                    sub = s["what"]
                lower_third(im3, nice_title(s.get("title", "")), sub)
        out = Image.new("RGB", (W3 + WP, H3))
        out.paste(im3, (0, 0))
        out.paste(self.panel_cache[pk], (W3, 0))
        return out


def render(n, mode="video", k=8, out=None, t_from=None, t_to=None):
    from check_procedure import gate
    ok, hard = gate()
    if not ok and mode != "stills":                    # stills are a preview; the video is never drawn past a failure
        print("check_procedure.gate() failed: not rendering", {k: len(v) for k, v in hard.items()}, flush=True)
        return 1
    t_b = time.time()
    B = build(n)
    print(f"ch{n}: built in {time.time() - t_b:.0f} s: {B.T:.0f} s, {len(B.events)} events, {len(B.shots)} shots, "
          f"{len(B.items)} items", flush=True)
    R = Renderer(B)
    if mode == "stills":
        sd = SCR / "stills"
        sd.mkdir(parents=True, exist_ok=True)
        times = []
        for sh in B.shots:
            times.append(min(sh["t0"] + 0.75 * (sh["t1"] - sh["t0"]), sh["t1"] - 0.05))
        if len(times) > k:
            idx = np.linspace(0, len(times) - 1, k).round().astype(int)
            times = [times[i] for i in idx]
        paths = []
        for i, t in enumerate(times):
            sh = next(s for s in B.shots if s["t0"] <= t < s["t1"] + 1e-6)
            R.setup_shot(sh)
            img = R.frame3d(t)
            im = R.compose(img, t)
            p = sd / f"ch{n}-{i:02d}-{t:06.1f}s.png"
            im.save(p)
            paths.append(str(p))
        print("\n".join(paths))
        return 0
    od = SCR / "ch"
    od.mkdir(parents=True, exist_ok=True)
    out = out or od / f"ch{n}.mp4"
    T0 = t_from or 0.0
    T1 = min(t_to or B.T, B.T)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W3 + WP}x{H3}",
           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p",
           str(out)]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    nf = int(round((T1 - T0) * FPS))
    cur = None
    t_r = time.time()
    last_pk, last_bytes, last_img3 = None, None, None
    for f in range(nf):
        t = T0 + f / FPS
        sh = None
        for s in B.shots:
            if s["t0"] <= t < s["t1"]:
                sh = s
                break
        if sh is None:
            sh = B.shots[-1]
        if sh is not cur:
            R.setup_shot(sh)
            cur = sh
        img3 = R.frame3d(t)
        k = R.event_at(t)
        pk = (id(img3), k, date_at(B, B.events[k] if B.events else None, t))
        if pk == last_pk:
            ff.stdin.write(last_bytes)
            continue
        im = R.compose(img3, t)
        last_bytes = im.tobytes()
        last_pk = pk
        ff.stdin.write(last_bytes)
        if f % (FPS * 20) == 0:
            el = time.time() - t_r
            print(f"  ch{n}: {t:7.1f}/{T1:.0f} s  ({el:.0f} s elapsed, {el / max(f, 1) * 1000:.0f} ms/frame)", flush=True)
    ff.stdin.close()
    ff.wait()
    print(f"ch{n}: {out} ({nf} frames, {time.time() - t_r:.0f} s)", flush=True)
    return 0


def plan(ns):
    out = {}
    for n in ns:
        B = build(n)
        out[n] = dict(title=B.ch["title"], length_s=round(B.T, 1), events=len(B.events), shots=len(B.shots),
                      steps=len(getattr(B, "steps", []) or []),
                      shot_lengths=[round(s["t1"] - s["t0"], 1) for s in B.shots],
                      shots_t=[[round(s["t0"], 2), round(s["t1"], 2)] for s in B.shots],
                      ev=[dict(t0=round(e["t0"], 2), t1=round(e.get("t1", e["t0"]), 2), kind=(e.get("step") or {}).get("kind", ""),
                               id=(e.get("step") or {}).get("id", ""), section=(e.get("step") or {}).get("section", ""),
                               title=(e.get("step") or {}).get("title", ""), what=(e.get("step") or {}).get("what", ""),
                               module=(e.get("step") or {}).get("module", ""))
                          for e in B.events])
        print(n, out[n]["title"], out[n]["length_s"], "s", out[n]["events"], "events", out[n]["shots"], "shots",
              flush=True)
    return out


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] == "plan":
        ns = [int(x) for x in a[1:]] or [c["n"] for c in CHAPTERS if c["stage"]]
        res = plan(ns)
        OUT.mkdir(exist_ok=True)
        json.dump(res, open(OUT / "timeline.json", "w"), indent=1)
    elif a[0] == "stills":
        sys.exit(render(int(a[1]), "stills", k=int(a[2]) if len(a) > 2 else 8))
    elif a[0] == "render":
        n = int(a[1])
        if len(a) >= 4:                                    # a part of a long chapter: render N t_from t_to
            t_f, t_t = float(a[2]), float(a[3])
            sys.exit(render(n, out=SCR / "ch" / f"ch{n}-{int(t_f):05d}.mp4", t_from=t_f, t_to=t_t))
        sys.exit(render(n))
