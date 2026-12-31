#!/usr/bin/env python3
"""MK-10c in FT-1's assembly: the lens and head, the beam tube (MK-10a as bought), the Wiegmann box and its lid's
full swing, the set screws' key, straight paths for laser light, and where the beam tube's switches can go.

    python3 -P asm_check.py          # asm.json beside this file; about 5 minutes
    (switch_figure.py draws img/switches_on_the_lid.png from the same scene)

Needs CadQuery, trimesh, python-fcl and embreex (switch_figure.py also needs pyvista). FT-1's parts come from this
branch's cad/ft_model.py, built once and cached by ../box-feet/feet_geom.py (ft1_parts), and the Wiegmann box from the
maker's STEP (feet_geom.box_step(): AutomationDirect's public file, sha256 checked, not committed).

What this changes from the model as drawn, for the checks only (the model itself is not edited):
- The LINOS lens and its protective glass are put 4.6 mm lower than ft_model draws them. ft_model's levels() seat the
  lens's flange A on the head's objective plate (lens_top = head_bot - 4.6, #363), and the collar and every level
  are drawn from that, but the lens solid is placed at head_bot (AX), so it overlaps the plate by 4.6 mm and its
  bottom face is drawn at 302.69 where levels() put it at 298.09. The levels are the design; the solid is the slip.
- The model's collar is replaced by MK-10c from mk10c.py, at (0, -30, lens_bot - 10).
- The center section is MK-10a as bought (L043: 4 in. OD x 0.250 wall, bore 88.9), not turned, with a 1.0 mm gap
  under the collar's floor (O-9) and the 92 x 3.5 counterbore over the window flange's spigot.
- The Saginaw box and its door are replaced by the Wiegmann SSN4161208, placed so its inner floor is the model's
  floor (the powder plane, the lens and the collar stay put); the parts on the door ride down with the Wiegmann's lid.
"""
from __future__ import annotations

import json
import math
import pathlib
import sys
import time

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
FT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(FT / "shop" / "box-feet"))
sys.path.insert(0, str(FT / "cad"))
sys.path.insert(0, str(FT / "cad" / "vendor" / "laser-optics"))
sys.dont_write_bytecode = True

import cadquery as cq  # noqa: E402
import fcl  # noqa: E402
import trimesh  # noqa: E402

import feet_geom as G  # noqa: E402
import mk10c as C  # noqa: E402

V = cq.Vector
OUT = HERE / "img"
LAX, LAY = 0.0, -30.0                      # lens axis (ft_model P["axis_off"])
TX, TY = 0.0, -10.0                        # beam tube center (ft_model tube_centre("FT-1"))
LENS_DROP = 4.6                            # see the docstring
TUBE = dict(ro=101.6 / 2, ri=88.9 / 2, gap_top=1.0, cb=(46.0, 3.5))
SW_DY = {"+x": 0.0, "-x": 0.0}              # the switches' shift along y from the first place tried (switch_sweep)
STRIP_UP = 3.0
STRIP = (0.5, 12.0)                        # baffle strip: thickness, width across the seam (est.)
STRIP_GAP = 0.05                           # the strip is FLAT (not formed to the tube): its underside this far above
#                                            the seam's crown, so the other half slides out under it (MK-10a)
LID_DEG_NEEDED = 21.0                      # ft_model P["door_open_deg"]: the bed swap, the renders and the robot study


def mesh_of(shape, tol=0.15):
    v, f = G.to_mesh(shape.wrapped if hasattr(shape, "wrapped") else shape, tol=tol)
    return trimesh.Trimesh(v, f, process=False)


def bvh(m):
    b = fcl.BVHModel()
    b.beginModel(len(m.vertices), len(m.faces))
    b.addSubModel(np.asarray(m.vertices, float), np.asarray(m.faces, int))
    b.endModel()
    return fcl.CollisionObject(b, fcl.Transform())


def dist(a, b):
    r = fcl.DistanceResult()
    return fcl.distance(a, b, fcl.DistanceRequest(enable_nearest_points=True), r), r


def moved(m, R=np.eye(3), t=np.zeros(3)):
    out = m.copy()
    out.vertices = (np.asarray(m.vertices) @ np.asarray(R).T) + t
    return out


def rot_x(deg):
    a = math.radians(deg)
    return np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])


