"""The Zaber stages and their cables, rebuilt from the derived three-view data (#349, FT-1 high-fidelity 2/6).

derived/<key>.json holds, for every solid in Zaber's STEP, its silhouettes along the file's axes and its round holes
(mp_derive.py). Here each solid is rebuilt (mp_derive.rebuild), tagged with its role (channel, carriage, motor,
controller housing, knob, M8 connectors, power terminal block, LEDs, screws) and moved into ft_vendor's local frames,
so the model swaps them in for ft_vendor's boxes without moving anything:

  X-LSM100B-E03 / X-LSM150B-E03: base on z = 0, travel along +x, carriage center (its M4 hole) at x = pos (0 = mid
      travel), motor and controller at -x, the controller's connectors on +y.
  X-VSR20A-E01: base face on z = 0, platform center on the z axis, platform top at 73 + lift; drive housing toward -y.

Rebuilt solids are cached in memory and in /tmp/ft-mp-cache (BREP, keyed by the sha256 of the json and mp_derive.py).

Connector names follow Zaber's drawing X-LSM-E (DWG 3429 R01A, read 2026-12-10): "RS-232 prev + power, M8 4-pin
male" and "RS-232 next + power, M8 4-pin female"; "Power 24-48 V DC terminal block, 2-pin 5 mm pitch"; "Indexed speed
or position control knob". In the STEP the female receptacle is the solid with four Ø1.3 socket holes.
"""
from __future__ import annotations

import functools
import hashlib
import json
import math
import pathlib
import sys

import cadquery as cq

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import mp_derive as D  # noqa: E402

V = cq.Vector
CACHE = pathlib.Path("/tmp/ft-mp-cache")

# local frame of each model: local = M @ file + t (M a proper rotation), and where the moving group sits in the file
FRAMES = {
    "X-LSM150B-E03": dict(key="x_lsm150", M=((0, 0, 1), (1, 0, 0), (0, 1, 0)), t=(-104.2, 0.0, 10.67), file_pos=-76.2),
    "X-LSM100B-E03": dict(key="x_lsm100", M=((0, 0, 1), (1, 0, 0), (0, 1, 0)), t=(-78.8, 0.0, 10.67), file_pos=-50.8),
    "X-VSR20A-E01": dict(key="x_vsr20a", M=((1, 0, 0), (0, 0, -1), (0, 1, 0)), t=(0.0, 0.0, 0.0), file_pos=0.0),
    "X-DC02": dict(key="x_dc02", M=((1, 0, 0), (0, 1, 0), (0, 0, 1)), t=(0.0, 0.0, 0.0), file_pos=0.0),
}

# M8 cable (Zaber X-DC02 STEP, 2026-12-10): plug overmolds Ø10.5, the female plug 36.1 long and the male 40.9, cable Ø4.44
M8_PLUG = dict(d=10.5, female_L=36.1, male_L=40.9, cable_d=4.44)
M8_BEND_STATIC = 5.0          # x OD: a fixed PVC/PUR control cable's least bend radius (IEC 60204-1 practice)
M8_BEND_FLEX = 10.0           # x OD where the cable flexes


def role_of(key, rec):
    """What a vendor solid is (by product name and measured volume, see the module docstring)."""
    p, v = rec["product"], rec["volume"]
    if key.startswith("x_lsm"):
        if "carriage" in p:
            return "carriage"
        if "base" in p:
            return ("channel" if v > 30000 else "end cap" if 6000 < v < 7000 else "motor-end plate" if 4000 < v < 5000
                    else "lead screw" if 2000 < v < 3200 else "screw")
        if v > 40000:
            return "controller housing"
    elif key == "x_vsr20a":
        if "VSR_top" in p:
            return "platform"
        if v > 100000:
            return "body"
    elif key == "x_dc02":
        return "cable" if v > 5000 else "plug"
    for lo, hi, r in ((1860, 1880, "knob"), (700, 710, "power terminal block"), (430, 500, "M8 receptacle"),
                      (355, 365, "M8 receptacle"), (240, 255, "motor cable grommet"), (10, 20, "LED")):
        if lo < v < hi:
            if r == "M8 receptacle":
                return "M8 female (next)" if any(abs(h["r"] - 0.65) < 0.01 for h in rec["holes"]) else "M8 male (prev)"
            return r
    return "motor"


HARDWARE = ("knob", "power terminal block", "M8 female (next)", "M8 male (prev)", "LED")


