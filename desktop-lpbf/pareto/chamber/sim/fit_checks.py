"""Fit checks for the chamber options (issue #387) on FT-1's own CAD model, with ft_checks.py's methods.

FT-1's model (desktop-lpbf/fast-track/cad/ft_model.py, build('FT-1'), the T3 bed) already draws the Saginaw box from
Saginaw's STEP. This script swaps parts of it for the alternatives and runs the same three checks ft_checks.py runs:
OCC boolean interference (a clash is a common volume over ft_checks.VOL_TOL), the beam cone (ft_model.beam_cone) and
the lid's swing as an FCL sweep (ft_checks.fcl_sweep, as ft_checks.door_swing does it).

  portal16  CH-16 as costed: 3/8 in. walls and the 43 angles of frame_fea.angle_layout() as L-sections, against FT-1's
            parts, the beam cone, the lid's swing and each other.
  flange    the head flanges of frame_fea's mk09 runs (the head hung by its entrance face from a flange on the head
            plate: FT-1's two bolted gussets, four welded, six welded) against FT-1's parts with its gantry and MK-09
            removed, the portal's plates and angles, and the beam cone.
  portal    CH-16: the bolted plate portal of frame_fea.py (FT1_PORTAL, with its front frame) in place of FT-1's gantry (parts.csv E4) and
            head mount (MK-09): the portal's plates against every other part, the beam cone against the plates, and
            the lid's swing with the plates in the way.
  wiegmann  CH-04 and CH-05: a maker's STEP of a Hubbell-Wiegmann box (AutomationDirect's public download; the file
            stays in /tmp and is never committed) put where the Saginaw is (inner floor at the same height, hinge at
            the back, door bored Ø94 at the window), against every FT-1 part inside the box and on the door; the beam
            cone against the door; and the door opening's clear span against the 306 x 245 deck.

Run (the STEP paths are arguments; -I because the STEP files are downloads):
  /tmp/venv/bin/python -I desktop-lpbf/pareto/chamber/sim/fit_checks.py portal
  /tmp/venv/bin/python -I desktop-lpbf/pareto/chamber/sim/fit_checks.py wiegmann <SSN4161208.STEP> <SSN4201608.STEP>
  /tmp/venv/bin/python -I desktop-lpbf/pareto/chamber/sim/fit_checks.py portal wiegmann <STEP> ...   (FT-1 built once)
Writes out/fit_checks.json and out/fit_checks.md (merged across runs).
"""
from __future__ import annotations

import json
import math
import pathlib
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
CAD = REPO / "desktop-lpbf/fast-track/cad"
sys.path.insert(0, str(CAD))
sys.path.insert(0, str(HERE))
import numpy as np  # noqa: E402
import cadquery as cq  # noqa: E402
import ft_model as M  # noqa: E402
import ft_checks as C  # noqa: E402

OUT = HERE.parent / "out"
JSON = OUT / "fit_checks.json"
STATE = "FT-1"
AXIS_Y = -30.0                      # FT-1's lens axis (P['axis_off'])
HEAD_BOTTOM = 346.7                 # the hurrySCAN's bottom face in ft_model (frame_fea uses ft_struct's 348.1)
REPLACED_BY_PORTAL = ("E4", "MK-09")
# flexible parts: they bend out of the way or pass through a hole or slot, so a clash with one is a routing note, not
# a fit failure (and they don't stop the lid's swing)
FLEX = ("cable", "Cable", "cordset", " cord", "harness", "hose", "Hose", "Thermocouple socket", "Process fiber", "PTFE tube", "thermocouple, 1/16")
# rigid lines leaving the box that must cross a portal wall: each needs a hole or an edge slot in that wall
THROUGH = ("Exhaust line",)
# FT-1's parts that pass through the box's walls or floor: in the maker's box they need the same holes, not a change
WALL_PARTS = ("Dump water-line glands", "IP68 cable glands", "bulkhead union", "Piston rod", "Box-air thermocouple", "Box-air probe",
              "Well-block heater and TC leads", "Recoater M8 data", "Plate heaters: leads", "Plate thermocouple's lead", "Vibration motor cable")
# the Saginaw's own collar studs and their nuts, drawn as FT-1 parts
SAGINAW_STUDS = ("Panel studs", "Stud nuts")


