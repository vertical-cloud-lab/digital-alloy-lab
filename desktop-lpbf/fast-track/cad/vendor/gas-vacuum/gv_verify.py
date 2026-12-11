"""Compare our gas and vacuum parts (gv_parts.py) with the vendors' own STEP files, where one was read (grade A).

For each pair: extents (ours, theirs), volume (exact, OpenCascade) and the IoU estimated from points sampled in the
union of both bounding boxes (inside-tests on both shapes). The vendor files are not in the repo: fetch them first
(fetch_vendor.py writes /tmp/gv-vendor/<vendor>/<pn>/) and point VENDOR_DIR elsewhere if needed.

    python desktop-lpbf/fast-track/cad/vendor/gas-vacuum/gv_verify.py            # -> out/verify.json, out/verify.md
"""
from __future__ import annotations

import glob
import json
import os
import pathlib
import sys

import cadquery as cq
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gv_parts as GPm  # noqa: E402

VENDOR_DIR = pathlib.Path(os.environ.get("GV_VENDOR_DIR", "/tmp/gv-vendor"))
OUT = HERE / "out"

# builder -> (vendor file glob under VENDOR_DIR, vendor-to-our-frame translation (mm), rotation (axis, deg) or None)
PAIRS = {
    "mcm_8077K237": ("mcmaster/8077K237/*.STEP", (0.0, 40.26, 0.0), None),
    "mcm_7833K76": ("mcmaster/7833K76/*.STEP", (0.0, 0.0, 0.0), None),
    "kf25_ring": ("mcmaster/4518K63/*.STEP", (0.0, 0.0, 0.0), None),
    "kf25_tee": ("mcmaster/4518K21/*.STEP", (0.0, 15.04, 0.0), None),
    # #363 child 4: Ideal Vacuum's STEPs (their frames: the elbow's faces on the y 0 and z 0 planes; the feedthrough's
    # face at y 0, its hub toward +y), each turned and moved into ours
    "kf25_elbow": ("sensing/idealvac-cad/P101225.step", (41.88, 0.0, -41.88), ((1, 1, 1), 120.0)),
    "kf25_tube_ft_0.25": ("sensing/idealvac-cad/P104210.step", (0.0, 0.0, 0.0), ((1, 0, 0), 90.0)),
    "iv_kf25_ft_flange_0.375": ("sensing/idealvac-cad/P103462.step", (0.0, 0.0, 0.0), ((1, 0, 0), 90.0)),
    "iv_kf25_npt_half": ("sensing/idealvac-cad/P101972.step", (0.0, 0.0, 0.0), ((0, 1, 0), -90.0)),
    "mcm_79215A713": ("mcmaster/79215A713/*.STEP", (0.0, 0.0, 0.0), None),       # #363 child 3: the supply's adapters
    "mcm_50785K66": ("mcmaster/50785K66/*.STEP", (0.0, 0.0, 0.0), None),
    "mcm_7919A26": ("mcmaster/7919A26/*.STEP", (0.0, 0.0, 0.0), None),
    "mcm_7915A3_stub": ("mcmaster/7915A3/*.STEP", (0.0, 0.0, 0.0), None),       # and the FT-1 hose's ends
}
BUILD = {   # keys that need arguments: the feedthrough with the STEP's tube lengths, the 3/8 in. blank alone
    "kf25_tube_ft_0.25": lambda: GPm.kf25_blank_feedthrough(0.25, stub_out=167.4 - 19.0, stub_in=231.0).shape(),
    "iv_kf25_ft_flange_0.375": lambda: GPm.iv_kf25_ft_flange(0.375),
    "iv_kf25_npt_half": lambda: __import__("gv_model").iv_kf25_npt_half(),      # the flare adapter's KF end (gv_model)
}


def _load(path):
    s = cq.importers.importStep(str(path))
    return cq.Compound.makeCompound([x for v in s.vals() for x in v.Solids()])


def _mesh(shape, tol=0.05):
    """The shape's tessellation as a VTK surface (closed shells, one per solid)."""
    import pyvista as pv
    vs, ts = shape.tessellate(tol, 0.2)
    pts = np.array([(v.x, v.y, v.z) for v in vs])
    return pv.PolyData(pts, np.hstack([[3, *t] for t in ts]))


