"""CH-16's and CH-18's portal plates as flat-pattern DXFs (for an instant quote) and STEPs of the portal in FT-1's frame.

The plates are frame_fea.py's FT1_PORTAL and FT1_FRONT_OPENING, the geometry the FEA and fit_checks.py used: two side
walls, a back wall and a front frame on a 1/2 in. (12.7 mm) 6061-T6 head plate, laser-cut. The walls' inner faces stay
put whatever their thickness, so every wall keeps its outline; only the head plate narrows to span thinner walls.

Two sets:
- `python portal_plates.py` (default, "drilled"): the order-ready sets, cad/out/ch16/ (3/8 in. 6061-T6 walls) and
  cad/out/ch18/ (1/4 in. A36/1008 mild steel walls). Each plate carries the screw holes of frame_fea.angle_layout, the
  one layout the FEA (portal_ft1_front5_*_L3j_f80 and _L3_f80) and the fit check (fit_checks.py portal16) use: 43
  angles of 2 x 2 x 1/4 in. 6061, 23 of them 100 mm long (12 at the inside corners, 11 under the head plate) and 20
  foot angles 80 mm long (5 a wall, outside), each with two holes a leg 28 mm from its heel, at +-30 mm from its
  middle (+-20 mm on the foot angles). Every plate hole is M8 x 1.25, tapped by
  SendCutSend (drawn at its 6.96 mm size), and the screws go in from the angle's side and stop inside the plate: no
  nuts, nothing standing proud of the head plate's top, and an angle on a plate's other face (a corner angle inside
  opposite a foot angle outside) never meets a screw. Both side walls get one hole pattern (one part, quantity 2):
  the left wall's head angles are a subset of the right wall's (the mirror-block notch leaves room for two there), so
  the left wall carries two holes it doesn't use. Each set also has the portal's STEP with the angles drawn, and
  holes.json (every hole, and each plate's thinnest ligament between a hole and the nearest other edge).
- `python portal_plates.py outlines`: the first set, outlines and large cut-outs only (the lens bore, the mirror-block
  notch, the feedthrough openings, the front frame's opening): cad/out/portal_*.dxf at 1/2 in. and the head plate for
  thinner walls, cad/out/portal_head_plate_walls_<t>mm.dxf. These were the first quotes' files.

Not drawn in either: the head plate's tapped holes for the scan head's flange (FT-1's head mount, MK-09; the flange
itself is head_flange.py), the back
wall's hole for exhaust line 2, and the bench's holes under the foot angles.

Run:  /tmp/venv/bin/python desktop-lpbf/pareto/chamber/cad/portal_plates.py [drilled|outlines]
"""
from __future__ import annotations

import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "sim"))
import cadquery as cq  # noqa: E402
import frame_fea as F  # noqa: E402

OUT = HERE / "out"
T = 12.7
AXIS_Y = -30.0          # FT-1's lens axis: FT-1 y = this script's y + AXIS_Y (fit_checks.py)
HEAD_BOTTOM = 346.7     # the scan head's bottom face in FT-1's model (fit_checks.py)


WALL_VARIANTS = {"9.53": "3/8 in. 6061-T6 walls", "6.35": "1/4 in. A36/1008 mild steel walls"}
SETS = {"ch16": ("9.53", "3/8 in. 6061-T6", 2.70e-6), "ch18": ("6.35", "1/4 in. A36/1008 mild steel", 7.85e-6)}
HOLE_TAP = 6.96         # M8 x 1.25 at SendCutSend's tapping service: draw 0.274 in. (6.96 mm), pick M8 x 1.25 at order
HOLE_ANGLE = 10.0       # the angles' own holes, drilled at BYU: M8 clearance, coarse (ISO 273), for the plates' tolerance
HOLE_OFF = 28.0         # a hole's center from the angle's heel (the legs are 50.8 mm)
HOLE_PITCH = 30.0       # two holes a leg, at +-30 mm from the angle's middle (the angles are 100 mm long)


def pitch(length):
    """A leg's two holes at +-this from the angle's middle: 30 mm on a 100 mm angle, 20 mm on an 80 mm foot angle
    (20 mm from each end either way)."""
    return min(HOLE_PITCH, length / 2.0 - 20.0)
SIDE = {"-x": "side_wall_left", "+x": "side_wall_right"}
ENDW = {"back": "back_wall", "front": "front_frame"}