def classify_box(cl):
    """Split a maker's box's clashes with FT-1 into the parts that pass through its walls (same holes), the Saginaw's
    own studs (not in the new box), the window stack on the door, and the rest (real fit changes)."""
    wall = [c for c in cl if c["b"].startswith(WALL_PARTS) or any(w in c["b"] for w in ("bulkhead union",))]
    studs = [c for c in cl if c["b"].startswith(SAGINAW_STUDS)]
    stack = [c for c in cl if " door " in c["a"] and "(MK-02)" in c["b"]]
    rest = [c for c in cl if c not in wall and c not in studs and c not in stack]
    return dict(through_wall_parts=wall, saginaw_studs=studs, window_stack=stack, clashes=rest)
# FT-1's bench items behind the box that the portal's back wall displaces; they move beside the portal
MOVED = ("Trace O2 analyzer", "Trace-cell isolation valve", "Trace-cell valve stand", "OX-6 stand", "Exhaust percent O2 transmitter",
         "Trace sample", "Room O2 monitor")
SAGINAW = ("Saginaw", "Box door (the lid)", "Box mounting screws", "Poured-in-place", "Quarter-turn latch", "Concealed hinges",
           "Box door ground stud", "Box door label", "Lid interlock")


class P_:
    def __init__(self, name, shape):
        self.name, self.shape = name, shape


def box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0))


def portal_parts(tw=12.7):
    """The portal's five plates in FT-1's frame; tw: the walls' thickness (the head plate stays 12.7 mm)."""
    import frame_fea as F
    g = F.FT1_PORTAL
    t = tw
    xn, xw, yb, yf, zb = g["xn"], g["xw"], g["yb"] + AXIS_Y, g["yf"] + AXIS_Y, g["zb"]
    zt0 = HEAD_BOTTOM - 12.7
    out = []
    for sx in (-1, 1):
        x0 = xw if sx > 0 else -xn - t
        w = box(x0, x0 + t, yf, yb, zb, zt0).cut(box(x0 - 1, x0 + t + 1, -100.0 + AXIS_Y, 100.0 + AXIS_Y, -40.0, 180.0))
        out.append(P_(f"Portal side wall {'+' if sx > 0 else '-'}x (12.7 mm 6061)", w))
    out.append(P_("Portal back wall (12.7 mm 6061)", box(-xn, xw, yb - t, yb, zb, zt0)))
    o = F.FT1_FRONT_OPENING                         # frame_fea's front frame: x and z are FT-1's
    out.append(P_("Portal front frame (12.7 mm 6061)", box(-xn, xw, yf, yf + t, zb, zt0).cut(box(o[0], o[1], yf - 1, yf + t + 1, o[2], o[3]))))
    n = g["notch"]
    hp = (box(-xn - t, xw + t, yf, yb, zt0, HEAD_BOTTOM)
          .cut(cq.Solid.makeCylinder(62.5, 12.7 + 2, cq.Vector(0, AXIS_Y, zt0 - 1)))
          .cut(box(n[0], n[1], n[2] + AXIS_Y, n[3] + AXIS_Y, zt0 - 1, HEAD_BOTTOM + 1)))
    out.append(P_("Portal head plate (12.7 mm 6061)", hp))
    return out


def angle_parts(tw):
    """The portal's angles (frame_fea.angle_layout, the layout the FEA and the plates' holes use) as 2 x 2 x 1/4 in.
    L-sections ANG_L long, in FT-1's frame: inside at the four vertical corners and under the head plate, outside at the
    feet."""
    import frame_fea as F
    g = F.FT1_PORTAL
    t = tw
    xn, xw, yb, yf, zb = g["xn"], g["xw"], g["yb"] + AXIS_Y, g["yf"] + AXIS_Y, g["zb"]
    zt0 = HEAD_BOTTOM - 12.7
    n = g["notch"]
    lay = F.angle_layout(xn, xw, yb, yf, zb, zt0, t, (n[0], n[1], n[2] + AXIS_Y, n[3] + AXIS_Y), slot=(-100.0 + AXIS_Y, 100.0 + AXIS_Y, -40.0, 180.0))
    A, T, L2 = F.ANG_LEG, F.ANG_T, F.ANG_L / 2.0
    yib, yif = yb - t, yf + t

    def lbox(x0, x1, y0, y1, z0, z1):
        return box(min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), min(z0, z1), max(z0, z1))

    out = []
    for a in lay["corner"]:
        x0, sx = (-xn, 1.0) if a["side"] == "-x" else (xw, -1.0)
        y0, sy = (yib, -1.0) if a["end"] == "back" else (yif, 1.0)
        z0, z1 = a["zc"] - L2, a["zc"] + L2
        sh = lbox(x0, x0 + sx * T, y0, y0 + sy * A, z0, z1).fuse(lbox(x0, x0 + sx * A, y0, y0 + sy * T, z0, z1))
        out.append(P_(f"Portal edge angle {a['side']}/{a['end']} z{a['zc']:.0f}", sh))
    for a in lay["head"]:
        c, w = a["c"], a["wall"]
        if w in ("-x", "+x"):
            x0, sx = (-xn, 1.0) if w == "-x" else (xw, -1.0)
            sh = lbox(x0, x0 + sx * T, c - L2, c + L2, zt0 - A, zt0).fuse(lbox(x0, x0 + sx * A, c - L2, c + L2, zt0 - T, zt0))
        else:
            y0, sy = (yib, -1.0) if w == "back" else (yif, 1.0)
            sh = lbox(c - L2, c + L2, y0, y0 + sy * T, zt0 - A, zt0).fuse(lbox(c - L2, c + L2, y0, y0 + sy * A, zt0 - T, zt0))
        out.append(P_(f"Portal head angle {w} {c:.0f}", sh))
    for a in lay["foot"]:
        c, w, F2 = a["c"], a["wall"], a.get("l", F.ANG_L) / 2.0
        if w in ("-x", "+x"):
            x0, sx = (-xn - t, -1.0) if w == "-x" else (xw + t, 1.0)
            sh = lbox(x0, x0 + sx * T, c - F2, c + F2, zb, zb + A).fuse(lbox(x0, x0 + sx * A, c - F2, c + F2, zb, zb + T))
        else:
            y0, sy = (yb, 1.0) if w == "back" else (yf, -1.0)
            sh = lbox(c - F2, c + F2, y0, y0 + sy * T, zb, zb + A).fuse(lbox(c - F2, c + F2, y0, y0 + sy * A, zb, zb + T))
        out.append(P_(f"Portal foot angle {w} {c:.0f}", sh))
    return out, lay


