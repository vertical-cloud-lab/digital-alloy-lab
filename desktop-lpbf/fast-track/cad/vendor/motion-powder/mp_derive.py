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
    """Round holes on axis-parallel cylinders (the material outside the cylinder): radius, axis, center, extent."""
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


LAYER_IOU = 0.95        # below this hull IoU a solid also gets its slab-by-slab outline
LAYER_MAX = 48          # at most this many slabs (the closest levels merged)
LAYER_MIN_MM3 = 20.0    # no slabs for a solid smaller than this
SMALL_MM3 = 5000.0      # under this (M8 receptacles, knob, terminal block, inserts) a solid is also cut at the ends of
#                         its round faces, and its slabs are chosen on sampled points: OCC's booleans between such a
#                         Zaber solid and its rebuild come back short now and then (the male M8: IoU 0.67 for 0.99)
N_SAMPLE_SMALL = 10000  # points for that choice (a body would take minutes per try; bodies keep exact booleans)


def _hull_iou(so, rec, small=False):
    import cadquery as cq  # noqa: F401
    ours = rebuild(dict(rec, layers=None, holes=rec["holes"]))
    if small:
        return sampled_iou(so, ours, N_SAMPLE_SMALL)
    try:
        vc = so.intersect(ours).Volume()
    except Exception:  # noqa: BLE001
        return 1.0
    vu = so.Volume() + ours.Volume() - vc
    return vc / vu if vu > 0 else 1.0


def _levels_fine(so, k, lo, hi):
    """A small solid's levels along axis k: its ends, its planar faces normal to k, and the ends of its cylinders and
    cones along k (a knob's steps); a plane's level is exact, a round face's end (its bounding box) a few um off, so
    that one gives way to a plane within 0.02 mm, and levels closer than 0.02 mm are one (no sliver, no gap)"""
    from OCP.BRepAdaptor import BRepAdaptor_Surface
    from OCP.GeomAbs import GeomAbs_Cone, GeomAbs_Cylinder, GeomAbs_Plane
    lv, lc = {lo[k], hi[k]}, set()
    for f in so.Faces():
        ad = BRepAdaptor_Surface(f.wrapped)
        t = ad.GetType()
        if t not in (GeomAbs_Plane, GeomAbs_Cylinder, GeomAbs_Cone):
            continue
        ax = {GeomAbs_Plane: ad.Plane, GeomAbs_Cylinder: ad.Cylinder, GeomAbs_Cone: ad.Cone}[t]().Axis().Direction()
        if abs(abs((ax.X(), ax.Y(), ax.Z())[k]) - 1.0) > 1e-6:
            continue
        fb = f.BoundingBox()
        ends = ((fb.xmin, fb.xmax), (fb.ymin, fb.ymax), (fb.zmin, fb.zmax))[k]
        if t == GeomAbs_Plane:
            lv.add(round((ends[0] + ends[1]) / 2, 3))
        else:
            lc.update(round(v, 3) for v in ends)
    lv |= {v for v in lc if min(abs(v - q) for q in lv) >= 0.02}
    lv = sorted({min(max(v, lo[k]), hi[k]) for v in lv})
    keep = lv[:1]
    for v in lv[1:]:
        if v - keep[-1] >= 0.02:
            keep.append(v)
    keep[-1] = lv[-1]
    return keep


def layers(so, rec):
    """For a solid its three-view hull fits badly (IoU < LAYER_IOU, volume > LAYER_MIN_MM3): along the axis that fits
    best, slabs between the levels of the solid's planar faces normal to it (and, under SMALL_MM3, the ends of its
    round faces: _levels_fine), each slab's outline seen along the axis.
    Returns dict(axis, iou_hull, iou, slabs=[[a, b, rows], ...]) or None."""
    import cadquery as cq
    from OCP.BRepAdaptor import BRepAdaptor_Surface
    from OCP.GeomAbs import GeomAbs_Plane
    if so.Volume() < LAYER_MIN_MM3:
        return None
    small = so.Volume() < SMALL_MM3
    iou0 = _hull_iou(so, rec, small)
    if iou0 >= LAYER_IOU:
        return None
    b = so.BoundingBox()
    lo, hi = [b.xmin, b.ymin, b.zmin], [b.xmax, b.ymax, b.zmax]
    best = None
    for k in range(3):
        if small:
            lv = _levels_fine(so, k, lo, hi)
        else:
            lv = {round(lo[k], 3), round(hi[k], 3)}
            for f in so.Faces():
                ad = BRepAdaptor_Surface(f.wrapped)
                if ad.GetType() != GeomAbs_Plane:
                    continue
                n = ad.Plane().Axis().Direction()
                nv = (n.X(), n.Y(), n.Z())
                if abs(abs(nv[k]) - 1.0) < 1e-6:
                    c = f.Center()
                    lv.add(round((c.x, c.y, c.z)[k], 3))
            lv = sorted(v for v in lv if lo[k] - 1e-6 <= v <= hi[k] + 1e-6)
        while len(lv) > LAYER_MAX + 1:                 # merge the closest pair of levels
            g = min(range(1, len(lv) - 2), key=lambda i: lv[i + 1] - lv[i]) if len(lv) > 3 else 1
            del lv[g + 1]
        slabs = []
        for a, c in zip(lv, lv[1:]):
            if c - a < 0.02:
                continue
            d = [0.0, 0.0, 0.0]
            d[k] = c - a
            o = [lo[0] - 1, lo[1] - 1, lo[2] - 1]
            o[k] = a
            sz = [hi[0] - lo[0] + 2, hi[1] - lo[1] + 2, hi[2] - lo[2] + 2]
            sz[k] = c - a
            cut = cq.Solid.makeBox(*sz, cq.Vector(*o))
            sl = so.intersect(cut)
            if sl.Volume() < 1e-3:
                continue
            rows = _poly_rows(silhouette(sl, k))
            if rows:
                slabs.append([round(a, 3), round(c, 3), rows])
        if not slabs:
            continue
        lay = dict(axis=k, slabs=slabs)
        try:
            ours = rebuild(dict(rec, layers=lay))
            if small:
                iou = sampled_iou(so, ours, N_SAMPLE_SMALL)
            else:
                vc = so.intersect(ours).Volume()
                iou = vc / (so.Volume() + ours.Volume() - vc)
        except Exception as e:  # noqa: BLE001
            print(f"  layers along axis {k}: {e}")
            continue
        if best is None or iou > best["iou"]:
            best = dict(axis=k, iou_hull=round(iou0, 4), iou=round(iou, 4), slabs=slabs)
    return best if best and best["iou"] > iou0 + 0.005 else None


