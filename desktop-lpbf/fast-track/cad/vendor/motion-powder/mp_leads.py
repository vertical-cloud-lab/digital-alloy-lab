"""The well block's heater and thermocouple leads as wires (#363, fidelity wave 2, child 8 of 8).

ft_model draws the block's lead bundle as a Ø6 tube along its route (grade D) and mp_model gave each cartridge 25 mm
stubs of lead. This draws what is there, in every state with a bed:

  cartridge leads  each KT-CP0013's two leads, 215 mm long (LulzBot's listing), Ø3.08 over the first 41 mm and Ø1.86
                   after it (fit to LulzBot's photo, scaled from the Ø6 body: see fit_leads.py), out of the cartridge's
                   open end; cut where their splice goes (the crimped pin, 6.2 mm, comes off).
  splices          Panduit BS18-C butt splices (non-insulated, 22-18 AWG, 15.7 mm), each under a heat-shrink sleeve,
                   staggered 27 mm apart along the bundle so no two share a place on the same side.
  extensions       8 x M16878/4 type E 18 AWG (PTFE, 200 C, Ø1.88) from the splices to the back wall's M20 gland
                   (box) or into the vacuum-side plug of the cube's second 9-pin feedthrough (FT-1V, x +32).
  block TC         the Omega KMTXL-062U-6 probe beyond the length ft_model draws in its hole: the rest of the 152 mm
                   1/16 in. sheath, bent at no less than 5 x D, the Ø9.7 x 28.7 mm molded transition, the 25.4 mm
                   spring and the TT-K-24 duplex lead (FT-1V: it leaves the bundle where the bundle turns for
                   feedthrough 2 and runs on into feedthrough 1's plug, x -88, beside the M8 cordset and the motor
                   cable: 2 + 4 + 2 of its 9 pins; feedthrough 2 carries the 8 heater wires).
  strain relief    an AS21919WCH05 cushioned loop clamp (5/16 in.) on an M4 x 35 hex standoff from the deck, where the
                   bundle turns toward the back wall; the M20 gland holds the bundle at the wall.

The bundle is laid as a ring of eight wires round the thermocouple, at 2.75 mm, opening out round a splice (4.3 mm)
and round the TC's transition and spring (5.95 mm); a cartridge's two leads sit opposite each other in the ring. Every
wire is swept along its own path (a B-spline through points 2 mm apart), and its least bend radius is reported against
its rule in LAST[state]. Names keep the prefix "Well-block heater and TC leads", so the checks' joint rules still apply.
"""
from __future__ import annotations

import math

import cadquery as cq
import numpy as np

V = cq.Vector

# ------------------------------------------------------------------------------------------------------------------
# the parts' numbers, with where each came from (u: one standard uncertainty, where measured)
# ------------------------------------------------------------------------------------------------------------------
KT = dict(
    lead=215.0,              # LulzBot listing "24V 50W heater cartridge, 215mm" (parts.csv H1)
    pin=6.2, pin_u=1.6,      # crimped pin at each lead's end (photo fit); cut off for the splice
    braid_d=1.86, braid_u=0.12,      # each lead over its fiberglass braid (photo fit)
    sleeve_d=3.08, sleeve_u=0.21,    # a second sleeve over each lead next to the cartridge (photo fit)
    sleeve_l=41.0, sleeve_lu=3.5,
    shrink=(2.32, 11.9),     # heat-shrink behind the pin (photo fit; cut off with the pin)
)
EXT = dict(d=1.88, what="M16878/4 type E, 18 AWG, PTFE, 200 C, 600 V")       # OD 0.074 in. (IEWC's M16878/4 table)
SPLICE = dict(l=15.7, d=3.6, shrink_d=4.4, shrink_l=25.0, pitch=27.0,
              what="Panduit BS18-C butt splice, 22-18 AWG, under a heat-shrink sleeve")   # l: Panduit; d, shrink est.
TC = dict(d=1.57, L=152.4, r_min=7.9, trans=(9.7, 28.7), spring=(4.0, 25.4), lead=(1.42, 2.36),
          what="Omega KMTXL-062U-6")      # JMTSS drawing (electronics FIDELITY.md); spring Ø est.; lead: TT-K-24
CLIP = dict(id=7.94, band_w=9.53, band_t=0.81, cushion=1.0, hole=5.2, tab=11.0,
            what="AS21919WCH05 cushioned loop clamp, 5/16 in.")   # band and hole: AS21919; cushion and tab length est.
STANDOFF = dict(af=7.0, L=35.0, what="M4 x 35 hex standoff, female-female, 7 mm across flats, and an M4 x 8 screw")
RING = dict(r=2.75, r_splice=4.3, r_trans=5.95, r_spring=3.2, ramp=15.0, ramp_t=25.0)
R_TRUNK = 25.0                       # the bundle's bends (centerline)
# a lead whose Ø3.08 sleeve reaches the ring rides out at this radius until the sleeve ends: 2.58 from its neighbors'
# braids at 45 degrees and 2.75 (1.54 + 0.94 + 0.1)
R_SL = 3.64
RULE = dict(lead=6 * KT["braid_d"], ext=6 * EXT["d"], tc_sheath=TC["r_min"], tc_lead=6 * TC["lead"][1])

LAST: dict = {}                      # per state: wire lengths, least bend radii, splice and clamp places


# ------------------------------------------------------------------------------------------------------------------
# geometry helpers
# ------------------------------------------------------------------------------------------------------------------
def _bent(points, r_bend, step=2.0):
    import mp_zaber as Z
    pts, _ = Z.bent_path(points, r_bend, seg_deg=5.0)
    P = np.array([[p.x, p.y, p.z] for p in pts])
    return _resample(P, step)


def _resample(P, step):
    d = np.linalg.norm(np.diff(P, axis=0), axis=1)
    keep = np.concatenate([[True], d > 1e-9])
    P = P[keep]
    d = np.linalg.norm(np.diff(P, axis=0), axis=1)
    s = np.concatenate([[0.0], np.cumsum(d)])
    n = max(2, int(math.ceil(s[-1] / step)) + 1)
    t = np.linspace(0.0, s[-1], n)
    return np.stack([np.interp(t, s, P[:, k]) for k in range(3)], 1)


def _arc(P):
    return np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])


