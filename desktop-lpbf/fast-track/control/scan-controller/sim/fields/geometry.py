"""Extract FT-1's layout for the interference model (issue 551).

Builds FT-1 from the fast-track CAD (cad/ft_model.build("FT-1")), records every cable's route as ft_electrical.cable()
draws it (by wrapping the geometry module's route()), and writes every part's bounding box and the cable polylines to
out/ft1_layout.json. World frame as ft_model: mm, origin at the powder plane's center, +x the recoat direction, +y to
the back, +z up.

    nice -n 10 /tmp/venv312/bin/python geometry.py
"""
import json
import pathlib
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
FT = HERE.parents[3]                       # desktop-lpbf/fast-track
CAD = FT / "cad"
sys.path.insert(0, str(CAD))
sys.path.insert(0, str(FT.parent / "cad"))

import ft_electrical as E  # noqa: E402

ROUTES = []
_orig_route = E.G.route


def _route(pts, d, r, *a, **k):
    rt = _orig_route(pts, d, r, *a, **k)
    ROUTES.append(dict(pts=[[float(c) for c in (p.toTuple() if hasattr(p, "toTuple") else p)] for p in pts],
                       d=float(d), r=float(r), length=float(getattr(rt, "length", 0.0))))
    return rt


E.G.route = _route
_orig_cable = E.cable


def _cable(out, key, a, b, way, name=None, ends=("", ""), free_end=None):
    n0 = len(ROUTES)
    rt = _orig_cable(out, key, a, b, way, name=name, ends=ends, free_end=free_end)
    if len(ROUTES) > n0:
        ROUTES[-1].update(key=key, name=name or E.CABLE[key]["what"], ends=list(ends))
    return rt


E.cable = _cable
sys.modules["ft_electrical"] = E
import ft_model as M  # noqa: E402

t0 = time.time()
parts = M.build("FT-1")
print(f"built FT-1: {len(parts)} parts in {time.time() - t0:.0f} s", flush=True)
boxes = []
for p in parts:
    try:
        bb = p.shape.BoundingBox()
    except Exception as e:  # noqa: BLE001
        continue
    boxes.append(dict(name=p.name, pid=getattr(p, "pid", ""), sub=getattr(p, "sub", ""), group=getattr(p, "group", ""),
                      bbox=[round(bb.xmin, 1), round(bb.ymin, 1), round(bb.zmin, 1),
                            round(bb.xmax, 1), round(bb.ymax, 1), round(bb.zmax, 1)]))
consts = dict(CAB_X=E.CAB_X, CAB_Y0=E.CAB_Y0, CAB_Z=E.CAB_Z, CW=E.CW, CH=E.CH, CD=E.CD, PC_X0=E.PC_X0, PC_Y0=E.PC_Y0,
              bench_z=M.P["bench_z"], laser_at=list(M.P.get("laser_at", [])), GLANDS={k: list(map(str, v)) for k, v in
                                                                                       E.GLANDS.items()})
out = dict(source="cad/ft_model.build('FT-1') with cad/ft_electrical.py (issue 551, extracted by sim/fields/geometry.py)",
           frame="world mm: origin at the powder plane's center, +x recoat, +y back, +z up",
           consts=consts, cables=[r for r in ROUTES if "key" in r], other_routes=[r for r in ROUTES if "key" not in r],
           parts=boxes)
(HERE / "out").mkdir(exist_ok=True)
(HERE / "out" / "ft1_layout.json").write_text(json.dumps(out, indent=1))
print(f"wrote out/ft1_layout.json: {len(boxes)} parts, {len(out['cables'])} cables ({time.time() - t0:.0f} s)")