def _location(fr):
    """the vendor file -> local frame map as a cq.Location (a proper rotation and a shift)"""
    from OCP.gp import gp_Trsf
    (a, b, c), (d, e, f), (g, h, i) = fr["M"]
    tx, ty, tz = fr["t"]
    t = gp_Trsf()
    t.SetValues(a, b, c, tx, d, e, f, ty, g, h, i, tz)
    return cq.Location(t)


@functools.lru_cache(maxsize=None)
def solids(model):
    """[(role, solid in the local frame, vendor record)] for a model, moving group at the file's position."""
    fr = FRAMES[model]
    path = D.DERIVED / f"{fr['key']}.json"
    raw = path.read_bytes()
    doc = json.loads(raw)
    h = hashlib.sha256(raw + pathlib.Path(D.__file__).read_bytes()).hexdigest()[:16]   # the json and the rebuild code
    CACHE.mkdir(exist_ok=True)
    cf = CACHE / f"{fr['key']}-{h}.brep"
    if cf.exists():
        comp_ = cq.Shape.importBrep(str(cf))
        built = list(comp_.Solids()) if hasattr(comp_, "Solids") else []
        if len(built) != len(doc["solids"]):
            built = None
    else:
        built = None
    if built is None:
        built = [D.rebuild(r) for r in doc["solids"]]
        built = [b.Solids()[0] if len(b.Solids()) == 1 else b for b in built]
        try:
            cq.Compound.makeCompound(built).exportBrep(str(cf))
        except Exception:  # noqa: BLE001  (the cache is only a speed-up)
            pass
    loc = _location(fr)
    return [(role_of(fr["key"], r), s.moved(loc), r) for s, r in zip(built, doc["solids"])]


def _comp(shapes):
    return cq.Compound.makeCompound(list(shapes))


@functools.lru_cache(maxsize=None)
def _groups(model):
    ss = solids(model)
    mov = {"X-VSR20A-E01": ("platform",)}.get(model, ("carriage",))
    body = _comp(s for r, s, _ in ss if r not in mov and r not in HARDWARE)
    hw = _comp(s for r, s, _ in ss if r in HARDWARE)
    moving = _comp(s for r, s, _ in ss if r in mov)
    return body, hw, moving


def x_lsm(model="X-LSM150B-E03", pos=0.0):
    """dict(body, hardware, carriage) for an X-LSM in ft_vendor's local frame, the carriage center at x = pos."""
    body, hw, car = _groups(model)
    dx = pos - FRAMES[model]["file_pos"]
    return dict(body=body, hardware=hw, carriage=car.translate(V(dx, 0, 0)))


@functools.lru_cache(maxsize=None)
def _vsr_body_slotted():
    """The X-VSR20A's body with the platform's travel slot (#363, v2.1). Rebuilt from the STEP, the body is one solid
    block from z 0 to 66, and the platform's skirt (its 12 solids, z 20 to 73 at lift 0) runs down inside it: 1,884 mm3
    of overlap at lift 0, so the platform drawn traveling down a build went into the body (the video's frame audit,
    46.9 mm). Cutting the platform at the bottom of its travel out of the body leaves the slot it travels in: the
    platform's sweep over the whole 20 mm (nine copies 2.5 mm apart, fused) takes out the same 1,883 mm3, since rising
    only lessens the overlap, and the cut body meets the platform at no lift (0 mm3 at 0, 1.3, 7.7, 15 and 20 mm).
    Cached as BREP beside the rebuilt solids."""
    body, _, plat = _groups("X-VSR20A-E01")
    fr = FRAMES["X-VSR20A-E01"]
    raw = (D.DERIVED / f"{fr['key']}.json").read_bytes()
    h = hashlib.sha256(raw + pathlib.Path(D.__file__).read_bytes() + b"slot-v1").hexdigest()[:16]
    cf = CACHE / f"{fr['key']}-slot-{h}.brep"
    if cf.exists():
        try:
            return cq.Shape.importBrep(str(cf))
        except Exception:  # noqa: BLE001
            pass
    cut = body.cut(plat)
    try:
        CACHE.mkdir(exist_ok=True)
        cut.exportBrep(str(cf))
    except Exception:  # noqa: BLE001  (the cache is only a speed-up)
        pass
    return cut


def x_vsr20a(lift=0.0):
    """dict(body, hardware, platform) for the X-VSR20A-E01 in ft_vendor's local frame, the platform up by lift. The
    body has the platform's travel slot cut in it (_vsr_body_slotted)."""
    _, hw, plat = _groups("X-VSR20A-E01")
    return dict(body=_vsr_body_slotted(), hardware=hw, platform=plat.translate(V(0, 0, lift)))


