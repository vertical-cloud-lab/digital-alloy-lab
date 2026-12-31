"""The catalog cup's clearances on byu-vcl's refined atomizer (repowder_ref.py's pin), for running it by hand.

    python robot/catalog/refined_check.py     # writes robot/catalog/out/refined_check.md and refined_check.json

The cup is cad_k.py's, unchanged (the P109688 adapter, the upper gasket and clamp, the spool, the lower gasket and
clamp, the end cap), hung from the cone's measured sealing face: its CAD frame's z + 244 puts the face at 246 above
the concrete (Audrey, Dec 29), where cad_k.py's fit.md uses Gage's 240. The machine is scene3d.py's: the refined
model's cone, flange, side port, couplings, handles, base frame and cabinet, this PR's hose loop and the refined
second hose, and Audrey's stay-out zone (Dec 30: everything right of the couplings' nearest edge, 65.97 from the axis,
from the couplings down to the floor).

Distances are between surface samples about 1 mm apart, so read them to about +-1 mm. cad_k.py's own checks (the
support, the robot's way out) are not repeated here: this is for the cup on and off by hand.
"""

import json
import sys
from pathlib import Path

import numpy as np
import trimesh
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
ROBOT = HERE.parent
for p_ in (ROBOT.parent, ROBOT.parent / "cad", ROBOT, HERE):
    if str(p_) not in sys.path:
        sys.path.insert(0, str(p_))
import cad_k as CK  # noqa: E402
import params_k as K  # noqa: E402
import scene3d as S  # noqa: E402

OUT = HERE / "out"
DZ = S.DZ                      # CAD frame (z 0 at the joint's mid-plane) -> Mark A frame: 244
SPACING = 1.0                  # mm between surface samples


def tri(shape, z=DZ):
    s = shape.val() if hasattr(shape, "val") else shape
    v, f = s.tessellate(0.1, 0.2)
    m = trimesh.Trimesh(np.array([(p.x, p.y, p.z) for p in v]), np.array(f), process=True)
    m.apply_translation((0, 0, z))
    return m


def from_pv(mesh):
    m = mesh.copy()
    m.clear_data()
    m = m.triangulate()
    faces = m.faces.reshape(-1, 4)[:, 1:]
    return trimesh.Trimesh(np.asarray(m.points), faces, process=True)


def samples(m):
    n = int(max(2000, min(400000, m.area / SPACING ** 2)))
    pts, _ = trimesh.sample.sample_surface_even(m, n) if n < 60000 else trimesh.sample.sample_surface(m, n)
    return np.vstack([pts, m.vertices])


def gap(a_pts, b_tree):
    d, i = b_tree.query(a_pts, k=1)
    k = int(np.argmin(d))
    return float(d[k]), a_pts[k]


def main():
    cup = [(n, tri(s)) for n, s, col, mt in CK.cup_parts()]
    pot_names = {n for n, s, col, mt in CK.pot_parts()}
    mach = {}
    for p in S.machine(cup=False):
        if p.key in ("cone", "cone_flange", "side_port", "couplings", "hoses", "handles", "rails", "feet", "cabinet",
                     "chamber", "door", "tower", "cable"):
            mach.setdefault(p.key, []).append(from_pv(p.mesh))
    mach = {k: trimesh.util.concatenate(v) for k, v in mach.items()}
    # only the region the cup and its way out can reach: x -520 to 260, y -450 to 250, z up to 300
    lo, hi = np.array((-520.0, -450.0, -10.0)), np.array((260.0, 250.0, 300.0))
    trees = {}
    for k, m in mach.items():
        pts = samples(m)
        pts = pts[np.all((pts >= lo) & (pts <= hi), axis=1)]
        if len(pts):
            trees[k] = cKDTree(pts)
    cup_pts = {n: samples(m) for n, m in cup}

    res = dict(model=S.RW.SHA, face_z=S.FACE, rows=[], stay_out=[], removal=[])
    # the floor
    low = min(m.bounds[0][2] for n, m in cup)
    cap = next(m for n, m in cup if n.startswith("end cap"))
    lower = next(m for n, m in cup if n.startswith("lower clamp"))
    res["floor"] = {"cap_bottom": round(cap.bounds[0][2], 1), "lower_clamp": round(lower.bounds[0][2], 1),
                    "lowest": round(low, 1), "at_240": {"cap_bottom": round(cap.bounds[0][2] - 6, 1),
                                                        "lower_clamp": round(lower.bounds[0][2] - 6, 1)}}
    # each cup part to each machine group
    for n, pts in cup_pts.items():
        for k, t in trees.items():
            d, p = gap(pts, t)
            res["rows"].append(dict(part=n, machine=k, gap=round(d, 1), at=[round(float(v), 1) for v in p]))
    # the stay-out zone: right of x 65.97 from the couplings' top down to the floor, chamber front to cabinet front
    z1 = S.STAY_OUT["z1"]
    for n, m in cup:
        v = m.vertices[(m.vertices[:, 2] <= z1)]
        res["stay_out"].append(dict(part=n, max_x=round(float(v[:, 0].max()), 1),
                                    margin=round(S.STAY_OUT["x0"] - float(v[:, 0].max()), 1)))
    # by hand: the upper clamp off, the pot drops until the gasket's bead is out of the adapter's groove (K.DROP), then
    # slides out toward the operator (-y) or to the left (-x); the adapter stays on the cone
    pot = np.vstack([cup_pts[n] for n, m in cup if n in pot_names or n.startswith("upper gasket")])
    pot = pot[np.random.default_rng(0).choice(len(pot), min(len(pot), 80000), replace=False)]
    adapter = next(m for n, m in cup if n.startswith("P109688"))
    statics = dict(trees)
    statics["adapter"] = cKDTree(samples(adapter))
    for direction, vec in (("front (-y)", (0, -1, 0)), ("left (-x)", (-1, 0, 0))):
        for s in range(0, 301, 20):
            off = np.array(vec, float) * s + np.array((0.0, 0.0, -K.DROP))
            row = dict(direction=direction, slide=s)
            for k, t in statics.items():
                row[k] = round(gap(pot + off, t)[0], 1)
            row["floor"] = round(float((pot + off)[:, 2].min()), 1)
            res["removal"].append(row)

    OUT.mkdir(exist_ok=True)
    (OUT / "refined_check.json").write_text(json.dumps(res, indent=1) + "\n")
    write_md(res)
    print((OUT / "refined_check.md").relative_to(ROBOT.parent.parent))