def _frames(P, up=(0.0, 0.0, 1.0)):
    """Rotation-minimizing frames (double reflection, Wang et al. 2008) along P: T, N, B per point."""
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    n0 = np.array(up, float) - np.dot(up, T[0]) * T[0]
    if np.linalg.norm(n0) < 1e-6:
        n0 = np.cross(T[0], [1.0, 0.0, 0.0])
    N = [n0 / np.linalg.norm(n0)]
    for i in range(len(P) - 1):
        v1 = P[i + 1] - P[i]
        c1 = v1 @ v1
        rL = N[i] - (2 / c1) * (v1 @ N[i]) * v1
        tL = T[i] - (2 / c1) * (v1 @ T[i]) * v1
        v2 = T[i + 1] - tL
        c2 = v2 @ v2
        n = rL - (2 / c2) * (v2 @ rL) * v2 if c2 > 1e-12 else rL
        N.append(n / np.linalg.norm(n))
    N = np.array(N)
    return T, N, np.cross(T, N)


def _min_radius(P):
    """least radius of the circle through points two apart along P (2 mm sampling: its own noise is below 0.1 mm)"""
    if P is None:
        return float("inf")
    P = np.asarray(P)
    if P.ndim != 2 or len(P) < 5:
        return float("inf")
    a, b, c = P[:-4], P[2:-2], P[4:]
    ab, bc, ca = (np.linalg.norm(b - a, axis=1), np.linalg.norm(c - b, axis=1), np.linalg.norm(a - c, axis=1))
    cr = np.linalg.norm(np.cross(b - a, c - a), axis=1)
    ok = cr > 1e-9
    if not ok.any():
        return float("inf")
    return float(np.min(ab[ok] * bc[ok] * ca[ok] / (2 * cr[ok])))


def _bezier(p0, t0, p3, t3, n=40, hr=0.42):
    L = np.linalg.norm(p3 - p0)
    h = hr * L
    c = [p0, p0 + t0 * h, p3 - t3 * h, p3]
    u = np.linspace(0, 1, n)[:, None]
    return ((1 - u) ** 3) * c[0] + 3 * ((1 - u) ** 2) * u * c[1] + 3 * (1 - u) * u ** 2 * c[2] + u ** 3 * c[3]


def _cut(P, s0, s1):
    """the part of polyline P between arc lengths s0 and s1, resampled at its own points (ends interpolated)"""
    s = _arc(P)
    s0, s1 = max(0.0, s0), min(s[-1], s1)
    if s1 - s0 < 0.2:
        return None
    inside = (s > s0) & (s < s1)
    a = np.array([np.interp(s0, s, P[:, k]) for k in range(3)])
    b = np.array([np.interp(s1, s, P[:, k]) for k in range(3)])
    return np.vstack([a, P[inside], b])


def _thin(Q, step=2.0):
    """drop points closer than step/2 to the last kept one (a spline through near-duplicates wiggles)"""
    out = [Q[0]]
    for q in Q[1:-1]:
        if np.linalg.norm(q - out[-1]) >= step / 2:
            out.append(q)
    if np.linalg.norm(Q[-1] - out[-1]) < step / 4 and len(out) > 1:
        out[-1] = Q[-1]
    else:
        out.append(Q[-1])
    return np.array(out)


def _rdp(P, tol):
    """Ramer-Douglas-Peucker: the fewest of P's points that keep it within tol"""
    P = np.asarray(P)
    if len(P) < 3:
        return P
    a, b = P[0], P[-1]
    ab = b - a
    L = np.linalg.norm(ab)
    if L < 1e-9:
        d = np.linalg.norm(P - a, axis=1)
    else:
        d = np.linalg.norm(np.cross(P - a, ab / L), axis=1)
    i = int(np.argmax(d))
    if d[i] <= tol:
        return np.vstack([a, b])
    return np.vstack([_rdp(P[:i + 1], tol)[:-1], _rdp(P[i:], tol)])


def _sweep(Q, profile, tol=0.04):
    """a solid swept along the points Q (simplified to within tol): a circle of diameter `profile`, or a flat duplex
    lead ('slot', w, h). Along a polyline with round corners, so its faces are cylinders and tori (the checks' booleans
    against a B-spline sweep ran for minutes)"""
    if Q is None or len(Q) < 2:
        return None
    Q = _rdp(_thin(np.asarray(Q)), tol)
    if len(Q) < 2:
        return None
    vs = [V(*map(float, q)) for q in Q]
    t0 = (vs[1] - vs[0]).normalized()
    d = profile[2] if isinstance(profile, tuple) else profile
    if len(vs) == 2:
        return cq.Solid.makeCylinder(d / 2, (vs[1] - vs[0]).Length, vs[0], t0)
    path = cq.Wire.makePolygon(vs)
    if isinstance(profile, tuple):                 # a flat duplex lead: a slot w x h
        _, w, h = profile
        pl = cq.Plane(origin=vs[0], xDir=_perp(t0), normal=t0)
        prof = cq.Workplane(pl).slot2D(w, h).wires().val()
    else:
        prof = cq.Wire.makeCircle(d / 2, vs[0], t0)
    try:
        s = cq.Solid.sweep(prof, [], path, makeSolid=True, isFrenet=False, transitionMode="round")
        if s.isValid():
            return s
    except Exception:  # noqa: BLE001
        pass
    parts = []                                     # fallback: cylinders and spheres
    for a, b in zip(vs[:-1], vs[1:]):
        if (b - a).Length > 1e-6:
            parts.append(cq.Solid.makeCylinder(d / 2, (b - a).Length, a, (b - a).normalized()))
        parts.append(cq.Solid.makeSphere(d / 2, angleDegrees1=-90, angleDegrees2=90).translate(b))
    return cq.Compound.makeCompound(parts)


def _perp(t):
    a = V(0, 0, 1) if abs(t.z) < 0.9 else V(1, 0, 0)
    return a.cross(t).normalized()


def _comp(shapes):
    shapes = [s for s in shapes if s is not None]
    return cq.Compound.makeCompound(shapes) if shapes else None


def _bump(s, c, half, ramp):
    """0 outside [c - half - ramp, c + half + ramp], 1 within half of c, a cosine ramp between"""
    x = abs(s - c) - half
    return np.where(x <= 0, 1.0, np.where(x >= ramp, 0.0, 0.5 * (1 + np.cos(np.pi * np.clip(x, 0, ramp) / ramp))))


# ------------------------------------------------------------------------------------------------------------------
# the routes
# ------------------------------------------------------------------------------------------------------------------
SLOTS = [math.radians(22.5 + 45.0 * k) for k in range(8)]     # the ring's eight places, round the TC
CUBE = dict(x=-84.0, rise_over=3.0, runs=(25.0, 22.0, 20.0), y1=(50.0, 52.0, 54.0, 56.0, 48.0, 58.0, 60.0),
            y_turn=170.0)