@functools.lru_cache(maxsize=None)
def ports(model):
    """Each connector, the knob and the terminal block in the local frame: dict(role -> dict(root=center where it
    leaves the body's outline, mouth=center of its outer end, axis=outward unit vector, r=half its middle size))."""
    out = {}
    bbb = _groups(model)[0].BoundingBox()
    lo, hi = (bbb.xmin, bbb.ymin, bbb.zmin), (bbb.xmax, bbb.ymax, bbb.zmax)
    for r, s, _ in solids(model):
        if r not in HARDWARE or r == "LED":
            continue
        b = s.BoundingBox()
        blo, bhi = (b.xmin, b.ymin, b.zmin), (b.xmax, b.ymax, b.zmax)
        best = max([(bhi[k] - hi[k], k, 1) for k in range(3)] + [(lo[k] - blo[k], k, -1) for k in range(3)])
        _, k, sg = best
        c = [(blo[i] + bhi[i]) / 2 for i in range(3)]
        root, mouth = list(c), list(c)
        root[k] = hi[k] if sg > 0 else lo[k]
        mouth[k] = bhi[k] if sg > 0 else blo[k]
        ax = [0.0, 0.0, 0.0]
        ax[k] = float(sg)
        size = sorted([bhi[i] - blo[i] for i in range(3) if i != k])
        out[r] = dict(root=tuple(round(v, 3) for v in root), mouth=tuple(round(v, 3) for v in mouth), axis=tuple(ax),
                      r=round(size[0] / 2, 3))
    return out


# --------------------------------------------------------------------------------------------------
# cables: a round cable along waypoints, with true bends (arcs of at least r_bend where the segments allow)
# --------------------------------------------------------------------------------------------------
def _v(p):
    return V(*p) if not isinstance(p, cq.Vector) else p


def bent_path(points, r_bend, seg_deg=15.0):
    """The waypoints with each interior corner replaced by a tangent arc of radius r_bend (one value, or one per
    corner), or less where the legs are too short: a leg shared by two corners is split between them in proportion to
    what each needs. Returns (points, [radius used at each corner])."""
    pts = [_v(p) for p in points]
    pts = [p for i, p in enumerate(pts) if i == 0 or (p - pts[i - 1]).Length > 1e-6]
    n = len(pts)
    rb = list(r_bend) if isinstance(r_bend, (list, tuple)) else [r_bend] * max(n - 2, 0)
    rb = [None] + rb + [None]                          # rb[i]: the radius wanted at corner i
    need = [0.0] * n                                   # tangent length each corner needs for its radius
    geo = [None] * n
    for i in range(1, n - 1):
        u, w = (pts[i - 1] - pts[i]), (pts[i + 1] - pts[i])
        u, w = u.normalized(), w.normalized()
        theta = math.acos(max(-1.0, min(1.0, u.dot(w))))
        if math.pi - theta < math.radians(1.0):
            continue
        need[i] = rb[i] / math.tan(theta / 2)
        geo[i] = (u, w, theta)
    out = [pts[0]]
    radii = []
    for i in range(1, n - 1):
        if geo[i] is None:
            out.append(pts[i])
            continue
        u, w, theta = geo[i]
        la, lc = (pts[i - 1] - pts[i]).Length, (pts[i + 1] - pts[i]).Length
        prev_room = la * need[i] / (need[i] + need[i - 1]) if need[i - 1] > 0 else la
        next_room = lc * need[i] / (need[i] + need[i + 1]) if need[i + 1] > 0 else lc
        t = min(need[i], prev_room, next_room)
        r = t * math.tan(theta / 2)
        radii.append(r)
        b = pts[i]
        p1, p2 = b + u * t, b + w * t
        bis = (u + w).normalized()
        cen = b + bis * (r / math.sin(theta / 2))
        turn = math.pi - theta
        m = max(2, int(math.degrees(turn) / seg_deg) + 1)
        e1, e2 = (p1 - cen), (p2 - cen)
        for k in range(m + 1):
            s_ = k / m
            out.append(cen + e1 * (math.sin((1 - s_) * turn) / math.sin(turn)) + e2 * (math.sin(s_ * turn) / math.sin(turn)))
    out.append(pts[-1])
    return out, radii


