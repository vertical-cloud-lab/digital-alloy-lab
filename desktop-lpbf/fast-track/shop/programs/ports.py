#!/usr/bin/env python3
"""The port blocks' tilted flange planes (issue 486, every-step video beat 2.0071) on the VF-4. Each program is checked
on a voxel model (mill4.py).

MK-19b is the camera port block: 33.9 deg on the box's door (FT-1 T3) and 24.8 deg on the cube (FT-1V). MK-21a is the
light-port block, at 15 and 30 deg. The ST-25Y turns each one along its boss's axis (st25y.py O21921, O21922, O22111,
O22112): bore, window seat and SM1 thread in one chucking, inside a collar just big enough to hold the tilted flange.
What the lathe can't make is left for the mill: the flange's sealing face, outline, O-ring groove and four screw
holes, and the counterbores on its top. The shop plan (../README.md) puts the flange planes on the VF-4's rotary,
which indexes to each tilt in place of a sine plate's gauge blocks.

What holds the piece. The collar covers the boss. On MK-19b only 0.19-0.33 mm of the Ø30.48 boss stands past it, and
the flange's high edge runs nearly the collar's whole length, so neither the boss nor the collar can be gripped while
the flange is cut. The piece's own SM1 thread can be, and it is the same thread on all four pieces and the datum of
the optical axis:
  - Op 1 (rotary; O31921, O31923, O32111, O32113) uses FX-3. FX-3 is a 1 in. 6061 plate between the rotary's faceplate
    and the tailstock (as FX-2's mandrel), its top face on the A axis at A0. A Ø29 x 20 column stands square to the
    plate, its axis crossing the A axis, with an SM1 internal thread in its end (turned as the port blocks' own). A
    Thorlabs SM1T2 coupler screws into the column, and the piece screws onto the coupler until the boss's end face
    seats on the column's end. The turned body is round, so where it stops turning on the thread doesn't matter.
    At A0 the piece's axis is vertical with the sealing-face end up, and A = -tilt levels the sealing plane. Then:
      - the 2.5 in. face mill takes the collar down to the sealing face, one pass a level;
      - the 1/2 in. end mill cuts away everything outside the flange's outline. The column is narrower than the
        boss, so the end mill reaches the collar's far end;
      - the 2 mm end mill cuts the face groove;
      - the spot drill and the 3.4 mm drill make the four holes.
  - Op 2 (3-axis on the VF-4 or DM-1; O31922, O31924, O32112, O32114) holds the piece sealing face down in soft jaws.
    The jaws are bored (MK-19b) or milled (MK-21a) to the flange's outline, 2.5 deep on a step, and a Ø3 pin in the
    step through one of the holes sets the turn. Then:
      - the 1/4 in. long-flute end mill clears the collar around the tilted boss down to the flange's top, in 2.0 mm
        Z-levels, then 0.3 mm levels where the boss's leaning sides need them;
      - the necked 1/8 in. end mill helixes the four Ø6 counterbores down to 3.0 from the sealing face. As the CAD
        draws them, they are open above through the boss.
What neither setup reaches: under the boss's leaning (+y) side the boss overhangs the flange's top. From above, a
vertical tool meets the boss; from below, it meets the flange. The check reports that wedge. It is a fillet between
the boss and the flange, on no fit and no seal, so file it or leave it.

The planner. Each level's paths are lines of equal distance (contourpy) from the part's outline above the tool's tip,
and from the fixture's outline plus 1 mm. They are clipped to where the tool removes stock. Open arcs start and end
outside the stock, and closed rings ramp in along themselves. Every pass climbs: with M03 (clockwise seen from
above) that puts the metal being cut on the right of the tool's travel (G41's side, CW round an outside, CCW in
a pocket).

    /tmp/venv/bin/python desktop-lpbf/fast-track/shop/programs/ports.py [MK-19b@33.9 ...]
      -> ports/O3....nc, out/ports.json, out/ports.md, out/ports-backplot/*.png
"""
from __future__ import annotations

import json
import math
import pathlib
import sys
import time

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import mill4 as M4  # noqa: E402

FT = HERE.parents[1]
OUTD = HERE / "ports"
OUTJ = HERE / "out"
PLOTS = OUTJ / "ports-backplot"
IN = 25.4
DATE = "2026-12-18"

# FX-3 (Op 1): the column's end (the shoulder the boss's end face seats on) above the A axis at A0, its radius (it
# bears on the boss's end face between the SM1 thread's Ø26.29 and the boss), the SM1T2 coupler's threaded radius
# inside the piece, and the plate (1 in. thick, its top face on the A axis; +-50 across, +-75 along A here)
Z_SH, R_ARB, R_CPL, CPL_IN = 20.0, 14.5, 12.9, 5.0     # the SM1T2 (12.7 long): 7.7 in the column, 5.0 out
PLATE = dict(t=25.4, half_w=50.0, half_l=75.0)
JAW = dict(grip=2.5)      # Op 2's soft jaws: their top above the step the sealing face sits on (Z0)
# the jaws themselves (one pair per flange shape, cut in place by O31900 / O32100 with op 2's G54): 6 in. aluminum soft
# jaws 1 in. thick and 1-1/2 in. tall, clamped on a 10 mm spacer low in the gap; the step under the flange 6 mm wide
# (round: room for the dowel) or 4 mm (square), a relief 2 deep inside it, the square's X walls 0.025 clear each side
JAWS = dict(L=152.4, T=25.4, H=38.1, gap=10.0, skim=0.3, relief=2.0, step=dict(round=6.0, square=4.0), sq_clear=0.025,
            dowel_d=3.175, dowel_deep=7.5, dowel_proud=2.0, spacer=(-30.0, -17.5))
JAW_PROGS = dict(round=("O31900", "JAWS-MK-19b"), square=("O32100", "JAWS-MK-21a"))
# the hole MK-19b's dowel goes through: holes[k] (phase + 45 + 90k deg). Box 103.4 deg (+Y jaw), cube 288.4 deg (-Y
# jaw): 41 mm apart, so both dowel holes fit in one pair; the other block's sits empty under the flange
PIN_HOLE = {"MK-19b@33.9": 0, "MK-19b@24.8": 2}
JAW_DIMS, JAW_PINS = {}, []      # the flanges' half-sizes and the dowel holes, set by load_cases()
CLR_FIX = 1.0             # the tool's tip stays this far above a fixture
FINE = 0.3                # Z step of the levels on the boss's leaning sides
G2 = 0.1                  # the planner's pixel (mm)
VOX = 0.5                 # the check's voxel (mm); FINE_VOX for the box round one hole and the groove
FINE_VOX = 0.15
JAW_VOX = 0.25           # the jaw programs' check

CASES = {
    "MK-19b@33.9": dict(pid="MK-19b", where="box door (FT-1 T3)", lathe="O21921", ops=("O31921", "O31922"),
                        slug="MK-19b-box", cam=("FT-1", "t3")),
    "MK-19b@24.8": dict(pid="MK-19b", where="cube (FT-1V)", lathe="O21922", ops=("O31923", "O31924"),
                        slug="MK-19b-cube", cam=("FT-1V",)),
    "MK-21a@15.0": dict(pid="MK-21a", where="light port, 15 deg", lathe="O22111", ops=("O32111", "O32112"),
                        slug="MK-21a-15"),
    "MK-21a@30.0": dict(pid="MK-21a", where="light port, 30 deg", lathe="O22112", ops=("O32113", "O32114"),
                        slug="MK-21a-30"),
}


def load_cases():
    """the turned bodies' dimensions as st25y.py made them (out/st25y.json), the flanges' from mon_parts, and MK-19b's
    screw phase from its frame on the enclosure (as st25y.py's export of the targets)"""
    sys.path.insert(0, str(FT / "fab"))
    sys.path.insert(0, str(FT / "cad"))
    import parts as F  # noqa: E402
    MOP = F.M.MOP
    lathe = {p["file"].split("/")[1][:6]: p["port"] for p in json.load(open(OUTJ / "st25y.json"))["programs"]
             if "port" in p}
    out = {}
    for key, c in CASES.items():
        q = dict(c, key=key, **lathe[c["lathe"]])
        if c["pid"] == "MK-19b":
            d = MOP.MK19B
            _, tilt, phase = MOP.mk19b_frame(F.M.camera_geometry(*c["cam"]))
            assert abs(tilt - q["tilt"]) < 0.01, (tilt, q["tilt"])
            q.update(round=True, R_fl=d["d"] / 2, rb=d["boss_r"], groove=d["groove"], phase=phase,
                     holes=[(d["screws_r"] * math.cos(math.radians(phase + 45 + 90 * k)),
                             d["screws_r"] * math.sin(math.radians(phase + 45 + 90 * k))) for k in range(4)])
        else:
            d = MOP.MK21
            q.update(round=False, W=d["w"] / 2, rb=d["boss_r"], groove=d["groove"], phase=0.0,
                     holes=[(sx * d["screws"], sy * d["screws"]) for sx in (-1, 1) for sy in (-1, 1)])
        q["s_bot"] = q["s_lo"] - 1.0           # O2....'s part-off: the GR3's -Z corner at s_lo - 4, so the face at s_lo - 1
        out[key] = q
    JAW_DIMS.update(round=MOP.MK19B["d"] / 2, square=MOP.MK21["w"] / 2)
    JAW_PINS[:] = [out[k]["holes"][PIN_HOLE[k]] for k in PIN_HOLE]
    (ax, ay), (bx, by) = JAW_PINS
    assert math.hypot(ax - bx, ay - by) > 10.0
    for px, py in JAW_PINS:                    # each dowel hole in a jaw (clear of the gap) and on the round's step
        assert abs(py) - JAWS["dowel_d"] / 2 > JAWS["gap"] / 2 + 2.0, (px, py)
        assert JAW_DIMS["round"] - JAWS["step"]["round"] + 0.5 < math.hypot(px, py) - JAWS["dowel_d"] / 2
    return out