_BB = {}
_BUILT = []


def bbox(shape):
    """A shape's bounding box, computed once. Not the optimal box cadquery's BoundingBox() computes by default, which is
    slow on large STEP shells; a slightly loose box only lets more pairs through to the exact boolean."""
    k = id(shape)
    if k not in _BB:
        _BB[k] = (shape, cq.occ_impl.geom.BoundBox._fromTopoDS(shape.wrapped, optimal=False))
    return _BB[k][1]


def built():
    """FT-1's model, built once a run (about 3 minutes)."""
    if not _BUILT:
        _BUILT.append(M.build(STATE))
    return _BUILT[0]


def clashes_of(new, old, skip=(), cavity=None):
    """cavity: {new part name: (x0, x1, y0, y1, z0, z1)}, a region inside that (hollow) part well clear of its walls; an
    old part whose box lies wholly inside it can't touch it, so the exact boolean is skipped for that pair."""
    rows = []
    for a in new:
        ab = bbox(a.shape)
        cv = (cavity or {}).get(a.name)
        for b in old:
            if b.name.startswith(skip):
                continue
            bb = bbox(b.shape)
            if not C.bb_overlap(ab, bb):
                continue
            if cv and cv[0] < bb.xmin and bb.xmax < cv[1] and cv[2] < bb.ymin and bb.ymax < cv[3] and cv[4] < bb.zmin and bb.zmax < cv[5]:
                continue
            v = C.common_volume(a.shape, b.shape)
            if v > C.VOL_TOL or v != v:
                rows.append(dict(a=a.name, b=b.name, volume_mm3=round(v, 1) if v == v else "OCC failed"))
    return rows


def beam_hits(parts):
    cone = M.beam_cone(STATE, 0.0, None, None)
    rows = []
    for p in parts:
        v = C.common_volume(cone, p.shape)
        try:
            d = cone.distance(p.shape)
        except Exception:  # noqa: BLE001
            d = float("nan")
        rows.append(dict(part=p.name, hit_mm3=round(v, 1), clearance_mm=round(d, 1)))
    return rows


def lid_swing(parts, extra_statics, max_deg=60, step=1.0):
    """ft_checks.door_swing with extra statics: the door group rotated about the hinge axis, the tube's centre section
    off, the camera on the door; the first angle at which anything on the door touches a fixed part."""
    y_h, z_h = M.door_hinge(STATE)
    door = [p for p in parts if p.name.startswith(M.DOOR_GROUP)]
    skip_names = ("Beam tube centre section", "Surface thermocouples", "Concealed hinges", "Poured-in-place", "Saginaw",
                  "Lid interlock", "Bench top", "Layer camera")
    statics = [p for p in parts if p not in door and not p.name.startswith(skip_names) and not any(f in p.name for f in FLEX)] + list(extra_statics)
    pivot = np.array([0.0, y_h, z_h])
    poses = []
    for k in range(0, int(max_deg / step) + 1):
        R = C._rot_x(-math.radians(k * step))
        poses.append((k * step, R, pivot - R @ pivot))
    _, hits = C.fcl_sweep(statics, door, poses, "door")
    first = None
    if hits:
        a0 = min(h["pose"] for h in hits)
        first = dict(angle_deg=float(a0), contacts=[f"{h['mover']} / {h['part']}" for h in hits if h["pose"] == a0][:6])
    return dict(first_contact=first, last_free_deg=(first["angle_deg"] - step) if first else max_deg)


