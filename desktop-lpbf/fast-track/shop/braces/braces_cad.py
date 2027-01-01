"""Decision 18 in the CAD model: the portal braces as cad/ft_model.py draws them (gantry variants g5 to g5c), their
cut lengths, and what they come near: clashes with FT-1's parts, the Wiegmann box and its lid swinging open (the
maker's STEP, placed by shop/box-feet/feet_geom.py), the front gap the hands reach in through, and the nearest parts
(scan head, lens, fiber, cabinet, cables).

    g5   decision 18 as decided: g4b's two diagonals (front -240 -> 140, back 185 -> 255 on the posts' axes), on 80/20
         14014 pivots at both ends, cut square and tapped M8 in 117 EB like the side diagonals
    g5m  g5 with the front diagonal mirrored (140 -> -240: high on the left post, clear of the lid switch); on the list
    g5b  the stiffer layout for about the same money: the front diagonal only, and the back knees 80/20 30-2570 45 degree
         supports (320 mm) in place of the 120 mm pivoted knees
    g5c  g5b fixed after this check: the front diagonal mirrored (140 -> -240, high on the left post, clear of the lid
         switch), and only the back right knee a 30-2570 (the left one would touch MK-09); the back left stays pivoted

    python braces_cad.py [gantry ...]   ->  out/braces_cad.json (merged per gantry; about 5 minutes each)
"""
import json
import math
import pathlib
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
FT = HERE.parents[1]
sys.path.insert(0, str(FT / "cad"))
sys.path.insert(0, str(FT / "shop" / "box-feet"))

import cadquery as cq  # noqa: E402
import fcl  # noqa: E402
import numpy as np  # noqa: E402

import ft_model as M  # noqa: E402
import ft_checks as C  # noqa: E402
import ef_tslot as EFT  # noqa: E402
import feet_geom as G  # noqa: E402

sys.path.insert(0, str(FT / "fab"))
import parts  # noqa: E402,F401  (fab/parts.py refuses any gantry but g3, and build() imports it lazily: load it first)

OUT = HERE / "out"
OUT.mkdir(exist_ok=True)
P = M.P
V = cq.Vector
VARIANTS = tuple(f"four_post_braced_front_g5{v}" for v in ("", "m", "b", "c"))
NEW_PARTS = ("Gantry portal diagonals (decision 18", "Gantry knee braces, back (g5", "Back knee brace screws (g5",
             "Back knee brace T-nuts (g5")
PIVOT_PARTS = ("Brace pivots: ", "Brace pivot screws: ", "Brace pivot T-nuts: ")


def geometry():
    """The frame's numbers, by the same formulas as ft_model.build()."""
    xc, yc = P["deck_c"]
    h = 15.0
    ry = (yc - P["rail_dy"], yc + P["rail_dy"])
    ux = (xc - 260.0, xc + 260.0)
    hp = P["post"] / 2
    y_f = ry[0] - h - P["front_post_gap"] - hp
    z_beam = M.levels("FT-1")["head_bot"] + 90.0
    return dict(xc=xc, yc=yc, h=h, ry=ry, ux=ux, hp=hp, y_f=y_f, z_beam=z_beam)


def diagonals(gantry):
    """Each portal diagonal: where its center line meets the posts' faces, the 14014s (as ft_model draws them) and the
    square-cut length between the pivots' end plates."""
    g = geometry()
    ux, hp = g["ux"], g["hp"]
    out = []
    for side, zl, zr in P["portal_diag"][gantry]:
        yd = g["y_f"] if side == "front" else g["ry"][1]
        zx = lambda x: zl + (x - ux[0]) / (ux[1] - ux[0]) * (zr - zl)  # noqa: E731
        qa, qb = (ux[0] + hp, yd, zx(ux[0] + hp)), (ux[1] - hp, yd, zx(ux[1] - hp))
        da = (V(*qb) - V(*qa)).normalized()
        ends, hw, pins = [], [], []
        for q_, n_, d_ in ((qa, (1, 0, 0), da), (qb, (-1, 0, 0), -da)):
            pj, sc_, nt_, e_ = EFT.pivot_14014(q_, n_, d_, (0, 0, 1), 45)
            pin = V(*q_) + d_ * ((EFT.PIVOT["F"] / 2) / d_.dot(V(*n_)))
            hw.append((pj, sc_, nt_))
            ends.append(e_)
            pins.append((round(pin.x, 2), round(pin.y, 2), round(pin.z, 2)))
        L = (V(*ends[1]) - V(*ends[0])).Length
        out.append(dict(side=side, z_left_axis=zl, z_right_axis=zr, y=round(yd, 2),
                        face_points=[[round(v, 2) for v in qa], [round(v, 2) for v in qb]],
                        center_line_between_faces_mm=round((V(*qb) - V(*qa)).Length, 2),
                        angle_from_horizontal_deg=round(math.degrees(math.atan2(qb[2] - qa[2], qb[0] - qa[0])), 2),
                        pins=pins, square_cut_length_mm=round(L, 1), _hw=hw, _ends=ends))
    return out