def layout(tw=T):
    """frame_fea.angle_layout in FT-1's frame (y shifted by AXIS_Y), as fit_checks.angle_parts() calls it."""
    g = F.FT1_PORTAL
    n = g["notch"]
    return F.angle_layout(g["xn"], g["xw"], g["yb"] + AXIS_Y, g["yf"] + AXIS_Y, g["zb"], HEAD_BOTTOM - T, tw,
                          (n[0], n[1], n[2] + AXIS_Y, n[3] + AXIS_Y), slot=(-100.0 + AXIS_Y, 100.0 + AXIS_Y, -40.0, 180.0))


def holes(tw=T):
    """The screw holes of every angle, plate by plate, in FT-1's frame: {plate: [(u, v, diameter)]}, where (u, v) is
    (y, z) on a side wall, (x, z) on the back wall and front frame, and (x, y) on the head plate."""
    g = F.FT1_PORTAL
    xn, xw, yb, yf, zb = g["xn"], g["xw"], g["yb"] + AXIS_Y, g["yf"] + AXIS_Y, g["zb"]
    zt0 = HEAD_BOTTOM - T
    yib, yif = yb - tw, yf + tw
    lay = layout(tw)
    H = {k: [] for k in (*SIDE.values(), *ENDW.values(), "head_plate")}
    pm = (-HOLE_PITCH, HOLE_PITCH)
    for a in lay["corner"]:
        ys = yib - HOLE_OFF if a["end"] == "back" else yif + HOLE_OFF
        xs = -xn + HOLE_OFF if a["side"] == "-x" else xw - HOLE_OFF
        H[SIDE[a["side"]]] += [(ys, a["zc"] + d, HOLE_TAP) for d in pm]
        H[ENDW[a["end"]]] += [(xs, a["zc"] + d, HOLE_TAP) for d in pm]
    for a in lay["head"]:
        c, w = a["c"], a["wall"]
        if w in SIDE:
            H[SIDE[w]] += [(c + d, zt0 - HOLE_OFF, HOLE_TAP) for d in pm]
            H["head_plate"] += [(-xn + HOLE_OFF if w == "-x" else xw - HOLE_OFF, c + d, HOLE_TAP) for d in pm]
        else:
            H[ENDW[w]] += [(c + d, zt0 - HOLE_OFF, HOLE_TAP) for d in pm]
            H["head_plate"] += [(c + d, yib - HOLE_OFF if w == "back" else yif + HOLE_OFF, HOLE_TAP) for d in pm]
    for a in lay["foot"]:
        w = a["wall"]
        pf = pitch(a.get("l", F.ANG_L))
        H[SIDE.get(w) or ENDW[w]] += [(a["c"] + d, zb + HOLE_OFF, HOLE_TAP) for d in (-pf, pf)]
    # one part for both side walls: the union of their holes (they share y and z, so one DXF cuts either wall)
    used = {k: len(H[k]) for k in SIDE.values()}
    u = sorted({(round(p[0], 3), round(p[1], 3), p[2]) for k in SIDE.values() for p in H[k]})
    for k in SIDE.values():
        H[k] = list(u)
    return H, lay, used


def angles(lay, tw=T):
    """The layout's angles as 2 x 2 x 1/4 in. L-sections in FT-1's frame (as fit_checks.angle_parts() draws them)."""
    g = F.FT1_PORTAL
    xn, xw, yb, yf, zb = g["xn"], g["xw"], g["yb"] + AXIS_Y, g["yf"] + AXIS_Y, g["zb"]
    zt0 = HEAD_BOTTOM - T
    A, t, L2 = F.ANG_LEG, F.ANG_T, F.ANG_L / 2.0
    yib, yif = yb - tw, yf + tw

    def lb(x0, x1, y0, y1, z0, z1):
        return cq.Solid.makeBox(abs(x1 - x0), abs(y1 - y0), abs(z1 - z0), cq.Vector(min(x0, x1), min(y0, y1), min(z0, z1)))

    out = []
    for a in lay["corner"]:
        x0, sx = (-xn, 1.0) if a["side"] == "-x" else (xw, -1.0)
        y0, sy = (yib, -1.0) if a["end"] == "back" else (yif, 1.0)
        z0, z1 = a["zc"] - L2, a["zc"] + L2
        out.append(lb(x0, x0 + sx * t, y0, y0 + sy * A, z0, z1).fuse(lb(x0, x0 + sx * A, y0, y0 + sy * t, z0, z1)))
    for a in lay["head"]:
        c, w = a["c"], a["wall"]
        if w in SIDE:
            x0, sx = (-xn, 1.0) if w == "-x" else (xw, -1.0)
            out.append(lb(x0, x0 + sx * t, c - L2, c + L2, zt0 - A, zt0).fuse(lb(x0, x0 + sx * A, c - L2, c + L2, zt0 - t, zt0)))
        else:
            y0, sy = (yib, -1.0) if w == "back" else (yif, 1.0)
            out.append(lb(c - L2, c + L2, y0, y0 + sy * t, zt0 - A, zt0).fuse(lb(c - L2, c + L2, y0, y0 + sy * A, zt0 - t, zt0)))
    for a in lay["foot"]:
        c, w, F2 = a["c"], a["wall"], a.get("l", F.ANG_L) / 2.0
        if w in SIDE:
            x0, sx = (-xn - tw, -1.0) if w == "-x" else (xw + tw, 1.0)
            out.append(lb(x0, x0 + sx * t, c - F2, c + F2, zb, zb + A).fuse(lb(x0, x0 + sx * A, c - F2, c + F2, zb, zb + t)))
        else:
            y0, sy = (yb, 1.0) if w == "back" else (yf, -1.0)
            out.append(lb(c - F2, c + F2, y0, y0 + sy * t, zb, zb + A).fuse(lb(c - F2, c + F2, y0, y0 + sy * A, zb, zb + t)))
    return out