# ----------------------------------------------------------------------------------------------------------------------
# geometry, analytic, in the block's frame (mon_parts): z = 0 the sealing face, +z out, the boss's axis (0, sin e, cos e)
# ----------------------------------------------------------------------------------------------------------------------
class Geo:
    def __init__(self, c):
        self.c = c
        e = math.radians(c["tilt"])
        self.e, self.sa, self.ca = e, math.sin(e), math.cos(e)
        self.axis = np.array([0.0, self.sa, self.ca])
        self.t = c["t"]
        self.gi, self.go, self.gd = c["groove"][0] / 2, c["groove"][1] / 2, c["groove"][2]

    def sl(self, y, z):
        return y * self.sa + z * self.ca, y * self.ca - z * self.sa

    def outline(self, x, y):
        c = self.c
        if c["round"]:
            return x * x + y * y <= c["R_fl"] ** 2
        return (np.abs(x) <= c["W"]) & (np.abs(y) <= c["W"])

    def bores(self, x, s, l):
        """the turned bore, seat and SM1 thread (all four pieces' along their whole length)"""
        c = self.c
        r2 = x * x + l * l
        return (r2 <= (c["bore"] / 2) ** 2) | ((s >= c["s_w"]) & (r2 <= (c["seat"] / 2) ** 2)) | \
               ((s >= c["s_w"] + c["seat_l"]) & (r2 <= (c["thread"] / 2) ** 2))

    def part(self, x, y, z):
        c, t = self.c, self.t
        s, l = self.sl(y, z)
        r2 = x * x + l * l
        body = (self.outline(x, y) & (z >= 0) & (z <= t)) | ((z >= 0) & (s <= c["s_end"]) & (r2 <= c["rb"] ** 2))
        body &= ~self.bores(x, s, l)
        rr = x * x + y * y
        body &= ~((z <= self.gd) & (rr >= self.gi ** 2) & (rr <= self.go ** 2))
        for hx, hy in c["holes"]:
            d2 = (x - hx) ** 2 + (y - hy) ** 2
            body &= ~(d2 <= 1.7 ** 2) & ~((d2 <= 3.0 ** 2) & (z >= t - 3.0))
        return body

    def stock(self, x, y, z):
        """the turned body (st25y.py's port()): collar from the part-off to s_c1, boss to s_end"""
        c = self.c
        s, l = self.sl(y, z)
        r2 = x * x + l * l
        body = ((s >= c["s_bot"]) & (s <= c["s_c1"]) & (r2 <= (c["collar"] / 2) ** 2)) | \
               ((s > c["s_c1"]) & (s <= c["s_end"]) & (r2 <= c["rb"] ** 2))
        return body & ~self.bores(x, s, l)

    def fix1(self, x, y, z):
        """FX-3: the SM1T2 in the piece's thread, the column, the plate"""
        c = self.c
        s, l = self.sl(y, z)
        r2 = x * x + l * l
        se = c["s_end"]
        return ((s >= se - CPL_IN) & (s <= se) & (r2 <= R_CPL ** 2)) | \
               ((s >= se) & (s <= se + Z_SH) & (r2 <= R_ARB ** 2)) | \
               ((s >= se + Z_SH) & (s <= se + Z_SH + PLATE["t"]) & (np.abs(x) <= PLATE["half_l"]) &
                (np.abs(l) <= PLATE["half_w"]))

    def fix2(self, x, y, z):
        """Op 2's soft jaws as O31900 / O32100 cut them (jaw_solid), with this block's dowel standing in its hole"""
        c = self.c
        kind = "round" if c["round"] else "square"
        sol = jaw_solid(kind, x, y, z, cut=True)
        if kind == "round":
            px, py = c["holes"][PIN_HOLE[c["key"]]]
            sol |= (np.hypot(x - px, y - py) <= JAWS["dowel_d"] / 2) & (z >= -JAWS["dowel_deep"]) & \
                (z <= JAWS["dowel_proud"])
        return sol

    # --- vertical lines through the pixels: where the part and the fixtures are ------------------------------------
    def cyl_iv(self, x, y, r, s0, s1):
        """z interval of each vertical line (x, y) inside the cylinder of radius r round the axis, s0 <= s <= s1"""
        w2 = r * r - x * x
        ok = w2 >= 0
        w = np.sqrt(np.where(ok, w2, 0.0))
        z0 = np.maximum((y * self.ca - w) / self.sa, (s0 - y * self.sa) / self.ca)
        z1 = np.minimum((y * self.ca + w) / self.sa, (s1 - y * self.sa) / self.ca)
        ok &= z1 >= z0
        return np.where(ok, z0, np.nan), np.where(ok, z1, np.nan)

    def part_span(self, x, y):
        """(lowest z, highest z) of the part on each vertical line (nan where none): every end of a piece of the
        part's line is an end of the flange, of the boss, or of a cut through them; test each candidate"""
        c, t = self.c, self.t
        cand_lo, cand_hi = [np.zeros_like(x), np.full_like(x, self.gd), np.full_like(x, t - 3.0)], \
                           [np.full_like(x, t), np.full_like(x, t - 3.0)]
        b0, b1 = self.cyl_iv(x, y, c["rb"], -40.0, c["s_end"])
        cand_lo.append(np.maximum(b0, 0.0))
        cand_hi.append(b1)
        for r, s0 in ((c["bore"] / 2, -40.0), (c["seat"] / 2, c["s_w"]), (c["thread"] / 2, c["s_w"] + c["seat_l"])):
            q0, q1 = self.cyl_iv(x, y, r, s0, c["s_end"] + 1.0)
            cand_lo.append(q1)
            cand_hi.append(q0)
        lo = np.full(x.shape, np.inf)
        hi = np.full(x.shape, -np.inf)
        for z in cand_lo:
            zz = np.where(np.isnan(z), 0.0, z) + 1e-4
            ok = ~np.isnan(z) & self.part(x, y, zz)
            lo = np.where(ok & (zz < lo), zz, lo)
        for z in cand_hi:
            zz = np.where(np.isnan(z), 0.0, z) - 1e-4
            ok = ~np.isnan(z) & self.part(x, y, zz)
            hi = np.where(ok & (zz > hi), zz, hi)
        return lo, hi

    def fix1_low(self, x, y):
        """lowest z of FX-3 on each vertical line"""
        c = self.c
        se = c["s_end"]
        lo = np.full(x.shape, np.inf)
        for r, s0, s1 in ((R_CPL, se - CPL_IN, se), (R_ARB, se, se + Z_SH)):
            z0, _ = self.cyl_iv(x, y, r, s0, s1)
            lo = np.where(~np.isnan(z0), np.minimum(lo, z0), lo)
        s0, s1 = se + Z_SH, se + Z_SH + PLATE["t"]
        w = PLATE["half_w"]
        z0 = np.maximum((y * self.ca - w) / self.sa, (s0 - y * self.sa) / self.ca)
        z1 = np.minimum((y * self.ca + w) / self.sa, (s1 - y * self.sa) / self.ca)
        ok = (z1 >= z0) & (np.abs(x) <= PLATE["half_l"])
        return np.where(ok, np.minimum(lo, z0), lo)


