#!/usr/bin/env python
"""Export FT-1's parts near the box opening as per-solid meshes for the robot-access check (issue 422).

Builds FT-1 from cad/ft_model.py (T3 plate, the carriage at the left park, the door opened to P['door_open_deg'],
21 degrees, under the gantry, open_door(); it swings free to 25, issue 493), keeps the parts whose bounding box meets the region a robot would work in, splits each
into its solids and tessellates them (0.5 mm). MuJoCo collides meshes as convex hulls, so each solid is its own
hull: posts, beams and blocks keep their shape, and a concave solid (the door with its window bore) is filled in,
which only makes the check stricter. The box body is left out here and drawn as five walls in robot_access.py,
since its hull would fill the box. Cables, hoses, labels and fasteners are left out (flexible or small).

    python ft1_meshes.py [--cache /tmp/ft1_robot]     # ~2 min; writes <cache>/manifest.json and <cache>/m*.stl
"""
import argparse
import json
import pathlib
import re
import sys
import time

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
FT = HERE.parents[1]
sys.path.insert(0, str(FT / "cad"))

REGION = ((-480.0, 320.0), (-320.0, 360.0), (-70.0, 620.0))
SKIP = re.compile(r"screw|nut|washer|bolt|rivet|label|cable|hose|lead|wire|cordset|harness|pigtail|tie|"
                  r"Saginaw SCE-16EL1208SSLP 304 box, 16 x 12 x 8 in. \(body\)|gasket|thermocouple|sticker", re.I)


def meets(bb):
    return all(bb[i] <= REGION[i][1] and bb[i + 3] >= REGION[i][0] for i in range(3))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", default="/tmp/ft1_robot")
    ap.add_argument("--hx", type=float, default=-64.0, help="hopper (carriage) position: the T3 left park")
    args = ap.parse_args()
    cache = pathlib.Path(args.cache)
    cache.mkdir(parents=True, exist_ok=True)
    import ft_model as fm
    import trimesh
    t0 = time.time()
    parts = fm.build("FT-1", bed="t3", hx=args.hx)
    parts = fm.open_door(parts, "FT-1")
    hinge = fm.door_hinge("FT-1")
    out = []
    k = 0
    for p in parts:
        b = p.shape.BoundingBox()
        bb = [b.xmin, b.ymin, b.zmin, b.xmax, b.ymax, b.zmax]
        if not meets(bb) or SKIP.search(p.name):
            continue
        for j, so in enumerate(p.shape.Solids()):
            sb = so.BoundingBox()
            if sb.DiagonalLength < 4.0:
                continue
            v, f = so.tessellate(0.5, 0.5)
            if len(f) < 4:
                continue
            V = np.array([[q.x, q.y, q.z] for q in v])
            mesh = trimesh.Trimesh(vertices=V, faces=np.array(f), process=True)
            fn = f"m{k:04d}.stl"
            mesh.export(cache / fn)
            out.append(dict(file=fn, part=p.name, group=p.group, solid=j,
                            bb=[sb.xmin, sb.ymin, sb.zmin, sb.xmax, sb.ymax, sb.zmax]))
            k += 1
    man = dict(hx=args.hx, door_open_deg=fm.P["door_open_deg"], door_hinge=list(hinge), levels={
        kk: float(vv) for kk, vv in fm.levels("FT-1").items() if isinstance(vv, (int, float))},
        box_out=list(fm.P["box_out"]), box_t=fm.P["box_t"], solids=out, build_s=round(time.time() - t0, 1))
    (cache / "manifest.json").write_text(json.dumps(man, indent=1))
    print("solids", len(out), "parts", len({o['part'] for o in out}), "s", man["build_s"])


if __name__ == "__main__":
    main()