def drill(P, H, tw=T):
    """Cut H's holes through the plates, each along its plate's thin direction."""
    g = F.FT1_PORTAL
    xn, xw = g["xn"], g["xw"]
    out = {}
    for name, s in P.items():
        cyl = []
        for u, v, d in H[name]:
            if name in SIDE.values():
                x0 = (xw - 1.0) if name == "side_wall_right" else (-xn - tw - 1.0)
                cyl.append(cq.Solid.makeCylinder(d / 2, tw + 2, cq.Vector(x0, u, v), cq.Vector(1, 0, 0)))
            elif name in ENDW.values():
                bb = s.BoundingBox()
                cyl.append(cq.Solid.makeCylinder(d / 2, bb.ylen + 2, cq.Vector(u, bb.ymin - 1, v), cq.Vector(0, 1, 0)))
            else:
                cyl.append(cq.Solid.makeCylinder(d / 2, T + 2, cq.Vector(u, v, HEAD_BOTTOM - T - 1), cq.Vector(0, 0, 1)))
        out[name] = s.cut(cq.Compound.makeCompound(cyl)) if cyl else s
    return out


def ligaments(P, H):
    """Each plate's thinnest ligament: the material between a hole's edge and the nearest other edge (the outline, a
    cut-out or another hole), measured in the plate's plane from the drilled solid's edges. Returns {plate: (ligament
    mm, u, v of that hole)}."""
    import numpy as np
    res = {}
    for name, s in P.items():
        bb = s.BoundingBox()
        dims = {"x": bb.xlen, "y": bb.ylen, "z": bb.zlen}
        keep = [i for i, a in enumerate("xyz") if a != min(dims, key=dims.get)]
        segs, pts = [], []                      # straight edges as 2D segments; other edges as sampled 2D points
        for e in s.Edges():
            if e.geomType() == "LINE":
                a, b = e.startPoint().toTuple(), e.endPoint().toTuple()
                segs.append(((a[keep[0]], a[keep[1]]), (b[keep[0]], b[keep[1]])))
            else:
                q = [e.positionAt(t).toTuple() for t in np.linspace(0.0, 1.0, 145)]
                pts.append(np.array([(c[keep[0]], c[keep[1]]) for c in q]))
        A = np.array([sg[0] for sg in segs]) if segs else np.zeros((0, 2))
        B = np.array([sg[1] for sg in segs]) if segs else np.zeros((0, 2))
        worst = None
        for u, v, d in H[name]:
            c = np.array([u, v])
            r = d / 2.0
            cand = []
            if len(A):
                AB = B - A
                L2 = (AB ** 2).sum(1)
                tt = np.clip(np.where(L2 > 0, ((c - A) * AB).sum(1) / np.where(L2 > 0, L2, 1.0), 0.0), 0.0, 1.0)
                dd = np.linalg.norm(A + AB * tt[:, None] - c, axis=1)
                # a hole's own seam line projects to a point at radius r: skip it
                cand += list(dd[np.abs(dd - r) > 0.05])
            for q in pts:
                dq = np.linalg.norm(q - c, axis=1)
                if np.all(np.abs(dq - r) < 0.05):
                    continue                    # the hole's own circle
                cand.append(dq.min())
            lig = min(cand) - r if cand else float("inf")
            if worst is None or lig < worst[0]:
                worst = (round(float(lig), 1), round(u, 1), round(v, 1))
        res[name] = worst
    return res