def run_portal(R):
    t0 = time.time()
    parts = built()
    kept = [p for p in parts if getattr(p, "pid", "") not in REPLACED_BY_PORTAL]
    removed = sorted({p.name for p in parts if getattr(p, "pid", "") in REPLACED_BY_PORTAL})
    pp = portal_parts()
    cl = clashes_of(pp, kept)
    # the head stands on the head plate: a contact, not a clash, if any common volume shows up
    contacts = [c for c in cl if c["b"].startswith(("SCANLAB hurrySCAN", "LINOS"))]
    cl = [c for c in cl if c not in contacts]
    flex = [c for c in cl if any(f in c["b"] for f in FLEX)]
    moved = [c for c in cl if c["b"].startswith(MOVED) and c not in flex]
    through = [c for c in cl if c["b"].startswith(THROUGH) and c not in flex]
    cl = [c for c in cl if c not in flex and c not in moved and c not in through]
    swing_portal = lid_swing(kept, pp)
    swing_ft1 = lid_swing(parts, [])
    R["portal"] = dict(state=STATE, removed=removed, plates=[p.name for p in pp], clashes=cl, head_contacts=contacts,
                       flexible_routing=flex, bench_items_to_move=moved, rigid_lines_through_walls=through,
                       geometry={k: v for k, v in __import__("frame_fea").FT1_PORTAL.items()},
                       beam=beam_hits(pp), lid_swing_with_portal=swing_portal, lid_swing_ft1_gantry=swing_ft1,
                       seconds=round(time.time() - t0), utc=time.strftime("%Y-%m-%d %H:%M", time.gmtime()))


def run_portal16(R, tw=9.53):
    """CH-16 as costed: the portal with 3/8 in. walls and its 43 angles, against FT-1's parts, the beam cone and the
    lid's swing; and the portal's own parts against each other (the angles must touch the plates, not cut into them)."""
    t0 = time.time()
    parts = built()
    kept = [p for p in parts if getattr(p, "pid", "") not in REPLACED_BY_PORTAL]
    pp = portal_parts(tw)
    ang, lay = angle_parts(tw)
    own = clashes_of(ang, pp) + [c for c in clashes_of(ang, ang) if c["a"] < c["b"]]
    cl = clashes_of(ang, kept)
    contacts = [c for c in cl if c["b"].startswith(("SCANLAB hurrySCAN", "LINOS"))]
    cl = [c for c in cl if c not in contacts]
    flex = [c for c in cl if any(f in c["b"] for f in FLEX)]
    moved = [c for c in cl if c["b"].startswith(MOVED) and c not in flex]
    through = [c for c in cl if c["b"].startswith(THROUGH) and c not in flex]
    cl = [c for c in cl if c not in flex and c not in moved and c not in through]
    swing = lid_swing(kept, pp + ang)
    R["portal16"] = dict(state=STATE, walls_mm=tw, n_angles={k: len(v) for k, v in lay.items()}, layout=lay,
                         angle_clashes=cl, angle_own_overlaps=own, angle_head_contacts=contacts, angle_flexible_routing=flex,
                         angle_bench_items=moved, angle_rigid_lines=through, beam=beam_hits(ang), lid_swing_with_angles=swing,
                         seconds=round(time.time() - t0), utc=time.strftime("%Y-%m-%d %H:%M", time.gmtime()))


HEAD_ENTRANCE_X = -57.15             # the hurrySCAN's entrance face in ft_model (lens axis - P['head_obj_x'])


def flange_parts(mk):
    """A head flange of frame_fea's mk09 runs (the flange plate and its gussets) in FT-1's frame, moved to the head's real
    entrance face: frame_fea centers the head on the lens axis (its entrance face at x -103.45), while ft_model's head
    sits 46.3 mm toward +x (P['head_obj_x'] 57.15 from the lens axis)."""
    import frame_fea as F
    g = F.geo_plate_portal(slots=True, brackets=True, front=F.FT1_FRONT_OPENING, nbrk=5, tw=9.53, edges=3, layout=True,
                           foot_l=80.0, mk09=mk, **F.FT1_PORTAL)
    xh = g["head_face"]["x"]                          # the flange's head face in frame_fea (moved already for _mk09w2r)
    dv = cq.Vector(HEAD_ENTRANCE_X - xh, AXIS_Y, HEAD_BOTTOM - F.Z_HB)
    return [P_(m["name"], m["bodies"][0][1].translate(dv)) for m in g["G"] if m["name"].startswith("head flange")]


