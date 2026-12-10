"""Derive our own models of the motion stages from the makers' STEP files (#349, FT-1 high-fidelity 2/6).

The makers' STEP files are not committed (no redistribution terms found; see FIDELITY.md). This script reads each one
from /tmp/ft-vcad/motion-powder/ (fetch_vendor_cad.py downloads it and checks its sha256) and writes, for every solid
in it, what a three-view drawing would show plus a hole table:

  * its silhouettes seen along the file's three axes (polygons with their holes, simplified to TOL_SIL mm),
  * every round hole and counterbore on an axis-parallel cylinder (radius, axis, depth),

into derived/<key>.json. mp_zaber.py rebuilds each solid as the intersection of the three silhouettes extruded
through it (its "visual hull"), less the holes. That is our model, drawn from the vendor's CAD (grade A in
FIDELITY.md) but containing none of its B-rep. score() compares the rebuilt solid with the vendor's, solid by solid:
volume ratio, intersection over union and the surface deviation (vendor surface points to our surface).

    /tmp/venv/bin/python -I desktop-lpbf/fast-track/cad/vendor/motion-powder/mp_derive.py derive [key ...]
    /tmp/venv/bin/python -I desktop-lpbf/fast-track/cad/vendor/motion-powder/mp_derive.py score [key ...]

Units mm. Frames: each json keeps the vendor file's frame; mp_zaber.py maps it onto ft_vendor's local frames.
"""
from __future__ import annotations

import json
import math
import pathlib
import sys
import time

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
VCAD = pathlib.Path("/tmp/ft-vcad/motion-powder")
DERIVED = HERE / "derived"
OUT = HERE / "out"
TOL_SIL = 0.02          # mm: silhouette simplification (Douglas-Peucker), well under a machined part's tolerance
TESS = (0.01, 0.15)     # linear (mm) and angular (rad) tessellation deflection for the silhouettes

# key: vendor STEP and how its products split into the model's moving groups (by product-name substring)
SOURCES = {
    "x_lsm150": dict(file="X-LSM150x-E03.step", groups={"carriage": "carriage", "motor": "fixed", "base": "fixed"}),
    "x_lsm100": dict(file="X-LSM100x-E03.step", groups={"carriage": "carriage", "motor": "fixed", "base": "fixed"}),
    "x_vsr20a": dict(file="X-VSR20A-E01.step", groups={"VSR_top": "platform", "VSR_base": "fixed"}),
    "mts50_z8": dict(file="MTS50_M-Z8-Step.step", groups={"": "fixed"}),
    "x_dc02": dict(file="X-DC02.step", groups={"": "fixed"}),          # M8 daisy-chain cable: its two plugs
}


# --------------------------------------------------------------------------------------------------
# reading a STEP with its product tree (XCAF): (product name, solid) pairs in the file's frame
# --------------------------------------------------------------------------------------------------
def read_products(path):
    from OCP.STEPCAFControl import STEPCAFControl_Reader
    from OCP.TCollection import TCollection_ExtendedString
    from OCP.TDataStd import TDataStd_Name
    from OCP.TDF import TDF_Label, TDF_LabelSequence
    from OCP.TDocStd import TDocStd_Document
    from OCP.TopAbs import TopAbs_SOLID
    from OCP.TopExp import TopExp_Explorer
    from OCP.TopLoc import TopLoc_Location
    from OCP.TopoDS import TopoDS
    from OCP.XCAFDoc import XCAFDoc_DocumentTool
    import cadquery as cq

    doc = TDocStd_Document(TCollection_ExtendedString("doc"))
    r = STEPCAFControl_Reader()
    r.SetNameMode(True)
    if r.ReadFile(str(path)) != 1:
        raise RuntimeError(f"cannot read {path}")
    r.Transfer(doc)
    st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
    out = []

    def name_of(lab):
        n = TDataStd_Name()
        return n.Get().ToExtString() if lab.FindAttribute(TDataStd_Name.GetID_s(), n) else "?"

    def walk(lab, loc, pname):
        if st.IsReference_s(lab):
            ref = TDF_Label()
            st.GetReferredShape_s(lab, ref)
            walk(ref, loc.Multiplied(st.GetLocation_s(lab)), pname)
            return
        nm = name_of(lab)
        if st.IsAssembly_s(lab):
            comps = TDF_LabelSequence()
            st.GetComponents_s(lab, comps)
            for i in range(1, comps.Length() + 1):
                walk(comps.Value(i), loc, nm)
            return
        shp = st.GetShape_s(lab).Moved(loc)
        e = TopExp_Explorer(shp, TopAbs_SOLID)
        while e.More():
            out.append((nm, cq.Solid(TopoDS.Solid_s(e.Current()))))
            e.Next()

    labs = TDF_LabelSequence()
    st.GetFreeShapes(labs)
    for i in range(1, labs.Length() + 1):
        walk(labs.Value(i), TopLoc_Location(), "")
    return out


