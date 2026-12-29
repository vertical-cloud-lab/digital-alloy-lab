"""The maker's STEP of the Wiegmann SSN4161208, measured, and PR 504's box holes tested against it.

    python -I wiegmann_step.py <SSN4161208.step> <PR 504's shop/programs/out/box-holes.json> <out.json>

The STEP is AutomationDirect's public download
(https://cdn.automationdirect.com/static/drawings/3d/step/ssn4161208.step, sha256 6d8ed7ee...6384f, read
2026-12-29). It is a vendor file: it stays under /tmp and is not committed. The repo's Dec 12 chamber study
(desktop-lpbf/pareto/chamber/sim/fit_checks.py) used the same file; this script does not import that code.

STEP frame: x across the 12 in. width (hinge at -x, clamps and hasp at +x), y along the 16 in. length, z up from
the outside of the back. FT-1's model frame (cad/ft_model.py): the box's length along x about x = -28.0, its width
along y about y = 45.0 with the latch (here clamp) side at -y, and the outside of the back at z = -64.605. So
model x = -28.0 +- STEP y (the Wiegmann is symmetric end to end), model y = 45.0 - STEP x, model z = STEP z - 64.605.
"""
import json
import sys

import cadquery as cq
from OCP.BRepAdaptor import BRepAdaptor_Surface

SAG = dict(LID_IN=226.52, door_out=230.33, wall=1.905, collar_top=12.7, stud_top=28.57, studs=(184.15, 285.75),
           opening=(241.3, 342.9), door=(295.28, 393.7))     # cad/vendor/enclosure-frame/ef_saginaw.py, PR 294 85ef3962
XC, YC, Z0 = -28.0, 45.0, -64.605


def bb(s):
    b = s.BoundingBox()
    return dict(x=[round(b.xmin, 2), round(b.xmax, 2)], y=[round(b.ymin, 2), round(b.ymax, 2)],
                z=[round(b.zmin, 2), round(b.zmax, 2)])


def cyls(s):
    out = []
    for f in s.Faces():
        if f.geomType() == "CYLINDER":
            ad = BRepAdaptor_Surface(f.wrapped).Cylinder()
            b = f.BoundingBox()
            out.append(dict(d=round(2 * ad.Radius(), 2), axis_z=abs(ad.Axis().Direction().Z()) > 0.99,
                            at=[round(ad.Location().X(), 2), round(ad.Location().Y(), 2)],
                            z=[round(b.zmin, 2), round(b.zmax, 2)]))
    return out


def probe(solid, p0, p1, w=0.5):
    """The pieces of `solid` a thin bar from p0 to p1 passes through, as (min, max) along the bar's long axis."""
    ax = max(range(3), key=lambda i: abs(p1[i] - p0[i]))
    size = [max(abs(p1[i] - p0[i]), w) for i in range(3)]
    mid = [(p0[i] + p1[i]) / 2 for i in range(3)]
    bar = cq.Workplane("XY").box(*size).translate(tuple(mid)).val()
    out = []
    for q in solid.intersect(bar).Solids():
        b = q.BoundingBox()
        lo, hi = [(b.xmin, b.xmax), (b.ymin, b.ymax), (b.zmin, b.zmax)][ax]
        out.append([round(lo, 2), round(hi, 2)])
    return sorted(out)