def run_flange(R, tw=9.53):
    """The head flanges (mk09: FT-1's way, 2 bolted gussets; mk09w: 4 welded; mk09w2: 6 welded, 2 of them beside the
    head) against FT-1's parts (its gantry and MK-09 removed, as for the portal), the portal's plates and angles (they
    should only touch), and the beam cone."""
    import frame_fea as F
    t0 = time.time()
    kept = [p for p in built() if getattr(p, "pid", "") not in REPLACED_BY_PORTAL]
    own = portal_parts(tw) + angle_parts(tw)[0]
    V = {}
    for key, mk in (("mk09", True), ("mk09w", F.MK09W), ("mk09w2", F.MK09W2), ("mk09w2r", F.MK09W2R)):
        fl = flange_parts(mk)
        cl = clashes_of(fl, kept)
        head = [c for c in cl if c["b"].startswith(("SCANLAB hurrySCAN", "LINOS"))]
        flex = [c for c in cl if any(f in c["b"] for f in FLEX) and c not in head]
        V[key] = dict(parts=[p.name for p in fl], clashes=[c for c in cl if c not in head and c not in flex], head=head,
                      flexible_routing=flex, own_overlaps=clashes_of(fl, own), beam=beam_hits(fl))
        print(key, len(V[key]["clashes"]), len(head), len(flex), len(V[key]["own_overlaps"]), flush=True)
    R["flange"] = dict(state=STATE, variants=V, seconds=round(time.time() - t0), utc=time.strftime("%Y-%m-%d %H:%M", time.gmtime()))


def wiegmann_parts(step_path, label):
    shp = cq.importers.importStep(step_path)
    sol = shp.solids().vals()
    T = cq.Matrix()
    T.rotateZ(-math.pi / 2)                      # the maker's -x (hinge side) to FT-1's +y (back)
    out = []
    door_ids = []
    for i, s in enumerate(sol):
        bb = s.BoundingBox()
        out.append((i, s, bb))
    # body: the largest solid; door: the largest solid whose bottom is near the body's top
    body_i = max(out, key=lambda r: r[1].Volume())[0]
    body_bb = out[body_i][2]
    for i, s, bb in out:
        if i != body_i and bb.zmin > body_bb.zmax - 25 and (bb.xlen > 0.6 * body_bb.xlen and bb.ylen > 0.6 * body_bb.ylen):
            door_ids.append(i)
    dz = -64.6 - body_bb.zmin                    # the body's underside where the Saginaw's is (FT-1 box z -64.6)
    cx, cy = -28.0, 45.0                         # the Saginaw footprint's centre in FT-1's frame
    parts = []
    for i, s, bb in out:
        s2 = s.transformShape(T).translate(cq.Vector(cx, cy, dz))
        if i in door_ids:
            s2 = s2.cut(cq.Solid.makeCylinder(47.0, 80.0, cq.Vector(0.0, -6.5, 100.0)))   # FT-1's Ø94 window bore
        kind = "body" if i == body_i else ("door" if i in door_ids else f"solid {i}")
        parts.append(P_(f"{label} {kind} ({s.Volume() / 1000:.1f} cm3)", s2))
    body = parts[body_i].shape
    # clear span of the door opening: a 1 x 1 mm probe bar along FT-1 y (and x) through the box centre, just under the
    # lip, intersected with the body; the gap between the pieces either side of the centre is the clear span
    zt = bbox(body).zmax
    spans = {}
    for z in (zt - 3.0, zt - 8.0, zt - 15.0):
        for ax in ("y", "x"):
            probe = (box(cx - 0.5, cx + 0.5, cy - 300.0, cy + 300.0, z - 0.5, z + 0.5) if ax == "y"
                     else box(cx - 300.0, cx + 300.0, cy - 0.5, cy + 0.5, z - 0.5, z + 0.5))
            try:
                pieces = body.intersect(probe).Solids()
            except Exception:  # noqa: BLE001
                spans[f"{ax}@z{z:.0f}"] = "OCC failed"
                continue
            c0 = cy if ax == "y" else cx
            lo, hi = c0 - 300.0, c0 + 300.0
            for q in pieces:
                b = q.BoundingBox()
                a0, a1 = (b.ymin, b.ymax) if ax == "y" else (b.xmin, b.xmax)
                if a1 <= c0:
                    lo = max(lo, a1)
                elif a0 >= c0:
                    hi = min(hi, a0)
                else:
                    lo = hi = c0          # the body crosses the centre line: no opening here
            spans[f"{ax}@z{z:.0f}"] = round(hi - lo, 1)
    return parts, door_ids, spans, dz