# ---------------------------------------------------------------------------------------------------------------
# the scene
# ---------------------------------------------------------------------------------------------------------------
def scene():
    rows_shapes = G.ft1_parts()
    lv = json.loads((G.FT1_CACHE / "levels.json").read_text())
    lb = lv["lens_bot"]
    parts = {}                              # name -> dict(mesh, pid, kind)
    door_names = ("Box door", "Window ring", "Window, ", "Window retaining flange", "Window-stack screws",
                  "Inner clamp ring", "Cover-slide holder", "Cover slide", "Camera port", "Layer camera",
                  "Camera post", "Lid interlock key", "Surface thermocouples", "Thermocouple socket",
                  "Type K extension cable")
    skip = ("Saginaw", "Box door", "Poured-in-place", "Concealed hinges", "Quarter-turn latch", "Box door ground",
            "Box door label", "Beam-tube lens collar", "Beam tube centre section", "Beam-tube interlock switch",
            "Keep-out")
    for r, s in rows_shapes:
        name = r["name"]
        bb = r["bb"]
        if bb[3] < -320 or bb[0] > 320 or bb[4] < -260 or bb[1] > 260 or bb[5] < 100 or bb[2] > 700:
            continue                                                       # far from the lid, tube and collar
        if name.startswith(skip):
            continue
        m = mesh_of(s, tol=0.2)
        if len(m.faces) == 0:
            continue
        kind = "door" if name.startswith(door_names) else "fixed"
        if name.startswith(("LINOS F-Theta", "LINOS label", "LINOS F-Theta-Ronar protective")):
            m = moved(m, t=np.array([0, 0, -LENS_DROP]))
            kind = "lens"
        parts[name] = dict(mesh=m, pid=r["pid"], kind=kind)
    # the Wiegmann: tub, lid, gasket, hinge, hasp, staple, lid stud, clamps; its inner floor on the model's floor
    S = G.read_step_solids(G.box_step())
    z0 = lv["floor_top"] - G.WALL                                          # the back's outer face (box Z = 0)
    def wmesh(i):
        v, f = G.to_mesh(S[i], tol=0.2)
        v = np.c_[v[:, 1] + G.XC, -v[:, 0] + G.YC, v[:, 2] + z0]
        return trimesh.Trimesh(v, f, process=False)
    lid_ids = (G.SOLIDS["lid"], G.SOLIDS["gasket"], G.SOLIDS["lid_stud"], G.SOLIDS["hasp"])
    for i in range(len(S)):
        if i in G.SOLIDS["feet"]:
            continue
        parts["Wiegmann solid %d" % i] = dict(mesh=wmesh(i), pid="E1", kind="wlid" if i in lid_ids else "wbox")
    lid = parts["Wiegmann solid %d" % G.SOLIDS["lid"]]["mesh"]
    hinge = (-G.HINGE_AXIS[0][0] + G.YC, G.HINGE_AXIS[0][2] + z0)        # (y, z) of the pin, along x
    # the Wiegmann lid's top over the window: the door's parts sit on it
    zl = lid.vertices[:, 2]
    near = (np.abs(lid.vertices[:, 0]) < 80) & (np.abs(lid.vertices[:, 1] + 10) < 80)
    lid_top = float(zl[near].max()) if near.any() else float(zl.max())
    dz_door = lid_top - lv["roof_out"]
    for p in parts.values():
        if p["kind"] == "door":
            p["mesh"] = moved(p["mesh"], t=np.array([0, 0, dz_door]))
    # MK-10c (the redraw) in place
    n = C.resolve(C.BLANK_A)
    col = C.build(n)
    cm = mesh_of(col, tol=0.05)
    zc = lb - 10.0
    parts["MK-10c lens collar (redraw)"] = dict(mesh=moved(cm, t=np.array([LAX, LAY, zc])), pid="MK-10c",
                                                 kind="fixed")
    # MK-10a as bought, two halves (split on x = 0), the bottom on the window flange
    fl = [p for k, p in parts.items() if k.startswith("Window retaining flange")][0]["mesh"]
    t0 = float(fl.vertices[:, 2].max()) - 3.0                            # the foot on the flange body, round its 3 mm spigot
    t1 = zc - TUBE["gap_top"]
    tube = cq.Solid.makeCylinder(TUBE["ro"], t1 - t0, V(TX, TY, t0)).cut(
        cq.Solid.makeCylinder(TUBE["ri"], t1 - t0 + 2, V(TX, TY, t0 - 1)))
    tube = tube.cut(cq.Solid.makeCylinder(TUBE["cb"][0], TUBE["cb"][1] + 0.01, V(TX, TY, t0 - 0.01)))
    halves = {}
    for sg, lab in ((1, "+x"), (-1, "-x")):
        kb = cq.Solid.makeBox(80, 140, t1 - t0 + 4, V(0.4 if sg > 0 else -80.4, TY - 70, t0 - 2))
        h = tube.intersect(kb)
        if sg > 0 and STRIP:                                          # issue 451's light baffle: 0.5 bare aluminum,
            zs0 = t0 + 0.2                                            # OUTSIDE over both seams, the full length (inside,
            for ys in (1, -1):                                        # it can't pass the flange's spigot). FLAT, bonded
                yb = TY + ys * (TUBE["ro"] + STRIP_GAP) - (STRIP[0] if ys < 0 else 0.0)   # on the +x side only: a
                # strip formed to the tube would ride over the -x half's crown (0.36 mm) and lock the halves together.
                # At +y the 4 in. tube stands 2.8 mm past the collar's edge, so the end gap is open there: the strip
                # stands STRIP_UP above the tube's top end (clear of the collar, whose edge is at y 37.7 here)
                hz = t1 - zs0 + (STRIP_UP if ys > 0 else 0.0)
                h = h.fuse(cq.Solid.makeBox(STRIP[1], STRIP[0], hz, V(TX - STRIP[1] / 2, yb, zs0)))
        halves[lab] = mesh_of(h, tol=0.05)
    return dict(parts=parts, halves=halves, lv=lv, lb=lb, zc=zc, t0=t0, t1=t1, hinge=hinge, dz_door=dz_door,
                lid_top=lid_top, n=n, collar_solid=col)