def to_part(name, shapes, color="alu_dark"):
    shp = shapes if isinstance(shapes, cq.Shape) else cq.Compound.makeCompound(list(shapes))
    return M.Part(name, shp, M.C[color] if color in M.C else color, "E4", "frame")


def strip(part, new_solids):
    """A combined pivot part without decision 18's own pivots (they are checked as separate parts)."""
    cents = [s.Center() for s in new_solids]
    keep = [s for s in part.shape.Solids() if min((s.Center() - c).Length for c in cents) > 0.5]
    return M.Part(part.name + " [the side diagonals' and back knees' only]", cq.Compound.makeCompound(keep), part.color,
                  part.pid, part.sub)


def bvh(v, f):
    m = fcl.BVHModel()
    m.beginModel(len(v), len(f))
    m.addSubModel(v, f)
    m.endModel()
    return fcl.CollisionObject(m, fcl.Transform())


def dist(a, b):
    return fcl.distance(a, b, fcl.DistanceRequest(), fcl.DistanceResult())


def wiegmann():
    """The Wiegmann's body (model frame, one mesh per solid) and its lid parts (box frame, rotated per angle)."""
    S = G.read_step_solids(G.box_step())
    T = G.trsf_box_to_model()
    lid_ids = (G.SOLIDS["lid"], G.SOLIDS["gasket"], G.SOLIDS["lid_stud"])
    names = {v: k for k, v in G.SOLIDS.items() if isinstance(v, int)}
    for k, v in G.SOLIDS.items():
        if isinstance(v, tuple):
            for i in v:
                names[i] = k
    body = {i: G.to_mesh(G.transform(s, T), tol=0.3) for i, s in enumerate(S) if i not in lid_ids}
    lid = [G.to_mesh(S[i], tol=0.3) for i in lid_ids]
    (px, _, pz), _ = G.HINGE_AXIS

    def lid_mesh(deg):
        a = math.radians(-deg)
        vs, fs, off = [], [], 0
        for v, f in lid:
            x, z = v[:, 0] - px, v[:, 2] - pz
            vv = np.c_[x * math.cos(a) + z * math.sin(a) + px, v[:, 1], -x * math.sin(a) + z * math.cos(a) + pz]
            vs.append(np.c_[vv[:, 1] + G.XC, -vv[:, 0] + G.YC, vv[:, 2] + G.UNDER + G.FOOT["t"]])
            fs.append(f + off)
            off += len(v)
        return np.vstack(vs), np.vstack(fs)
    return body, names, lid_mesh