def run_wiegmann(R, paths):
    t0 = time.time()
    parts = built()
    inside = [p for p in parts if not p.name.startswith(SAGINAW)]
    gantry = {p.name for p in parts if getattr(p, "pid", "") in REPLACED_BY_PORTAL}
    for path in paths:
        pn = pathlib.Path(path).stem
        wp, door_ids, spans, dz = wiegmann_parts(path, f"Wiegmann {pn}")
        body = [p for p in wp if " body " in p.name][0]
        b0 = bbox(body.shape)
        # the body's cavity well clear of its 1.9 mm walls, the door lip at the top and the subpanel studs on the floor
        cav = {body.name: (b0.xmin + 25.0, b0.xmax - 25.0, b0.ymin + 25.0, b0.ymax - 25.0, b0.zmin + 25.0, b0.zmax - 30.0)}
        cl = clashes_of(wp, inside, cavity=cav)
        cl_gantry = [c for c in cl if c["b"] in gantry]           # FT-1's 80/20 gantry and head mount: matter for CH-04, not CH-16
        cl = [c for c in cl if c["b"] not in gantry]
        door = [p for p in wp if " door " in p.name]
        door_top = round(max(bbox(p.shape).zmax for p in door), 1) if door else None
        R[f"wiegmann_{pn}"] = dict(step=pathlib.Path(path).name, solids=len(wp), door_solids=door_ids, z_shift_mm=round(dz, 1),
                                   opening_clear_span_mm=spans, deck_mm=[306.0, 245.0], **classify_box(cl), clashes_with_gantry=cl_gantry,
                                   beam=beam_hits(door), door_top_z=door_top,
                                   seconds=round(time.time() - t0), utc=time.strftime("%Y-%m-%d %H:%M", time.gmtime()),
                                   note="FT-1's internals as drawn (T3 bed), the maker's box in the Saginaw's place; parts on the Saginaw "
                                        "(its latches, hinges, gasket, studs, interlock key) left out, so a clash is with FT-1's own parts")