# ----------------------------------------------------------------------------------------------------------------------
# the planner: Z-levels of contour-parallel passes, from the part's (and fixture's) outline above the tip
# ----------------------------------------------------------------------------------------------------------------------
class Plan:
    """one op's frame. depth d grows into the piece: op 1 d = z (tool on the sealing face's side), op 2 d = -z.
    to_m(x, y, d): machine X Y Z of a tool tip over the block's (x, y) at depth d"""

    def __init__(self, G, op, grid, X3, stockv, target, fix_low_d, to_m, mflip):
        self.G, self.op, self.g = G, op, grid
        self.stockv, self.target = stockv, target
        self.Dv = X3[2] if op == 1 else -X3[2]
        self.xs = np.arange(-56.0, 56.0 + 1e-9, G2)
        self.ys = np.arange(-56.0, 60.0 + 1e-9, G2)
        PX, PY = np.meshgrid(self.xs, self.ys, indexing="ij")
        lo, hi = G.part_span(PX, PY)
        self.part_d = lo if op == 1 else -hi                   # the part's nearest depth on each line (inf: none)
        self.part_d = np.where(np.isfinite(self.part_d), self.part_d, np.inf)
        self.fix_d = fix_low_d(PX, PY) if fix_low_d is not None else np.full(PX.shape, np.inf)
        self.to_m, self.mflip = to_m, mflip                    # mflip: the machine's Y is -y (op 1)
        self.vx, self.vy = grid.c[0], grid.c[1]

    def with_stock(self, stockv):
        import copy
        q = copy.copy(self)
        q.stockv = stockv
        return q

    def keep_out(self, d):
        return (self.part_d < d - 1e-3) | (self.fix_d <= d + CLR_FIX)

    def need(self, d0, d1):
        """the stock a pass at depth d1 cuts after one at d0: every voxel whose depth span (its center +- h/2)
        reaches into (d0, d1]. Counting centers alone dropped a face's last pass when the level before it sat on a
        voxel center: the skin between was thinner than a voxel"""
        hh = self.g.h / 2
        m = self.stockv & ~self.target & (self.Dv + hh > d0 + 1e-6) & (self.Dv - hh < d1 - 1e-6)
        return m.any(axis=2)

    def edt(self, mask, h):
        from scipy import ndimage
        if not mask.any():
            return np.full(mask.shape, np.inf)
        return ndimage.distance_transform_edt(~mask, sampling=h)

    def sample(self, A, xs, ys, P, h):
        i = np.clip(np.round((P[:, 0] - xs[0]) / h).astype(int), 0, len(xs) - 1)
        j = np.clip(np.round((P[:, 1] - ys[0]) / h).astype(int), 0, len(ys) - 1)
        return A[i, j]

    def lines(self, F, level):
        import contourpy
        gen = contourpy.contour_generator(self.xs, self.ys, np.where(np.isfinite(F), F, 1e6).T)
        return [ln for ln in gen.lines(level) if len(ln) >= 3]

    def runs(self, ln, keep_fn, grow=1.0, step=0.25):
        """resample a contour line, keep where keep_fn, grow the kept spans by `grow` mm, split; closed if whole"""
        closed = np.allclose(ln[0], ln[-1], atol=1e-6)
        seg = np.diff(ln, axis=0)
        s = np.concatenate([[0.0], np.cumsum(np.hypot(seg[:, 0], seg[:, 1]))])
        if s[-1] < 0.5:
            return []
        n = max(int(s[-1] / step), 3)
        u = np.linspace(0.0, s[-1], n + 1)
        P = np.stack([np.interp(u, s, ln[:, 0]), np.interp(u, s, ln[:, 1])], 1)
        k = keep_fn(P)
        if not k.any():
            return []
        if k.all():
            return [(P, closed)]
        g = int(round(grow / step))
        kk = k.copy()
        for sh in range(1, g + 1):
            kk[sh:] |= k[:-sh]
            kk[:-sh] |= k[sh:]
            if closed:
                kk[:sh] |= k[-sh:]
                kk[-sh:] |= k[:sh]
        out, cur = [], []
        for i in range(len(P)):
            if kk[i]:
                cur.append(i)
            elif cur:
                out.append(cur)
                cur = []
        if cur:
            out.append(cur)
        if closed and len(out) > 1 and out[0][0] == 0 and out[-1][-1] == len(P) - 1:
            out[0] = out[-1] + out[0][1:]
            out.pop()
        return [(P[idx], False) for idx in out if len(idx) >= 3]

    def orient(self, P, F, sign):
        """climb with M03: the metal being cut on the right of the travel in machine XY (a tooth enters it at the
        full chip and leaves thin). sign -1: that metal is toward lower F (rings round the part); +1: toward higher F
        (pockets from the outside in)"""
        m = len(P) // 2
        tx, ty = P[m + 1] - P[m - 1]
        gx, gy = np.gradient(np.where(np.isfinite(F), F, 1e6), G2)
        q = P[m:m + 1]
        gxx = self.sample(gx, self.xs, self.ys, q, G2)[0] * sign
        gyy = self.sample(gy, self.xs, self.ys, q, G2)[0] * sign
        if self.mflip:                                         # machine (X, Y) = (x, -y): mirror the direction
            ty, gyy = -ty, -gyy
        return P if (-ty * gxx + tx * gyy) < 0 else P[::-1]

    def level_paths(self, d, d_prev, r_t, allow, so, extra_keep=None, only_ring0=False):
        """the passes at depth d: (P local xy, closed, d, d_prev)"""
        need = self.need(d_prev, d)
        if not need.any():
            return []
        dn = self.edt(need, self.g.h)                            # mm to the nearest voxel of stock to cut
        near = lambda P: self.sample(dn, self.vx, self.vy, P, self.g.h) < r_t - 0.05
        K = self.keep_out(d)
        out = []
        if K.any():
            dK = self.edt(K, G2)
            if only_ring0:
                levels = [r_t + allow + 0.005]
            else:
                pix = need.nonzero()
                Pn = np.stack([self.vx[pix[0]], self.vy[pix[1]]], 1)
                far = float(self.sample(dK, self.xs, self.ys, Pn, G2).max())
                nlev = int(math.ceil(max(far + r_t - (r_t + allow), 0.0) / so))
                levels = [r_t + allow + 0.005 + i * so for i in range(nlev, -1, -1)]
            for L in levels:
                for ln in self.lines(dK, L):
                    keep = near if extra_keep is None else (lambda P: near(P) & extra_keep(P))
                    for P, closed in self.runs(ln, keep):
                        out.append((self.orient(P, dK, -1), closed, d, d_prev, only_ring0))
        else:
            # nothing of the part or the fixture above this level: pocket the stock's slab from its outside in
            from scipy import ndimage
            T = np.zeros((len(self.xs), len(self.ys)), bool)
            Pg = np.stack(np.meshgrid(self.xs, self.ys, indexing="ij"), -1).reshape(-1, 2)
            T = (self.sample(dn, self.vx, self.vy, Pg, self.g.h) < r_t - 0.3).reshape(T.shape)
            dT = ndimage.distance_transform_edt(T, sampling=G2)
            i = 0
            while True:
                L = 0.05 + i * so
                if L > dT.max():
                    break
                for ln in self.lines(dT, L):
                    for P, closed in self.runs(ln, near):
                        out.append((self.orient(P, dT, +1), closed, d, d_prev, False))
                i += 1
        return out

    def op_levels(self, d_top, d_bot, step, r_t, allow, so, flats=(), fine=False):
        """coarse levels from d_top to d_bot (step, plus each depth in flats), each followed by FINE levels over the
        slab where the part's outline above the tip grows (the leaning sides), clipped to where the coarse pass
        couldn't reach"""
        ds = sorted(set([round(v, 4) for v in list(np.arange(d_top + step, d_bot, step)) + [d_bot] +
                         [f for f in flats if d_top < f < d_bot]]))
        paths, prev = [], d_top
        for d in ds:
            paths += self.level_paths(d, prev, r_t, allow, so)
            if fine:
                Kc = self.edt(self.keep_out(d), G2)
                coarse_out = lambda P, Kc=Kc: self.sample(Kc, self.xs, self.ys, P, G2) < r_t + allow - 0.02
                f_prev = prev
                for df in np.arange(prev + FINE, d - 1e-6, FINE):
                    paths += self.level_paths(df, f_prev, r_t, 0.0, so, extra_keep=coarse_out, only_ring0=True)
                    f_prev = df
            prev = d
        return paths


# ----------------------------------------------------------------------------------------------------------------------
# G-code
# ----------------------------------------------------------------------------------------------------------------------
def simplify(P, closed, tol=0.01):
    from shapely.geometry import LineString
    q = np.asarray(LineString(P).simplify(tol, preserve_topology=False).coords)
    if closed and not np.allclose(q[0], q[-1]):
        q = np.vstack([q, q[:1]])
    return q


def emit_paths(p, plan, paths, key, z_clear, ramp_deg=3.0):
    """each pass: up to z_clear, over its start, down to 1 mm above the last level, then a plunge (open arcs start
    outside the stock) or a ramp along the ring (closed rings), the pass, and up. A ring on a 0.3 mm finishing level
    is only the ramp: the next level's ramp takes what one ramp leaves"""
    f = M4.tool_feed(key)
    fz = f / 2
    r_t = M4.tool(key)["d"] / 2
    n_lines0 = len(p.body)
    for P, closed, d, d_prev, fine in paths:
        P = simplify(P, closed)
        if len(P) < 2:
            continue
        M = np.array([plan.to_m(x, y, d) for x, y in P])
        z_cut, z_prev = M[0, 2], plan.to_m(P[0][0], P[0][1], d_prev)[2]
        p.g0(z=z_clear)
        p.g0(x=M[0, 0], y=M[0, 1])
        p.g0(z=z_prev + 1.0)
        if closed:
            seg = np.hypot(*np.diff(M[:, :2], axis=0).T)
            L = float(seg.sum())
            drop = z_prev - z_cut
            laps = max(1, int(math.ceil(drop / max(L * math.tan(math.radians(ramp_deg)), 1e-6))))
            p.g1(z=z_prev, f=fz)
            cum = np.concatenate([[0.0], np.cumsum(seg)])
            first = True
            for lap in range(laps):
                for k in range(1, len(M)):
                    zz = z_prev - drop * (lap * L + cum[k]) / (laps * L)
                    p.g1(x=M[k, 0], y=M[k, 1], z=zz, f=fz if first else None)
                    first = False
            first = True
            for k in range(1, len(M) if not fine else 1):
                p.g1(x=M[k, 0], y=M[k, 1], f=f if first else None)
                first = False
        else:
            p.g1(z=z_cut, f=fz)
            first = True
            for k in range(1, len(M)):
                p.g1(x=M[k, 0], y=M[k, 1], f=f if first else None)
                first = False
        p.g0(z=z_clear)
    return len(p.body) - n_lines0


def helix_circle(p, X, Y, r_c, z_top, z_bot, pitch, f, full=True):
    """a helix of radius r_c (the tool center) round (X, Y) from z_top down to z_bot, CCW (climb on the inside of a
    hole with M03), then a full turn at z_bot"""
    p.g0(x=X + r_c, y=Y)
    p.g0(z=z_top + 1.0)
    p.g1(z=z_top, f=f)
    z = z_top
    while z > z_bot + 1e-9:
        z = max(z - pitch, z_bot)
        p.arc(X + r_c, Y, -r_c, 0.0, cw=False, z=z, f=f)
    if full:
        p.arc(X + r_c, Y, -r_c, 0.0, cw=False, f=f)


def tipl(d, ang=118.0):
    return d / 2 / math.tan(math.radians(ang / 2))


# ----------------------------------------------------------------------------------------------------------------------
# the two setups
# ----------------------------------------------------------------------------------------------------------------------
def op1_frame(G):
    c = G.c
    H = c["s_end"] + Z_SH
    Yc, Zf = H * G.sa, H * G.ca                      # the sealing face's center and height at A = -tilt
    R0 = np.array([[1.0, 0.0, 0.0], [0.0, -G.ca, G.sa], [0.0, -G.sa, -G.ca]])
    assert abs(np.linalg.det(R0) - 1.0) < 1e-9

    def mount(P, a):
        Q = (P - c["s_end"] * G.axis) @ R0.T
        Q[:, 2] += Z_SH
        return Q @ M4.rot_x(a).T

    # at A = -tilt the block's frame is (x, -y, -z) about the sealing face's center
    chk = mount(np.array([[0.0, 0.0, 0.0], [1.0, 2.0, 3.0]]), -c["tilt"])
    assert np.allclose(chk[0], (0.0, Yc, Zf)) and np.allclose(chk[1] - chk[0], (1.0, -2.0, -3.0)), chk
    return mount, (lambda x, y, d: (x, Yc - y, Zf - d)), Yc, Zf


def header1(c, G, Yc, Zf, z_index):
    o2 = c["ops"][1]
    return [
        "%s %s, %s [%.3f DEG]: OP 1 OF 2, ON THE ROTARY: THE SEALING FACE, THE FLANGE'S OUTLINE, THE O-RING GROOVE "
        "AND 4 X D3.4" % (c["pid"], "CAMERA PORT BLOCK" if c["pid"] == "MK-19b" else "LIGHT-PORT BLOCK",
                          c["where"].upper(), c["tilt"]),
        "STOCK: THE ST-25Y'S %s TURNED BODY [COLLAR D%.1f X %.1f, BORE D%.0f, SEAT D%.1f, SM1 THREAD], 6061-T6511"
        % (c["lathe"], c["collar"], c["s_c1"] - c["s_bot"], c["bore"], c["seat"]),
        "HOLD: FX-3 ON THE ROTARY [A 1 IN. PLATE FROM THE FACEPLATE TO THE TAILSTOCK, ITS TOP FACE ON THE A AXIS AT A0; "
        "A D29 COLUMN SQUARE TO IT, ITS AXIS CROSSING THE A AXIS, ITS END %.3f ABOVE THE A AXIS]. SCREW A THORLABS "
        "SM1T2 INTO THE COLUMN, THEN THE PIECE ONTO THE SM1T2 UNTIL THE BOSS'S END FACE SEATS ON THE COLUMN; SNUG IT "
        "WITH A STRAP WRENCH. THE BODY IS ROUND: ITS TURN ON THE THREAD DOES NOT MATTER" % Z_SH,
        "G54: X0 ON THE COLUMN'S AXIS, Y0 Z0 ON THE A AXIS [AS THE OTHER ROTARY PROGRAMS]",
        "A%.3f LEVELS THE SEALING FACE: Z%.3f, ITS CENTER AT X0 Y%.3f. DRY-RUN CHECK: AT A%.3f THE COLLAR'S FREE END "
        "LEANS TOWARD +Y. IF IT LEANS TOWARD -Y, THE ROTARY TURNS THE OTHER WAY: STOP" % (-c["tilt"], Zf, Yc, -c["tilt"]),
        "INDEXES AT Z%.1f [CLEAR OF THE PIECE'S SWING]. OP 2 IS %s, IN SOFT JAWS" % (z_index, o2),
    ]


