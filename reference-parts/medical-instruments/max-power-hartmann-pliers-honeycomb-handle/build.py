"""Hollow honeycomb-filled handle for Hartmann pliers (ENT grasping forceps), binder-jet 17-4PH (Max Power Life Sciences).
Reconstruction for digital-alloy-lab issue 580 (medical instruments). Only the claims in the Metal AM news item are known
(17-4PH, binder jetting, hollow handle with honeycomb interior, about 40 % lighter than solid); the finger-ring handle outline
and the honeycomb cell size are estimated from a conventional Hartmann forceps (about 130 mm overall).
Run with the CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from shapely import affinity  # noqa: E402
from shapely.geometry import Point, Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

S = [
    Source("S1", "Max Power Life Sciences uses Binder Jetting for Hartmann pliers", "Metal AM magazine", "2026-05-08",
           "https://www.metal-am.com/max-power-life-sciences-uses-binder-jetting-for-hartmann-pliers/",
           "copyrighted, cited only",
           "text and photo read on 2026-12-18 in the Wayback copy of 2026-05-18 (the live page blocks the runner): "
           "handles in 17-4PH (tensile strength over 1,200 N/mm2) made by metal binder jetting, hollow with a "
           "honeycomb interior, about 40 % lighter; the photo shows one handle, a closed finger ring on a straight "
           "arm that ends in a thin tang with a small hole, with no scale"),
]
d = {
    "ring_od_x": Dim(34.0, "est.: finger-ring outer width of a Hartmann forceps handle (conventional instrument)", "+-4 mm"),
    "ring_od_y": Dim(28.0, "est.: finger-ring outer height", "+-4 mm"),
    "ring_id_x": Dim(24.0, "est.: finger opening width", "+-3 mm"),
    "ring_id_y": Dim(18.0, "est.: finger opening height", "+-3 mm"),
    "arm_len": Dim(60.0, "est.: arm length from the ring to the box joint; forceps about 130 mm overall", "+-10 mm"),
    "arm_w_ring": Dim(10.0, "est.: arm width at the ring", "+-2 mm"),
    "arm_w_joint": Dim(8.0, "est.: arm width at the joint end", "+-2 mm"),
    "thick": Dim(7.0, "est.: handle thickness", "+-1.5 mm"),
    "skin": Dim(1.2, "est.: outer skin over the honeycomb (a hollow binder-jet handle needs 1 mm or more of skin "
                     "for powder removal and sintering)", "+-0.3 mm"),
    "cell": Dim(4.0, "est.: honeycomb cell across flats, sized to give about 40 % less mass than solid (S1)", "+-1 mm"),
    "web": Dim(0.8, "est.: honeycomb web thickness (binder-jet resolution, 0.8 mm)", "+-0.2 mm"),
}
v = lambda k: float(d[k].value)
T, skin, cell, web = v("thick"), v("skin"), v("cell"), v("web")

# plan outline in XY: the ring at x = 0, the arm toward +x
ring = Point(0, 0).buffer(1.0, 64)
ring = affinity.scale(ring, v("ring_od_x") / 2, v("ring_od_y") / 2)
hole = affinity.scale(Point(0, 0).buffer(1.0, 64), v("ring_id_x") / 2, v("ring_id_y") / 2)
x0 = v("ring_od_x") / 2 - 3.0
x1 = x0 + v("arm_len")
arm = Polygon([(x0, -v("arm_w_ring") / 2), (x1, -v("arm_w_joint") / 2), (x1, v("arm_w_joint") / 2),
               (x0, v("arm_w_ring") / 2)])
outline = unary_union([ring, arm]).difference(hole)
outline = outline.buffer(1.2).buffer(-1.2)  # soften the ring-arm junction
outline = outline.simplify(0.02)


def to_wire(poly, z=0.0):
    ext = list(poly.exterior.coords)[:-1]
    w = cq.Workplane("XY").workplane(offset=z).polyline(ext).close()
    return w


def extrude_poly(poly, h, z=0.0):
    solid = to_wire(poly, z).extrude(h)
    for ring_ in poly.interiors:
        pts = list(ring_.coords)[:-1]
        solid = solid.cut(cq.Workplane("XY").workplane(offset=z).polyline(pts).close().extrude(h))
    return solid


handle = extrude_poly(outline, T)
# internal cavity: the outline eroded by the skin, thickness T - 2 skin, filled with hexagonal cells (honeycomb)
cav = outline.buffer(-skin)
pitch_x = cell + web
cells = []
r = cell / math.sqrt(3)  # circumradius of a hexagon with across-flats `cell`
dx, dy = 1.5 * (r + web / math.sqrt(3) * 1.0), math.sqrt(3) * (r + web / math.sqrt(3) * 1.0) / 1.0
minx, miny, maxx, maxy = cav.bounds
i = 0
x = minx
while x < maxx + dx:
    off = (dy / 2) if (i % 2) else 0.0
    y = miny - dy + off
    while y < maxy + dy:
        hexp = Polygon([(x + r * math.cos(math.radians(60 * k)), y + r * math.sin(math.radians(60 * k))) for k in range(6)])
        c = hexp.intersection(cav)
        if not c.is_empty and c.geom_type == "Polygon" and c.area > 0.5:
            cells.append(c)
        y += dy
    x += dx
    i += 1
hz0 = skin
cavity_cut = None
for c in cells:
    if c.geom_type != "Polygon":
        continue
    pts = list(c.exterior.coords)[:-1]
    prism = cq.Workplane("XY").workplane(offset=hz0).polyline(pts).close().extrude(T - 2 * skin)
    cavity_cut = prism if cavity_cut is None else cavity_cut.union(prism)
handle = handle.cut(cavity_cut)
shape = handle
assert shape.val().isValid()

part = Part(
    slug="max-power-hartmann-pliers-honeycomb-handle",
    name="Hollow honeycomb handle for Hartmann pliers (ENT grasping forceps), binder-jet 17-4PH",
    catalog_id="max-power-hartmann-pliers-honeycomb-handle", material="17-4PH", process="binder jet",
    grade="D",
    grade_reason="Only S1's text and one unscaled photo are known: a 17-4PH binder-jet handle with a honeycomb "
                 "interior, about 40 % lighter than a solid one, shaped as a finger ring on a straight arm. Every "
                 "dimension (the finger-ring and arm outline, the thickness, the skin, the cell size and web) is "
                 "estimated from a conventional Hartmann forceps, since the photo has no scale. The cell size is chosen to come near the stated 40 % saving (this model reaches about 33 %), not measured.",
    sources=S, dims=d,
    plausible=["the whole outline and its proportions", "the 7 mm handle thickness", "closed 1.2 mm skin and a flat-sided "
               "hexagonal honeycomb through the thickness", "the arm ends square: the thin tang with a small hole that S1's photo shows at the jaw end is left out"],
    pins_down=["a hollow handle with a honeycomb interior in 17-4PH, made by binder jetting (S1)",
               "the mass is about 40 % under a solid handle's (S1): this model is about a third under a solid handle of the same outline "
               "(about 4.6 cm3 against 6.8 cm3, est.), so its cells are a little heavy"],
    still_guessed=["all dimensions", "how the handle joins the jaw half", "the cell pattern and any powder-escape holes",
                   "the build orientation"],
    min_wall=web, min_hole=None, section_axis="z", section_at=T / 2, view=(0.4, -1.0, 1.0),
    role="One finger-ring handle of a manual ENT grasping forceps. Making it hollow with a honeycomb core cuts its weight "
         "so the surgeon holds a lighter instrument, while the skin and webs keep it stiff.",
    method="""
1. S1 names the material, process, hollow handle with honeycomb and the 40 % saving, and its photo (no scale) shows a
   closed finger ring on a straight arm, so the outline is a typical Hartmann forceps handle: a 34 x 28 mm finger ring with a 24 x 18 mm opening and a 60 mm tapered arm.
2. The handle is extruded 7 mm. The inside, eroded by a 1.2 mm skin in plan and 1.2 mm top and bottom, is cut into
   hexagonal cells 4 mm across flats, leaving 0.8 mm webs.
3. The 40 % lighter claim is a check on the cell size: the model is about 33 % lighter than a solid handle of the same outline.
""",
    section_suggestion="the whole handle at full size: about 91 x 28 x 7 mm on the T3 plate",
    print_note="""
The handle is about 91 x 28 x 7 mm and fits FT-1 whole at full size on the T3 plate (108 x 47 mm, 11 mm tall). The 0.8 mm
honeycomb webs are above FT-1's 0.40 mm 'near the limit' line, and the 1.2 mm skin well above it. The closed cells trap
powder, so a print needs powder-escape holes (est.): the real binder-jet part would have them too. 17-4PH is the
real material.
""",
)
if __name__ == "__main__":
    finish(part, shape, HERE, tol=0.02, angtol=0.1)