def _path_edges(points, r_bend):
    """Lines and true tangent arcs along the waypoints (bent_path's corners as arcs). Returns (edges, radii, length)."""
    pts, radii = bent_path(points, r_bend, seg_deg=1e9)       # each corner as p1, its mid point, p2
    edges, L = [], 0.0
    seq = []                                                   # ("L", a, b) or ("A", a, m, b)
    cur = pts[0]
    j = 1
    while j < len(pts):
        p = pts[j]
        # an arc is three consecutive points that are not collinear with the straight legs: detect by look-ahead
        if j + 1 < len(pts) and _is_arc(cur, p, pts[j + 1]):
            seq.append(("A", cur, p, pts[j + 1]))
            cur = pts[j + 1]
            j += 2
        else:
            seq.append(("L", cur, p))
            cur = p
            j += 1
    for it in seq:
        if it[0] == "L":
            if (it[2] - it[1]).Length > 1e-4:
                edges.append(cq.Edge.makeLine(it[1], it[2]))
                L += (it[2] - it[1]).Length
        else:
            e = cq.Edge.makeThreePointArc(it[1], it[2], it[3])
            edges.append(e)
            L += e.Length()
    return edges, radii, L


def _is_arc(a, m, b):
    """three points of one corner's arc (bent_path with one segment emits p1, pm, p2 with |p1 - pm| = |pm - p2|)"""
    u, w = m - a, b - m
    if u.Length < 1e-6 or w.Length < 1e-6:
        return False
    return abs(u.Length - w.Length) < 1e-6 * max(1.0, u.Length) and u.normalized().dot(w.normalized()) < 0.999999


def cable(points, d, r_bend):
    """A cable of diameter d along the waypoints with bends of r_bend (one value or one per corner; less where it can't
    fit), swept as one solid. Returns (shape, least bend radius used, path length)."""
    edges, radii, L = _path_edges(points, r_bend)
    path = cq.Wire.assembleEdges(edges)
    e0 = edges[0]
    start = e0.startPoint()
    tan = e0.tangentAt(0)
    prof = cq.Wire.makeCircle(d / 2, start, tan)
    try:
        sh = cq.Solid.sweep(prof, [], path, True, False, None, "right")
        if not sh.isValid():
            raise ValueError("invalid sweep")
    except Exception:  # noqa: BLE001  (fall back to cylinders and spheres)
        pts, _ = bent_path(points, r_bend)
        parts = []
        for a, b in zip(pts[:-1], pts[1:]):
            dv = b - a
            if dv.Length > 1e-6:
                parts.append(cq.Solid.makeCylinder(d / 2, dv.Length, a, dv.normalized()))
        for p_ in pts[1:-1]:
            parts.append(cq.Solid.makeSphere(d / 2, p_, V(0, 0, 1), -90, 90, 360))
        sh = _comp(parts)
    return sh, (min(radii) if radii else float("inf")), L


@functools.lru_cache(maxsize=None)
def _plug_solids():
    """The X-DC02's two plug overmolds from the derived data, each moved so its mating face is at z = 0 and the cable
    leaves along -z: dict(female=solid, male=solid), with their lengths."""
    out = {}
    for r, s, rec in solids("X-DC02"):
        if r != "plug":
            continue
        b = s.BoundingBox()
        if b.zmax > -1.0:                      # the female plug: mating face at z 0, cable out along -z
            out["female"] = (s, b.zlen)
        else:                                  # the male plug: mating face at z -677, cable out along +z: flip it
            m = s.rotate(V(0, 0, 0), V(1, 0, 0), 180)
            bb = m.BoundingBox()
            out["male"] = (m.translate(V(0, 0, -bb.zmax)), b.zlen)
    return out


def m8_plug(base, axis, female=True, seat=1.0):
    """A Zaber X-DC02 M8 plug (female plug on a male receptacle, male plug on a female one) mated on a receptacle whose
    root on the device face is at `base`, the receptacle pointing along `axis`: the plug's mating face `seat` mm out
    from the device face. Returns (shape, the cable's exit point, the exit direction)."""
    s, L = _plug_solids()["female" if female else "male"]
    a = _v(axis).normalized()
    z = V(0, 0, -1)                              # the plug's cable direction in its own frame
    # rotate the plug's -z onto a (the cable leaves the plug away from the device)
    ang = math.degrees(math.acos(max(-1.0, min(1.0, z.dot(a)))))
    ax_ = z.cross(a)
    if ax_.Length < 1e-9:
        ax_ = V(1, 0, 0)
    sh = s.rotate(V(0, 0, 0), ax_, ang) if ang > 1e-6 else s
    front = _v(base) + a * seat
    sh = sh.translate(front)
    return sh, front + a * L, a


# the 48 V supply's plug in the stage's "2-pin 5 mm pitch" terminal block (Zaber's drawing names no maker): drawn as
# Phoenix Contact's MSTB 2,5/ 2-ST-5,08 (1757019): length 18.3 along the wires, width 10.16, height 15 (product PDF
# 2018-11-22 via Rapid 52-3934, read 2026-12-10); the 5.0 mm MSTB 2,5/ 2-ST (1754449) is 18.2 x 10 x 15
MSTB_PLUG = (18.3, 10.16, 15.0)