def op1(c, G, plan, z_index, z_clear):
    mount, to_m, Yc, Zf = op1_frame(G)
    p = M4.Prog(c["ops"][0], c["slug"] + "_OP1", "%s %.1f DEG OP 1: SEALING FACE, OUTLINE, GROOVE, HOLES"
                % (c["pid"], c["tilt"]), header=header1(c, G, Yc, Zf, z_index), uses_a=True)
    p.writer = "PORTS.PY"
    d_top = float(plan.Dv[plan.stockv].min()) - 0.5
    # 1. the face mill, one pass along X a level, down to the sealing face
    fm = M4.tool(1)
    R = fm["d"] / 2
    p.tool(1, -60.0 - R, Yc, z_index, op="face the collar down to the sealing face, %.1f deep in <= 4.0 levels"
                                         % -d_top)
    p.index(-c["tilt"], z_index)
    ds = sorted(set([round(v, 4) for v in np.arange(d_top + 4.0, 0.0, 4.0)] + [0.0]))
    nlev, prev = 0, d_top
    for d in ds:
        need = plan.need(prev, d)
        prev = d
        if not need.any():
            continue
        ii, jj = need.nonzero()
        y0, y1 = plan.vy[jj].min() - plan.g.h, plan.vy[jj].max() + plan.g.h
        x0, x1 = plan.vx[ii].min() - plan.g.h, plan.vx[ii].max() + plan.g.h
        npass = 1 if y1 - y0 <= 2 * R - 6.0 else int(math.ceil((y1 - y0 - (2 * R - 6.0)) / (0.7 * 2 * R))) + 1
        ys = [(y0 + y1) / 2] if npass == 1 else list(np.linspace(y0 + R - 3.0, y1 - R + 3.0, npass))
        if d == 0.0:
            ys = [0.0]                                  # the sealing face: one pass over the flange's center
        for k, y in enumerate(ys):
            xa, xb = (x0 - R - 3.0, x1 + R + 3.0) if k % 2 == 0 else (x1 + R + 3.0, x0 - R - 3.0)
            X0, Y0, Z0 = to_m(xa, y, d)
            X1 = to_m(xb, y, d)[0]
            p.g0(z=z_clear)
            p.g0(x=X0, y=Y0)
            p.g0(z=Z0)
            p.g1(x=X1, f=M4.tool_feed(1))
            p.g0(z=z_clear)
        nlev += 1
    # 2. the outline: everything outside the flange, from the sealing face down to the collar's far end
    r2 = M4.tool(2)["d"] / 2
    need_all = plan.stockv & ~plan.target & (plan.Dv > 0.0)
    d_bot = float(plan.Dv[need_all].max()) if need_all.any() else 0.0
    paths = plan.op_levels(0.0, d_bot, 3.0, r2, 0.0, 0.4 * 2 * r2, flats=(c["t"],), fine=True)
    P0 = to_m(paths[0][0][0][0], paths[0][0][0][1], 0.0) if paths else (0.0, Yc, Zf)
    p.tool(2, P0[0], P0[1], z_clear, op="cut everything outside the flange's outline [%s] down to the collar's far "
                                        "end, %.1f deep: 3.0 levels, 0.3 where the boss leans out past the outline"
                                        % ("D%.1f" % (2 * c["R_fl"]) if c["round"] else "%.0f SQUARE" % (2 * c["W"]),
                                           d_bot))
    emit_paths(p, plan, paths, 2, z_clear)
    # 3. the O-ring groove: two circles of the 2 mm end mill, helical down 0.25 a turn
    rt5 = M4.tool(5)["d"] / 2
    f5 = M4.tool_feed(5)
    p.tool(5, G.gi + rt5, Yc, z_clear, op="O-ring groove D%.1f-D%.1f x %.2f deep [the CAD's]: a helix down on the inner circle, then once round the outer"
                                          % (2 * G.gi, 2 * G.go, G.gd))
    r_in, r_out = G.gi + rt5, G.go - rt5
    helix_circle(p, 0.0, Yc, r_in, Zf + 0.3, Zf - G.gd, 0.65, f5)
    p.g1(x=r_out, y=Yc, f=f5)
    p.arc(r_out, Yc, -r_out, 0.0, cw=False, f=f5)
    p.g1(x=(r_in + r_out) / 2, y=Yc, f=f5)
    p.g0(z=z_clear)
    # 4. the holes: spot, then 3.4 through the flange into the collar below it (op 2 takes that collar away)
    pts = [to_m(hx, hy, 0.0)[:2] for hx, hy in c["holes"]]
    p.tool(7, pts[0][0], pts[0][1], z_clear, op="spot 4 x D3.4: 90 deg, 0.8 deep")
    p.drill(pts, Zf + 1.0, Zf - 0.8, zi=Zf + 5.0)
    p.tool(27, pts[0][0], pts[0][1], z_clear, op="drill 4 x D3.4 to %.2f below the face [through the %.1f flange]"
                                                 % (c["t"] + 1.0 + tipl(3.4), c["t"]))
    p.drill(pts, Zf + 1.0, Zf - (c["t"] + 1.0 + tipl(3.4)), q=1.5, zi=Zf + 5.0)
    return p, mount


def header2(c, G):
    o1 = c["ops"][0]
    kind = "round" if c["round"] else "square"
    jo = JAW_PROGS[kind][0]
    if c["round"]:
        px, py = c["holes"][PIN_HOLE[c["key"]]]
        hold = ("HOLD: SEALING FACE DOWN IN THE SOFT JAWS %s CUT [BORED D%.2f, %.1f DEEP, ON A %.0f MM STEP], ON THE "
                "1/8 X 3/8 IN. DOWEL IN THE STEP AT X%.2f Y%.2f [%.1f PROUD] THROUGH THE D3.4 HOLE THERE: IT SETS THE "
                "TURN. THE BOSS LEANS TOWARD +Y" % (jo, 2 * c["R_fl"], JAW["grip"], JAWS["step"][kind], px, py,
                                                   JAWS["dowel_proud"]))
    else:
        hold = ("HOLD: SEALING FACE DOWN IN THE SOFT JAWS %s CUT [A %.0f SQUARE NOTCH %.1f DEEP ON A %.0f MM STEP, "
                "GRIPPING THE +-Y FACES]: THE NOTCH SETS X, Y AND THE TURN. PUT THE BOSS LEANING TOWARD +Y"
                % (jo, 2 * c["W"], JAW["grip"], JAWS["step"][kind]))
    return [
        "%s %s [%.3f DEG]: OP 2 OF 2, 3-AXIS: THE COLLAR AROUND THE TILTED BOSS DOWN TO THE FLANGE'S TOP [Z%.1f], "
        "THEN 4 X D6 C'BORES TO Z%.1f" % (c["pid"], c["where"].upper(), c["tilt"], c["t"], c["t"] - 3.0),
        "STOCK: %s'S RESULT" % o1,
        hold,
        "G54: THE ONE %s CUT THE JAWS IN: X0 Y0 ON THE FLANGE'S CENTER, Z0 ON THE STEP [THE SEALING FACE]" % jo,
        "NO VERTICAL TOOL REACHES UNDER THE BOSS'S +Y SIDE, WHERE IT OVERHANGS THE FLANGE'S TOP: A SMALL WEDGE IS LEFT "
        "THERE [SEE OUT/PORTS.MD]. FILE IT OR LEAVE IT: NO FIT OR SEAL IS THERE",
    ]


def op2(c, G, plan, z_clear, sim_fn):
    """the 1/2 in. end mill roughs the collar round the boss (0.3 mm left on the part's outline), then the 1/4 in.
    long-flute end mill finishes on what the roughing left (simulated first): 2.0 levels and the 0.3 levels on the
    boss's leaning sides, the flange's top at t; then the counterbores"""
    to_m = lambda x, y, d: (x, y, -d)
    p = M4.Prog(c["ops"][1], c["slug"] + "_OP2", "%s %.1f DEG OP 2: AROUND THE BOSS, C'BORES" % (c["pid"], c["tilt"]),
                header=header2(c, G))
    p.writer = "PORTS.PY"
    d_top = float(plan.Dv[plan.stockv].min()) - 0.5
    r2 = M4.tool(2)["d"] / 2
    paths = plan.op_levels(d_top, -c["t"], 3.0, r2, 0.3, 0.4 * 2 * r2, flats=(), fine=False)
    P0 = paths[0][0][0] if paths else (0.0, 0.0)
    p.tool(2, P0[0], P0[1], z_clear, op="rough the collar round the boss down to the flange's top, Z%.1f, in 3.0 "
                                        "levels, 0.3 left on the boss" % c["t"])
    emit_paths(p, plan, paths, 2, z_clear)
    rough = sim_fn(p)
    planf = plan.with_stock(rough)
    r10 = M4.tool(10)["d"] / 2
    paths = planf.op_levels(d_top, -c["t"], 2.0, r10, 0.0, 0.4 * 2 * r10, flats=(), fine=True)
    P0 = paths[0][0][0] if paths else (0.0, 0.0)
    p.tool(10, P0[0], P0[1], z_clear, op="finish round the boss and the flange's top: 2.0 levels, then 0.3 levels on "
                                         "the boss's leaning sides [steps about 0.3 x sin(tilt) deep]")
    emit_paths(p, planf, paths, 10, z_clear)
    # the counterbores: Ø6 from the top of the boss in their column (or the flange's top) down to t - 3
    r9 = M4.tool(9)["d"] / 2
    rc = 3.0 - r9
    f9 = M4.tool_feed(9) * rc / 3.0
    hx, hy = c["holes"][0]
    p.tool(9, hx + rc, hy, z_clear, op="4 x D6 c'bores to Z%.1f, helical 0.8 a turn from the top of the metal in "
                                       "each [the boss where they cut it]" % (c["t"] - 3.0))
    for hx, hy in c["holes"]:
        ang = np.linspace(0.0, 2 * math.pi, 73)
        rr = np.linspace(0.0, 3.0, 7)
        qx = (hx + np.outer(rr, np.cos(ang))).ravel()
        qy = (hy + np.outer(rr, np.sin(ang))).ravel()
        _, b1 = G.cyl_iv(qx, qy, c["rb"], -40.0, c["s_end"])
        ztop = max(c["t"], float(np.nanmax(b1)) if np.isfinite(b1).any() else c["t"]) + 0.3
        helix_circle(p, hx, hy, rc, ztop, c["t"] - 3.0, 0.8, f9)
        p.g1(x=hx, y=hy, f=f9)
        p.g0(z=z_clear)
    return p, (lambda P, a: P.copy())