# FT-1V: the vibration motor's cable (mp_model.motor_loop, not ours to move) crosses x -84 at y 162 at feedthrough 1's
# height less 6 (z 29.4) on its way to it. The bundle climbs before it (between y 50 and 75 or so) and runs level 3.0
# above the feedthroughs' center, over the cable (9.0 mm apart: 5.2 needed, 8.2 where the ring opens for the TC). The
# climb is placed so the TC's rigid transition lies on the level run and the clamp on the low run before it. 3 mm past
# the TC's spring the bundle turns +x along the back plate (R 25) and +y again into feedthrough 2 (x +32); the TC's
# lead goes straight on, out between two wires of the ring (opened to EXIT_R there), into feedthrough 1 (x -88).
# The two feedthroughs: Accu-Glass 9C-K25 on the back plate's KF-25 ports at x deck_c -+ 60, z cube_c - 60 (ft_model,
# gv_model.cube_outside draws them); each one's vacuum-side plug (Ø15.2 x 18, gv_parts.accuglass_9ck25) sits in its
# port's bore, its face KF_STUB - 18 past the plate's outer face. Every cable ends on that face.
FT_DX = (-60.0, 60.0)
KF_STUB = 3.81 + 5.1 + 30.0          # ef_parts.KF_STUB: a KF-25 port's tube end off the plate's flange face
FT_PLUG = (15.2, 18.0)               # the 9C-K25's vacuum-side plug, Ø x length (gv_parts.accuglass_9ck25)
TC_AT_FT1 = 4.0                      # the TC lead's x off feedthrough 1's axis at its plug (z: rise_over)
# the ring opens to EXIT_R (gap 2 x 5.0 x sin 22.5 - 1.88 = 1.95 for the TC lead's 1.42) over the whole turn and 2 mm
# either side, ramping over EXIT_RAMP on the straights, so the wires' own bends there keep to the extension's rule
EXIT_R, EXIT_L, EXIT_RAMP = 5.0, math.pi / 2 * 25.0 + 4.0, 20.0


def cube_plugs(c):
    """FT-1V: the two feedthroughs' vacuum-side plug faces (x, y, z), 1 then 2: where the cables end"""
    P_, L_ = c["P"], c["L"]
    xc, yc = P_["deck_c"]
    y = yc + P_["cube_in"] / 2 + P_["cube_plate_t"] + KF_STUB - FT_PLUG[1]
    return [(xc + dx, y, L_["cube_c"] - 60.0) for dx in FT_DX]


def _z_run(c):
    """the bundle's height where the loop clamp holds it: a stock M4 x 35 standoff from the deck under the clamp's tab"""
    return c["L"]["deck_top"] + STANDOFF["L"] + CLIP["id"] / 2 + CLIP["cushion"] + CLIP["band_t"]


def _route(c, variant=None, y_turn=None):
    """the trunk's corners for this state and bed, where it ends, and the clamp's place (y, its tab's side in x)"""
    z = _z_run(c)
    if c["cube"]:
        x2, yp, zf = cube_plugs(c)[1]
        y1, run = variant or (CUBE["y1"][0], CUBE["runs"][0])
        zt = zf + CUBE["rise_over"]
        x = CUBE["x"]
        y_t = y_turn if y_turn is not None else CUBE["y_turn"]     # no TC: a turn clear of the back plate
        pts = [(-56.0, 0.0, z), (x, 0.0, z), (x, y1, z), (x, y1 + run, zt), (x, y_t, zt), (x2, y_t, zt), (x2, yp, zt)]
        end = "the vacuum-side plug of the cube's KF-25 electrical feedthrough 2 (Accu-Glass 9C-K25, x +32)"
        return pts, end, None, -1.0
    if c["bed"] == "t3":
        pts = [(92.0, 44.0, z), (92.0, -62.0, z), (-101.0, -62.0, z), (-101.0, 125.0, z), (-95.0, 160.0, -10.0),
               (-95.0, 195.0, -10.0)]
        return pts, "the back wall's M20 gland", -30.0, -1.0
    pts = [(-56.0, 0.0, z), (-101.0, 0.0, z), (-101.0, 125.0, z), (-95.0, 160.0, -10.0), (-95.0, 195.0, -10.0)]
    return pts, "the back wall's M20 gland", 32.0, -1.0


def _inside(Q, boxes, pad):
    for b in boxes:
        x0, x1, y0, y1, z0, z1 = b
        m = ((Q[:, 0] > x0 - pad) & (Q[:, 0] < x1 + pad) & (Q[:, 1] > y0 - pad) & (Q[:, 1] < y1 + pad)
             & (Q[:, 2] > z0 - pad) & (Q[:, 2] < z1 + pad))
        if m.any():
            return True
    return False


def _straight(C, sC, s0, s1):
    """how far the trunk between arc lengths s0 and s1 strays from the chord (0 on a straight leg)"""
    m = (sC >= s0) & (sC <= s1)
    if m.sum() < 2:
        return 0.0
    a = np.array([np.interp(s0, sC, C[:, k]) for k in range(3)])
    b = np.array([np.interp(s1, sC, C[:, k]) for k in range(3)])
    u = (b - a) / max(np.linalg.norm(b - a), 1e-9)
    Q = C[m] - a
    return float(np.max(np.linalg.norm(Q - np.outer(Q @ u, u), axis=1), initial=0.0))