def write_md(R):
    L = ["# Fit checks on FT-1's CAD model (interference, beam cone, lid swing)", "",
         "Written by [`../sim/fit_checks.py`](../sim/fit_checks.py) with ft_checks.py's methods (OCC common volume over "
         f"{C.VOL_TOL} mm³ is a clash; the beam cone of ft_model.beam_cone; the lid's swing as an FCL sweep). Status: simulated (CAD).", ""]
    p = R.get("portal")
    if p:
        L += ["## CH-16: bolted plate portal in place of FT-1's gantry and head mount", "",
              f"Removed from FT-1: {len(p['removed'])} parts (parts.csv E4 and MK-09). Added: {', '.join(p['plates'])}.", "",
              f"- **Clashes with rigid FT-1 parts:** {len(p['clashes'])}" + (": " + "; ".join(f"{c['a']} / {c['b']} ({c['volume_mm3']} mm³)" for c in p["clashes"][:12]) if p["clashes"] else "."),
              f"- **Bench items behind the box that move beside the portal:** {len(p.get('bench_items_to_move', []))}" + (": " + "; ".join(sorted({c['b'][:60] for c in p['bench_items_to_move']})) if p.get('bench_items_to_move') else "."),
              f"- **Cables and hoses through the walls (holes or slots):** {len(p.get('flexible_routing', []))}" + (": " + "; ".join(sorted({c['b'][:50] for c in p['flexible_routing']})) if p.get('flexible_routing') else "."),
              f"- **Rigid lines that cross a wall (a hole or an edge slot each, cut where the line crosses):** {len(p.get('rigid_lines_through_walls', []))}"
              + (": " + "; ".join(f"{c['b'][:70]} through the {c['a'].replace('Portal ', '').split(' (')[0]}" for c in p['rigid_lines_through_walls']) if p.get('rigid_lines_through_walls') else "."),
              f"- **Beam cone:** " + "; ".join(f"{b['part']}: {b['hit_mm3']} mm³ inside, {b['clearance_mm']} mm clear" for b in p["beam"]),
              f"- **Lid swing** (cables and hoses taken as flexible): free to {p['lid_swing_with_portal']['last_free_deg']:.0f}° with the portal "
              f"(FT-1 with its gantry: {p['lid_swing_ft1_gantry']['last_free_deg']:.0f}°)"
              + (f"; first contact {p['lid_swing_with_portal']['first_contact']['contacts'][:3]}" if p['lid_swing_with_portal']['first_contact'] else ""), ""]
    q = R.get("portal16")
    if q:
        bmin = min(q["beam"], key=lambda b: b["clearance_mm"]) if q["beam"] else None
        flens = ", ".join(sorted({f"{a.get('l', 100.0):.0f}" for a in q["layout"]["foot"]}))
        L += ["## CH-16 as costed: 3/8 in. walls and the portal's angles", "",
              f"The {sum(q['n_angles'].values())} angles of `frame_fea.angle_layout()` (the layout the FEA and the plates' holes use) as 2 x 2 x 1/4 in. "
              f"L-sections: {q['n_angles']['corner']} at the vertical corners and {q['n_angles']['head']} under the head plate (2 on the -x wall, "
              f"behind the notch for the input-mirror block), 100 mm long; {q['n_angles']['foot']} at the feet, "
              f"{flens} mm long. "
              f"Walls {q['walls_mm']} mm; the plates' checks are above.", "",
              f"- **Angles against rigid FT-1 parts:** {len(q['angle_clashes'])}" + (": " + "; ".join(f"{c['a']} / {c['b']} ({c['volume_mm3']} mm³)" for c in q["angle_clashes"][:12]) if q["angle_clashes"] else "."),
              f"- **Angles against bench items that move anyway, cables and hoses, rigid lines:** {len(q['angle_bench_items'])}, {len(q['angle_flexible_routing'])}, {len(q['angle_rigid_lines'])}"
              + (" (" + "; ".join(sorted({c['a'] + ' / ' + c['b'][:40] for c in q['angle_flexible_routing'] + q['angle_rigid_lines']}))[:600] + ")" if q['angle_flexible_routing'] or q['angle_rigid_lines'] else "") + ".",
              f"- **Angles cutting into the plates or each other** (they should only touch): {len(q['angle_own_overlaps'])}"
              + (": " + "; ".join(f"{c['a']} / {c['b']} ({c['volume_mm3']} mm³)" for c in q["angle_own_overlaps"][:10]) if q["angle_own_overlaps"] else "."),
              f"- **Beam cone against the angles:** " + (f"none inside; the nearest is {bmin['part']}, {bmin['clearance_mm']} mm clear" if bmin and all(b['hit_mm3'] == 0 for b in q['beam'])
                                                       else "; ".join(f"{b['part']}: {b['hit_mm3']} mm³" for b in q['beam'] if b['hit_mm3'])),
              f"- **Lid swing with the plates and the angles:** free to {q['lid_swing_with_angles']['last_free_deg']:.0f}°"
              + (f"; first contact {q['lid_swing_with_angles']['first_contact']['contacts'][:3]}" if q['lid_swing_with_angles']['first_contact'] else ""), ""]
    fq = R.get("flange")
    if fq:
        names = {"mk09": "FT-1's way: 2 gussets 80 mm deep, bolted", "mk09w": "4 gussets 120 mm deep outside, welded",
                 "mk09w2": "the same and 2 gussets 100 mm deep beside the head, welded",
                 "mk09w2r": "the six-gusset flange with the window for the head's plugs (the design)"}
        L += ["## The head flange: the scan head hung by its entrance face on the portal's head plate", "",
              "The hurrySCAN mounts by its entrance face (M6 screws and 6 h6 pins, FT-1's MK-09a), so on the portal it hangs from "
              "a 12 mm 6061 flange (278 x 120, FT-1's turret opening through its bottom edge) standing on the head plate, as "
              "frame_fea's `_mk09` runs model it. Here the flange stands on the head's real entrance face (x -57.15 in FT-1's "
              "model; frame_fea centers the head on the lens axis, 46.3 mm further toward -x). Checked against FT-1's parts with "
              "its gantry and MK-09 removed, the portal's plates and angles, and the beam cone.", "",
              "| Flange | Clashes with rigid FT-1 parts | With the head or its lens | Cables and hoses | Cutting the portal's plates or angles | Beam cone |",
              "|---|---|---|---|---|---|"]
        for k, v in fq["variants"].items():
            bm = min(v["beam"], key=lambda b: b["clearance_mm"]) if v["beam"] else None
            L.append(f"| {names.get(k, k)} (`{k}`) | {len(v['clashes'])}"
                     + (": " + "; ".join(f"{c['a']} / {c['b'][:50]} ({c['volume_mm3']} mm³)" for c in v["clashes"][:6]) if v["clashes"] else "")
                     + f" | {len(v['head'])}" + (": " + "; ".join(f"{c['a']} / {c['b'][:40]} ({c['volume_mm3']} mm³)" for c in v["head"][:4]) if v["head"] else "")
                     + f" | {len(v['flexible_routing'])}" + (" (" + "; ".join(sorted({c['a'] + ' / ' + c['b'][:30] for c in v['flexible_routing']}))[:300] + ")" if v["flexible_routing"] else "")
                     + f" | {len(v['own_overlaps'])}" + (": " + "; ".join(f"{c['a']} / {c['b']} ({c['volume_mm3']} mm³)" for c in v["own_overlaps"][:4]) if v["own_overlaps"] else "")
                     + " | " + (f"clear; nearest {bm['part']}, {bm['clearance_mm']} mm" if bm and all(b['hit_mm3'] == 0 for b in v['beam'])
                                else "; ".join(f"{b['part']}: {b['hit_mm3']} mm³" for b in v['beam'] if b['hit_mm3'])) + " |")
        L.append("")
    for k, w in R.items():
        if not k.startswith("wiegmann_"):
            continue
        L += [f"## {w['step'].replace('.STEP', '')}: the maker's STEP in the Saginaw's place", "",
              f"- **Door opening, clear span through the centre:** {w['opening_clear_span_mm']} mm (FT-1 y is the box's 12 or 16 in. side; the deck is 306 x 245).",
              f"- **Clashes with FT-1's internals (fit changes):** {len(w['clashes'])}" + (": " + "; ".join(f"{c['a']} / {c['b']} ({c['volume_mm3']} mm³)" for c in w["clashes"][:14]) if w["clashes"] else "."),
              f"- **FT-1's parts through the walls and floor** (the same holes, drilled in this box): {len(w.get('through_wall_parts', []))}"
              + (": " + "; ".join(sorted({c['b'][:45] for c in w['through_wall_parts']})) if w.get("through_wall_parts") else "."),
              f"- **The window stack on the door** (MK-02, clamped through the door's skin): "
              + ("; ".join(f"{c['b'][:40]} ({c['volume_mm3']} mm³)" for c in w['window_stack']) + ". The overlap is the door skin sitting lower than the Saginaw's, so the stack sits that much lower; see the z of the door below" if w.get("window_stack") else "none."),
              f"- **The Saginaw's own studs** (drawn as FT-1 parts; not in this box): {len(w.get('saginaw_studs', []))}.",
              f"- **Door outer face:** z {w.get('door_top_z', '?')} mm here, against 165.7 for the Saginaw's door in FT-1's model.",
              f"- **Clashes with FT-1's 80/20 gantry and head mount** (CH-04 keeps them; CH-16 replaces them): {len(w.get('clashes_with_gantry', []))}"
              + (": " + "; ".join(f"{c['a']} / {c['b']} ({c['volume_mm3']} mm³)" for c in w["clashes_with_gantry"][:8]) if w.get("clashes_with_gantry") else "."),
              f"- **Beam cone against the door (bored Ø94):** " + "; ".join(f"{b['hit_mm3']} mm³ inside, {b['clearance_mm']} mm clear" for b in w["beam"]), ""]
    (OUT / "fit_checks.md").write_text("\n".join(L) + "\n")