# ----------------------------------------------------------------------------------------------------------------------
# Op 2's soft jaws: their solid (op 2's fixture in the check) and the two programs that cut them in place
# ----------------------------------------------------------------------------------------------------------------------
def dogbones():
    """the square notch's four inside corners: the 1/4 in. tool's center pushed along the bisector until the corner
    point is inside its circle, with 0.05 to spare (the walls are relieved 0.96 deep there)"""
    J, R, r3 = JAWS, JAW_DIMS["square"], M4.tool(3)["d"] / 2
    cx, cy = R + J["sq_clear"] - r3, R - r3
    t = (math.sqrt(2.0) - 1.0) * r3 + 0.05
    return [(sx * (cx + t / math.sqrt(2.0)), sy * (cy + t / math.sqrt(2.0))) for sx in (-1, 1) for sy in (-1, 1)]


def jaw_cut(kind, x, y, z):
    """what O31900 / O32100 take out of the jaws below their top (op 2's G54)"""
    J, R, r3 = JAWS, JAW_DIMS[kind], M4.tool(3)["d"] / 2
    if kind == "round":
        r = np.hypot(x, y)
        out = ((r <= R) & (z >= 0.0)) | ((r <= R - J["step"]["round"]) & (z >= -J["relief"]))
        for px, py in JAW_PINS:
            out |= (np.hypot(x - px, y - py) <= J["dowel_d"] / 2) & (z >= -J["dowel_deep"])
        return out
    out = (np.abs(x) <= R + J["sq_clear"]) & (np.abs(y) <= R) & (z >= 0.0)
    for qx, qy in dogbones():
        out |= (np.hypot(x - qx, y - qy) <= r3) & (z >= 0.0)
    rc = R - J["step"]["square"] - r3
    out |= ((np.maximum(np.abs(x) - rc, 0.0) ** 2 + np.maximum(np.abs(y) - rc, 0.0) ** 2) <= r3 ** 2) & \
        (z >= -J["relief"])
    return out


def jaw_solid(kind, x, y, z, cut=True):
    """the pair of jaws in op 2's G54, "gap" apart: the blanks (their tops "skim" proud of Z grip), or as cut"""
    J = JAWS
    g2 = J["gap"] / 2
    top = JAW["grip"] + (0.0 if cut else J["skim"])
    blank = (np.abs(x) <= J["L"] / 2) & (np.abs(y) >= g2) & (np.abs(y) <= g2 + J["T"]) & \
        (z >= JAW["grip"] - J["H"]) & (z <= top)
    return (blank & ~jaw_cut(kind, x, y, z)) if cut else blank


def jaw_prog(kind, cases):
    """skim the tops (2.5 in. face mill), the grip pocket to Z0 and the relief under it (1/4 in. end mill, every
    pass entering in the gap and climbing), MK-19b's dowel holes (1/8 in. end mill, pecked)"""
    J, R = JAWS, JAW_DIMS[kind]
    onum, name = JAW_PROGS[kind]
    r3 = M4.tool(3)["d"] / 2
    g2 = J["gap"] / 2
    ye = g2 - r3 - 0.3                          # the tool's center in the gap, clear of both jaws
    zc = JAW["grip"] + J["skim"] + 10.0
    blocks = [k for k in cases if cases[k]["round"] == (kind == "round")]
    ops2 = ", ".join(cases[k]["ops"][1] for k in blocks)
    if kind == "round":
        what = ("BORE D%.2f TO Z0 [THE STEP], A D%.0f RELIEF %.1f DEEP INSIDE A %.0f MM STEP, 2 X 1/8 IN. DOWEL HOLES "
                "%.1f DEEP" % (2 * R, 2 * (R - J["step"]["round"]), J["relief"], J["step"]["round"], J["dowel_deep"]))
        after = ("AFTER: TAKE OUT THE SPACER, DEBURR, AND PRESS A 1/8 X 3/8 IN. DOWEL INTO THE HOLE FOR THE BLOCK BEING "
                 "CUT, %.1f PROUD: %s. THE OTHER HOLE STAYS EMPTY" % (J["dowel_proud"], "; ".join(
                     "%s %s X%.2f Y%.2f" % (cases[k]["ops"][1], cases[k]["where"].upper(), *cases[k]["holes"][PIN_HOLE[k]])
                     for k in PIN_HOLE)))
    else:
        what = ("A %.0f SQUARE NOTCH [X WALLS %.3f CLEAR EACH SIDE, CORNERS RELIEVED] TO Z0, A %.0f SQUARE RELIEF %.1f "
                "DEEP INSIDE A %.0f MM STEP" % (2 * R, J["sq_clear"], 2 * (R - J["step"]["square"]), J["relief"],
                                                J["step"]["square"]))
        after = "AFTER: TAKE OUT THE SPACER AND DEBURR. THE BLOCK DROPS IN SEALING FACE DOWN, THE BOSS LEANING TOWARD +Y"
    hdr = ["SOFT JAWS FOR OP 2 OF %s [%s]: %s" % (cases[blocks[0]]["pid"], ops2, what),
           "STOCK: A PAIR OF 6 IN. ALUMINUM SOFT JAWS %.1f X %.1f X %.1f ON THE VISE, CLAMPED ON A %.1f SPACER LOW IN "
           "THE GAP [ITS TOP AT Z%.1f OR LOWER: NO TOOL GOES BELOW Z-%.1f]" % (J["L"], J["T"], J["H"], J["gap"],
                                                                            J["spacer"][1], J["dowel_deep"]),
           "G54, KEPT FOR OP 2: X0 THE JAWS' CENTER ALONG X, Y0 THE MIDDLE OF THE GAP, Z0 %.1f BELOW THE JAWS' TOP AS "
           "CLAMPED [THE SKIM TAKES THEM TO Z%.1f]" % (JAW["grip"] + J["skim"], JAW["grip"]),
           after]
    p = M4.Prog(onum, name, "SOFT JAWS FOR %s OP 2" % cases[blocks[0]]["pid"], header=hdr)
    p.writer = "PORTS.PY"
    # 1. the tops
    x0 = J["L"] / 2 + M4.tool(1)["d"] / 2 + 5.0
    f1 = M4.tool_feed(1)
    p.tool(1, -x0, 0.0, zc, op="skim the tops %.1f to Z%.1f in one pass along X" % (J["skim"], JAW["grip"]))
    p.g0(z=JAW["grip"] + 1.0)
    p.g1(z=JAW["grip"], f=f1)
    p.g1(x=x0, f=f1)
    p.g0(z=zc)
    # 2. the grip pocket and the relief: 1/4 in. end mill, every pass from the gap
    f3 = M4.tool_feed(3)
    if kind == "round":
        def rings(r_out):
            n = int(math.ceil((r_out - r3 - (g2 + r3 - 0.5)) / 5.0)) + 1
            return list(np.linspace(g2 + r3 - 0.5, r_out - r3, n))
        first = rings(R)[0]
        p.tool(3, first, 0.0, zc, op="the D%.2f grip bore to Z0, then the D%.0f relief to Z-%.1f: circles from the "
                                     "inside out, each from the gap, CCW [climb]" % (2 * R, 2 * (R - J["step"]["round"]),
                                                                                    J["relief"]))
        for zl, r_out in ((0.0, R), (-J["relief"], R - J["step"]["round"])):
            rs = rings(r_out)
            p.g0(x=rs[0], y=0.0)
            p.g0(z=JAW["grip"] + J["skim"] + 1.0)
            p.g1(z=zl, f=f3)
            for rc_ in rs:
                p.g1(x=rc_, y=0.0, f=f3)
                p.arc(rc_, 0.0, -rc_, 0.0, cw=False, f=f3)
            p.g0(z=zc)
        # 3. the dowel holes
        p.tool(4, JAW_PINS[0][0], JAW_PINS[0][1], zc, op="2 x 1/8 in. dowel holes to Z-%.1f, pecked 0.75 [a light "
                                                          "press for the dowel]" % J["dowel_deep"])
        p.drill(JAW_PINS, 1.0, -J["dowel_deep"], q=0.75, f=round(M4.tool_feed(4) / 2, 0))
        p.g0(z=zc)
        return p
    cx = R + J["sq_clear"] - r3                  # the notch's X walls (tool center)
    cyw = R - r3                                 # its grip face (tool center)
    rc = R - J["step"]["square"] - r3            # the relief (tool center, both ways)

    def ys(y_out):
        n = int(math.ceil((y_out - (g2 + r3 - 0.3)) / 5.0)) + 1
        return list(np.linspace(g2 + r3 - 0.3, y_out, n))
    p.tool(3, cx, ye, zc, op="the %.0f square notch to Z0 [passes along X, then the walls with the corners "
                             "relieved], then the relief to Z-%.1f; each jaw from the gap, climbing" % (2 * R, J["relief"]))
    db = {(int(math.copysign(1, qx)), int(math.copysign(1, qy))): (qx, qy) for qx, qy in dogbones()}
    for sy in (1, -1):                           # +Y jaw: travel -X (the metal at +Y on the right); -Y jaw: +X
        xa = cx if sy > 0 else -cx
        p.g0(x=xa, y=sy * ye)
        p.g0(z=JAW["grip"] + J["skim"] + 1.0)
        p.g1(z=0.0, f=f3)
        for yk in ys(cyw)[:-1]:
            p.g1(x=xa, y=sy * yk, f=f3)
            p.g1(x=-xa, f=f3)
            p.g1(y=sy * ye, f=f3)
            p.g1(x=xa, f=f3)
        # the walls: up one, along the grip face, down the other, the corners relieved
        p.g1(x=xa, y=sy * cyw, f=f3)
        qx, qy = db[(int(math.copysign(1, xa)), sy)]
        p.g1(x=qx, y=qy, f=f3)
        p.g1(x=xa, y=sy * cyw, f=f3)
        p.g1(x=-xa, f=f3)
        qx, qy = db[(int(math.copysign(1, -xa)), sy)]
        p.g1(x=qx, y=qy, f=f3)
        p.g1(x=-xa, y=sy * cyw, f=f3)
        p.g1(y=sy * ye, f=f3)
        # the relief
        xr = rc if sy > 0 else -rc
        p.g1(x=xr, f=f3)
        p.g1(z=-J["relief"], f=f3)
        for yk in ys(rc):
            p.g1(x=xr, y=sy * yk, f=f3)
            p.g1(x=-xr, f=f3)
            p.g1(y=sy * ye, f=f3)
            p.g1(x=xr, f=f3)
        p.g0(z=zc)
    return p


