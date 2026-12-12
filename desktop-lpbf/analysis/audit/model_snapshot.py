"""Snapshot of the low-profile model (cad/lpbf_low.py): one row per part with its name, bounding box, volume, centre,
mass, material, BOM line and motion group, so that two versions of the model can be compared part by part
(analysis/audit/model_diff.py).

Run:  python desktop-lpbf/analysis/audit/model_snapshot.py OUT.json [MODULE [RESERVOIR]] [--monitoring] [--cad DIR]
"""
from __future__ import annotations

import inspect
import json
import pathlib
import sys
import time

args = [a for a in sys.argv[1:] if not a.startswith("--")]
flags = [a for a in sys.argv[1:] if a.startswith("--")]
cad = pathlib.Path(__file__).resolve().parent.parent.parent / "cad"
for f in flags:
    if f.startswith("--cad="):
        cad = pathlib.Path(f.split("=", 1)[1]).resolve()
sys.path.insert(0, str(cad))
import lpbf_low as M  # noqa: E402


def main():
    out = pathlib.Path(args[0])
    module = args[1] if len(args) > 1 else "M50"
    reservoir = args[2] if len(args) > 2 else None
    kw = dict(module=module, reservoir=reservoir)
    mon = "--monitoring" in flags
    if "monitoring" in inspect.signature(M.build).parameters:
        kw["monitoring"] = mon
    elif mon:
        raise SystemExit("this model has no monitoring option")
    t0 = time.time()
    parts = M.build(**kw)
    rows, seen = [], {}
    for p in parts:
        k = seen.get(p.name, 0)
        seen[p.name] = k + 1
        bb = p.shape.BoundingBox()
        c = p.shape.Center()
        vol = p.shape.Volume()
        mass = p.mass_kg if p.mass_kg is not None else vol * 1e-9 * M.MAT[p.mat]["rho"]
        rows.append(dict(key=p.name if k == 0 else f"{p.name} #{k + 1}", name=p.name, module=p.module, group=p.group, bom=p.bom, mcm=p.mcm, mat=p.mat,
                         context="context" in p.tags, step=p.step,
                         bbox=[round(v, 3) for v in (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)],
                         centre=[round(c.x, 3), round(c.y, 3), round(c.z, 3)], volume_mm3=round(vol, 2), mass_kg=round(mass, 4),
                         mass_basis="catalogue/estimate" if p.mass_kg is not None else "volume x density"))
    real = [r for r in rows if not r["context"]]
    zs = [r["bbox"][5] for r in real]
    snap = dict(module=module, reservoir=reservoir or M.MP.MODULES[module]["reservoir"], monitoring=mon, n_parts=len(rows), n_parts_no_context=len(real),
                mass_kg=round(sum(r["mass_kg"] for r in real), 2), top_z_mm=round(max(zs), 2), z_tray_mm=getattr(M, "Z_TRAY", None),
                build_s=round(time.time() - t0, 1), parts=rows)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(snap, indent=1))
    print(f"{out}: {len(rows)} parts ({len(real)} without context), {snap['mass_kg']} kg, top z {snap['top_z_mm']} mm, built in {snap['build_s']} s")


if __name__ == "__main__":
    main()