def run(gantry, W):
    P["gantry"] = gantry
    t0 = time.time()
    parts = M.build("FT-1")
    print(f"{gantry}: built {len(parts)} parts in {time.time() - t0:.0f} s", flush=True)
    dg = diagonals(gantry)
    new = [p for p in parts if p.name.startswith(NEW_PARTS)]
    new_solids = []
    for d in dg:
        for e, (pj, sc, nt) in zip(("left", "right"), d["_hw"]):
            tag = f"(portal diagonal, {d['side']}, {e} end)"
            new += [to_part(f"Brace pivots {tag}", pj), to_part(f"Brace pivot screws {tag}", sc, "ss_dark"),
                    to_part(f"Brace pivot T-nuts {tag}", nt, "ss_dark")]
            new_solids += list(pj.Solids()) + [s for x in sc for s in x.Solids()] + [s for x in nt for s in x.Solids()]
    others = []
    for p in parts:
        if p.name.startswith(NEW_PARTS):
            continue
        if p.name.startswith(PIVOT_PARTS) and new_solids:
            p = strip(p, new_solids)
        others.append(p)
    # screen with meshes (python-fcl), then exact B-rep intersections only where the meshes come within 0.5 mm
    mesh = {}

    def obj(p):
        if id(p) not in mesh:
            v, f = G.to_mesh(p.shape.wrapped, tol=0.3)
            mesh[id(p)] = bvh(v, f) if len(f) else None
        return mesh[id(p)]
    bb = {id(p): p.shape.BoundingBox() for p in new + others}
    clashes, contacts, near = [], [], []
    for i, a in enumerate(new):
        for b in new[i + 1:] + others:
            if not C.bb_overlap(bb[id(a)], bb[id(b)], pad=80.0):
                continue
            oa, ob = obj(a), obj(b)
            if oa is None or ob is None:
                continue
            dd = dist(oa, ob)
            if b in others and not a.name.startswith(("Brace pivot screws", "Brace pivot T-nuts", "Back knee brace screws",
                                                      "Back knee brace T-nuts")):
                near.append(dict(new=a.name, part=b.name, gap_mm=round(max(dd, 0.0), 1)))
            if dd > 0.5:
                continue
            v = C.common_volume(a.shape, b.shape)
            if not (v > C.VOL_TOL or v != v):
                continue
            why = C.joint(a.name, b.name)
            row = dict(a=a.name, b=b.name, volume_mm3=round(v, 1) if v == v else "OCC failed")
            (contacts if why else clashes).append({**row, **({"why": why} if why else {})})
    near.sort(key=lambda r: r["gap_mm"])
    # the Wiegmann (the real box; FT-1's model still draws the Saginaw): body static, lid swung 0 to 100 degrees
    body, names, lid_mesh = W
    newm = [o for o in (obj(p) for p in new) if o is not None]
    body_gap = {}
    for i, (v, f) in body.items():
        o = bvh(v, f)
        body_gap[f"{names.get(i, 'solid')} {i}"] = round(min(dist(o, n_) for n_ in newm), 1)
    sweep, first = {}, None
    for deg in range(0, 101):
        lo = bvh(*lid_mesh(deg))
        dmin = min(dist(lo, n_) for n_ in newm)
        if deg in (0, 10, 20, 21, 24, 25, 30, 45, 60, 76, 90, 100):
            sweep[deg] = round(dmin, 1)
        if first is None and dmin <= 0.5:
            first = deg
    # the front gap: the front diagonal's top across the box's opening, against the Wiegmann's rim
    g = geometry()
    rim = G.to_model(0.0, 0.0, 223.55)[2]
    gap = []
    for d in dg:
        if d["side"] != "front":
            continue
        (xa, _, za), (xb, _, zb) = d["face_points"]
        s = (zb - za) / (xb - xa)
        half = 15.0 * math.sqrt(1 + s * s)
        for lab, x in (("box left wall", g["xc"] - G.HALF_L + G.WALL), ("plate", 0.0),
                       ("box right wall", g["xc"] + G.HALF_L - G.WALL)):
            zc = za + (x - xa) * s
            gap.append(dict(at=lab, x=round(x, 1), top_z=round(zc + half, 1), rim_z=round(rim, 1),
                            below_rim_by_mm=round(rim - (zc + half), 1)))
    res = dict(gantry=gantry, n_parts=len(parts), new_parts=[p.name for p in new],
               diagonals=[{k: v for k, v in d.items() if not k.startswith("_")} for d in dg],
               clashes=clashes, contacts=contacts, nearest=near[:40],
               wiegmann=dict(body_nearest=dict(sorted(body_gap.items(), key=lambda kv: kv[1])[:6]),
                             lid_gap_by_angle_deg=sweep, lid_first_contact_deg=first,
                             note="the lid swings about its continuous hinge; MK-10c's check stops it at 24.5 deg "
                                  "(the hasp against MK-10c), 21 needed"),
               front_gap=gap, runtime_s=round(time.time() - t0))
    print(f"{gantry}: {len(clashes)} clashes, {len(contacts)} designed contacts; nearest "
          f"{[(r['new'][:40], r['part'][:50], r['gap_mm']) for r in near[:8]]}; Wiegmann body "
          f"{res['wiegmann']['body_nearest']}; lid first contact {first} deg, gaps {sweep}; front gap {gap} "
          f"({time.time() - t0:.0f} s)", flush=True)
    return res


if __name__ == "__main__":
    W = wiegmann()
    f_ = OUT / "braces_cad.json"
    for gname in (sys.argv[1:] or VARIANTS):
        res = run(gname, W)
        out = json.load(open(f_)) if f_.exists() else {}         # re-read: another run may have written meanwhile
        out[gname] = res
        json.dump(dict(sorted(out.items())), open(f_, "w"), indent=1, default=str)