def make_jaws(cases):
    """write and check O31900 and O32100: voxels of JAW_VOX from the blanks to jaw_solid(cut=True)"""
    out = {}
    for kind in ("round", "square"):
        p = jaw_prog(kind, cases)
        t = p.text(date=DATE)
        onum, name = JAW_PROGS[kind]
        for old in OUTD.glob("%s_*.nc" % onum):
            old.unlink()
        (OUTD / ("%s_%s.nc" % (onum, name))).write_text(t)
        g2 = JAWS["gap"] / 2
        g = M4.Grid((-JAWS["L"] / 2 - 2, -(g2 + JAWS["T"] + 2), -JAWS["dowel_deep"] - 2.0),
                    (JAWS["L"] / 2 + 2, g2 + JAWS["T"] + 2, JAW["grip"] + JAWS["skim"] + 0.6), JAW_VOX)
        X3 = g.coords()
        start, target = jaw_solid(kind, *X3, cut=False), jaw_solid(kind, *X3, cut=True)
        res, fin, mv = M4.simulate(t, p.tools_by_h(), g, start, target, lambda P, a: P.copy())
        above = X3[2] > 0.1                     # the plot looks down through the jaws: show them above the step
        M4.backplot(PLOTS / ("%s_%s.png" % (onum, name)), "%s soft jaws for %s op 2: the result above Z0.1 (the "
                    "step), %.2f mm voxels" % (onum, "MK-19b" if kind == "round" else "MK-21a", g.h), mv, g,
                    fin & above, target & above, lambda P, a: P.copy(), top_axis=2)
        out[kind] = dict(program="%s_%s.nc" % (onum, name), lines=t.count("\n"), check=summarize(res))
        print(kind, json.dumps(out[kind]["check"])[:600])
    return out


# ----------------------------------------------------------------------------------------------------------------------
# FX-3: the model and its sheet
# ----------------------------------------------------------------------------------------------------------------------
FX3 = dict(L=260.0, W=100.0, T=25.4, end_t=30.0, end_h=70.0, col_d=29.0, col_h=Z_SH, thread_l=8.0, cpl_l=12.7,
           cpl_d=26.29, screw="M8 x 25 socket head from below, into a 12 deep tap in the column's base")


def fx3_solids():
    """FX-3 at A0 in the rotary programs' G54: X along A (0 at the column's axis), Z up, the plate's top face on the
    A axis (Z 0)"""
    import cadquery as cq
    f = FX3
    out = {}
    plate = cq.Workplane("XY").box(f["L"], f["W"], f["T"]).translate((0, 0, -f["T"] / 2))
    plate = plate.cut(cq.Workplane("XY").circle(4.5).extrude(f["T"] + 2).translate((0, 0, -f["T"] - 1)))
    plate = plate.cut(cq.Workplane("XY").circle(7.5).extrude(8.5).translate((0, 0, -f["T"] - 0.1)))
    out["FX-3a plate"] = plate
    for sgn, name in ((-1, "FX-3b end block, faceplate side (bolted to the rotary's faceplate)"),
                      (1, "FX-3c end block, tailstock side (60 deg center hole on the A axis)")):
        x0 = sgn * (f["L"] / 2 + f["end_t"] / 2)
        blk = cq.Workplane("XY").box(f["end_t"], f["W"], f["end_h"]).translate((x0, 0, -f["end_h"] / 2 + 20.0))
        if sgn > 0:
            blk = blk.cut(cq.Workplane("YZ").circle(3.0).extrude(8.0).translate((x0 + f["end_t"] / 2 - 8.0, 0, 0)))
        out[name] = blk
    col = cq.Workplane("XY").circle(f["col_d"] / 2).extrude(f["col_h"])
    col = col.cut(cq.Workplane("XY").circle(f["cpl_d"] / 2).extrude(f["thread_l"] + 0.1).translate(
        (0, 0, f["col_h"] - f["thread_l"])))
    col = col.cut(cq.Workplane("XY").circle(3.4).extrude(12.0))
    out["FX-3d column, SM1 internal thread 1.035-40 x %.0f deep in its end" % f["thread_l"]] = col
    cpl = cq.Workplane("XY").circle(f["cpl_d"] / 2).circle(12.0).extrude(f["cpl_l"]).translate(
        (0, 0, f["col_h"] + CPL_IN - f["cpl_l"]))
    out["Thorlabs SM1T2 coupler (bought), %.1f out of the column" % CPL_IN] = cpl
    return out


def draw_fx3(path, cases):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle, Polygon
    f = FX3
    fig, axs = plt.subplots(1, 2, figsize=(15, 6.2), gridspec_kw=dict(width_ratios=[1.5, 1]))
    ax = axs[0]
    ax.add_patch(Rectangle((-f["L"] / 2 - f["end_t"] - 60, -80), 60, 160, fc="#bbb", ec="k"))
    ax.text(-f["L"] / 2 - f["end_t"] - 30, 0, "rotary's\nfaceplate", ha="center", va="center", fontsize=8)
    ax.add_patch(Rectangle((-f["L"] / 2, -f["T"]), f["L"], f["T"], fc="#9fb3c8", ec="k"))
    for sgn in (-1, 1):
        x0 = -f["L"] / 2 - f["end_t"] if sgn < 0 else f["L"] / 2
        ax.add_patch(Rectangle((x0, 20.0 - f["end_h"]), f["end_t"], f["end_h"], fc="#9fb3c8", ec="k"))
    ax.plot([f["L"] / 2 + f["end_t"], f["L"] / 2 + f["end_t"] + 30], [0, 0], "k-", lw=2)
    ax.text(f["L"] / 2 + f["end_t"] + 32, 4, "tailstock's\nlive center", fontsize=8)
    ax.add_patch(Rectangle((-f["col_d"] / 2, 0), f["col_d"], f["col_h"], fc="#7d93ad", ec="k"))
    ax.add_patch(Rectangle((-f["cpl_d"] / 2, f["col_h"]), f["cpl_d"], CPL_IN, fc="#333", ec="k"))
    c = cases["MK-21a@30.0"]
    Ls = c["s_end"] - c["s_bot"]
    ax.add_patch(Rectangle((-c["collar"] / 2, f["col_h"]), c["collar"], Ls, fc="#f2e6cf", ec="#a0703c", ls="--"))
    ax.text(0, f["col_h"] + Ls / 2, "%s's turned body\n(%s), boss end down" % (c["pid"], c["lathe"]), ha="center",
            va="center", fontsize=8)
    ax.axhline(0, color="r", lw=0.6, ls="-.")
    ax.text(-f["L"] / 2 + 5, 3, "A axis (G54 Y0 Z0)", color="r", fontsize=8)
    ax.set_aspect("equal")
    ax.set_xlim(-f["L"] / 2 - f["end_t"] - 70, f["L"] / 2 + f["end_t"] + 80)
    ax.set_ylim(-90, 95)
    ax.set_xlabel("machine X (mm), along A; G54 X0 = the column's axis")
    ax.set_title("FX-3 at A0, seen from the front (-Y): plate %.0f x %.0f x %.1f, end blocks %.0f x %.0f x %.0f, "
                 "column Ø%.0f x %.0f" % (f["L"], f["W"], f["T"], f["end_t"], f["W"], f["end_h"], f["col_d"],
                                         f["col_h"]), fontsize=9)
    ax = axs[1]
    c = cases["MK-19b@33.9"]
    G = Geo(c)
    mount, _, Yc, Zf = op1_frame(G)

    def poly(pts_local, **kw):
        P = mount(np.array(pts_local, float), -c["tilt"])
        ax.add_patch(Polygon(P[:, 1:], closed=True, **kw))

    a, ap = G.axis, np.array([0.0, G.ca, -G.sa])
    se = c["s_end"]
    rect = lambda s0, s1, r: [s0 * a + r * ap, s1 * a + r * ap, s1 * a - r * ap, s0 * a - r * ap]
    poly(rect(se + Z_SH, se + Z_SH + f["T"], f["W"] / 2), fc="#9fb3c8", ec="k")
    poly(rect(se, se + Z_SH, f["col_d"] / 2), fc="#7d93ad", ec="k")
    poly(rect(c["s_bot"], c["s_c1"], c["collar"] / 2), fc="#f2e6cf", ec="#a0703c", ls="--")
    poly([(0, -c["R_fl"], 0), (0, c["R_fl"], 0), (0, c["R_fl"], c["t"]), (0, -c["R_fl"], c["t"])], fc="#c8c8cc", ec="k")
    te = math.tan(G.e) * c["rb"]
    poly([te * a + c["rb"] * ap, se * a + c["rb"] * ap, se * a - c["rb"] * ap, -te * a - c["rb"] * ap],
         fc="#c8c8cc", ec="k")
    ax.axhline(Zf, color="g", lw=0.8)
    ax.text(Yc + 30, Zf + 2, "sealing face Z%.2f at A%.2f" % (Zf, -c["tilt"]), color="g", fontsize=8)
    ax.plot([0], [0], "r+", ms=12)
    ax.text(2, -6, "A axis", color="r", fontsize=8)
    ax.set_aspect("equal")
    ax.set_xlabel("machine Y (mm)")
    ax.set_ylabel("machine Z (mm)")
    ax.set_title("op 1 of MK-19b (box, 33.9°) at A%.3f, seen along +X: the turned body (dashed), the block (gray)"
                 % -c["tilt"], fontsize=9)
    ax.set_xlim(-60, 90)
    ax.set_ylim(-45, 75)
    import textwrap
    fig.suptitle(textwrap.fill("FX-3, the port blocks' arbor on the rotary (issue 486), 6061. The piece screws onto a "
                               "Thorlabs SM1T2 in the column's SM1 thread (%.1f out) until the boss's end face seats "
                               "on the column's end, %.0f above the A axis. The column: %s." % (CPL_IN, Z_SH,
                                                                                            FX3["screw"]), 150),
                 fontsize=9)
    fig.tight_layout()
    fig.savefig(path, dpi=100)
    plt.close(fig)