# --------------------------------------------------------------------------------------------------
# silhouettes and holes
# --------------------------------------------------------------------------------------------------
def silhouette(solid, axis):
    """The solid's outline seen along a file axis (0 x, 1 y, 2 z): a shapely (Multi)Polygon in the other two
    coordinates (in increasing axis order), holes included."""
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    vs, ts = solid.tessellate(*TESS)
    P = np.array([(v.x, v.y, v.z) for v in vs])
    ij = [k for k in range(3) if k != axis]
    p2 = P[:, ij]
    polys = []
    for t in ts:
        q = p2[list(t)]
        a = 0.5 * abs((q[1, 0] - q[0, 0]) * (q[2, 1] - q[0, 1]) - (q[2, 0] - q[0, 0]) * (q[1, 1] - q[0, 1]))
        if a > 1e-7:
            polys.append(Polygon(q))
    u = unary_union(polys)
    u = u.buffer(0.002, join_style=2).buffer(-0.002, join_style=2)   # close the cracks between triangles
    return u.simplify(TOL_SIL, preserve_topology=True)


def _poly_rows(g):
    """shapely (Multi)Polygon -> [[exterior, [hole, ...]], ...] with coordinates rounded to 0.001 mm"""
    geoms = getattr(g, "geoms", [g])
    rows = []
    for p in geoms:
        if p.is_empty or p.area < 0.01:
            continue
        ext = [[round(x, 3), round(y, 3)] for x, y in list(p.exterior.coords)[:-1]]
        ints = [[[round(x, 3), round(y, 3)] for x, y in list(r.coords)[:-1]] for r in p.interiors
                if abs(_ring_area(r.coords)) > 0.01]
        rows.append([ext, ints])
    return rows


def _ring_area(c):
    c = list(c)
    return 0.5 * sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(c, c[1:] + c[:1]))


def holes(solid):
    """Round holes on axis-parallel cylinders (the material outside the cylinder): radius, axis, centre, extent."""
    from OCP.BRepAdaptor import BRepAdaptor_Surface
    from OCP.GeomAbs import GeomAbs_Cylinder
    out = []
    for f in solid.Faces():
        ad = BRepAdaptor_Surface(f.wrapped)
        if ad.GetType() != GeomAbs_Cylinder:
            continue
        cy = ad.Cylinder()
        d = cy.Axis().Direction()
        dv = np.array([d.X(), d.Y(), d.Z()])
        k = int(np.argmax(np.abs(dv)))
        if abs(dv[k]) < 0.9999:
            continue
        loc = cy.Axis().Location()
        c = np.array([loc.X(), loc.Y(), loc.Z()])
        r = cy.Radius()
        # concave (a hole) if the face's outward normal points toward the axis
        u0, u1, v0, v1 = ad.FirstUParameter(), ad.LastUParameter(), ad.FirstVParameter(), ad.LastVParameter()
        if u1 - u0 < math.radians(170):           # a fillet or a partial round, not a hole (STEP splits holes in halves)
            continue
        um, vm = (u0 + u1) / 2, (v0 + v1) / 2
        pnt = ad.Value(um, vm)
        p = np.array([pnt.X(), pnt.Y(), pnt.Z()])
        n = f.normalAt(cq_vec(p))
        nv = np.array([n.x, n.y, n.z])
        radial = p - c - np.dot(p - c, dv) * dv
        if np.dot(nv, radial) > 0:                # normal points outward: a boss, not a hole
            continue
        bb = f.BoundingBox()
        lo, hi = (bb.xmin, bb.ymin, bb.zmin)[k], (bb.xmax, bb.ymax, bb.zmax)[k]
        ij = [q for q in range(3) if q != k]
        out.append(dict(axis=k, r=round(r, 3), c=[round(c[ij[0]], 3), round(c[ij[1]], 3)], lo=round(lo, 3),
                        hi=round(hi, 3)))
    # one row per hole (a hole's cylinder may be split into two faces); keep it only if the cylinder is empty in the
    # vendor's solid (a concave half-round of a slot or a groove is not a hole)
    import cadquery as cq
    seen, rows = set(), []
    for h in out:
        key = (h["axis"], h["r"], tuple(h["c"]), h["lo"], h["hi"])
        if key in seen:
            continue
        seen.add(key)
        k = h["axis"]
        ij = [q for q in range(3) if q != k]
        p0 = [0.0, 0.0, 0.0]
        p0[ij[0]], p0[ij[1]], p0[k] = h["c"][0], h["c"][1], h["lo"]
        d = [0.0, 0.0, 0.0]
        d[k] = 1.0
        L = h["hi"] - h["lo"]
        if L <= 0.01:
            continue
        cyl_ = cq.Solid.makeCylinder(h["r"] * 0.98, L * 0.98, cq.Vector(*p0) + cq.Vector(*d) * (0.01 * L), cq.Vector(*d))
        try:
            filled = fuzzy_common(solid, cyl_).Volume() / cyl_.Volume()
        except Exception:  # noqa: BLE001
            filled = 1.0
        if filled < 0.02:
            rows.append(h)
    return rows