def write_md(res):
    L = []
    w = L.append
    fl = res["floor"]
    w("# The catalog cup on byu-vcl's refined atomizer, by hand\n")
    w(f"Written by `robot/catalog/refined_check.py`. The cup is `cad_k.py`'s, unchanged, hung from the cone's sealing "
      f"face at the measured {res['face_z']:.0f} mm above the concrete; the machine is byu-vcl's refined model "
      f"(`{res['model'][:7]}`) with this PR's hose loop and Audrey's stay-out zone, as `robot/scene3d.py` draws it. "
      "Distances between surface samples about 1 mm apart: read them to about ±1 mm.\n")
    w("## Under the cup\n")
    w("| | at 246 (measured) | at 240 (Gage, `fit.md`) |")
    w("|---|---:|---:|")
    w(f"| end cap's bottom above the concrete | {fl['cap_bottom']:.1f} | {fl['at_240']['cap_bottom']:.1f} |")
    w(f"| lower clamp's band (the lowest point) | {fl['lower_clamp']:.1f} | {fl['at_240']['lower_clamp']:.1f} |")
    w("")
    w("## Closest machine part to each cup part (seated)\n")
    w("| Cup part | Closest | Gap | Where (x, y, z) |")
    w("|---|---|---:|---|")
    by = {}
    for r in res["rows"]:
        if r["part"] not in by or r["gap"] < by[r["part"]]["gap"]:
            by[r["part"]] = r
    for n, r in by.items():
        w(f"| {n} | {r['machine']} | {r['gap']:.1f} | ({r['at'][0]:.0f}, {r['at'][1]:.0f}, {r['at'][2]:.0f}) |")
    w("")
    w("| Pair | Gap |")
    w("|---|---:|")
    for part, mk, label in (("P109688 adapter", "couplings", "adapter to the couplings"),
                            ("upper clamp", "couplings", "upper clamp to the couplings"),
                            ("upper clamp", "hoses", "upper clamp to the hoses"),
                            ("lower clamp", "hoses", "lower clamp to the hoses"),
                            ("spool", "hoses", "spool to the hoses"),
                            ("P109688 adapter", "side_port", "adapter to the side port"),
                            ("P109688 adapter", "cone_flange", "adapter to the cone's flange (the KF ring and clamp "
                                                               "between)"),
                            ("upper clamp", "rails", "upper clamp to the base frame")):
        g = min((r["gap"] for r in res["rows"] if r["part"].startswith(part) and r["machine"] == mk), default=float("nan"))
        w(f"| {label} | {g:.1f} |")
    w("")
    w("The cone's handles hang to 89 mm above the face (Audrey, Dec 29), so nothing of the cup comes near them. The "
      "closest points on both 3 in clamps are their hinge blocks, at x 60 toward the hoses (the wing nut and the "
      "toggle's lever point left, 180°): the hinge is modeled, not measured, so check the real clamps' hinges against "
      "the 66 mm line when they arrive.\n")
    w("## The stay-out zone (right of 65.97, the couplings down to the floor)\n")
    w("| Cup part | Farthest right, x | Margin to 65.97 |")
    w("|---|---:|---:|")
    for r in res["stay_out"]:
        w(f"| {r['part']} | {r['max_x']:.1f} | {r['margin']:.1f} |")
    w("")
    w("## Taking the pot off by hand\n")
    w(f"The upper clamp off, the pot dropped {K.DROP:.0f} mm (the gasket's bead out of the adapter's groove, as "
      "`cad_k.py` does it), then slid out 300 mm; the closest gap over the slide, to each part:\n")
    keys = [k for k in res["removal"][0] if k not in ("direction", "slide")]
    w("| Slide | " + " | ".join(keys) + " |")
    w("|---|" + "---:|" * len(keys))
    for d in ("front (-y)", "left (-x)"):
        rows = [r for r in res["removal"] if r["direction"] == d]
        w(f"| {d} | " + " | ".join(f"{min(r[k] for r in rows):.1f}" for k in keys) + " |")
    w("")
    (OUT / "refined_check.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