def make_fx3(cases):
    import cadquery as cq
    d = HERE / "fixtures"
    sol = fx3_solids()
    asm = cq.Assembly()
    for name, w in sol.items():
        asm.add(w, name=name.split(" ")[0] + "_" + str(len(asm.children)))
    asm.save(str(d / "FX-3.step"))
    draw_fx3(d / "FX-3.png", cases)
    return list(sol)


# ----------------------------------------------------------------------------------------------------------------------
# the check
# ----------------------------------------------------------------------------------------------------------------------
def grid_for(G, h, box=None):
    c = G.c
    if box is None:
        R = max(c["collar"] / 2, 2 * c["rb"])
        lo, hi = (-R - 2, -R - 14, -R - 2), (R + 2, R + 16, R + 12)
    else:
        lo, hi = box
    return M4.Grid(lo, hi, h)


def run_case(c, fine_box=False):
    G = Geo(c)
    t0 = time.time()
    h = FINE_VOX if fine_box else VOX
    if fine_box is True:
        hx, hy = c["holes"][0]
        box = ((hx - 8.0, hy - 8.0, -2.0), (hx + 8.0, hy + 8.0, c["t"] + 14.0))
        g = grid_for(G, h, box)
    elif fine_box:
        g = grid_for(G, h, fine_box)
    else:
        g = grid_for(G, h)
    X3 = g.coords()
    stock, target = G.stock(*X3), G.part(*X3)
    f1, jaws = G.fix1(*X3) & ~stock, G.fix2(*X3)
    assert not (stock & f1).any()
    mount1, to_m1, Yc, Zf = op1_frame(G)
    # heights: indexing clear of the swing (the farthest metal from the A axis), passes 3 mm over the stock
    Ps = np.stack([X3[k][stock | f1] for k in range(3)], 1)
    swing = float(np.hypot(*mount1(Ps, 0.0)[:, 1:].T).max())
    if fine_box:
        # the coarse run's programs, checked again on fine voxels
        return g, X3, stock, target, f1, jaws, mount1, None
    plan1 = Plan(G, 1, g, X3, stock, target, G.fix1_low, to_m1, True)
    z_clear1 = Zf - (float(plan1.Dv[stock].min())) + 3.0
    z_index = math.ceil(max(swing, z_clear1) + 10.0)
    p1, mount1 = op1(c, G, plan1, z_index, z_clear1)
    t1 = p1.text(date=DATE)
    res1, fin1, mv1 = M4.simulate(t1, p1.tools_by_h(), g, stock, target, mount1, fixture=f1)
    seat = float((jaws & fin1).sum() * g.h ** 3 / 1000.0)    # op 1's piece inside the jaws: it wouldn't sit down
    f2 = jaws & ~fin1 & ~target
    plan2 = Plan(G, 2, g, X3, fin1, target, None, lambda x, y, d: (x, y, -d), False)
    z_clear2 = float(X3[2][fin1].max()) + 3.0
    sim2 = lambda prog: M4.simulate(prog.text(date=DATE), prog.tools_by_h(), g, fin1, target,
                                    lambda P, a: P.copy(), fixture=f2)[1]
    p2, mount2 = op2(c, G, plan2, z_clear2, sim2)
    t2 = p2.text(date=DATE)
    res2, fin2, mv2 = M4.simulate(t2, p2.tools_by_h(), g, fin1, target, mount2, fixture=f2)
    return dict(G=G, g=g, X3=X3, stock=stock, target=target, f1=f1, f2=f2, p1=p1, p2=p2, t1=t1, t2=t2, res1=res1,
                res2=res2, fin1=fin1, fin2=fin2, mv1=mv1, mv2=mv2, mount1=mount1, mount2=mount2,
                secs=round(time.time() - t0, 1), Yc=Yc, Zf=Zf, z_index=z_index, seat=seat,
                dowel=dowel_clear(c, mv2, p2.tools_by_h()), floors=floors(c, t1, t2, Zf))


def tool_min_z(text, h):
    """the lowest Z the program sends Haas tool h to (G54)"""
    on, zs = False, []
    for ln in text.splitlines():
        if ln.startswith("("):
            continue
        if " M06" in ln:
            on = ln.split()[1] == "T%d" % h if ln.split()[0].startswith("N") else ln.split()[0] == "T%d" % h
        elif on and not ln.startswith("G43") and "G53" not in ln:
            for w in ln.split():
                if w.startswith("Z"):
                    zs.append(float(w[1:]))
    return min(zs) if zs else None


def floors(c, t1, t2, Zf):
    """the faces' last passes, read off the programs: the face mill on the sealing face (op 1), the end mills on the
    flange's top (op 2). The voxel check can't see a skin thinner than a voxel, so this is checked apart"""
    out = dict(seal_face_mill=round(tool_min_z(t1, 1) - Zf, 4), flange_top_rough=round(tool_min_z(t2, 2) - c["t"], 4),
               flange_top_finish=round(tool_min_z(t2, 10) - c["t"], 4))
    assert all(abs(v) < 0.005 for v in out.values()), (c["key"], out)
    return out


def dowel_clear(c, moves, tbh):
    """how far the lowest tool tip over MK-19b's dowel stays above its top (None for the square)"""
    if not c["round"]:
        return None
    px, py = c["holes"][PIN_HOLE[c["key"]]]
    zmin = 1e9
    for m in moves:
        r = M4.tool(tbh[m["t"]])["d"] / 2 + JAWS["dowel_d"] / 2
        p0, p1 = np.array(m["p0"][:3], float), np.array(m["p1"][:3], float)
        if not (np.isfinite(p0).all() and np.isfinite(p1).all()):
            continue                            # the G53 moves home: no G54 position
        n = max(2, int(np.linalg.norm(p1 - p0) / 0.1) + 2)
        q = p0 + np.linspace(0.0, 1.0, n)[:, None] * (p1 - p0)
        near = np.hypot(q[:, 0] - px, q[:, 1] - py) < r
        if near.any():
            zmin = min(zmin, float(q[near, 2].min()))
    return dict(z_tip_min=round(zmin, 3), clear_mm=round(zmin - JAWS["dowel_proud"], 3))


def fine_check(c, t1, t2, tbh1, tbh2, box=True):
    """the same programs on FINE_VOX voxels round the first hole (its c'bore, the groove beside it, the outline), or
    in another box"""
    g, X3, stock, target, f1, jaws, mount1, _ = run_case(c, fine_box=box)
    r1, fin1, _ = M4.simulate(t1, tbh1, g, stock, target, mount1, fixture=f1)
    r2, fin2, _ = M4.simulate(t2, tbh2, g, fin1, target, lambda P, a: P.copy(), fixture=jaws & ~fin1 & ~target)
    return r1, r2, g, fin2, target


def bulge_box(c):
    """the boss's leaning (+y) side past the flange's edge, the wedge under it and the outline there"""
    half = c["R_fl"] if c["round"] else c["W"]
    return ((-14.0, half - 7.0, -2.0), (14.0, half + 11.0, c["t"] + 18.0))


def wedge(G, g, X3, fin, target):
    """what is left under the boss's +y side above the flange's top (the reach no vertical tool has)"""
    left = fin & ~target
    s, l = G.sl(X3[1], X3[2])
    zone = (X3[2] > G.t - 0.01) & (l > 0) & (X3[1] > 0)
    w = left & zone
    vox = g.h ** 3 / 1000.0
    if not w.any():
        return dict(cm3=0.0)
    from scipy import ndimage
    ld = ndimage.distance_transform_edt(left, sampling=g.h)
    return dict(cm3=round(float(w.sum() * vox), 4), max_mm=round(float(ld[w].max()), 2),
                z=[round(float(X3[2][w].min()), 2), round(float(X3[2][w].max()), 2)],
                y=[round(float(X3[1][w].min()), 2), round(float(X3[1][w].max()), 2)])


def summarize(res):
    keep = ("removed_pct", "to_remove_cm3", "gouge_cm3", "gouge_deep_cm3", "gouge_max_mm", "left_cm3",
            "left_thick_cm3", "left_max_mm", "fixture_cut_cm3", "run_min", "res_mm")
    out = {k: res[k] for k in keep}
    out.update(rapid_hits=len(res["rapid_hits"]), holder_hits=len(res["holder_hits"]),
               rapid_at=res["rapid_hits"][:3], holder_at=res["holder_hits"][:3], gouge_at=res["gouge_at"][:3],
               left_at=res["left_at"][:4])
    return out


def main():
    want = [a for a in sys.argv[1:] if not a.startswith("-")]
    cases = load_cases()
    OUTD.mkdir(exist_ok=True)
    PLOTS.mkdir(parents=True, exist_ok=True)
    js = OUTJ / "ports.json"
    allres = json.loads(js.read_text()) if js.exists() else {}
    only = [f for f in ("--fx3", "--jaws") if f in sys.argv]
    if "--fx3" in only or not (want or only):
        print("FX-3:", make_fx3(cases))
    if "--jaws" in only or not (want or only):
        allres["jaws"] = make_jaws(cases)
        js.write_text(json.dumps(allres, indent=1))
    if only and not want:
        refresh_floors(allres, cases)
        write_md(allres)
        return
    for key, c in cases.items():
        if want and key not in want:
            continue
        r = run_case(c)
        G, g = r["G"], r["g"]
        names = []
        for k, (p, t) in enumerate(((r["p1"], r["t1"]), (r["p2"], r["t2"]))):
            name = "%s_%s_OP%d.nc" % (p.onum, c["slug"], k + 1)
            for old in OUTD.glob("%s_*.nc" % p.onum):
                old.unlink()
            (OUTD / name).write_text(t)
            names.append(name)
        w = wedge(G, g, r["X3"], r["fin2"], r["target"])
        fr1, fr2, fg, ffin, ftgt = fine_check(c, r["t1"], r["t2"], r["p1"].tools_by_h(), r["p2"].tools_by_h())
        br1, br2, bg, _, _ = fine_check(c, r["t1"], r["t2"], r["p1"].tools_by_h(), r["p2"].tools_by_h(),
                                        box=bulge_box(c))
        for k, (mv, fin, mount, fx, ttl) in enumerate(((r["mv1"], r["fin1"], r["mount1"], r["f1"], "op 1, rotary"),
                                                        (r["mv2"], r["fin2"], r["mount2"], r["f2"], "op 2, jaws"))):
            M4.backplot(PLOTS / ("%s_%s_OP%d.png" % (c["ops"][k], c["slug"], k + 1)),
                        "%s %s %.1f deg, %s (%s): %s" % (c["ops"][k], c["pid"], c["tilt"], ttl, c["where"],
                                                         "result after this op, %.1f mm voxels" % g.h),
                        mv, g, fin, r["target"], mount, fixture=fx, top_axis=0 if k == 0 else 2)
        tv = float(r["target"].sum() * g.h ** 3 / 1000)
        allres[key] = dict(
            pid=c["pid"], tilt=round(c["tilt"], 3), where=c["where"], lathe=c["lathe"], programs=names,
            phase=round(c["phase"], 3), holes=[[round(a, 3) for a in hxy] for hxy in c["holes"]],
            collar=c["collar"], stock_len=round(c["s_c1"] - c["s_bot"], 2), boss_past_collar=round(c["s_end"] - c["s_c1"], 2),
            target_cm3_voxels=round(tv, 3), op1=summarize(r["res1"]), op2=summarize(r["res2"]),
            lines=[r["t1"].count("\n"), r["t2"].count("\n")],
            fine=dict(box=fg.lo.tolist() + fg.hi.tolist(), op1=summarize(fr1), op2=summarize(fr2)),
            fine_bulge=dict(box=bg.lo.tolist() + bg.hi.tolist(), op1=summarize(br1), op2=summarize(br2)),
            wedge=w, sealing_face=dict(A=round(-c["tilt"], 3), Y=round(r["Yc"], 3), Z=round(r["Zf"], 3)),
            seat_in_jaws_cm3=round(r["seat"], 4), dowel=r["dowel"], z_index=r["z_index"], secs=r["secs"])
        print(key, json.dumps({k: allres[key][k] for k in ("op1", "op2", "wedge")}, indent=None)[:1500])
        js.write_text(json.dumps(allres, indent=1))
    refresh_floors(allres, cases)
    write_md(allres)


