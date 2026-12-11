"""Check the well block's leads (mp_leads.py) among themselves: the overlaps between the bundle's own solids that are
not designed (a lead's sleeve, braid, splice and extension are one wire; the clamp's parts are one clamp). The full
interference run (ft_checks.py) counts the bundle's parts as one joint, so it does not look inside it.

    python mp_leads_check.py FT-1:d40 FT-1:t3 FT-1V FT-0     # STATE[:bed[:piston]]; prints each route's report
"""
from __future__ import annotations

import glob
import json
import os
import pathlib
import pickle
import sys
import tempfile
import time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
sys.path.insert(0, str(HERE))


def _common(a, b):
    from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
    from OCP.BRepGProp import BRepGProp
    from OCP.GProp import GProp_GProps
    ba, bb = a.BoundingBox(), b.BoundingBox()
    if (ba.xmax < bb.xmin or bb.xmax < ba.xmin or ba.ymax < bb.ymin or bb.ymax < ba.ymin or ba.zmax < bb.zmin
            or bb.zmax < ba.zmin):
        return 0.0
    g = GProp_GProps()
    BRepGProp.VolumeProperties_s(BRepAlgoAPI_Common(a.wrapped, b.wrapped).Shape(), g)
    return g.Mass()


def check(spec, tmp):
    st, bed, pist = (spec.split(":") + ["-", "-"])[:3]
    os.environ["FT_LEADS_DUMP"] = tmp
    import ft_model as M
    import mp_leads as ML
    kw = {k: v for k, v in (("bed", bed), ("piston", pist)) if v != "-"}
    for f in glob.glob(os.path.join(tmp, "*.pkl")):
        os.remove(f)
    M.build(st, **kw)
    f = glob.glob(os.path.join(tmp, "*.pkl"))[0]
    c, exits, tc_start, boxes = pickle.load(open(f, "rb"))
    out, rep = ML.build(c, exits, tc_start, boxes)
    sol = []
    for i in range(len(out["ext"])):
        sol += [(f"w{i}.sleeve", i, out["leads"][2 * i]), (f"w{i}.braid", i, out["leads"][2 * i + 1]),
                (f"w{i}.shrink", i, out["splices"][i]), (f"w{i}.ext", i, out["ext"][i])]
    sol += [(f"tc{k}", -1, s) for k, s in enumerate(out["tc"])] + [(f"clip{k}", -2, s) for k, s in enumerate(out["clip"])]
    sol = [x for x in sol if x[2] is not None]
    same_wire = {("sleeve", "braid"), ("braid", "shrink"), ("ext", "shrink"), ("shrink", "ext"), ("shrink", "braid"),
                 ("braid", "sleeve")}
    bad = []
    for a in range(len(sol)):
        for b in range(a + 1, len(sol)):
            (na, ia, sa), (nb, ib, sb) = sol[a], sol[b]
            if ia == ib and (ia < 0 or (na.split(".")[1], nb.split(".")[1]) in same_wire):
                continue
            v = _common(sa, sb)
            if v > 0.01:
                bad.append((round(v, 2), na, nb))
    rep = {k: v for k, v in rep.items() if k not in ("route", "rule")}
    return rep, sorted(bad, reverse=True)


def main():
    tmp = tempfile.mkdtemp(prefix="mp-leads-")
    for spec in sys.argv[1:] or ["FT-1:d40", "FT-1:t3", "FT-1V", "FT-0"]:
        t = time.time()
        rep, bad = check(spec, tmp)
        print(f"== {spec} ({time.time() - t:.0f} s)")
        print(json.dumps({k: rep[k] for k in ("end", "trunk_len", "warnings", "stations") if k in rep}, default=float))
        print(f"   overlaps among the bundle's own solids that are not designed: {len(bad)}", bad[:12], flush=True)


if __name__ == "__main__":
    main()