def plates(tw=T):
    """The five plates in FT-1's frame, as fit_checks.portal_parts() draws them; tw: the walls' thickness."""
    g = F.FT1_PORTAL
    xn, xw, yb, yf, zb = g["xn"], g["xw"], g["yb"] + AXIS_Y, g["yf"] + AXIS_Y, g["zb"]
    zt0 = HEAD_BOTTOM - T

    def box(x0, x1, y0, y1, z0, z1):
        return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0))

    P = {}
    for sx, name in ((-1, "side_wall_left"), (1, "side_wall_right")):
        x0 = xw if sx > 0 else -xn - tw
        P[name] = box(x0, x0 + tw, yf, yb, zb, zt0).cut(box(x0 - 1, x0 + tw + 1, -100.0 + AXIS_Y, 100.0 + AXIS_Y, -40.0, 180.0))
    P["back_wall"] = box(-xn, xw, yb - tw, yb, zb, zt0)
    o = F.FT1_FRONT_OPENING
    P["front_frame"] = box(-xn, xw, yf, yf + tw, zb, zt0).cut(box(o[0], o[1], yf - 1, yf + tw + 1, o[2], o[3]))
    n = g["notch"]
    P["head_plate"] = (box(-xn - tw, xw + tw, yf, yb, zt0, HEAD_BOTTOM)
                       .cut(cq.Solid.makeCylinder(62.5, T + 2, cq.Vector(0, AXIS_Y, zt0 - 1)))
                       .cut(box(n[0], n[1], n[2] + AXIS_Y, n[3] + AXIS_Y, zt0 - 1, HEAD_BOTTOM + 1)))
    return P


def flat(name, s):
    """The plate laid flat: its thin direction to z, its largest face at z = 0, then that face as a 2D section."""
    bb = s.BoundingBox()
    dims = {"x": bb.xlen, "y": bb.ylen, "z": bb.zlen}
    thin = min(dims, key=dims.get)
    if thin == "x":
        s = s.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), 90)
    elif thin == "y":
        s = s.rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), 90)
    bb = s.BoundingBox()
    s = s.translate(cq.Vector(-bb.xmin, -bb.ymin, -bb.zmin))
    return s


def outlines():
    """The first set: outlines and large cut-outs only (1/2 in. walls), and the head plate for each thinner wall."""
    OUT.mkdir(parents=True, exist_ok=True)
    P = plates()
    summary = {}
    asm = cq.Assembly(name="portal_ft1")
    for name, s in P.items():
        asm.add(s, name=name, color=cq.Color(0.75, 0.75, 0.8))
        f = flat(name, s)
        bb = f.BoundingBox()
        wp = cq.Workplane("XY").add(f).section(T / 2)
        cq.exporters.export(wp, str(OUT / f"portal_{name}.dxf"))
        summary[name] = dict(size_mm=[round(bb.xlen, 1), round(bb.ylen, 1)], thickness_mm=T,
                             mass_kg=round(s.Volume() * 2.70e-6, 2), material="6061-T6, 1/2 in.", dxf=f"portal_{name}.dxf")
        print(name, summary[name])
    asm.save(str(OUT / "portal_ft1.step"))
    total = round(sum(v["mass_kg"] for v in summary.values()), 1)
    (OUT / "portal_plates.json").write_text(json.dumps(dict(plates=summary, total_mass_kg=total,
                                                            frame="FT-1 (ft_model): lens axis at (0, -30), bench top at z -272.6",
                                                            source="frame_fea.py FT1_PORTAL and FT1_FRONT_OPENING"), indent=1))
    print("total", total, "kg")
    variants = {}
    for tws, label in WALL_VARIANTS.items():
        tw = float(tws)
        Pv = plates(tw)
        f = flat("head_plate", Pv["head_plate"])
        bb = f.BoundingBox()
        name = f"portal_head_plate_walls_{tws}mm.dxf"
        cq.exporters.export(cq.Workplane("XY").add(f).section(T / 2), str(OUT / name))
        rho = 7.85e-6 if "steel" in label else 2.70e-6
        walls = {k: round(v.Volume() * rho, 2) for k, v in Pv.items() if k != "head_plate"}
        variants[tws] = dict(walls=label, head_plate_size_mm=[round(bb.xlen, 1), round(bb.ylen, 1)], head_plate_dxf=name,
                             wall_mass_kg=walls, head_plate_mass_kg=round(Pv["head_plate"].Volume() * 2.70e-6, 2),
                             total_mass_kg=round(sum(walls.values()) + Pv["head_plate"].Volume() * 2.70e-6, 1),
                             note="the walls' DXFs are the 1/2 in. set's (same outlines)")
        print(tws, variants[tws])
    d = json.loads((OUT / "portal_plates.json").read_text())
    d["thinner_walls"] = variants
    (OUT / "portal_plates.json").write_text(json.dumps(d, indent=1))