# ---------------------------------------------------------------------------------------------------------------
# the checks
# ---------------------------------------------------------------------------------------------------------------
def statics(sc, kinds=("fixed", "lens", "wbox")):
    return {k: bvh(p["mesh"]) for k, p in sc["parts"].items() if p["kind"] in kinds}


def lid_swing(sc, lens_drop=True, step=0.5, max_deg=45.0):
    """the lid and everything on it about the Wiegmann's hinge pin, the tube's center section off: first contact"""
    flex = ("Surface thermocouples", "Thermocouple socket", "Type K extension", "Lid interlock key")
    mov = {k: p["mesh"] for k, p in sc["parts"].items() if p["kind"] in ("door", "wlid") and not k.startswith(flex)}
    fix = {k: p["mesh"] for k, p in sc["parts"].items() if p["kind"] in ("fixed", "lens")}
    fix.update(sc.get("extra_fixed", {}))
    if not lens_drop:
        fix = {k: (moved(m, t=np.array([0, 0, LENS_DROP])) if sc["parts"][k]["kind"] == "lens" else m)
               for k, m in fix.items()}
    fix.pop("MK-10c lens collar (redraw)", None) if not lens_drop else None
    fo = {k: bvh(m) for k, m in fix.items()}
    yh, zh = sc["hinge"]
    piv = np.array([0.0, yh, zh])
    first, near = None, []
    for a in np.arange(0.0, max_deg + 1e-9, step):
        R = rot_x(-a)                                  # the front edge rises: rotation about +x, negative
        t = piv - R @ piv
        hits = []
        for km, m in mov.items():
            mo = bvh(moved(m, R, t))
            for kf, f in fo.items():
                req = fcl.CollisionRequest()
                res = fcl.CollisionResult()
                if fcl.collide(mo, f, req, res):
                    hits.append((km, kf))
        if hits and a > 0:
            first = dict(angle_deg=float(a), contacts=sorted(set(hits))[:8])
            break
    last = (first["angle_deg"] - step) if first else max_deg
    # clearances at the angle needed (21 deg): the moving parts to MK-10c and to the lens
    R = rot_x(-LID_DEG_NEEDED)
    t = piv - R @ piv
    gaps = {}
    for kf in [k for k in fo if k.startswith(("MK-10c", "LINOS F-Theta-Ronar f"))]:
        best = (1e9, None)
        for km, m in mov.items():
            d, _ = dist(bvh(moved(m, R, t)), fo[kf])
            if d < best[0]:
                best = (d, km)
        gaps[kf] = dict(min_mm=round(best[0], 1), nearest_on_lid=best[1])
    return dict(hinge_y=round(yh, 2), hinge_z=round(zh, 2), first_contact=first, last_free_deg=last,
                needed_deg=LID_DEG_NEEDED, at_needed_deg_gaps=gaps)


