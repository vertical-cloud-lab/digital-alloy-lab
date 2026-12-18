"""Build FT-1 (ft_model.build, with ft_electrical's cabinet, stand, PC and harnesses) and cache what the scan
controller's enclosure is placed against and checked for clashes: every part's name, color and solid, as one STEP in
the scratch folder ($SCX_SCRATCH, default /tmp/scx) and a JSON of names and bounding boxes. The makers' CAD cache is
switched off, as ft_electrical.step() does, so nothing vendor-licensed ends up in the cache.

    python ft1_context.py            # ~1-3 min; writes $SCX_SCRATCH/ft1_context.step and out/ft1_context.json
"""
from __future__ import annotations

import json
import os
import pathlib
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
CAD = HERE.parents[2] / "cad"                                     # desktop-lpbf/fast-track/cad
sys.path.insert(0, str(CAD))
sys.path.insert(0, str(CAD.parents[1] / "cad"))                    # desktop-lpbf/cad (vendor package)
SCRATCH = pathlib.Path(os.environ.get("SCX_SCRATCH", "/tmp/scx"))


def main(state="FT-1"):
    t0 = time.time()
    import ft_electrical as E                                       # noqa: F401  (ft_model imports it by name)
    from vendor.electronics import vendor_cad as VC
    VC.ENABLED = False
    VC._MEM.clear()
    import ft_model as M
    parts = M.build(state)
    print(f"built {len(parts)} parts in {time.time() - t0:.0f} s", flush=True)
    SCRATCH.mkdir(parents=True, exist_ok=True)
    rows = []
    for p in parts:
        bb = p.shape.BoundingBox()
        rows.append(dict(name=p.name, color=getattr(p, "color", ""), pid=getattr(p, "pid", ""),
                         bbox=[round(v, 2) for v in (bb.xmin, bb.ymin, bb.zmin, bb.xmax, bb.ymax, bb.zmax)]))
    (HERE / "out").mkdir(exist_ok=True)
    json.dump(dict(state=state, n=len(rows), parts=rows), open(HERE / "out" / "ft1_context.json", "w"), indent=1)
    M.to_assembly(parts, f"ft1_context_{state.replace('-', '_')}").export(str(SCRATCH / "ft1_context.step"))
    print(f"wrote {SCRATCH / 'ft1_context.step'} and out/ft1_context.json in {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    main(*(sys.argv[1:] or []))