def fuzzy_common(a, b, fuzz=1e-3):
    """a & b with a fuzzy tolerance (coplanar faces in vendor files trip the exact boolean)"""
    import cadquery as cq
    from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
    from OCP.TopTools import TopTools_ListOfShape
    op = BRepAlgoAPI_Common()
    la, lb = TopTools_ListOfShape(), TopTools_ListOfShape()
    la.Append(a.wrapped)
    lb.Append(b.wrapped)
    op.SetArguments(la)
    op.SetTools(lb)
    op.SetFuzzyValue(fuzz)
    op.Build()
    return cq.Shape.cast(op.Shape())


def cq_vec(p):
    import cadquery as cq
    return cq.Vector(*map(float, p))


# --------------------------------------------------------------------------------------------------
# rebuild (used here for the score, and by mp_zaber.py for the model)
# --------------------------------------------------------------------------------------------------
def _face(rows, axis, k0):
    """faces at coordinate k0 on the given axis from silhouette rows"""
    import cadquery as cq
    ij = [k for k in range(3) if k != axis]

    def p3(a, b):
        v = [0.0, 0.0, 0.0]
        v[ij[0]], v[ij[1]], v[axis] = a, b, k0
        return cq.Vector(*v)

    faces = []
    for ext, ints in rows:
        ow = cq.Wire.makePolygon([p3(a, b) for a, b in ext], close=True)
        iw = [cq.Wire.makePolygon([p3(a, b) for a, b in h], close=True) for h in ints]
        faces.append(cq.Face.makeFromWires(ow, iw))
    return faces


def rebuild(rec):
    """Our solid for one derived record: the three extruded silhouettes intersected, less the holes."""
    import cadquery as cq
    bb = rec["bbox"]
    lo = [bb[0], bb[2], bb[4]]
    hi = [bb[1], bb[3], bb[5]]
    solid = None
    for axis in range(3):
        rows = rec["sil"][axis]
        if not rows:
            continue
        d = [0.0, 0.0, 0.0]
        d[axis] = hi[axis] - lo[axis] + 2.0
        ext = [cq.Solid.extrudeLinear(f, cq.Vector(*d)) for f in _face(rows, axis, lo[axis] - 1.0)]
        e = ext[0] if len(ext) == 1 else cq.Compound.makeCompound(ext).fuse().clean()
        solid = e if solid is None else solid.intersect(e)
    for h in rec["holes"]:
        k = h["axis"]
        ij = [q for q in range(3) if q != k]
        p = [0.0, 0.0, 0.0]
        p[ij[0]], p[ij[1]], p[k] = h["c"][0], h["c"][1], h["lo"]
        d = [0.0, 0.0, 0.0]
        d[k] = 1.0
        L = h["hi"] - h["lo"]
        if L <= 0.01 or h["r"] < 0.2:
            continue
        solid = solid.cut(cq.Solid.makeCylinder(h["r"], L, cq.Vector(*p), cq.Vector(*d)))
    return solid.clean() if hasattr(solid, "clean") else solid