def _stack(lay):
    """the slabs of a layers record, extruded and fused"""
    import cadquery as cq
    k = lay["axis"]
    out = []
    for a, c, rows in lay["slabs"]:
        d = [0.0, 0.0, 0.0]
        d[k] = c - a
        out += [cq.Solid.extrudeLinear(f, cq.Vector(*d)) for f in _face(rows, k, a)]
    return cq.Compound.makeCompound(out).fuse().clean() if len(out) > 1 else out[0]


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
    if rec.get("layers"):
        solid = solid.intersect(_stack(rec["layers"]))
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
    if rec.get("layers"):  # cleaned, the layered shape is one OCC calls valid but returns null booleans on (#349)
        return solid.fix()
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
        lay = layers(so, rec)
        if lay:
            rec["layers"] = lay
        recs.append(rec)
    DERIVED.mkdir(exist_ok=True)
    doc = dict(key=key, vendor_file=src["file"], derived_utc=time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()),
               method="per solid: silhouettes along the file's x, y, z (tessellation %.2f mm, simplified %.2f mm) and "
                      "a table of round holes on axis-parallel cylinders; rebuilt as the intersection of the three "
                      "extruded silhouettes less the holes (mp_derive.rebuild); a solid whose hull scores IoU < "
                      "%.2f also keeps its outline slab by slab along one axis (the levels of its planar faces), "
                      "and the hull is cut to that stack; under %.0f mm3 the levels also take the ends of round faces and the "
                      "choice is made on %d sampled points" % (TESS[0], TOL_SIL, LAYER_IOU, SMALL_MM3, N_SAMPLE_SMALL),
               solids=recs)
    (DERIVED / f"{key}.json").write_text(json.dumps(doc, separators=(",", ":")))
    nv = sum(len(e) + sum(len(h) for h in i) for r in recs for s in r["sil"] for e, i in s)
    print(f"{key}: {len(recs)} solids, {nv} silhouette vertices, {sum(len(r['holes']) for r in recs)} holes "
          f"({time.time() - t0:.1f} s) -> derived/{key}.json")


N_SAMPLE = 40000


def sampled_iou(a, b, n=N_SAMPLE):
    """IoU of two solids from n points drawn in their joint bounding box (OCC's point classifier), for the pairs whose
    booleans come back null. 40,000 points put the X-VSR20A body's IoU within about +/-0.003."""
    from OCP.BRepClass3d import BRepClass3d_SolidClassifier
    from OCP.gp import gp_Pnt
    from OCP.TopAbs import TopAbs_IN
    ba, bb = a.BoundingBox(), b.BoundingBox()
    lo = np.array([min(ba.xmin, bb.xmin), min(ba.ymin, bb.ymin), min(ba.zmin, bb.zmin)])
    hi = np.array([max(ba.xmax, bb.xmax), max(ba.ymax, bb.ymax), max(ba.zmax, bb.zmax)])
    pts = lo + (hi - lo) * np.random.default_rng(0).random((n, 3))
    ca, cb = BRepClass3d_SolidClassifier(a.wrapped), BRepClass3d_SolidClassifier(b.wrapped)
    both = either = 0
    for p in pts:
        g = gp_Pnt(*p)
        ca.Perform(g, 1e-6)
        cb.Perform(g, 1e-6)
        ia, ib = ca.State() == TopAbs_IN, cb.State() == TopAbs_IN
        both += ia and ib
        either += ia or ib
    return both / either if either else 1.0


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
        how = "boolean"
        if not vc > 1e-6 or vv < SMALL_MM3:   # null (the layered X-VSR20A body), or a small solid's (now and then short)
            iou_s = sampled_iou(so, ours)
            if not vc > 1e-6 or abs(vc / (vv + vo - vc) - iou_s) > 0.02:      # sample points instead
                vc, how = iou_s * (vv + vo) / (1.0 + iou_s), f"sampled ({N_SAMPLE} points)"
        vu = vv + vo - vc
        vs_, ts_ = ours.tessellate(0.01, 0.1)
        mesh = trimesh.Trimesh(np.array([(v.x, v.y, v.z) for v in vs_]), np.array(ts_), process=False)
        pv, _ = so.tessellate(0.01, 0.1)
        pts = np.array([(v.x, v.y, v.z) for v in pv])
        if len(pts) > n_pts:
            pts = pts[np.random.default_rng(0).choice(len(pts), n_pts, replace=False)]
        _, dist, _ = trimesh.proximity.closest_point(mesh, pts)
        rows.append(dict(product=pname, group=rec["group"], bbox=rec["bbox"], vendor_mm3=round(vv, 1),
                         ours_mm3=round(vo, 1), iou=round(vc / vu, 4) if vu > 0 else None, iou_from=how,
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