def static_fits(sc):
    """the collar against the lens, the head and the tube, as assembled"""
    P = sc["parts"]
    col = bvh(P["MK-10c lens collar (redraw)"]["mesh"])
    out = {}
    for k, p in P.items():
        if p["kind"] in ("lens",) or k.startswith(("SCANLAB hurrySCAN 25 (", "Scan-head flange plate", "Window retaining")):
            d, _ = dist(col, bvh(p["mesh"]))
            out[k] = round(d, 2)
    for lab, h in sc["halves"].items():
        d, _ = dist(col, bvh(h))
        out["MK-10a half %s" % lab] = round(d, 2)
    lens = [p for k, p in P.items() if k.startswith("LINOS F-Theta-Ronar f")][0]["mesh"]
    lb_real = float(lens.vertices[:, 2].min())
    return dict(min_gap_mm=out, lens_bottom_z=round(lb_real, 2), collar_floor_top_z=round(sc["zc"] + C.FLOOR, 2),
                focus_travel_down_mm=round(lb_real - (sc["zc"] + C.FLOOR), 2),
                tube=dict(bottom_z=round(sc["t0"], 2), top_z=round(sc["t1"], 2), length_mm=round(sc["t1"] - sc["t0"], 2),
                          gap_under_collar_mm=TUBE["gap_top"],
                          spigot_radial_gap_mm=round(TUBE["ri"] - C.mid(C.SP_D, C.SP_TOL) / 2, 3)))


def slide_off(sc, travel=80.0, step=2.0):
    """each half-shell slid straight out (+-x), against every fixed part and the lid's parts"""
    st = {k: bvh(p["mesh"]) for k, p in sc["parts"].items() if p["kind"] in ("fixed", "lens", "door", "wlid", "wbox")
          and not k.startswith(("Surface thermocouples",))}
    out = {}
    for lab, h in sc["halves"].items():
        sg = 1.0 if lab == "+x" else -1.0
        first = None
        for d in np.arange(step, travel + 1e-9, step):
            mo = bvh(moved(h, t=np.array([sg * d, 0, 0.25])))            # lifted 0.25 off the flange
            hit = [k for k, f in st.items() if fcl.collide(mo, f, fcl.CollisionRequest(), fcl.CollisionResult())]
            if hit:
                first = dict(at_mm=float(d), parts=hit[:4])
                break
        out[lab] = dict(first_contact=first, free_mm=(first["at_mm"] - step) if first else travel,
                        needed_to_clear_spigots_mm=round(45.5 + 0.4 + 1.5, 1),
                        then="tip the top out: it rises at most 0.8 mm under the collar's floor (1.0 gap)")
    return out


def key_access(sc):
    """a straight 2 mm hex driver (bit 2.3 across corners x 60, handle 25 x 100) on each set screw's axis, and the
    same tipped 20 deg up (a ball-end bit): what it meets"""
    st = {k: bvh(p["mesh"]) for k, p in sc["parts"].items()
          if p["kind"] in ("fixed", "door", "wlid", "wbox") and not k.startswith("MK-10c")}
    st.update({k: bvh(m) for k, m in sc.get("extra_fixed", {}).items()})
    res = {}
    for i, ((x, y, z), (ux, uy, _)) in enumerate(C.ss_points()):
        p0 = np.array([LAX + x, LAY + y, sc["zc"] + z])
        u = -np.array([ux, uy, 0.0])
        row = {}
        for tilt in (0.0, 20.0):
            d = u * math.cos(math.radians(tilt)) + np.array([0, 0, math.sin(math.radians(tilt))])
            bit = trimesh.creation.cylinder(1.15, 60.0, sections=12)
            hdl = trimesh.creation.cylinder(12.5, 100.0, sections=24)
            ax = np.array([0, 0, 1.0])
            Rm = trimesh.geometry.align_vectors(ax, d)[:3, :3]
            b = moved(bit, Rm, p0 + d * (2.0 + 30.0))
            hh = moved(hdl, Rm, p0 + d * (2.0 + 60.0 + 50.0))
            hits = []
            for k, f in st.items():
                for part, m in (("bit", b), ("handle", hh)):
                    if fcl.collide(bvh(m), f, fcl.CollisionRequest(), fcl.CollisionResult()):
                        hits.append("%s meets %s" % (part, k))
            row["tilt %g" % tilt] = hits or "clear"
        res["C%d at %g deg" % (i + 1, C.SS_ANG[i])] = dict(screw_at_world=[round(v, 1) for v in p0], **row)
    return res


