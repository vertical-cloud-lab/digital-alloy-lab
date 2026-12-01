"""Shareable exports from the cache (run cad/build.py first).

    python cad/export.py
    writes out/stl/rocket_assembly.stl and out/stl/engine_module.stl (decimated, small enough for GitHub's
    3-D viewer) and out/step/<part>.step for the strong metal-AM candidates and the LOX aft bulkhead.

The chamber's exact STEP is ~40 MB (48 channels on a 400-point contour), so it stays in out/cache/
(gitignored); rebuild it with cad/build.py.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import cadquery as cq
import pyvista as pv

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import params as P  # noqa: E402

CACHE = P.OUT / "cache"
ENGINE = ("chamber", "injector", "igniter", "engine_bolts", "thrust_structure")


def merged(keys, target_tris):
    meshes = [pv.read(str(CACHE / f"{k}.stl")).triangulate() for k in keys]
    m = meshes[0].merge(meshes[1:]) if len(meshes) > 1 else meshes[0]
    m = m.extract_surface().triangulate()
    if m.n_cells > target_tris:
        m = m.decimate_pro(1 - target_tris / m.n_cells, preserve_topology=True)
    return m


def main():
    meta = json.loads((P.OUT / "parts.json").read_text())
    am = json.loads((P.OUT / "am_candidates.json").read_text())["rows"]
    stl = P.OUT / "stl"
    stl.mkdir(exist_ok=True)
    for f in stl.glob("*.stl"):
        f.unlink()
    merged([m["key"] for m in meta], 60000).save(str(stl / "rocket_assembly.stl"), binary=True)
    merged(list(ENGINE), 50000).save(str(stl / "engine_module.stl"), binary=True)
    step = P.OUT / "step"
    step.mkdir(exist_ok=True)
    for f in step.glob("*.step"):
        f.unlink()
    for r in am:                     # the strong candidates, plus the LOX bulkhead with its integral baffle
        if (r["verdict"] != "strong" and r["key"] != "lox_aft_bulkhead") or r["key"] == "chamber":
            continue
        sh = cq.Shape.importBrep(str(CACHE / f"{r['key']}.brep"))
        cq.exporters.export(sh, str(step / f"{r['key']}.step"))
    for f in sorted(list(stl.glob("*.stl")) + list(step.glob("*.step"))):
        print(f"{f.relative_to(P.ROOT)}  {f.stat().st_size / 1e6:.2f} MB")


if __name__ == "__main__":
    main()
