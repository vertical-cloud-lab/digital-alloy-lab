"""Measure a STEP file: bounding box, volume, and every cylindrical and conical face (radius, axis, position, extent)."""
import sys, math, collections
import cadquery as cq
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Cylinder, GeomAbs_Cone, GeomAbs_Plane, GeomAbs_Torus
from OCP.BRepBndLib import BRepBndLib
from OCP.Bnd import Bnd_Box


def measure(path):
    shape = cq.importers.importStep(path).val()
    bb = shape.BoundingBox()
    print(f"bbox x {bb.xmin:.3f}..{bb.xmax:.3f} ({bb.xlen:.3f})  y {bb.ymin:.3f}..{bb.ymax:.3f} ({bb.ylen:.3f})  "
          f"z {bb.zmin:.3f}..{bb.zmax:.3f} ({bb.zlen:.3f})  volume {shape.Volume():.2f} mm3  solids {len(shape.Solids())}")
    cyl = collections.defaultdict(list)
    cones = []
    planes = collections.Counter()
    for f in shape.Faces():
        s = BRepAdaptor_Surface(f.wrapped)
        t = s.GetType()
        fb = f.BoundingBox()
        if t == GeomAbs_Cylinder:
            c = s.Cylinder()
            ax = c.Axis().Direction()
            loc = c.Location()
            d = (round(abs(ax.X()), 3), round(abs(ax.Y()), 3), round(abs(ax.Z()), 3))
            if d[2] > 0.99:
                key = ("Z", round(2 * c.Radius(), 3), round(loc.X(), 3), round(loc.Y(), 3))
                ext = (round(fb.zmin, 3), round(fb.zmax, 3))
            elif d[0] > 0.99:
                key = ("X", round(2 * c.Radius(), 3), round(loc.Y(), 3), round(loc.Z(), 3))
                ext = (round(fb.xmin, 3), round(fb.xmax, 3))
            elif d[1] > 0.99:
                key = ("Y", round(2 * c.Radius(), 3), round(loc.X(), 3), round(loc.Z(), 3))
                ext = (round(fb.ymin, 3), round(fb.ymax, 3))
            else:
                key = ("skew", round(2 * c.Radius(), 3), d, (round(loc.X(), 2), round(loc.Y(), 2), round(loc.Z(), 2)))
                ext = (round(fb.zmin, 3), round(fb.zmax, 3))
            cyl[key].append(ext)
        elif t == GeomAbs_Cone:
            c = s.Cone()
            loc = c.Location()
            cones.append((round(math.degrees(c.SemiAngle()), 2), round(loc.X(), 3), round(loc.Y(), 3),
                          round(fb.zmin, 3), round(fb.zmax, 3), round(fb.xlen, 3)))
        elif t == GeomAbs_Plane:
            p = s.Plane()
            n = p.Axis().Direction()
            if abs(n.Z()) > 0.999:
                planes[("z", round(fb.zmin, 3))] += 1
    # merge split cylinder faces
    out = collections.defaultdict(list)
    for key, exts in cyl.items():
        lo, hi = min(e[0] for e in exts), max(e[1] for e in exts)
        out[(key[0], key[1], lo, hi)].append(key[2:])
    for (axis, dia, lo, hi), locs in sorted(out.items(), key=lambda kv: (kv[0][0], -kv[0][1])):
        if axis == "Z":
            rs = sorted({round(math.hypot(x, y), 3) for x, y in locs})
            angs = sorted({round(math.degrees(math.atan2(y, x)) % 360, 1) for x, y in locs if math.hypot(x, y) > 1e-6})
            print(f"  cyl {axis} dia {dia:8.3f}  along {lo:8.3f}..{hi:8.3f}  n={len(locs)}  r={rs}  angles={angs[:12]}  centers={sorted(locs)[:4]}")
        else:
            print(f"  cyl {axis} dia {dia:8.3f}  along {lo:8.3f}..{hi:8.3f}  n={len(locs)}  at={sorted(locs)[:8]}")
    cc = collections.Counter((c[0], c[3], c[4], c[5]) for c in cones)
    for (ang, z0, z1, w), n in sorted(cc.items()):
        print(f"  cone half-angle {ang} deg  z {z0}..{z1}  width {w}  n={n}")
    print("  z planes:", sorted(planes.items()))


for p in sys.argv[1:]:
    print("=====", p)
    measure(p)