def _bends(C, sC, tol=0.02):
    """the trunk's bends as arc-length intervals: where the direction turns (more than tol rad per 2 mm)"""
    T = np.gradient(C, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    turn = np.r_[0.0, np.arccos(np.clip(np.sum(T[1:] * T[:-1], 1), -1, 1))]
    on = turn > tol
    out, i = [], 0
    while i < len(on):
        if on[i]:
            j = i
            while j < len(on) and on[j]:
                j += 1
            out.append((float(sC[max(i - 1, 0)]), float(sC[min(j, len(sC) - 1)])))
            i = j
        else:
            i += 1
    return out


def _overlap(Q, rq, obstacles, skip_head=0.0):
    """the deepest overlap (mm, > 0 is a hit) of a wire along Q (radius rq per point) with the obstacles: other wires
    (points with radii, and a mask of the points that count) and the clamp's band (an annulus round the trunk)"""
    worst = -1e9
    sQ = _arc(Q)
    for ob in obstacles:
        if ob["kind"] == "band":
            a = (Q - ob["c"]) @ ob["t"]
            rho = np.linalg.norm(Q - ob["c"] - np.outer(a, ob["t"]), axis=1)
            hit = (np.abs(a) < ob["w"] / 2 + rq) & (rho > ob["ri"] - rq) & (rho < ob["ro"] + rq)
            if hit.any():
                pen = np.minimum(rho - (ob["ri"] - rq), (ob["ro"] + rq) - rho)[hit]
                worst = max(worst, float(pen.max()))
            continue
        keep = sQ >= (skip_head if ob.get("same") else 0.0)
        if ob.get("outside") is not None:                   # only where both are outside the ring's zone
            keep &= ob["out_q"](Q)
        if not keep.any():
            continue
        Qk, rk = Q[keep], (rq[keep] if np.ndim(rq) else np.full(keep.sum(), rq))
        P, rp = ob["P"], ob["r"]
        if ob.get("outside") is not None:
            P, rp = P[ob["outside"]], rp[ob["outside"]]
        if len(P) == 0:
            continue
        d = np.linalg.norm(Qk[:, None, :] - P[None, :, :], axis=2) - rk[:, None] - rp[None, :]
        worst = max(worst, float(-d.min()))
    return worst


def _wire_r(Q):
    """a heater lead's radius along its lead-in: the Ø3.08 sleeve over the first 41 mm (+ its uncertainty), then braid"""
    s = _arc(Q)
    return np.where(s <= KT["sleeve_l"] + KT["sleeve_lu"], KT["sleeve_d"] / 2, KT["braid_d"] / 2)


def _join(start, ax, C, sC, at, slot_of, r_rule, boxes, pad, s_min=6.0, avoid=(), li_min=0.0, obstacles=(),
          rad=None, skip_head=0.0, tol=0.05, fallback=False, s_max=None):
    """where a wire joins the trunk: the first place downstream of the trunk's point nearest its start where the
    lead-in (a cubic from the start, along ax, to its slot, along the trunk) bends at no less than r_rule, stays out
    of the boxes, goes forward and clears the obstacles by tol; not inside the avoid intervals (the TC's transition).
    slot_of(pj, tj, nj, bj) -> (slot point, its tag). Returns (lead-in length, sj, Q, tag, overlap) or None."""
    s_near = float(sC[int(np.argmin(np.linalg.norm(C - start, axis=1)))])
    least = None
    for sj in np.arange(max(s_min, s_near), min(sC[-1], s_max or sC[-1] + 40.0) - 40.0, 2.0):
        if any(a <= sj <= b for a, b in avoid):
            continue
        pj, tj, nj, bj = at(sj)
        slot, tag = slot_of(pj, tj, nj, bj)
        if slot is None or np.dot(slot - start, ax) < 4.0:
            continue
        for hr in (0.42, 0.55, 0.7, 0.32):                      # the cubic's handles, as fractions of the chord
            Q = _bezier(start, ax, slot, tj, hr=hr)
            Qr = _resample(Q, 1.0)
            li = _arc(Qr)[-1]
            if li < li_min or _min_radius(Qr) < r_rule or _inside(Qr[3:], boxes, pad):
                continue
            ov = -1e9
            if obstacles:
                Qh = _resample(Q, 0.5)
                ov = _overlap(Qh, rad(Qh) if rad else 0.8, obstacles, skip_head)
                if ov > tol:                                  # touching (to 0.05 mm) is allowed
                    if least is None or ov < least[4]:
                        least = (li, sj, Q, tag, ov)
                    continue
            return (li, sj, Q, tag, ov)
    return least if fallback else None


def build(c, heaters, tc_start, boxes=()):
    """heaters: [(open-end center, axis out of the cartridge)] (4 or none); tc_start: (point where the drawn stub
    ends, axis out, the stub's length) or None; boxes: keep-out boxes (the block). Returns (solids, report)."""
    variants = [None]
    if c["cube"]:
        variants = [(y1, run) for run in CUBE["runs"] for y1 in CUBE["y1"]]
    best_v = None
    for var in variants:                                      # FT-1V: the first climb that keeps the TC's
        got = _trunk(c, var, tc_start, boxes)                 # transition on a straight leg and the clamp on the
        if got is None:                                       # low run before the climb
            continue
        if best_v is None or got["score"] < best_v["score"]:
            best_v = got
        if got["score"] <= 0.05:
            break
    T_ = best_v
    pts, end, C, sC, T, N, B, tc, clip = (T_[k] for k in ("pts", "end", "C", "sC", "T", "N", "B", "tc", "clip"))
    rep = dict(end=end, trunk_len=round(float(sC[-1]), 1), wires=[], splices=[], warnings=[],
               route=[[round(float(v), 1) for v in p] for p in pts])
    s_split = T_.get("s_split")                               # FT-1V: where the TC's lead leaves the ring
    opens = [(s_split - 2.0 + EXIT_L / 2, EXIT_R, EXIT_L / 2, EXIT_RAMP)] if s_split is not None else []
    if c["cube"]:
        rep["climb"] = dict(y1=T_["var"][0], run=T_["var"][1])
        if s_split is not None:
            rep["split"] = dict(s=round(s_split, 1), turn_y=round(T_["y_turn"], 1), ring_r=EXIT_R)

    def at(s):
        i = int(np.clip(np.searchsorted(sC, s), 1, len(sC) - 1))
        f = (s - sC[i - 1]) / max(sC[i] - sC[i - 1], 1e-9)
        p = C[i - 1] + f * (C[i] - C[i - 1])
        return p, T[i], N[i], B[i]

    if tc is not None:
        li = _arc(tc["lead_in"])[-1]
        rep["tc"] = dict(lead_in_mm=round(li, 1), sheath_out_mm=round(TC["L"] - tc_start[2], 1),
                         transition_at=[round(float(v), 1) for v in at(tc["s_sheath_end"])[0]],
                         spring_end_at=[round(float(v), 1) for v in at(tc["s_s1"])[0]])

    def ring_r(s, extra):
        r = np.full_like(s, RING["r"])
        if tc is not None:
            for a_, b_, r_ in ((tc["s_sheath_end"], tc["s_t1"], RING["r_trans"]), (tc["s_t1"], tc["s_s1"], RING["r_spring"])):
                r = np.maximum(r, RING["r"] + (r_ - RING["r"]) * _bump(s, (a_ + b_) / 2, (b_ - a_) / 2, RING["ramp_t"]))
        for item in list(extra) + opens:                     # (center, radius[, half-length]): a station, a sleeve
            hw = item[2] if len(item) > 2 else SPLICE["shrink_l"] / 2       # or where the TC leaves (FT-1V)
            rp = item[3] if len(item) > 3 else RING["ramp"]
            r = np.maximum(r, RING["r"] + (item[1] - RING["r"]) * _bump(s, item[0], hw, rp))
        return r

    def on_ring(theta, s0, s1, splices=()):
        idx = (sC >= s0) & (sC <= s1)
        s = sC[idx]
        r = ring_r(s, splices)
        return C[idx] + r[:, None] * (np.cos(theta) * N[idx] + np.sin(theta) * B[idx])

    # the lead-ins join before the turn where the TC leaves (FT-1V; where the bundle ended before feedthrough 2)
    s_join = s_split + 40.0 if s_split is not None else None
    avoid = []
    if tc is not None:
        avoid = [(tc["s_sheath_end"] - RING["ramp_t"] - 2.0, tc["s_s1"] + RING["ramp_t"] + 2.0)]
    out = dict(leads=[], ext=[], splices=[], tc=[], clip=[])

    # --- obstacles for the lead-ins: the TC (its lead-in and its sheath up the trunk's center), the clamp's band, and
    # each lead-in already placed (outside the ring's zone, where the ring's places keep the wires apart) ---
    def outside_ring(Q):
        d = np.min(np.linalg.norm(Q[:, None, :] - C[None, ::2, :], axis=2), axis=1)
        return d > RING["r"] + 1.2

    obstacles = []
    if tc is not None:
        core = C[(sC >= tc["sj"]) & (sC <= tc["s_sheath_end"])]
        P_tc = np.vstack([_resample(tc["lead_in"], 0.5), _resample(core, 0.5) if len(core) > 1 else core])
        obstacles.append(dict(kind="wire", P=P_tc, r=np.full(len(P_tc), TC["d"] / 2)))
    pc, tcv = clip["c"], clip["t"]
    obstacles.append(dict(kind="band", c=pc, t=tcv, w=CLIP["band_w"] + 1.0, ri=CLIP["id"] / 2,
                          ro=CLIP["id"] / 2 + CLIP["cushion"] + CLIP["band_t"] + 0.5))

    # --- the heater leads, nearest the trunk's start first: each takes the free place in the ring on its own side, so
    # it joins the bundle without crossing it ---
    order = []
    for k, (o, ax) in enumerate(heaters):
        o, ax = np.array(o, float), np.array(ax, float)
        for j, sgn in enumerate((1.0, -1.0)):
            start = o + sgn * 1.55 * np.array([0.0, 0.0, 1.0])     # the two leads leave one above the other
            s_near = float(sC[int(np.argmin(np.linalg.norm(C - start, axis=1)))])
            order.append((s_near, k, j, start, ax))
    order.sort(key=lambda t: (t[0], t[1], t[2]))
    free = set(range(len(SLOTS)))
    wires = []
    li0 = KT["sleeve_l"] + KT["sleeve_lu"] + 1.0                 # the Ø3.08 sleeve ends before the ring
    # the first half to reach the trunk take the even places, the rest the odd ones: each half's splices share a
    # station, four sleeves 90 degrees apart
    for n_, (s_near, k, j, start, ax) in enumerate(order):
        par = 0 if n_ < (len(order) + 1) // 2 else 1

        def slot_of(pj, tj, nj, bj, start=start, par=par, R=RING["r"], rank=0):
            v = start - pj
            phi = math.atan2(v @ bj, v @ nj)
            mine = [q for q in free if q % 2 == par] or list(free)
            if len(mine) <= rank:
                return None, None
            i = sorted(mine, key=lambda q: abs(math.remainder(SLOTS[q] - phi, 2 * math.pi)))[rank]
            th = SLOTS[i]
            return pj + R * (math.cos(th) * nj + math.sin(th) * bj), i

        def slot_r(R, rank, so=slot_of):
            return lambda pj, tj, nj, bj: so(pj, tj, nj, bj, R=R, rank=rank)
        best, r_join = None, RING["r"]
        # first the free place nearest its side, with the sleeve ending before the ring; failing that, the sleeve may
        # reach the ring (the lead then rides out at R_SL until its sleeve ends, clear of its neighbors); then the
        # next-nearest free place
        tries = [(rr_, lm_, R_, rk_) for rk_ in (0, 1) for rr_, lm_, R_ in (
            (RULE["lead"] + 4.0, li0, RING["r"]), (RULE["lead"], li0, RING["r"]), (RULE["lead"] + 4.0, 0.0, R_SL),
            (RULE["lead"], 0.0, R_SL))]
        for rr_, lm_, R_, rk_ in tries:
            best = _join(start, ax, C, sC, at, slot_r(R_, rk_), rr_, boxes, 1.6, avoid=avoid, li_min=lm_,
                         obstacles=obstacles, rad=_wire_r, skip_head=5.0, s_max=s_join)
            if best is not None:
                r_join = R_
                break
        if best is None:                                     # none clears: the least overlap
            cands = [(_join(start, ax, C, sC, at, slot_r(R_, rk_), rr_, boxes, 1.6, avoid=avoid, li_min=lm_,
                            obstacles=obstacles, rad=_wire_r, skip_head=5.0, fallback=True, s_max=s_join), R_)
                     for rr_, lm_, R_, rk_ in tries]
            cands = [x for x in cands if x[0] is not None]
            if cands:
                best, r_join = min(cands, key=lambda x: x[0][4])
                rep["warnings"].append(f"heater {k} lead {j}: no lead-in clears the others in the point check (deepest "
                                       f"{best[4]:.2f} mm); mp_leads_check.py measures the solids")
        if best is None:
            for rr_ in (0.7 * RULE["lead"],):
                best = _join(start, ax, C, sC, at, slot_of, rr_, boxes, 1.6, avoid=avoid, s_max=s_join)
            r_join = RING["r"]
            rep["warnings"].append(f"heater {k} lead {j}: lead-in bends under the rule")
        li, sj, Q, slot, ov = best
        free.discard(slot)
        lead_in = _resample(Q, 2.0)
        l_on = max(0.0, li0 - float(_arc(lead_in)[-1]))           # the sleeve's length on the ring
        own_r = [] if r_join == RING["r"] else [(sj + l_on / 2, r_join, l_on / 2)]
        wires.append(dict(k=k, j=j, slot=slot, theta=SLOTS[slot], sj=sj, lead_in=lead_in, own=own_r))
        Qh = _resample(Q, 0.5)
        own = dict(kind="wire", P=Qh, r=_wire_r(Qh), same=False)
        mask = outside_ring(Qh)
        own["outside"] = mask
        own["out_q"] = outside_ring
        obstacles.append(own)
        # and its place in the ring from the join on, so a later lead-in can't come in across it
        ring_path = _resample(on_ring(SLOTS[slot], sj, sC[-1], own_r), 0.7)
        obstacles.append(dict(kind="wire", P=ring_path, r=np.where(_arc(ring_path) <= l_on, KT["sleeve_d"] / 2,
                                                                     max(KT["braid_d"], EXT["d"]) / 2)))
    # splice stations: the wires in every other place of the ring (90 degrees apart, so four splices fit at a
    # station) share one; the two stations 27 mm apart, latest first, off the TC's transition
    run = {}
    for w in wires:
        li = _arc(w["lead_in"])[-1]
        w["li"] = li
        # how far up the trunk the lead reaches: along the wire's own path on the ring (longer than the trunk's on
        # the outside of a bend and up the TC's ramps), 1.5 mm kept for the ramp out to the station's ring
        tr0 = on_ring(w["theta"], w["sj"], sC[-1], w["own"])
        a0 = _arc(np.vstack([w["lead_in"][:-1], tr0]))[len(w["lead_in"]) - 1:]
        s_tr = sC[(sC >= w["sj"]) & (sC <= sC[-1])]
        k_run = int(np.searchsorted(a0, KT["lead"] - KT["pin"] + SPLICE["l"] / 2 - 3.0 - 1.5)) - 1
        w["run"] = float(s_tr[min(max(k_run, 0), len(s_tr) - 1)])
    s_last = sC[-1] - (45.0 if c["cube"] else 10.0) - SPLICE["shrink_l"] / 2 - 2.0   # clear of the gland's nut; in
    # the cube, of the last 45 mm, where the M8 cordset and the motor cable close in on the feedthrough
    half = SPLICE["shrink_l"] / 2 + RING["ramp"]                # a station's reach along the trunk (sleeve + ramp)
    bad = [(clip["s"] - CLIP["band_w"] / 2 - half - 1.0, clip["s"] + CLIP["band_w"] / 2 + half + 1.0)]
    for a_, b_ in _bends(C, sC):                               # off the bends (the barrel is rigid)
        bad.append((a_ - SPLICE["l"] / 2 - 1.0, b_ + SPLICE["l"] / 2 + 1.0))
    if s_split is not None:                                    # and off where the TC's lead leaves the ring
        bad.append((s_split - SPLICE["shrink_l"] / 2 - 1.0, s_split + EXIT_L + SPLICE["shrink_l"] / 2 + 1.0))
    soft = []
    if tc is not None:                                         # and off the TC's rigid Ø9.7 transition (a sleeve
        soft.append((tc["s_sheath_end"] - SPLICE["shrink_l"] / 2 - 1.0,  # beside the spring or the lead clears:
                     tc["s_t1"] + SPLICE["shrink_l"] / 2 + 1.0))         # 2.1 > 2.0), or the ring opens wider there
    r_wide = TC["trans"][0] / 2 + SPLICE["shrink_d"] / 2 + 0.15
    ok_hard = lambda e: all(not (a_ < e < b_) for a_, b_ in bad)      # noqa: E731
    ok_at = lambda e: ok_hard(e) and all(not (a_ < e < b_) for a_, b_ in soft)      # noqa: E731
    groups = {}
    for w in wires:
        groups.setdefault(w["slot"] % 2, []).append(w)
    win = {g: (max(w["sj"] for w in ws) + half, min(min(w["run"] for w in ws), s_last)) for g, ws in groups.items()}
    best_pair = None
    gs = list(groups)
    r_pair = SPLICE["shrink_d"] / 2 / math.sin(math.radians(22.5)) + 0.05   # sleeves 45 deg apart side by side
    close = False
    prefs = [(ok_at, SPLICE["pitch"]), (ok_hard, SPLICE["pitch"]), (ok_hard, 0.0)]
    if s_split is not None:     # FT-1V: between the TC's transition and the turn for feedthrough 2 there is room for
        prefs.insert(1, (ok_at, 0.0))   # one station only; both there side by side rather than one opened wide
        #                                 beside the transition, whose ramp would fall in the climb's top bend (R 10)
    for ok_, pitch in prefs:
        # beside the TC's transition only if nothing else fits; the two stations side by side (the ring opened to
        # r_pair) only if they don't fit 27 mm apart
        close = pitch == 0.0
        for order_ in ([gs] if len(gs) < 2 else [gs, gs[::-1]]):
            e_of_g, prev = {}, None
            for g in reversed(order_):                          # the later station first, as late as it can go
                lo, hi = win[g]
                if prev is not None:
                    hi = min(hi, prev - pitch)
                e = next((v for v in np.arange(hi, lo - 1e-9, -1.0) if ok_at(v)), None)
                if e is None:
                    e = next((v for v in np.arange(hi, lo - 1e-9, -1.0) if ok_(v)), None)
                if e is None:
                    break
                e_of_g[g] = float(e)
                prev = e
            if len(e_of_g) == len(gs) and (best_pair is None or sum(e_of_g.values()) > sum(best_pair.values())):
                best_pair = e_of_g
        if best_pair is not None:
            break
    if best_pair is None:                                       # no room by the rules: latest-first, say so
        rep["warnings"].append("splice stations: no place clear of the clamp, the TC and the bends; placed by lead")
        best_pair, prev = {}, None
        for g in sorted(gs, key=lambda g: win[g][1], reverse=True):
            e = win[g][1] if prev is None else min(win[g][1], prev - SPLICE["pitch"])
            best_pair[g] = float(e)
            prev = e
    r_of = {g: (RING["r_splice"] if ok_at(e) else r_wide) for g, e in best_pair.items()}
    if len(best_pair) == 2 and abs(np.diff(list(best_pair.values()))[0]) < SPLICE["pitch"]:
        r_of = {g: max(r, r_pair) for g, r in r_of.items()}
        rep["stations_note"] = "the two splice stations side by side, the ring opened to %.2f" % r_pair
    e_of = {(w["k"], w["j"]): best_pair[w["slot"] % 2] for w in wires}
    rep["stations"] = {int(g): dict(window=[round(float(v), 1) for v in win[g]], at=round(best_pair[g], 1),
                                    ring_r=round(r_of[g], 2)) for g in gs}
    rep["bad"] = [[round(a_, 1), round(b_, 1)] for a_, b_ in bad]
    # a station opened wide beside the TC's transition ramps out over a longer run, so the wires' own bends there
    # keep to the lead's rule (a cosine ramp of height a over L bends at 2 L^2 / (pi^2 a))
    ramp_of = {g: max(RING["ramp"], math.sqrt((r_of[g] - RING["r"]) * math.pi ** 2 / 2 * (RULE["lead"] + 3.0)))
               for g in gs}
    all_e = sorted({(best_pair[g], r_of[g], SPLICE["shrink_l"] / 2, ramp_of[g]) for g in gs})
    if opens:                   # FT-1V: a station just before the turn: the ring stays open at its radius from the
        # station on (the max of a cosine ramp down and the opening is a kink, R 9 in the wires)
        s0 = s_split - 2.0
        near = [(best_pair[g] + SPLICE["shrink_l"] / 2, r_of[g]) for g in gs
                if s0 - EXIT_RAMP - 1.0 < best_pair[g] + SPLICE["shrink_l"] / 2 < s0 + EXIT_L]
        if near:
            a0 = min(s0, min(e_ for e_, _ in near) - 0.5)
            r0 = max([EXIT_R] + [r_ for _, r_ in near])
            b0 = s0 + EXIT_L
            opens[0] = ((a0 + b0) / 2, r0, (b0 - a0) / 2, EXIT_RAMP)
            rep["split"]["ring_r"] = round(r0, 2)
    for w in wires:
        e = e_of[(w["k"], w["j"])]
        trunk = on_ring(w["theta"], w["sj"], sC[-1], all_e + w["own"])
        full = np.vstack([w["lead_in"][:-1], trunk])
        sF = _arc(full)
        k_e = int(np.argmin(np.abs(sC[(sC >= w["sj"]) & (sC <= sC[-1])] - e)))
        e_w = float(sF[len(w["lead_in"]) - 1 + k_e])            # the splice's middle, along this wire's own path
        L_lead = e_w - SPLICE["l"] / 2 + 3.0                    # the stripped end 3 mm into the barrel
        if L_lead > KT["lead"] - KT["pin"] + 0.05:
            rep["warnings"].append(f"heater {w['k']} lead {w['j']}: needs {L_lead:.1f} mm of a {KT['lead'] - KT['pin']:.1f} mm lead")
        seg_sleeve = _cut(full, 0.0, KT["sleeve_l"])
        seg_braid = _cut(full, KT["sleeve_l"], L_lead)
        seg_shrink = _cut(full, e_w - SPLICE["shrink_l"] / 2, e_w + SPLICE["shrink_l"] / 2)
        seg_ext = _cut(full, e_w + SPLICE["l"] / 2 - 3.0, sF[-1])
        out["leads"] += [_sweep(seg_sleeve, KT["sleeve_d"]), _sweep(seg_braid, KT["braid_d"])]
        out["splices"].append(_sweep(seg_shrink, SPLICE["shrink_d"]))
        out["ext"].append(_sweep(seg_ext, EXT["d"]))
        r_lead = _min_radius(_cut(full, 0.0, L_lead))
        r_ext = _min_radius(seg_ext) if seg_ext is not None and len(seg_ext) > 5 else float("inf")
        rep["wires"].append(dict(heater=w["k"], lead=w["j"], slot=w["slot"], join_s=round(float(w["sj"]), 1),
                                 lead_used_mm=round(L_lead, 1),
                                 lead_spare_mm=round(KT["lead"] - KT["pin"] - L_lead, 1),
                                 ext_mm=round(float(sF[-1] - e_w - SPLICE["l"] / 2 + 3.0), 1),
                                 r_min_lead=round(r_lead, 1), r_min_ext=round(r_ext, 1)))
        pe = at(e)[0]
        rep["splices"].append(dict(heater=w["k"], lead=w["j"], at=[round(float(v), 1) for v in pe]))
    rep["rule"] = {k: round(v, 1) for k, v in RULE.items()}
    # --- the thermocouple's parts along the ring's center ---
    if tc is not None:
        s_end = sC[-1]
        sh = np.vstack([tc["lead_in"][:-1], C[(sC >= tc["sj"]) & (sC <= tc["s_sheath_end"])]])
        pa, ta, _, _ = at(tc["s_sheath_end"])
        pb, _, _, _ = at(tc["s_t1"])
        out["tc"].append(_sweep(np.vstack([sh, pa]), TC["d"]))
        tr = cq.Solid.makeCylinder(TC["trans"][0] / 2, float(np.linalg.norm(pb - pa)), V(*pa), V(*(pb - pa)).normalized())
        out["tc"].append(tr)
        sp = C[(sC >= tc["s_t1"]) & (sC <= tc["s_s1"])]
        out["tc"].append(_sweep(np.vstack([pb, sp]), TC["spring"][0]))
        ld = C[sC >= tc["s_s1"]]
        if s_split is not None:                               # FT-1V: on along the ring's center to the turn, then
            p_s, t_s = at(s_split)[:2]                        # straight on, out of the ring, into feedthrough 1's plug
            x1, y1p, _ = cube_plugs(c)[0]
            p_end = np.array([x1 + TC_AT_FT1, y1p, p_s[2]])
            n_ = max(2, int(math.ceil(np.linalg.norm(p_end - p_s) / 2.0)) + 1)
            ld = np.vstack([C[(sC >= tc["s_s1"]) & (sC < s_split)], p_s + np.linspace(0, 1, n_)[:, None] * (p_end - p_s)])
            rep["end_tc"] = ("the vacuum-side plug of the cube's feedthrough 1 (x -88), beside the M8 cordset and the "
                             "motor cable")
            rep["tc_lead_off_axis"] = round(float(np.degrees(np.arccos(np.clip(
                (p_end - p_s) @ t_s / np.linalg.norm(p_end - p_s), -1, 1)))), 2)
        out["tc"].append(_sweep(ld, ("slot", TC["lead"][1], TC["lead"][0])))
        rep["tc"].update(r_min_sheath=round(_min_radius(_resample(np.vstack([sh, pa]), 2.0)), 1),
                         r_min_lead=round(_min_radius(ld) if len(ld) > 5 else float("inf"), 1),
                         transition_off_path_mm=round(_straight(C, sC, tc["s_sheath_end"], tc["s_t1"]), 2),
                         lead_in_box_mm=round(float(_arc(ld)[-1]), 1))
    # --- the loop clamp on its standoff, where the bundle runs toward the back wall ---
    tab = clip["tab"]
    rr = CLIP["id"] / 2
    ro_c = rr + CLIP["cushion"]
    ro_b = ro_c + CLIP["band_t"]
    ax_ = V(*tcv).normalized()
    base = V(*pc) - ax_ * (CLIP["band_w"] / 2)
    band = cq.Solid.makeCylinder(ro_b, CLIP["band_w"], base, ax_).cut(cq.Solid.makeCylinder(ro_c, CLIP["band_w"], base, ax_))
    cush = cq.Solid.makeCylinder(ro_c, CLIP["band_w"], base, ax_).cut(cq.Solid.makeCylinder(rr, CLIP["band_w"], base, ax_))
    z_tab_top = pc[2] - ro_b + 2 * CLIP["band_t"]
    t0 = V(pc[0], pc[1], z_tab_top - 2 * CLIP["band_t"])
    tab_len = ro_b + CLIP["tab"]
    tabs = cq.Solid.makeBox(tab_len, CLIP["band_w"], 2 * CLIP["band_t"],
                            V(min(pc[0], pc[0] + tab * tab_len), pc[1] - CLIP["band_w"] / 2, t0.z))
    hole_x = pc[0] + tab * (ro_b + CLIP["tab"] - CLIP["band_w"] / 2)
    tabs = tabs.cut(cq.Solid.makeCylinder(CLIP["hole"] / 2, 5, V(hole_x, pc[1], t0.z - 1), V(0, 0, 1)))
    z_deck = c["L"]["deck_top"]
    so_h = t0.z - z_deck
    hexs = cq.Workplane("XY").polygon(6, STANDOFF["af"] / math.cos(math.radians(30))).extrude(so_h).val()
    hexs = hexs.translate(V(hole_x, pc[1], z_deck))
    screw = cq.Solid.makeCylinder(3.5, 2.8, V(hole_x, pc[1], t0.z + 2 * CLIP["band_t"]), V(0, 0, 1))
    out["clip"] = [band, cush, tabs, hexs, screw]
    rep["clip"] = dict(at=[round(float(v), 1) for v in pc], standoff_mm=round(float(so_h), 1),
                       standoff_xy=[round(float(hole_x), 1), round(float(pc[1]), 1)])
    rep["standoff_note"] = (f"{so_h:.1f} mm from the deck to the tab: an M4 x 35 standoff if the deck's hole is "
                            f"counterbored {35 - so_h:.1f} mm, else a 32 mm one and a washer stack" if so_h < 34.95 else "")
    return out, rep


def _trunk(c, var, tc_start, boxes, y_turn=None):
    """the trunk for one route variant, the TC's place along it and the clamp's; with a score (mm) that is 0 when the
    TC's transition sits on a straight leg and the clamp on a straight, level one. FT-1V: laid twice, the second time
    turning for feedthrough 2 3 mm past the TC's spring (the TC's lead goes straight on from there)"""
    if c["cube"] and y_turn is None and tc_start is not None:
        first = _trunk(c, var, tc_start, boxes, y_turn=cube_plugs(c)[1][1] - R_TRUNK - 5.0)
        if first is None or first["tc"] is None:
            return None
        y_s1 = float(np.interp(first["tc"]["s_s1"], first["sC"], first["C"][:, 1]))
        y_t = y_s1 + 3.0 + R_TRUNK
        if y_t > cube_plugs(c)[1][1] - R_TRUNK - 5.0:
            return None
        got = _trunk(c, var, tc_start, boxes, y_turn=y_t)
        if got is not None:
            got["s_split"] = float(got["sC"][int(np.argmin(np.linalg.norm(
                got["C"] - np.array([CUBE["x"], y_t - R_TRUNK, got["pts"][4][2]]), axis=1)))])
            got["y_turn"] = y_t
        return got
    pts, end, clip_y, tab = _route(c, var, y_turn)
    C = _bent(pts, R_TRUNK, 2.0)
    sC = _arc(C)
    T, N, B = _frames(C)

    def at(s):
        i = int(np.clip(np.searchsorted(sC, s), 1, len(sC) - 1))
        f = (s - sC[i - 1]) / max(sC[i] - sC[i - 1], 1e-9)
        p = C[i - 1] + f * (C[i] - C[i - 1])
        return p, T[i], N[i], B[i]

    score = 0.0
    tc = None
    if tc_start is not None:
        p0, a0 = np.array(tc_start[0], float), np.array(tc_start[1], float)
        L_out = TC["L"] - tc_start[2]                         # sheath left past the drawn stub
        best = _join(p0, a0, C, sC, at, lambda pj, tj, nj, bj: (pj, 0), max(TC["r_min"], 15.0), boxes, 1.0, s_min=10.0)
        if best is None:
            return None
        _, sj, Q, _, _ = best
        lead_in = _resample(Q, 2.0)
        li = _arc(lead_in)[-1]
        s_sheath_end = sj + (L_out - li)                      # trunk arc where the sheath ends
        s_t1 = s_sheath_end + TC["trans"][1]
        s_s1 = s_t1 + TC["spring"][1]
        tc = dict(sj=sj, lead_in=lead_in, s_sheath_end=s_sheath_end, s_t1=s_t1, s_s1=s_s1)
        score += _straight(C, sC, s_sheath_end - 2.0, s_t1 + 2.0)
    # the clamp: on a straight, level leg along y; for FT-1V, the low run's middle before the climb
    if clip_y is None:
        xe = CUBE["x"]
        y_a = 0.0
        m = (np.abs(C[:, 0] - xe) < 1e-6) & (np.abs(T[:, 1]) > 0.999) & (np.abs(C[:, 2] - pts[0][2]) < 1e-6)
        ys = C[m, 1]
        ys = ys[ys > y_a]
        y_lo, y_hi = (float(ys.min()), float(ys.max())) if len(ys) else (0.0, 0.0)
        clip_y = (y_lo + y_hi) / 2
        room = (y_hi - y_lo) - CLIP["band_w"] - 2.0
        score += max(0.0, -room)
    i = int(np.argmin(np.abs(C[:, 1] - clip_y) + 1e3 * (np.abs(T[:, 1]) < 0.9)))
    clip = dict(c=C[i].copy(), t=T[i].copy(), s=float(sC[i]), tab=tab)
    return dict(pts=pts, end=end, C=C, sC=sC, T=T, N=N, B=B, tc=tc, clip=clip, score=score, var=var)