# --------------------------------------------------------------------------------------------------
# field-wireable M8 male (Murrelektronik 7000-08611-0000000: M8 male 0 deg, A-coded, 4-pole, screw terminals,
# 0.14-0.5 mm2, cable Ø2.5-5, 60 V DC / 4 A, IP67; product PDF v2024-05-14 via Rapid 05-5228, read 2026-12-10): 45 long,
# 13.5 wide and deep, SW12.5. The datasheet gives these outline sizes only: the coupling nut's length (10) and Ø10.5 are
# the X-DC02 male's (Zaber STEP), the rest is the Ø13.5 body with its SW12.5 flats.
# --------------------------------------------------------------------------------------------------
M8_FIELD = dict(L=45.0, d=13.5, sw=12.5, nut_d=10.5, nut_L=10.0)


def m8_field_male(base, axis, seat=1.0):
    """The field-wireable male mated on a female receptacle whose root is at `base`, pointing along `axis`. Returns
    (shape, the cable's exit point, the exit direction)."""
    g = M8_FIELD
    nut = cq.Solid.makeCylinder(g["nut_d"] / 2, g["nut_L"], V(0, 0, 0), V(0, 0, 1))
    body = cq.Solid.makeCylinder(g["d"] / 2, g["L"] - g["nut_L"], V(0, 0, g["nut_L"]), V(0, 0, 1))
    body = body.intersect(cq.Solid.makeBox(g["sw"], g["d"] + 2, g["L"], V(-g["sw"] / 2, -g["d"] / 2 - 1, 0)))  # SW12.5
    sh = nut.fuse(body).clean()
    a = _v(axis).normalized()
    z = V(0, 0, 1)
    ang = math.degrees(math.acos(max(-1.0, min(1.0, z.dot(a)))))
    ax_ = z.cross(a)
    if ax_.Length < 1e-9:
        ax_ = V(1, 0, 0)
    if ang > 1e-6:
        sh = sh.rotate(V(0, 0, 0), ax_, ang)
    f0 = _v(base) + a * seat
    return sh.translate(f0), f0 + a * g["L"], a


# --------------------------------------------------------------------------------------------------
# right-angle M8 female cordset (Murrelektronik 7000-08101-631xxxx: M8 female 90 deg, A-coded, 4-pole, PUR 4 x 0.25,
# free cable end; drawing in its product PDF, read 2026-12-10): 20 mm from the coupling nut's face to the back of the
# head along the mating axis, 25 mm from the nut's top to the end of the strain relief, nut Ø10 (M8 x 1, SW9).
# 60 V DC / 4 A (IEC; UL 30 V); jacket Ø4.5; bend radius 5 x OD fixed, 10 x OD flexing.
# --------------------------------------------------------------------------------------------------
M8_ANGLED = dict(L=20.0, H=25.0, nut_d=10.0, nut_L=7.0, exit_a=14.5, tail_d=6.5, head_e=11.0, cable_d=4.5)


def m8_angled(base, axis, exit_dir, seat=1.0):
    """The right-angle female plug mated on a male receptacle whose root (device face) is at `base`, pointing along
    `axis`; the cable leaves along `exit_dir` (perpendicular to axis). Returns (shape, cable start, exit_dir)."""
    g = M8_ANGLED
    a = _v(axis).normalized()
    e = _v(exit_dir).normalized()
    w = a.cross(e)
    f0 = _v(base) + a * seat                     # nut face
    r = g["nut_d"] / 2

    def P_(ax, ee, ww):
        return f0 + a * ax + e * ee + w * ww

    nut = cq.Solid.makeCylinder(r, g["nut_L"], f0, a)
    # head (the overmold): a block from the nut's back to L along the axis, 2r wide, from the nut's top (-r) to head_e
    # toward the exit; the strain relief (tail) carries on to H - r
    ha0, ha1 = g["nut_L"], g["L"]
    pts = [P_(ha0, -r, -r), P_(ha1, -r, -r), P_(ha1, g["head_e"], -r), P_(ha0, g["head_e"], -r)]
    head = (cq.Workplane(cq.Plane(origin=pts[0], xDir=a, normal=w)).rect(ha1 - ha0, g["head_e"] + r, centered=False)
            .extrude(2 * r).val())
    tail = cq.Solid.makeCylinder(g["tail_d"] / 2, g["H"] - r - g["head_e"], P_(g["exit_a"], g["head_e"], 0), e)
    shape = nut.fuse(head).fuse(tail).clean()
    start = P_(g["exit_a"], g["H"] - r, 0)
    return shape, start, e