def main():
    step, holes_json, out_path = sys.argv[1:4]
    S = cq.importers.importStep(step).solids().vals()
    by_vol = sorted(range(len(S)), key=lambda i: -S[i].Volume())
    body, door = S[by_vol[0]], S[by_vol[1]]
    B, D = bb(body), bb(door)
    feet = [bb(s) for s in S if abs(s.BoundingBox().zmax) < 0.01 and s.BoundingBox().zmin < -1]
    studs = [s for s in S if abs(s.BoundingBox().zmin - 1.88) < 0.2 and s.BoundingBox().zlen > 30]
    top = [bb(s) for s in S if s.BoundingBox().zmin > 200 and s is not door and s is not body]   # clamps, hasp, hinge, gasket

    res = dict(solids=len(S), body=B, door_pan=D)
    # walls and back, by a thin bar through each
    back = probe(body, (0, 0, -10), (0, 0, 100))
    side = probe(body, (-170, 0, 100), (170, 0, 100))
    end = probe(body, (0, -220, 100), (0, 220, 100))
    skin = probe(door, (0, 0, 190), (0, 0, 240))
    res["wall_mm"] = dict(back=round(back[0][1] - back[0][0], 2), sides=[round(b - a, 2) for a, b in side],
                          ends=[round(b - a, 2) for a, b in end], door_skin=round(skin[-1][1] - skin[-1][0], 2),
                          saginaw_model=SAG["wall"])
    floor_in = back[0][1]
    # the opening between the collar's inside faces, just under the rolled lip
    cx = probe(body, (-170, 0, 215), (170, 0, 215))
    cy = probe(body, (0, -220, 215), (0, 220, 215))
    ox = (cx[0][1], cx[-1][0])
    oy = (cy[0][1], cy[-1][0])
    res["opening"] = dict(x=list(ox), y=list(oy), size=[round(ox[1] - ox[0], 2), round(oy[1] - oy[0], 2)],
                          lip_top_z=B["z"][1], saginaw=SAG["opening"])
    res["door"] = dict(size=[round(D["x"][1] - D["x"][0], 2), round(D["y"][1] - D["y"][0], 2)], saginaw_size=SAG["door"],
                       inner_face_z=skin[-1][0], outer_face_z=skin[-1][1],
                       inner_face_above_inside_floor=round(skin[-1][0] - floor_in, 2), saginaw_LID_IN=SAG["LID_IN"],
                       lower_than_saginaw_inner=round(SAG["LID_IN"] - (skin[-1][0] - floor_in), 2),
                       lower_than_saginaw_outer=round(SAG["door_out"] - skin[-1][1], 2),
                       note="the STEP draws the gasket 2.33 mm into the collar's lip, so the built height depends on how "
                            "far the clamps compress it")
    st = []
    for s in studs:
        b = s.BoundingBox()
        c = sorted(cyls(s), key=lambda c: c["z"])
        ds = sorted({c_["d"] for c_ in c if c_["axis_z"]})
        collar = [c_ for c_ in c if c_["axis_z"] and c_["d"] > 12]
        st.append(dict(at=[round((b.xmin + b.xmax) / 2, 2), round((b.ymin + b.ymax) / 2, 2)], diameters=ds,
                       collar_top_above_floor=round(max(c_["z"][1] for c_ in collar) - floor_in, 2) if collar else None,
                       top_above_floor=round(b.zmax - floor_in, 2)))
    res["studs"] = dict(each=st, pattern=[round(2 * abs(st[0]["at"][0]), 2), round(2 * abs(st[0]["at"][1]), 2)],
                        saginaw_pattern=SAG["studs"], saginaw_collar_top=SAG["collar_top"], saginaw_top=SAG["stud_top"])
    res["feet"] = dict(each=feet, thickness=round(-min(f["z"][0] for f in feet), 2),
                       holes=sorted({(c["d"], abs(c["at"][0]), abs(c["at"][1])) for s in S
                                     if abs(s.BoundingBox().zmax) < 0.01 and s.BoundingBox().zmin < -1 for c in cyls(s)}),
                       beyond_each_end=round(max(f["y"][1] for f in feet) - B["y"][1], 2))
    res["on_the_rim"] = top
    res["back_holes"] = sorted({(c["d"], abs(c["at"][0]), abs(c["at"][1])) for c in cyls(body)
                                if c["axis_z"] and c["z"][0] < 2.5})

    # ---- PR 504's holes against it ----
    H = json.load(open(holes_json))
    sag_door = (H["box"]["door_x"], H["box"]["door_y"])
    # The door's bounding box takes in the rolled lip at the foot of its returns on three sides. The returns
    # themselves, 7.5 mm under the skin, are where an edge finder touches if it is set higher than the lip.
    zr = skin[-1][0] - 7.5
    rx = probe(door, (-170, 0, zr), (170, 0, zr))
    ry = probe(door, (0, -220, zr), (0, 220, zr))
    ret = dict(x=[rx[0][0], rx[-1][1]], y=[ry[0][0], ry[-1][1]])
    res["door"]["at_the_returns"] = dict(x=ret["x"], y=ret["y"], size=[round(ret["x"][1] - ret["x"][0], 2), round(ret["y"][1] - ret["y"][0], 2)])
    gasket = [s_ for s_ in S if abs(s_.BoundingBox().zmax - skin[-1][0]) < 0.02 and s_.BoundingBox().xlen > 200][0]
    res["door"]["gasket_bead_x_at_mid_length"] = probe(gasket, (-170, 0, skin[-1][0] - 3.5), (170, 0, skin[-1][0] - 3.5))
    lip = ([XC - D["y"][1], XC + D["y"][1]], [YC - D["x"][1], YC - D["x"][0]])
    rtn = ([XC - ret["y"][1], XC + ret["y"][1]], [YC - ret["x"][1], YC - ret["x"][0]])
    def shift(m):
        dx, dy = m[0][0] - sag_door[0][0], m[1][0] - sag_door[1][0]
        return [round(dx, 2), round(dy, 2), round((dx * dx + dy * dy) ** 0.5, 2)]
    wieg_door_model = lip
    res["door_datum"] = dict(
        saginaw_door_model=sag_door, wiegmann_door_model_over_the_lip=[[round(v, 2) for v in a] for a in lip],
        wiegmann_door_model_at_the_returns=[[round(v, 2) for v in a] for a in rtn],
        corner_shift_mm_on_the_lip=shift(lip), corner_shift_mm_on_the_returns=shift(rtn),
        note="O51001 takes its G54 from the outside of the door's returns at one corner; run from the Wiegmann door's "
             "corner, every door hole lands this far (x, y, total) from where the model wants it. Two cases: the edge "
             "taken on the rolled lip, or on the return above it")
    rows = []
    wo = dict(x=[XC - oy[1], XC - oy[0]], y=[YC - ox[1], YC - ox[0]])              # the opening in the model frame
    so = dict(x=[XC - SAG["opening"][1] / 2, XC + SAG["opening"][1] / 2], y=[YC - SAG["opening"][0] / 2, YC + SAG["opening"][0] / 2])
    for h in H["holes"]:
        c, r = h["c"], (h.get("d") or h.get("a") or 0) / 2
        row = dict(face=h["face"], name=h["name"][:70], d=h.get("d") or h.get("a"), c=[round(v, 2) for v in c])
        if h["face"] == "door":
            def edge(o):
                return round(min(c[0] - r - o["x"][0], o["x"][1] - c[0] - r, c[1] - r - o["y"][0], o["y"][1] - c[1] - r), 2)
            row["to_opening_edge_wiegmann"] = edge(wo)
            row["to_opening_edge_saginaw"] = edge(so)
            row["verdict"] = ("latch cutout: the Wiegmann has no latch" if "latch" in h["name"] else
                              "outside the Wiegmann's opening" if row["to_opening_edge_wiegmann"] < 0 else
                              "inside the opening; position must be re-referenced to the Wiegmann's door")
        elif h["face"] == "floor":
            sx, sy = YC - c[1], abs(c[0] - XC)
            hit = [f for f in feet if f["x"][0] - r <= sx <= f["x"][1] + r and f["y"][0] - r <= sy * (1 if f["y"][0] > 0 else -1) <= f["y"][1] + r]
            row["verdict"] = "under a mounting foot" if hit else "clear of the feet"
        else:
            zs = c[2] - Z0
            row["below_wall_top_mm"] = round(B["z"][1] - (B["z"][1] - 203.2) - zs - r, 2)      # the wall's top is at 203.2
            near = []
            for t in top:
                if h["face"] == "front" and t["x"][1] > 150:
                    sy = abs(c[0] - XC)
                    if t["y"][0] - r <= sy <= t["y"][1] + r or t["y"][0] - r <= -sy <= t["y"][1] + r:
                        near.append(round(t["z"][0] - zs - r, 2))
                if h["face"] in ("left", "right") and abs(t["y"][1]) > 204 or (h["face"] in ("left", "right") and abs(t["y"][0]) > 204):
                    sx = YC - c[1]
                    if t["x"][0] - r <= sx <= t["x"][1] + r:
                        near.append(round(t["z"][0] - zs - r, 2))
            row["under_a_clamp_or_hasp_by_mm"] = min(near) if near else None
            row["verdict"] = ("under a clamp or the hasp: check the fitting's body against it" if near and min(near) < 40 else
                              "wall is plain here; re-reference to the Wiegmann's walls")
        rows.append(row)
    res["pr504_holes"] = rows
    res["pr504_summary"] = {}
    for r_ in rows:
        k = f"{r_['face']}: {r_['verdict']}"
        res["pr504_summary"][k] = res["pr504_summary"].get(k, 0) + 1
    json.dump(res, open(out_path, "w"), indent=1)
    for k in ("wall_mm", "opening", "door", "studs", "door_datum", "pr504_summary", "back_holes"):
        print(k, json.dumps(res[k])[:1500])
    print("feet", json.dumps({k: v for k, v in res["feet"].items() if k != "each"}))


if __name__ == "__main__":
    main()
