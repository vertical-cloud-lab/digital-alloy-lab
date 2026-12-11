"""Through-profile ('blank') DXFs for plate-like FT-1 pieces: the material present through the whole thickness
(intersection of sections at 9 heights), so pockets, counterbores and steps drop out and only the outline and
through holes stay. Circles are written as CIRCLE entities. Units mm."""
import json, math, pathlib
import cadquery as cq, ezdxf, numpy as np
from shapely.geometry import Polygon, MultiPolygon
from shapely.ops import unary_union
from OCP.BRepTools import BRepTools
from OCP.TopoDS import TopoDS_Shape
from OCP.BRep import BRep_Builder
rows = json.load(open("/tmp/ftq/parts.json"))
OUT = pathlib.Path("/tmp/ftq/blank")
def load(pid):
    sh = TopoDS_Shape(); BRepTools.Read_s(sh, f"/tmp/ft-fab/pieces/{pid}.brep", BRep_Builder()); return cq.Shape.cast(sh)
def face_poly(f):
    def ring(w):
        n = max(24, int(w.Length() / 0.25))
        return [(v.x, v.y) for v in w.positions(list(np.linspace(0, 1, n, endpoint=False)))]
    outer = ring(f.outerWire()); inner = [ring(w) for w in f.innerWires()]
    return Polygon(outer, inner).buffer(0)
INCH = 25.4
STD = [0.125, 0.160, 0.190, 0.250, 0.3125, 0.375, 0.500, 0.625, 0.750]
out = []
for r in rows:
    pid = r["pid"]
    if r["route"].startswith("sheet") or r["route"].startswith("lathe") or "Macor" in r["material"] or "tube" in r["material"] or "PEEK" in r["material"]:
        continue
    bb = r["bbox"]; t = min(bb); ax = bb.index(t)
    big = sorted(bb)[1:]
    if t > 13.0 or big[0] < 2.5 * t:
        continue
    s = load(pid)
    # rotate so the thin axis is z
    if ax == 0: s = s.rotate((0,0,0),(0,1,0),90)
    elif ax == 1: s = s.rotate((0,0,0),(1,0,0),90)
    b = s.BoundingBox(); z0, z1 = b.zmin, b.zmax
    polys = []
    for z in np.linspace(z0 + 0.05, z1 - 0.05, 9):
        sec = s.intersect(cq.Solid.makeBox(b.xlen + 20, b.ylen + 20, 0.01, cq.Vector(b.xmin - 10, b.ymin - 10, z)))
        fs = [f for f in sec.Faces() if abs(f.normalAt().z) > 0.99 and abs(f.Center().z - z) < 0.006]
        polys.append(unary_union([face_poly(f) for f in fs]))
    thru = unary_union(polys).buffer(0)   # material at any height: through holes stay, blind features fill
    geoms = list(thru.geoms) if isinstance(thru, MultiPolygon) else [thru]
    thk_in = next(x for x in STD if x * INCH >= t - 0.05)
    doc = ezdxf.new("R2010"); doc.header["$INSUNITS"] = 4; msp = doc.modelspace()
    nh = nc = 0
    for g in geoms:
        if g.area < 1: continue
        msp.add_lwpolyline(list(g.exterior.coords), close=True)
        for i in g.interiors:
            pts = np.array(i.coords); c = pts.mean(axis=0); rr = np.hypot(*(pts - c).T)
            if len(pts) > 12 and rr.max() / rr.min() < 1.02:
                msp.add_circle(tuple(c), float(rr.mean())); nc += 1
            else:
                msp.add_lwpolyline(list(i.coords), close=True); nh += 1
    fn = OUT / f"{pid}_blank_{thk_in:.3f}in.dxf"
    doc.saveas(fn)
    out.append(dict(pid=pid, dxf=fn.name, part_t=round(t, 2), stock_in=thk_in, circles=nc, other_holes=nh,
                    outline_mm=[round(thru.bounds[2]-thru.bounds[0],1), round(thru.bounds[3]-thru.bounds[1],1)],
                    qty=r["qty"]))
    print(out[-1])
json.dump(out, open("/tmp/ftq/blanks.json", "w"), indent=1)