def drilled():
    """The order-ready sets, ch16/ and ch18/: every plate with its angles' screw holes, the portal's STEP with the
    angles, and holes.json."""
    for key, (tws, label, rho) in SETS.items():
        tw = float(tws)
        out = OUT / key
        out.mkdir(parents=True, exist_ok=True)
        H, lay, used = holes(tw)
        P = drill(plates(tw), H, tw)
        lig = ligaments(P, H)
        asm = cq.Assembly(name=f"portal_{key}")
        info = {}
        for name, s in P.items():
            asm.add(s, name=name, color=cq.Color(0.75, 0.75, 0.8))
            f = flat(name, s)
            bb = f.BoundingBox()
            th = T if name == "head_plate" else tw
            sec = cq.Workplane("XY").add(f).section(th / 2)
            cq.exporters.export(sec, str(out / f"portal_{name}.dxf"))
            circles = [e for e in sec.edges().vals() if e.geomType() == "CIRCLE" and abs(e.radius() - 62.5) > 0.1]
            m = (2.70e-6 if name == "head_plate" else rho) * s.Volume()
            info[name] = dict(dxf=f"{key}/portal_{name}.dxf", size_mm=[round(bb.xlen, 1), round(bb.ylen, 1)], thickness_mm=th,
                              material="6061-T6, 1/2 in." if name == "head_plate" else label, mass_kg=round(m, 2),
                              holes=len(H[name]), hole_diameters_mm=sorted({d for _, _, d in H[name]}), holes_in_dxf=len(circles),
                              thinnest_ligament_mm=lig[name][0], at_uv=lig[name][1:],
                              holes_used=used.get(name, len(H[name])))
            print(key, name, info[name], flush=True)
        for i, a in enumerate(angles(lay, tw)):
            asm.add(a, name=f"angle_{i:02d}", color=cq.Color(0.55, 0.6, 0.7))
        asm.save(str(out / f"portal_{key}.step"))
        n = {k: len(v) for k, v in lay.items()}
        (out / "holes.json").write_text(json.dumps(dict(
            set=key, walls=label, wall_thickness_mm=tw, head_plate="6061-T6, 1/2 in.",
            frame="FT-1 (ft_model): lens axis at (0, -30), bench top at z -272.6; (u, v) is (y, z) on a side wall, (x, z) "
                  "on the back wall and front frame, (x, y) on the head plate",
            angles=dict(n, total=sum(n.values()), section="2 x 2 x 1/4 in. 6061 angle", length_mm=F.ANG_L,
                        foot_length_mm=sorted({a.get("l", F.ANG_L) for a in lay["foot"]}),
                        holes=(f"two a leg, 28 mm from the heel, at +-{pitch(F.ANG_L):.0f} mm from the middle "
                               f"(+-{pitch(min(a.get('l', F.ANG_L) for a in lay['foot'])):.0f} mm on the foot angles), "
                               f"{HOLE_ANGLE:.0f} mm, drilled at BYU from one jig a length")),
            plates=info, total_mass_kg=round(sum(v["mass_kg"] for v in info.values()), 1),
            hole_rule=("every plate hole is M8 x 1.25, tapped by SendCutSend (drawn 6.96 mm); screws go in from the angle's side "
                       "and stop inside the plate (M8 x 16 into 3/8 in. aluminum, M8 x 14 into 1/4 in. steel, M8 x 20 into the "
                       "1/2 in. head plate, each with a 1.6 mm washer), so an angle on the plate's other face is never in the way"),
            layout=lay,
            holes={k: [[round(u, 2), round(v, 2), d] for u, v, d in h] for k, h in H.items()}), indent=1))


def main():
    what = sys.argv[1] if len(sys.argv) > 1 else "drilled"
    if what == "outlines":
        outlines()
    else:
        drilled()


if __name__ == "__main__":
    main()