def main():
    """fit_checks.py portal | wiegmann <STEP> ... | portal wiegmann <STEP> ... (FT-1 is built once)."""
    R = json.loads(JSON.read_text()) if JSON.exists() else {}
    OUT.mkdir(parents=True, exist_ok=True)
    args = sys.argv[1:]
    if "portal" in args:
        run_portal(R)
        JSON.write_text(json.dumps(R, indent=1, default=str))
        write_md(R)
        print("portal done", flush=True)
    if "portal16" in args:
        run_portal16(R)
        JSON.write_text(json.dumps(R, indent=1, default=str))
        write_md(R)
        print("portal16 done", flush=True)
    if "flange" in args:
        run_flange(R)
        JSON.write_text(json.dumps(R, indent=1, default=str))
        write_md(R)
        print("flange done", flush=True)
    if "wiegmann" in args:
        for path in args[args.index("wiegmann") + 1:]:
            run_wiegmann(R, [path])
            JSON.write_text(json.dumps(R, indent=1, default=str))
            write_md(R)
            print("wiegmann done:", path.split("/")[-1], flush=True)
    print(json.dumps({k: (v.get("clashes"), v.get("opening_clear_span_mm"), v.get("lid_swing_with_portal")) for k, v in R.items()}, indent=1, default=str)[:3000])


if __name__ == "__main__":
    main()