def refresh_floors(allres, cases):
    """the faces' last passes (floors()), read off the programs on disk"""
    js = OUTJ / "ports.json"
    for key, c in cases.items():
        if key in allres:
            t1, t2 = ((OUTD / n).read_text() for n in allres[key]["programs"])
            allres[key]["floors"] = floors(c, t1, t2, allres[key]["sealing_face"]["Z"])
    js.write_text(json.dumps(allres, indent=1))


def write_md(allres):
    keys = [k for k in CASES if k in allres]
    L = ["# The port blocks' tilted flange planes on the VF-4 (issue 486)", "",
         "Written by [`ports.py`](../ports.py) on %s. Programs: [`ports/`](../ports/). Each program is **proven only "
         "in simulation**: voxel models at %.1f mm for the whole piece and %.2f mm in two boxes, from the ST-25Y's "
         "turned body to the CAD's block (`mon_parts.mk19b_port_block`, `mk21a_light_block`). Nothing has been cut."
         % (DATE, VOX, FINE_VOX), "",
         "| Block | Programs | Op 1 (rotary): removed, gouge, left thick, rapids/holder, fixture | Op 2 (jaws): removed, "
         "gouge, left thick, rapids/holder, fixture | Run (min, model) | Wedge left under the boss |",
         "|---|---|---|---|---|---|"]
    for key in keys:
        a = allres[key]
        o1, o2, w = a["op1"], a["op2"], a["wedge"]
        L.append("| %s %.1f° (%s) | %s | %.1f %%, %.3f cm3 (deep %.3f), %.3f cm3, %d/%d, %.3f cm3 | %.1f %%, %.3f cm3 "
                 "(deep %.3f), %.3f cm3, %d/%d, %.3f cm3 | %.1f + %.1f | %s |"
                 % (a["pid"], a["tilt"], a["where"], " ".join("`%s`" % n for n in a["programs"]),
                    o1["removed_pct"], o1["gouge_cm3"], o1["gouge_deep_cm3"], o1["left_thick_cm3"], o1["rapid_hits"],
                    o1["holder_hits"], o1["fixture_cut_cm3"], o2["removed_pct"], o2["gouge_cm3"],
                    o2["gouge_deep_cm3"], o2["left_thick_cm3"], o2["rapid_hits"], o2["holder_hits"],
                    o2["fixture_cut_cm3"], o1["run_min"], o2["run_min"],
                    ("%.3f cm3, up to %.2f mm" % (w["cm3"], w.get("max_mm", 0.0))) if w["cm3"] else "none"))
    L += ["", "Fine checks (%.2f mm voxels) round each block's first hole (the hole, its counterbore, the groove beside "
          "it and the outline there) and on the boss's leaning side past the flange's edge (the outline there, the "
          "wedge, the boss's foot):" % FINE_VOX, "",
          "| Block | Box | Op 1 gouge (deep) / left thick | Op 2 gouge (deep) / left thick | Rapids, holder hits, "
          "fixture cut | Left after op 2, largest pieces |", "|---|---|---|---|---|---|"]
    for key in keys:
        a = allres[key]
        for nm, fk in (("first hole", "fine"), ("leaning side", "fine_bulge")):
            if fk not in a:
                continue
            f1, f2 = a[fk]["op1"], a[fk]["op2"]
            L.append("| %s %.1f° | %s | %.4f (%.4f) / %.4f cm3 | %.4f (%.4f) / %.4f cm3 | %d, %d, %.4f cm3 | %s |"
                     % (a["pid"], a["tilt"], nm, f1["gouge_cm3"], f1["gouge_deep_cm3"], f1["left_thick_cm3"],
                        f2["gouge_cm3"], f2["gouge_deep_cm3"], f2["left_thick_cm3"],
                        f1["rapid_hits"] + f2["rapid_hits"], f1["holder_hits"] + f2["holder_hits"],
                        f1["fixture_cut_cm3"] + f2["fixture_cut_cm3"],
                        "; ".join("%.4f cm3 at z %.1f-%.1f, %.2f mm" % (q["cm3"], q["bbox"][2], q["bbox"][5],
                                                                       q["max_mm"])
                                  for q in f2["left_at"][:2] if q["cm3"] >= 0.0005) or "none"))
    if "jaws" in allres:
        L += ["", "Op 2's soft jaws, cut in place with op 2's G54 (%.2f mm voxels, from the blanks to the jaws as "
              "op 2's check models them):" % JAW_VOX, "",
              "| Program | For | Run (min, model) | Removed | Gouge deeper than a voxel | Left thicker than a voxel | "
              "Rapids, holder hits |", "|---|---|---|---|---|---|---|"]
        for kind, nm in (("round", "MK-19b (both): D50 bore, 6 mm step, 2 dowel holes"),
                         ("square", "MK-21a (both): 46 square notch, 4 mm step")):
            j = allres["jaws"][kind]
            ck = j["check"]
            L.append("| [`%s`](../ports/%s) | %s | %.1f | %.1f %% | %.4f cm3 (max %.2f mm) | %.4f cm3 | %d, %d |"
                     % (j["program"].split("_")[0], j["program"], nm, ck["run_min"], ck["removed_pct"],
                        ck["gouge_deep_cm3"], ck["gouge_max_mm"], ck["left_thick_cm3"], ck["rapid_hits"],
                        ck["holder_hits"]))
    L += ["", "Faces, seating and the dowel. A skin thinner than a voxel doesn't show in the voxel check, so the "
          "faces' last passes are read off the programs: the face mill's lowest Z against the sealing face (op 1), "
          "and the end mills' against the flange's top (op 2), in mm (the check fails past 0.005):", ""]
    for key in keys:
        a = allres[key]
        if "seat_in_jaws_cm3" not in a:
            continue
        d, fl = a.get("dowel"), a.get("floors") or {}
        L.append("- %s %.1f°: the last passes are %s off the faces. Op 1's piece inside the jaws' solid: %.4f cm3. %s"
                 % (a["pid"], a["tilt"], ", ".join("%+.4f" % fl[k] for k in ("seal_face_mill", "flange_top_rough",
                                                                             "flange_top_finish") if k in fl) or "?",
                    a["seat_in_jaws_cm3"],
                    ("The lowest tool tip over the dowel is Z%.2f, %.2f above its top." % (d["z_tip_min"],
                                                                                          d["clear_mm"]))
                    if d else "No dowel: the notch sets the turn."))
    L += ["", "Notes", "",
          "- **FX-3** (op 1) is new: a 1 in. 6061 plate between the rotary's faceplate and the tailstock, its top face "
          "on the A axis, and a Ø29 x 20 column on it with an SM1 internal thread in its end, plus a Thorlabs SM1T2 "
          "coupler. Its model and sheet are [`../fixtures/FX-3.step`](../fixtures/FX-3.step) and "
          "[`FX-3.png`](../fixtures/FX-3.png) (`ports.py --fx3`). Its own parts have no program yet. Like the port "
          "blocks, it is `later` in the $35,000 cut plan.",
          "- **The soft jaws** (op 2): one pair of 6 in. aluminum soft jaws per flange shape, cut in place on the vise "
          "by `O31900` (MK-19b) or `O32100` (MK-21a), clamped on a 10 mm spacer. Keep that G54 for op 2. MK-19b's "
          "turn is set by a 1/8 x 3/8 in. dowel, %.1f proud, through one of its Ø3.4 holes: the box's at 103.4°, the "
          "cube's at 288.4°, so one pair holds either. MK-21a's notch sets its turn. The check's fixture for op 2 is "
          "the jaws as these programs cut them, with the dowel in." % JAWS["dowel_proud"],
          "- **Climb.** Every contour climbs: with M03 the metal being cut is on the right of the tool's travel (CW "
          "round an outside, CCW in a pocket or a hole).",
          "- **The rotary's direction.** The programs index A to minus the tilt, so that +A turns +Y toward +Z. Each "
          "op 1 header says what the dry run should show, and to stop if the collar leans the wrong way.",
          "- **The wedge.** Under the boss's +y (leaning) side, the boss overhangs the flange's top. A vertical tool "
          "can't reach there from above (op 2) or through the flange (op 1). The check leaves it in place and the "
          "table gives its size. It is a fillet between the boss and the flange, on no fit and no seal.",
          "- **The boss's outside** is cut in 0.3 mm Z-levels where it leans. That leaves steps about 0.3 x sin(tilt) "
          "deep (0.17 mm at 33.9°) on a surface that isn't a fit. MK-19b's must stay clear of the beam tube's "
          "half-shell (ft_checks.tube_removal), which these steps add to by less than 0.2 mm.",
          "- The speeds and feeds are the library's for 6061 (fab/tools.py) and are estimates.", ""]
    (OUTJ / "ports.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
