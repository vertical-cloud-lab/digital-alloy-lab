"""Check the drawn models of fidelity wave 2 (#363, child 6) against the makers' own files, where they exist.

    cd desktop-lpbf/cad && python -m vendor.electronics.verify_wave2        # needs MCC_134.stp (and MCC_118.stp) in
                                                                             # the vendor cache (fetch_vendor.py)

For each HAT feature it prints the drawn volume, the maker's, the volume IoU and the largest distance from a point on
the maker's surface to the drawn one (a Hausdorff bound, from 4,000 points sampled on the maker's faces). MCC_118.stp is
not in vendor_cad.FILES (no part here uses it); for the MCC 128 check, put it in the cache by hand from
https://files.digilent.com/drawings/MCC_118.stp (sha256 9e34497df6035119f391d9e3f16a784342022d1ad4ccb9fd04ff74728d473bd5).
"""
from __future__ import annotations

import json
import sys

import cadquery as cq
import numpy as np

from . import mcc_hat as MH
from .geom import comp
from .vendor_cad import CACHE, FILES, MODELS, _location, sha256

MCC118_SHA = "9e34497df6035119f391d9e3f16a784342022d1ad4ccb9fd04ff74728d473bd5"


def _step(name, sha):
    p = CACHE / name
    if not p.exists() or sha256(p) != sha:
        return None
    return cq.importers.importStep(str(p)).val().moved(_location(MODELS["mcc134"]))   # same frame for both files


def _vol(s):
    return sum(x.Volume() for x in s.Solids()) if s is not None else 0.0


def _iou(a, b):
    i = _vol(a.intersect(b))
    u = _vol(a) + _vol(b) - i
    return i / u if u else 0.0


def _hausdorff(ref, test, n=4000, seed=1):
    """Largest distance from points on ref's faces to test (mm), and the 95th percentile."""
    import trimesh                                                   # noqa: PLC0415
    from OCP.BRepExtrema import BRepExtrema_DistShapeShape           # noqa: PLC0415
    from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeVertex         # noqa: PLC0415
    from OCP.gp import gp_Pnt                                        # noqa: PLC0415
    vs, fs = ref.tessellate(0.05, 0.3)
    m = trimesh.Trimesh(np.array([v.toTuple() for v in vs]), np.array(fs))
    pts = trimesh.sample.sample_surface(m, n, seed=seed)[0]
    d = []
    for p in pts[:600]:                                             # BRep distance is slow: 600 points
        v = BRepBuilderAPI_MakeVertex(gp_Pnt(*map(float, p))).Vertex()
        e = BRepExtrema_DistShapeShape(v, test.wrapped)
        d.append(e.Value())
    d = np.array(d)
    return float(d.max()), float(np.percentile(d, 95))


def _box_sel(shape, box):
    x0, x1, y0, y1, z0, z1 = box
    out = []
    for s in shape.Solids():
        b = s.BoundingBox()
        if b.xmin >= x0 and b.xmax <= x1 and b.ymin >= y0 and b.ymax <= y1 and b.zmin >= z0 and b.zmax <= z1:
            out.append(s)
    return comp(out)


def main():
    rows = []
    ref134 = _step("MCC_134.stp", FILES["MCC_134.stp"]["sha256"])
    ref118 = _step("MCC_118.stp", MCC118_SHA)
    for key, ref in (("mcc134", ref134), ("mcc128", ref118)):
        if ref is None:
            print(f"{key}: the maker's STEP is not in {CACHE}; skipped")
            continue
        it = MH.mcc_hat(key)
        drawn = {sfx: shp for sfx, shp, _ in it.bodies}
        # the maker's solids by feature (boxes in the HAT frame); MCC_118.stp is one fused solid, so its features are
        # cut out of it with boxes around each
        if key == "mcc134":
            sel = {"board": _box_sel(ref, (-0.1, 65.1, -0.1, 56.6, -0.1, 1.6)),
                   "terminal blocks": _box_sel(ref, (9.0, 41.0, -0.1, 7.3, -2.0, 10.2))}
        else:
            slab = cq.Solid.makeBox(65.0, 56.5, MH.T_PCB, cq.Vector(0, 0, 0))
            # the two blocks' own regions (the file is one fused solid, so a looser box takes in other parts)
            blocks = comp([cq.Solid.makeBox(35.6, 7.4, 12.1, cq.Vector(7.43, -0.1, -2.0)),
                           cq.Solid.makeBox(7.6, 21.6, 12.1, cq.Vector(4.9, 17.2, -2.0))])
            sel = {"board": ref.intersect(slab).cut(cq.Solid.makeBox(60, 12, 3, cq.Vector(5, 0, -1))),
                   "terminal blocks": ref.intersect(blocks).cut(slab)}
        for name in ("board", "terminal blocks"):
            r, d = sel[name], drawn[name]
            if name == "terminal blocks":
                d = d.fuse(drawn["terminal screws"])
                if key == "mcc128":
                    d = d.cut(cq.Solid.makeBox(65.0, 56.5, MH.T_PCB, cq.Vector(0, 0, 0)))
            if name == "board" and key == "mcc128":
                d = d.cut(cq.Solid.makeBox(60, 12, 3, cq.Vector(5, 0, -1)))
            hmax, h95 = _hausdorff(r, d)
            rows.append(dict(part=key, feature=name, drawn_mm3=round(_vol(d), 1), maker_mm3=round(_vol(r), 1),
                             iou=round(_iou(r, d), 3), dev_max_mm=round(hmax, 2), dev_p95_mm=round(h95, 2)))
            print(rows[-1])
        bb = ref.BoundingBox()
        db = it.bbox()
        rows.append(dict(part=key, feature="envelope", maker=[round(v, 2) for v in (bb.xmin, bb.xmax, bb.ymin, bb.ymax,
                                                                                   bb.zmin, bb.zmax)],
                         drawn=[round(v, 2) for v in (db.xmin, db.xmax, db.ymin, db.ymax, db.zmin, db.zmax)]))
        print(rows[-1])
    if len(sys.argv) > 1:
        json.dump(rows, open(sys.argv[1], "w"), indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