# --------------------------------------------------------------------------------------------------
def derive(key):
    src = SOURCES[key]
    path = VCAD / src["file"]
    t0 = time.time()
    prods = read_products(path)
    recs = []
    for pname, so in prods:
        grp = next((g for k, g in src["groups"].items() if k in pname), "fixed")
        b = so.BoundingBox()
        rec = dict(product=pname, group=grp, volume=round(so.Volume(), 2),
                   bbox=[round(v, 3) for v in (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)],
                   n_faces=len(so.Faces()))
        rec["sil"] = [_poly_rows(silhouette(so, a)) for a in range(3)]
        rec["holes"] = holes(so)
        recs.append(rec)
    DERIVED.mkdir(exist_ok=True)
    doc = dict(key=key, vendor_file=src["file"], derived_utc=time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()),
               method="per solid: silhouettes along the file's x, y, z (tessellation %.2f mm, simplified %.2f mm) and "
                      "a table of round holes on axis-parallel cylinders; rebuilt as the intersection of the three "
                      "extruded silhouettes less the holes (mp_derive.rebuild)" % (TESS[0], TOL_SIL),
               solids=recs)
    (DERIVED / f"{key}.json").write_text(json.dumps(doc, separators=(",", ":")))
    nv = sum(len(e) + sum(len(h) for h in i) for r in recs for s in r["sil"] for e, i in s)
    print(f"{key}: {len(recs)} solids, {nv} silhouette vertices, {sum(len(r['holes']) for r in recs)} holes "
          f"({time.time() - t0:.1f} s) -> derived/{key}.json")


def score(key, n_pts=4000):
    """Ours against the vendor's, solid by solid: volume ratio, IoU, and the vendor's surface points' distance to our
    surface (median, 95th percentile, max)."""
    import cadquery as cq
    import trimesh
    src = SOURCES[key]
    prods = read_products(VCAD / src["file"])
    doc = json.loads((DERIVED / f"{key}.json").read_text())
    rows = []
    tot = dict(v_vendor=0.0, v_ours=0.0, v_common=0.0, v_union=0.0)
    for (pname, so), rec in zip(prods, doc["solids"]):
        ours = rebuild(rec)
        vv, vo = so.Volume(), ours.Volume()
        try:
            vc = fuzzy_common(so, ours).Volume()
        except Exception:  # noqa: BLE001
            vc = float("nan")
        if not vc > 1e-6:      # the fuzzy boolean returns nothing on some solids (the X-VSR20A's body): the exact one
            try:
                vc = so.intersect(ours).Volume()
            except Exception:  # noqa: BLE001
                vc = float("nan")
        vu = vv + vo - vc
        vs_, ts_ = ours.tessellate(0.01, 0.1)
        mesh = trimesh.Trimesh(np.array([(v.x, v.y, v.z) for v in vs_]), np.array(ts_), process=False)
        pv, _ = so.tessellate(0.01, 0.1)
        pts = np.array([(v.x, v.y, v.z) for v in pv])
        if len(pts) > n_pts:
            pts = pts[np.random.default_rng(0).choice(len(pts), n_pts, replace=False)]
        _, dist, _ = trimesh.proximity.closest_point(mesh, pts)
        rows.append(dict(product=pname, group=rec["group"], bbox=rec["bbox"], vendor_mm3=round(vv, 1),
                         ours_mm3=round(vo, 1), iou=round(vc / vu, 4) if vu > 0 else None,
                         dev_median_mm=round(float(np.median(dist)), 3), dev_p95_mm=round(float(np.percentile(dist, 95)), 3),
                         dev_max_mm=round(float(dist.max()), 3)))
        tot["v_vendor"] += vv
        tot["v_ours"] += vo
        tot["v_common"] += vc
        tot["v_union"] += vu
    res = dict(key=key, vendor_file=src["file"], n_solids=len(rows), volume_vendor_mm3=round(tot["v_vendor"], 1),
               volume_ours_mm3=round(tot["v_ours"], 1), iou_by_volume=round(tot["v_common"] / tot["v_union"], 4),
               dev_p95_worst_mm=max(r["dev_p95_mm"] for r in rows), dev_max_worst_mm=max(r["dev_max_mm"] for r in rows),
               solids=rows)
    OUT.mkdir(exist_ok=True)
    f = OUT / "fidelity-scores.json"
    allr = json.loads(f.read_text()) if f.exists() else {}
    allr[key] = res
    f.write_text(json.dumps(allr, indent=1))
    print(f"{key}: IoU {res['iou_by_volume']:.4f}, volume ours/vendor {res['volume_ours_mm3'] / res['volume_vendor_mm3']:.4f},"
          f" worst p95 deviation {res['dev_p95_worst_mm']} mm, worst max {res['dev_max_worst_mm']} mm")
    return res


if __name__ == "__main__":
    cmd, keys = sys.argv[1], sys.argv[2:] or list(SOURCES)
    for k in keys:
        if not (VCAD / SOURCES[k]["file"]).exists():
            print(f"{k}: {SOURCES[k]['file']} not in {VCAD}; run fetch_vendor_cad.py first")
            continue
        (derive if cmd == "derive" else score)(k)
