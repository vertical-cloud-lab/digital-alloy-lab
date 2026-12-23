"""FRCE V-22 main landing gear door stop fitting (repair fitting), aluminum LPBF. Grade D: plausible bracket sized for a hand-held aluminum part. Issue 430. Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

IN = 25.4
S = [
    Source('S1', 'FRCE delivers first metal 3D printed parts to fleet', 'US Navy Fleet Readiness Center East (via DVIDS)', '2026-04-27',
           'https://www.dvidshub.net/news/563693/frce-delivers-first-metal-3d-printed-parts-fleet',
           'US-gov public domain', "names the part: V-22 main landing gear repair fitting, 'basically a doorstop for the landing gear door when it comes up', aluminum; no dimensions or photo"),
]
d = {
    'base_l': Dim(70.0, 'est.: palm-size fitting', '+-30 mm', unit='mm', note=''),
    'base_w': Dim(40.0, 'est.', '+-15 mm', unit='mm', note=''),
    'base_t': Dim(5.0, 'est.', '+-2 mm', unit='mm', note=''),
    'stop_h': Dim(30.0, 'est.: stop standing above the base', '+-12 mm', unit='mm', note=''),
    'stop_w': Dim(25.0, 'est.', '+-10 mm', unit='mm', note=''),
    'stop_t': Dim(8.0, 'est.', '+-3 mm', unit='mm', note=''),
    'bolt_hole': Dim(6.5, 'est.: M6 clearance', '+-2 mm', unit='mm', note=''),
    'pad_dia': Dim(18.0, 'est.: rubber or contact pad seat', '+-6 mm', unit='mm', note=''),
}
v = lambda k: d[k].value
base = cq.Workplane("XY").rect(v("base_l"), v("base_w")).extrude(v("base_t")).edges("|Z").fillet(4)
stop = (cq.Workplane("XY").workplane(offset=v("base_t")).center(v("base_l") / 2 - v("stop_t") / 2 - 6, 0)
        .rect(v("stop_t"), v("stop_w")).extrude(v("stop_h")))
rib = (cq.Workplane("XZ").polyline([(v("base_l") / 2 - 6 - v("stop_t"), v("base_t")), (v("base_l") / 2 - 6 - v("stop_t") - 20, v("base_t")),
        (v("base_l") / 2 - 6 - v("stop_t"), v("base_t") + 20)]).close().extrude(v("stop_t") / 2, both=True))
body = base.union(stop).union(rib)
body = body.cut(cq.Workplane("XY").workplane(offset=-1).pushPoints([(-v("base_l") / 2 + 10, -12), (-v("base_l") / 2 + 10, 12),
        (-v("base_l") / 2 + 30, -12), (-v("base_l") / 2 + 30, 12)]).circle(v("bolt_hole") / 2).extrude(v("base_t") + 2))
body = body.cut(cq.Workplane("YZ").workplane(offset=v("base_l") / 2 - 20).center(0, v("base_t") + v("stop_h") * 0.6).circle(v("pad_dia") / 2 - 4).extrude(30))
SHAPE = cq.Workplane("XY").add(body.val())

part = Part(
    slug='frce-v22-mlg-repair-fitting', sources=S, dims=d,
    name='V-22 main landing gear door-stop repair fitting (FRCE)',
    catalog_id='frce-v22-mlg-repair-fitting',
    material='Aluminum powder (alloy not stated); AlSi10Mg stand-in',
    process='LPBF',
    grade='D',
    grade_reason='S1 gives only the function (a door stop for the landing gear door) and the material; no photo or dimension is published, so the shape is a plausible stop bracket.',
    plausible=['the whole shape: base plate with four bolt holes, a stop block with a gusset, and a through hole in the block', 'all dimensions'],
    pins_down=['the part is a fitting for the V-22 main gear door that stops the door as it rises; aluminum'],
    still_guessed=['every dimension and feature'],
    min_wall=5.0,
    min_hole=6.5,
    section_axis='y',
    view=(1, -1, 0.8),
    role='Repair fitting for the V-22 Osprey main landing gear, delivered to the V-22 support team in 2025 (S1); an official calls it a doorstop for the landing gear door.',
    method="Only the part's name, function and material are published (S1). A base plate with four bolt holes carries a stop block and a gusset; sizes are chosen for a hand-held part (about 70 x 40 x 35 mm).",
    section_suggestion='the base plate with the gusset (70 x 40 x 11 mm) at full size on the T3 plate',
    print_note="About 70 x 40 x 35 mm: no axis-aligned orientation fits the 11 mm (T3) or 15 mm (D40) height at full size, so best whole-part scale is 0.43 on D40. Print the **base plate with the gusset cut off at 11 mm** at full size on the T3 plate, or the whole part at the scale FT-1's fit report gives. Treat the shape as a stand-in only (grade D).",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