def _inside(shape, pts):
    """Which points are inside the shape: VTK's enclosed-points filter on its tessellation (OpenCascade's per-point
    classifier took minutes a part on the vendors' many-face files)."""
    import pyvista as pv
    sel = pv.PolyData(pts).select_enclosed_points(_mesh(shape), tolerance=1e-6, check_surface=False)
    return np.asarray(sel["SelectedPoints"]).astype(bool)


def iou(a, b, n=20000, seed=1):
    ba, bb = a.BoundingBox(), b.BoundingBox()
    lo = np.minimum([ba.xmin, ba.ymin, ba.zmin], [bb.xmin, bb.ymin, bb.zmin])
    hi = np.maximum([ba.xmax, ba.ymax, ba.zmax], [bb.xmax, bb.ymax, bb.zmax])
    rng = np.random.default_rng(seed)
    pts = lo + rng.random((n, 3)) * (hi - lo)
    ia, ib = _inside(a, pts), _inside(b, pts)
    u = (ia | ib).sum()
    return float((ia & ib).sum() / u) if u else float("nan"), int(u)


def main(keys=None):
    rows = []
    for key, (pat, t, rot) in PAIRS.items():
        if keys and key not in keys:
            continue
        files = sorted(glob.glob(str(VENDOR_DIR / pat)))
        if not files:
            rows.append(dict(part=key, status="vendor file not fetched"))
            continue
        theirs = _load(files[0])
        if rot:
            theirs = theirs.rotate(cq.Vector(0, 0, 0), cq.Vector(*rot[0]), rot[1])
        theirs = theirs.translate(cq.Vector(*t))
        ours = BUILD[key]() if key in BUILD else getattr(GPm, key)().shape()
        bo, bt = ours.BoundingBox(), theirs.BoundingBox()
        vo, vt = sum(s.Volume() for s in ours.Solids()), sum(s.Volume() for s in theirs.Solids())
        j, nu = iou(ours, theirs)
        rows.append(dict(part=key, file=pathlib.Path(files[0]).name,
                         ours_extents=[round(x, 2) for x in (bo.xlen, bo.ylen, bo.zlen)],
                         vendor_extents=[round(x, 2) for x in (bt.xlen, bt.ylen, bt.zlen)],
                         bbox_offset_max=round(max(abs(a - b) for a, b in zip(
                             (bo.xmin, bo.ymin, bo.zmin, bo.xmax, bo.ymax, bo.zmax),
                             (bt.xmin, bt.ymin, bt.zmin, bt.xmax, bt.ymax, bt.zmax))), 2),
                         ours_volume=round(vo, 1), vendor_volume=round(vt, 1), volume_diff_pct=round(100 * (vo / vt - 1), 1),
                         iou=round(j, 3), iou_points_in_union=nu))
        print(rows[-1], flush=True)
    OUT.mkdir(exist_ok=True)
    if keys and (OUT / "verify.json").exists():         # a partial run keeps the other parts' rows, in PAIRS order
        old = {r["part"]: r for r in json.loads((OUT / "verify.json").read_text())}
        old.update({r["part"]: r for r in rows})
        rows = [old[k] for k in PAIRS if k in old]
    (OUT / "verify.json").write_text(json.dumps(rows, indent=1))
    lines = ["# Our gas and vacuum parts against the vendors' STEP files", "",
             "Extents and volumes are exact; IoU is estimated from 20,000 points sampled in the union of both bounding "
             "boxes (inside-tests on each part's tessellation). `bbox offset` is the largest difference between the two boxes' faces (mm), after moving the "
             "vendor's file into our frame.", "",
             "| Part | Vendor file | Extents, ours (mm) | Extents, vendor's (mm) | bbox offset | Volume, ours vs vendor's | IoU |",
             "|---|---|---|---|---:|---:|---:|"]
    for r in rows:
        if "iou" not in r:
            lines.append(f"| {r['part']} | {r['status']} | | | | | |")
            continue
        lines.append(f"| {r['part']} | {r['file']} | {' x '.join(map(str, r['ours_extents']))} | "
                     f"{' x '.join(map(str, r['vendor_extents']))} | {r['bbox_offset_max']} | "
                     f"{r['volume_diff_pct']:+.1f} % | {r['iou']:.3f} |")
    (OUT / "verify.md").write_text("\n".join(lines) + "\n")
    return rows


if __name__ == "__main__":
    main(sys.argv[1:] or None)
