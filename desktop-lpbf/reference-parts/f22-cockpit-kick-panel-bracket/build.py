"""F-22 Raptor cockpit kick panel bracket, titanium LPBF. Grade D: plausible L-bracket with lightening holes. Issue 430. Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

IN = 25.4
S = [
    Source('S1', 'F-22 Raptor fitted with 3D printed titanium part', '3D Printing Industry', '2019-01-18',
           'https://3dprintingindustry.com/news/f-22-raptor-fitted-with-3d-printed-titanium-part-147384/',
           'copyrighted, cited only', 'names the part (cockpit kick panel bracket) and the change from aluminum to titanium; no dimensions'),
]
d = {
    'leg_a': Dim(90.0, 'est.: palm-to-forearm size bracket', '+-35 mm', unit='mm', note=''),
    'leg_b': Dim(50.0, 'est.', '+-20 mm', unit='mm', note=''),
    'width': Dim(35.0, 'est.', '+-15 mm', unit='mm', note=''),
    'thk': Dim(3.0, 'est.: sheet-bracket thickness', '+-1.5 mm', unit='mm', note=''),
    'hole': Dim(5.0, 'est.: fastener clearance', '+-1.5 mm', unit='mm', note=''),
    'lighten': Dim(14.0, 'est.: lightening hole', 'unknown', unit='mm', note=''),
    'flange': Dim(8.0, 'est.: edge stiffening flange height', '+-4 mm', unit='mm', note=''),
}
v = lambda k: d[k].value
A, B, W, T = v("leg_a"), v("leg_b"), v("width"), v("thk")
l1 = cq.Workplane("XY").box(A, W, T, centered=(False, True, False))
l2 = cq.Workplane("XY").box(T, W, B, centered=(False, True, False))
body = l1.union(l2)
gus = cq.Workplane("XZ").polyline([(T, T), (28, T), (T, 24)]).close().extrude(T / 2, both=True)
body = body.union(gus)
fl = cq.Workplane("XY").box(A, T, v("flange"), centered=(False, True, False)).translate((0, W / 2 - T / 2, T))
body = body.union(fl).union(fl.translate((0, -W + T, 0)))
body = body.cut(cq.Workplane("XY").workplane(offset=-1).pushPoints([(A - 12, -9), (A - 12, 9), (A - 30, 0)]).circle(v("hole") / 2).extrude(T + 2))
body = body.cut(cq.Workplane("YZ").workplane(offset=-1).center(0, B / 2 + 6).circle(v("lighten") / 2).extrude(T + 2))
body = body.cut(cq.Workplane("XY").workplane(offset=-1).center(48, 0).circle(v("lighten") / 2 - 3).extrude(T + 2))
SHAPE = cq.Workplane("XY").add(body.val())

part = Part(
    slug='f22-cockpit-kick-panel-bracket', sources=S, dims=d,
    name='F-22 cockpit kick panel bracket (titanium)',
    catalog_id='f22-cockpit-kick-panel-bracket',
    material='Titanium (Ti-6Al-4V assumed; replaced an aluminum part)',
    process='LPBF',
    grade='D',
    grade_reason='only the name, the material swap and the process are published (S1); the shape is a plausible L-bracket.',
    plausible=['L shape with gusset and edge flanges', 'all dimensions, hole sizes and positions'],
    pins_down=['titanium, replacing an aluminum bracket in the cockpit kick panel'],
    still_guessed=['everything geometric'],
    min_wall=3.0,
    min_hole=5.0,
    section_axis='y',
    view=(1, -1, 0.8),
    role='Bracket in the F-22 cockpit kick panel; a printed titanium part replaced an aluminum one when the original was out of production (S1).',
    method='Nothing geometric is published (S1). An L-bracket with a gusset, two edge flanges, three fastener holes and two lightening holes, about 90 x 50 x 35 mm, stands in for it.',
    section_suggestion='the horizontal leg (90 x 35 x 3 mm plus flanges) at full size flat on the T3 plate',
    print_note="Whole part is 90 x 35 x 53 mm; on the T3 plate it must be laid on its side (53 mm tall exceeds 11 mm), so FT-1's best scale is lower. Print the **horizontal leg with its flanges** (90 x 35 x 11 mm) at full size on the T3 plate: it checks 3 mm walls and 5 mm holes. Titanium is not an FT-1 alloy yet; use 316L or AlSi10Mg for geometry.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
