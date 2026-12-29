"""The ST-25Y: turning, drilling on the axis, and live tools, on the same voxel grid as the mills.

The part frame is the program's: Z along the spindle axis, X radial (programs give X as a diameter; the reader
halves it). Turning tools remove a body of revolution, slice by slice: an OD tool everything at or outside its
nose's radius over the insert's width behind the nose, a boring bar everything inside, a drill on the axis its
cone and everything behind it. Live tools use the mill sweep: axial tools along -Z at the C angle, radial tools
along -X at C = 0, 90, 180 or 270 (other angles are listed as not simulated).
"""
from __future__ import annotations

import math
import re

import numpy as np

import sim as SM

# insert width behind the nose (mm) for the removal slab, by kind
SLAB = dict(od=8.0, groove=3.0, thread=2.0, id=6.0)


def lathe_tool(text: str) -> dict:
    """a turret station from its header comment, e.g. 'OD TURN AND FACE, DCGT 11T304 ...' or
    '6.10 DRILL, LIVE AXIAL'"""
    t = text.upper()
    out = dict(name=text.strip(), live=None)
    if "LIVE" in t:
        out["live"] = "radial" if "RADIAL" in t else "axial"
    m = re.search(r"(\d+\.\d+|\d+)\s*(?:MM)?\s*(?:DRILL|SPOT)", t)
    if "IN." in t:
        m2 = re.search(r"(\d+)/(\d+)\s*IN\.", t)
        if m2:
            out["d"] = 25.4 * int(m2.group(1)) / int(m2.group(2))
    if "d" not in out and m:
        out["d"] = float(m.group(1))
    if "TAP" in t:
        m3 = re.search(r"M(\d+(?:\.\d+)?)\s*X\s*(\d*\.?\d+)", t)
        out["kind"] = "tap"
        if m3:
            out["d"] = float(m3.group(1)) - float(m3.group(2))
    elif "SPOT" in t:
        out["kind"] = "drill"
        out["angle"] = 90.0
    elif "DRILL" in t:
        out["kind"] = "drill"
        out["angle"] = 118.0
    elif "BORING" in t:
        out["kind"] = "id"
        m4 = re.search(r"BORING BAR (\d+\.?\d*)", t)
        out["d"] = float(m4.group(1)) if m4 else 8.0
    elif "GROOV" in t or "PART" in t or "CUT-OFF" in t or "CUTOFF" in t:
        out["kind"] = "groove"
        m5 = re.search(r"(\d+\.?\d*)\s*(?:MM)?\s*WIDE", t)
        out["w"] = float(m5.group(1)) if m5 else 3.0
    elif "THREAD" in t:
        out["kind"] = "thread"
    elif "END MILL" in t:
        out["kind"] = "endmill"
        m6 = re.search(r"(\d+(?:\.\d+)?)\s*FLUTE\b", t.replace("3-FLUTE", ""))
        out["edge"] = float(m6.group(1)) if m6 else 12.0
    else:
        out["kind"] = "od"
    out.setdefault("d", 6.0)
    out.setdefault("edge", 30.0)
    out["stickout"] = out.get("stickout", 45.0)
    out["shape"] = {"drill": "drill", "tap": "tap", "endmill": "endmill"}.get(out["kind"], "endmill")
    return out


class LatheMaterial:
    """turning removal on a Grid whose Z is the spindle axis"""

    def __init__(self, g: SM.Grid):
        self.g = g
        X = g.centers(0)[:, None]
        Y = g.centers(1)[None, :]
        self.R = np.sqrt(X * X + Y * Y)
        self.zc = g.centers(2)

    def turn(self, a, b, tool: dict, remove=True, dirty=None):
        """material in (and, if remove, removed from) a turning or on-axis tool's sweep from a to b
        (x radius, y, z). Returns the voxel count."""
        kind = tool["kind"]
        g = self.g
        ra, za = a[0], a[2]
        rb, zb = b[0], b[2]
        if kind == "drill" or kind == "tap":
            half = math.radians(tool.get("angle", 118.0)) / 2
            r = tool["d"] / 2
            z0 = min(za, zb)
            k0 = int(np.searchsorted(self.zc, z0))
            n = 0
            for k in range(k0, len(self.zc)):
                rr = min(r, (self.zc[k] - z0) * math.tan(half))
                if rr <= 0:
                    continue
                m2 = self.R <= rr
                col = g.occ[:, :, k]
                hit = col & m2
                c = int(hit.sum())
                if c:
                    n += c
                    if remove:
                        col[m2] = False
            if remove and n and dirty is not None:
                dirty.append([(0, int(g.n[0])), (0, int(g.n[1])), (k0, int(g.n[2]))])
            return n
        L = tool.get("w", SLAB.get(kind, 8.0))
        z_lo, z_hi = min(za, zb), max(za, zb) + L
        k0 = int(np.searchsorted(self.zc, z_lo))
        k1 = int(np.searchsorted(self.zc, z_hi, side="right"))
        n = 0
        for k in range(k0, k1):
            z = self.zc[k]
            # the parameter range where the slab [z(t), z(t) + L] covers this slice
            if abs(zb - za) < 1e-9:
                if not (za - 1e-9 <= z <= za + L + 1e-9):
                    continue
                rs = (ra, rb)
            else:
                t0 = (z - L - za) / (zb - za)
                t1 = (z - za) / (zb - za)
                lo, hi = max(0.0, min(t0, t1)), min(1.0, max(t0, t1))
                if lo > hi:
                    continue
                rs = (ra + lo * (rb - ra), ra + hi * (rb - ra))
            col = g.occ[:, :, k]
            if kind == "id":
                m2 = self.R <= max(rs)
            else:
                m2 = self.R >= min(rs)
            hit = col & m2
            c = int(hit.sum())
            if c:
                n += c
                if remove:
                    col[m2] = False
        if remove and n and dirty is not None:
            dirty.append([(0, int(g.n[0])), (0, int(g.n[1])), (k0, k1)])
        return n


def live_view(g: SM.Grid, tool: dict, c_deg: float | None):
    """the setup view a live tool cuts in, and how to turn a machine-frame move into it. Axial tools work at any
    C (the part frame is the machine frame turned by -C about Z). Radial tools need C at a right angle, else None."""
    c = (c_deg or 0.0) % 360.0
    if tool.get("live") != "radial":
        cr, sr = math.cos(math.radians(-c)), math.sin(math.radians(-c))
        v = g.view(np.eye(3), (0, 0, 0))

        def to_part(p):
            x, y, z = p
            return (cr * x - sr * y, sr * x + cr * y, z)
        return v, to_part
    if abs(c - 90.0 * round(c / 90.0)) > 0.01:
        return None
    q = round(c / 90.0) % 4
    cs, sn = [(1, 0), (0, 1), (-1, 0), (0, -1)][q]
    Rc = np.array([[cs, -sn, 0], [sn, cs, 0], [0, 0, 1]], float)     # part -> machine at this C
    P = np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0]], float)           # machine -> view (x: Y, y: Z, z: X)
    v = g.view(P @ Rc, (0, 0, 0))

    def to_view(p):
        return tuple(P @ np.asarray(p, float))
    return v, to_view