def light_paths(sc, n_src=600, n_exit=600, seed=1):
    """Straight lines from inside the beam's enclosure to points just outside each joint's outer opening: is every
    one blocked by an opaque part? The window, the cover slide, the lens's glass are transparent; the lens's metal,
    the head, the collar, the tube, the window stack and the box are opaque. Sources: inside the tube's bore and
    on the bed under the window."""
    rng = np.random.default_rng(seed)
    P = sc["parts"]
    keep = [k for k in P if not k.startswith(("Window, ", "Cover slide,", "LINOS F-Theta-Ronar protective",
                                              "Surface thermo", "Thermocouple socket", "Type K extension"))]
    opaque = [P[k]["mesh"] for k in keep] + list(sc["halves"].values())
    names_o = keep + ["MK-10a half %s" % k for k in sc["halves"]]
    import lo_parts as LO                                  # the objective plate's 4 screws (SCANLAB: M4 on R60)
    rx, ry = LO.HS25["ring_screws"]
    zp = sc["lv"]["head_bot"] - LO.HS25["obj_plate"][1]
    for sx in (-1, 1):
        for sy in (-1, 1):
            opaque.append(trimesh.creation.cylinder(3.7, LO.HS25["obj_plate"][1] + 6, sections=16).apply_translation(
                [LAX + sx * rx, LAY + sy * ry, zp + (LO.HS25["obj_plate"][1] + 6) / 2 - 0.01]))
            names_o.append("objective plate screw")
    scene_m = trimesh.util.concatenate(opaque)
    inter = trimesh.ray.ray_pyembree.RayMeshIntersector(scene_m)
    t0, t1, zc = sc["t0"], sc["t1"], sc["zc"]
    def in_bore(k):                             # points inside the tube's bore, away from its wall
        r = np.sqrt(rng.uniform(0, 1, k)) * (TUBE["ri"] - 1.0)
        a = rng.uniform(0, 2 * np.pi, k)
        z = rng.uniform(t0 + 4, t1 - 1, k)
        return np.c_[TX + r * np.cos(a), TY + r * np.sin(a), z]
    def on_bed(k):
        return np.c_[rng.uniform(-56, 56, k), rng.uniform(-26, 26, k), np.full(k, 0.5)]
    src = np.vstack([in_bore(n_src), on_bed(n_src // 2)])
    a = rng.uniform(0, 2 * np.pi, n_exit)
    exits = {
        "top joint: the end gap's outer edge (tube to collar)":
            np.c_[TX + (TUBE["ro"] + 0.4) * np.cos(a), TY + (TUBE["ro"] + 0.4) * np.sin(a),
                  rng.uniform(t1 + 0.05, zc - 0.05, n_exit)],
        "bottom joint: the tube's foot on the window flange":
            np.c_[TX + (TUBE["ro"] + 0.4) * np.cos(a), TY + (TUBE["ro"] + 0.4) * np.sin(a),
                  np.full(n_exit, t0 + 0.05)],
        "the seams (0.8 kerf at +-y), outside":
            np.c_[rng.uniform(-0.3, 0.3, n_exit), TY + np.where(rng.uniform(0, 1, n_exit) < 0.5, 1, -1) * (TUBE["ro"] + 0.4),
                  rng.uniform(t0 + 0.5, t1 - 0.5, n_exit)],
        "the collar's top, between its bore and the lens":
            np.c_[LAX + rng.uniform(59.1, sc["n"]["bore_model"] / 2 - 0.05, n_exit) * np.cos(a),
                  LAY + rng.uniform(59.1, sc["n"]["bore_model"] / 2 - 0.05, n_exit) * np.sin(a),
                  np.full(n_exit, zc + C.H + 0.3)],
    }
    out = {}
    for name, ex in exits.items():
        S_ = np.repeat(src, len(ex), axis=0)
        E_ = np.tile(ex, (len(src), 1))
        d = E_ - S_
        L = np.linalg.norm(d, axis=1)
        d /= L[:, None]
        hit_any = np.zeros(len(S_), bool)
        B = 400000
        for i in range(0, len(S_), B):
            loc, idx, _ = inter.intersects_location(S_[i:i + B], d[i:i + B], multiple_hits=False)
            if len(idx):
                dd = np.linalg.norm(loc - S_[i:i + B][idx], axis=1)
                ok = dd < L[i:i + B][idx] - 0.02
                hit_any[i + idx[ok]] = True
        n_open = int((~hit_any).sum())
        out[name] = dict(lines=int(len(S_)), unblocked=n_open)
        if n_open:
            k = np.where(~hit_any)[0]
            out[name]["examples"] = [dict(src=[round(v, 2) for v in S_[j]], to=[round(v, 2) for v in E_[j]]) for j in k[:3]]
            # carry each unblocked line on past the opening: what does it land on?
            loc, idx, tri = inter.intersects_location(E_[k] + d[k] * 0.05, d[k], multiple_hits=False)
            names = np.array(sum([[nm] * len(mm.faces) for nm, mm in zip(names_o, opaque)], []))
            land = {}
            for j, t_ in zip(idx, tri):
                land[names[t_]] = land.get(names[t_], 0) + 1
            land["nothing (into the room)"] = int(len(k) - len(idx))
            out[name]["lands_on"] = land
    # the floor bore's +y edge: a line straight up from just inside it, and one at the lens ring's radius (r 59.95):
    # what each meets first going up. With Ø80 (until Dec 31) the edge reached r 60.0, past the ring, and the second
    # line went up the ring-to-bore annulus; at Ø76 the edge is at r 58.0, under the ring
    edge = C.SP_Y + C.mid(C.BR_D, C.BR_TOL) / 2
    names = np.array(sum([[nm] * len(mm.faces) for nm, mm in zip(names_o, opaque)], []))
    for r_, lab in ((edge - 0.05, "the floor bore's +y edge (r %.2f)" % edge), (59.95, "the lens ring's radius (r 59.95)")):
        loc, idx, tri = inter.intersects_location(np.array([[LAX, LAY + r_, sc["zc"] - 20]]), np.array([[0, 0, 1.0]]),
                                                  multiple_hits=True)
        hits = sorted(((float(l[2]), int(t)) for l, t in zip(loc, tri)))
        first = [(round(h, 2), names[t_]) for h, t_ in hits[:3]] if len(hits) else []
        out["vertical line up at " + lab] = dict(z_hits=[round(h[0], 2) for h in hits[:6]], first_hits=first)
    return out


def key_search(sc):
    """the set screws' pattern turned in 10 deg steps: for each, which screws a straight driver (and one tipped
    20 deg up) reaches; the base pattern is (90, 210, 330)"""
    keep = C.SS_ANG
    rows = []
    for rot in range(0, 120, 10):
        C.SS_ANG = tuple((a + rot) % 360 for a in keep)
        r = key_access(sc)
        rows.append(dict(angles=list(C.SS_ANG), straight_clear=sum(v["tilt 0"] == "clear" for v in r.values()),
                         tipped_clear=sum(v["tilt 20"] == "clear" for v in r.values())))
    C.SS_ANG = keep
    return rows


def d4ns_beside_collar(sc, side, dy=0.0):
    """the D4NS-2CF (Omron's drawing, lo_parts.d4ns_2cf) lying beside the collar on the +x or -x side, its back face
    1 mm off the collar's OD, long axis along y, the head toward -y (the front), the key slot on its front face
    facing out (+-x): above the floor's underside, so the half-shell slides off under it"""
    import lo_parts as LO
    sw = LO.d4ns_2cf()                       # back face y = 0, front +y, mounting line z = 0, head +z
    sw = sw.rotate(V(0, 0, 0), V(0, 0, 1), -90)          # local front (+y) -> world +x
    sw = sw.rotate(V(0, 0, 0), V(1, 0, 0), 90)           # local head (+z) -> world -y
    if side < 0:
        sw = sw.mirror("YZ")
    bb = sw.BoundingBox()
    x0 = LAX + C.RO + 1.0 if side > 0 else LAX - C.RO - 1.0
    sw = sw.translate(V(x0 - (bb.xmin if side > 0 else bb.xmax), LAY - (bb.ymin + bb.ymax) / 2 - 5.0 + dy,
                        sc["zc"] + 0.5 - bb.zmin))
    return sw


def switches(sc):
    """where the beam tube's two switches can go without holes in MK-10c: beside the collar, hung from the head"""
    out = {}
    st = {k: bvh(p["mesh"]) for k, p in sc["parts"].items() if p["kind"] in ("fixed", "lens", "wbox", "door", "wlid")}
    meshes = {}
    for side, lab in ((1, "+x"), (-1, "-x")):
        sw = d4ns_beside_collar(sc, side, SW_DY[lab])
        m = mesh_of(sw, tol=0.2)
        meshes["D4NS for the %s half-shell (proposed place)" % lab] = m
        hits = [k for k, f in st.items() if fcl.collide(bvh(m), f, fcl.CollisionRequest(), fcl.CollisionResult())]
        gaps = {}
        for k, f in st.items():
            if k.startswith(("MK-10c", "SCANLAB hurrySCAN 25 (", "LINOS F-Theta-Ronar f", "hurrySCAN 45", "hurrySCAN input")):
                gaps[k] = round(dist(bvh(m), f)[0], 1)
        hm = sc["halves"][lab]
        bb = sw.BoundingBox()
        out[lab] = dict(bbox=[round(v, 1) for v in (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)],
                        meets=hits, gaps_mm=gaps,
                        above_the_half_shell_mm=round(bb.zmin - float(hm.vertices[:, 2].max()), 2))
    sc["extra_fixed"] = meshes
    return out


def switch_sweep(sc):
    """the -x switch moved along y: the lid's first contact with it on"""
    rows = []
    keep = dict(SW_DY)
    for dy in (0.0, 15.0, 30.0, 45.0, 60.0):
        SW_DY["-x"] = dy
        m = mesh_of(d4ns_beside_collar(sc, -1, dy), tol=0.3)
        sc["extra_fixed"] = {"D4NS -x": m}
        r = lid_swing(sc, True, step=0.5, max_deg=30.0)
        st = {k: bvh(p["mesh"]) for k, p in sc["parts"].items() if p["kind"] in ("fixed", "lens", "wbox")}
        hits = [k for k, f in st.items() if fcl.collide(bvh(m), f, fcl.CollisionRequest(), fcl.CollisionResult())]
        rows.append(dict(dy=dy, lid_free_deg=r["last_free_deg"], first=r["first_contact"], static_meets=hits))
        print("  -x switch dy %g: lid free to %s deg, static %s" % (dy, r["last_free_deg"], hits), flush=True)
    SW_DY.update(keep)
    sc.pop("extra_fixed", None)
    return rows


def lid_switch_solids(sc):
    """the proposed place: both D4NS-2CF lying on the lid's top behind the tube, out of the half-shells' path, riding
    with the lid. Long axis along y, the head toward the tube (-y), the key slot in the head's front face looking out
    (+x for the +x half's switch); back faces 6 mm off the center line; 2.5 mm behind the window flange's back edge.
    Each half carries its key (D4DS-K1) on a bracket behind it and pushes it in along -x (+x) as it slides home."""
    import lo_parts as LO
    fl = [p["mesh"] for k, p in sc["parts"].items() if k.startswith("Window retaining flange")][0]
    y0 = float(fl.vertices[:, 1].max()) + 2.5
    out = {}
    for side, lab in ((1, "+x"), (-1, "-x")):
        sw = LO.d4ns_2cf()                                 # back face y = 0, front +y, mounting line z = 0, head +z
        sw = sw.rotate(V(0, 0, 0), V(0, 0, 1), -90)        # local front (+y) -> +x
        sw = sw.rotate(V(0, 0, 0), V(1, 0, 0), 90)         # local head (+z) -> -y: (x, y, z) -> (y, -z, -x)
        slot = np.array([LO.D4NS["head"][1] if "head" in LO.D4NS else 30.6, -(41.0 - 4.4), 0.0])
        if side < 0:
            sw = sw.mirror("YZ")
            slot[0] = -slot[0]
        bb = sw.BoundingBox()
        t = np.array([(6.0 - bb.xmin) if side > 0 else (-6.0 - bb.xmax), y0 - bb.ymin, sc["lid_top"] + 0.5 - bb.zmin])
        sw = sw.translate(V(*t))
        out[lab] = (sw, slot + t)
    return out, y0


def switches_on_lid(sc):
    """the proposed place checked: what each switch meets with the lid shut, how far each key must reach from its
    half, and the lid's swing with both riding on it"""
    sol, y0 = lid_switch_solids(sc)
    out, meshes = dict(y_front_mm=round(y0, 1)), {}
    st = {k: bvh(p["mesh"]) for k, p in sc["parts"].items() if p["kind"] in ("fixed", "lens", "door", "wlid", "wbox")
          and not k.startswith(("Wiegmann solid %d" % G.SOLIDS["lid"],))}
    for lab, (sw, slot) in sol.items():
        m = mesh_of(sw, tol=0.25)
        k = "D4NS on the lid for the %s half-shell (proposed)" % lab
        meshes[k] = m
        bb = sw.BoundingBox()
        h = sc["halves"][lab]
        # the key's reach: from the slot's mouth to the nearest point of its half's outside, in plan
        v = h.vertices
        dxy = np.hypot(v[:, 0] - slot[0], v[:, 1] - slot[1])
        out[lab] = dict(bbox=[round(q, 1) for q in (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)],
                        key_slot_mouth_world=[round(q, 1) for q in slot],
                        meets=[n for n, f in st.items() if fcl.collide(bvh(m), f, fcl.CollisionRequest(), fcl.CollisionResult())],
                        gap_to_its_half_shell_mm=round(dist(bvh(m), bvh(h))[0], 1),
                        key_bracket_reach_in_plan_mm=round(float(dxy.min()), 1))
    for k, m in meshes.items():                            # they ride with the lid
        sc["parts"][k] = dict(mesh=m, pid="S5", kind="door")
    out["lid_swing_with_them"] = lid_swing(sc, True)
    for k in meshes:
        sc["parts"][k]["kind"] = "fixed"                   # lid shut: they stay for the slide-off and the driver
    sc["lid_switches"] = meshes
    return out


def switch_on_collar(sc):
    """the D4NS-2CF (Omron's drawing, lo_parts.d4ns_2cf) where ft_model's 24 x 20 x 18 envelope sits, on the
    collar's +x side, back face on the collar's OD, long axis along y, head toward -y: what it meets"""
    import lo_parts as LO
    sw = LO.d4ns_2cf()                       # back face y = 0, front +y, mounting line z = 0, head +z
    # turn it: its back (y=0) against x = 68 (the collar's OD), its front toward +x; its long axis (z) along -y
    sw = sw.rotate(V(0, 0, 0), V(0, 0, 1), -90)          # local +y -> world +x
    sw = sw.rotate(V(0, 0, 0), V(1, 0, 0), 90)           # local +z (head) -> world -y... (about x)
    bb = sw.BoundingBox()
    zc = sc["zc"]
    sw = sw.translate(V(LAX + C.RO - bb.xmin, LAY - (bb.ymin + bb.ymax) / 2, zc + 0.0 - bb.zmin))
    m = mesh_of(sw, tol=0.2)
    st = {k: bvh(p["mesh"]) for k, p in sc["parts"].items() if p["kind"] in ("fixed", "lens", "wbox")
          and not k.startswith("MK-10c")}
    hits = [k for k, f in st.items() if fcl.collide(bvh(m), f, fcl.CollisionRequest(), fcl.CollisionResult())]
    bb = sw.BoundingBox()
    return dict(bbox=[round(v, 1) for v in (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)], meets=hits,
                mesh=m)


def main():
    t = time.time()
    OUT.mkdir(exist_ok=True)
    sc = scene()
    print("scene: %d parts, lid top %.2f (door parts moved %+.2f), hinge y %.2f z %.2f, %.0f s" % (
        len(sc["parts"]), sc["lid_top"], sc["dz_door"], sc["hinge"][0], sc["hinge"][1], time.time() - t), flush=True)
    res = dict(made_by="shop/mk-10c/asm_check.py", date=time.strftime("%Y-%m-%d"),
               model_fixes=dict(lens_lowered_mm=LENS_DROP, door_parts_moved_mm=round(sc["dz_door"], 2),
                                tube="MK-10a as bought: 4 in. x 0.250, 1.0 mm under the collar's floor"))
    res["fits"] = static_fits(sc)
    print("fits", json.dumps(res["fits"]), flush=True)
    res["lid"] = dict(with_the_lens_lowered=lid_swing(sc, True))
    print("lid", json.dumps(res["lid"]), flush=True)
    res["light"] = light_paths(sc)
    print("light", json.dumps(res["light"]), flush=True)
    if "--sweep" in sys.argv:
        res["switch_sweep"] = switch_sweep(sc)
    res["rejected_switches_beside_the_collar"] = switches(sc)
    print("switches beside the collar", json.dumps(res["rejected_switches_beside_the_collar"]), flush=True)
    res["rejected_lid_with_switches_beside_the_collar"] = lid_swing(sc, True)
    print("lid with them", json.dumps(res["rejected_lid_with_switches_beside_the_collar"]), flush=True)
    sc.pop("extra_fixed", None)
    res["switches_on_the_lid"] = switches_on_lid(sc)
    print("switches on the lid", json.dumps(res["switches_on_the_lid"]), flush=True)
    res["slide_off"] = slide_off(sc)
    print("slide", json.dumps(res["slide_off"]), flush=True)
    res["key"] = key_access(sc)
    print("key", json.dumps(res["key"]), flush=True)
    res["key_search"] = key_search(sc)
    print("key search", json.dumps(res["key_search"]), flush=True)
    f, lw, li = res["fits"], res["lid"]["with_the_lens_lowered"], res["light"]
    sl, k = res["switches_on_the_lid"], res["key"]
    nl = sum(v["lines"] for v in li.values() if isinstance(v, dict) and "lines" in v)
    nu = sum(v["unblocked"] for v in li.values() if isinstance(v, dict) and "unblocked" in v)
    res["drawing_lines"] = [
        "8. Checked in the machine's model (asm_check.py, %s): lens ring to the bore %.2f min; collar to the head %.1f;"
        % (res["date"], f["min_gap_mm"]["LINOS F-Theta-Ronar f = 254 mm (datasheet drawing)"],
           f["min_gap_mm"]["SCANLAB hurrySCAN 25 (SN 28805: SCANLAB drawing + listing photos)"]),
        "    lid free to %.1f deg (%.0f needed); %s of %.1f M straight lines of light get out; a straight key reaches %d of 3."
        % (lw["last_free_deg"], lw["needed_deg"], "none" if nu == 0 else str(nu), nl / 1e6,
           sum(v["tilt 0"] == "clear" for v in k.values())),
    ]
    res["seconds"] = round(time.time() - t)
    (HERE / "asm.json").write_text(json.dumps(res, indent=1) + "\n")
    print("asm.json written, %d s" % res["seconds"])


if __name__ == "__main__":
    main()
