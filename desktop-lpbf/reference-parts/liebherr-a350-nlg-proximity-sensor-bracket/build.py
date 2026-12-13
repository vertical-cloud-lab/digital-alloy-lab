"""A350 nose-landing-gear proximity-sensor bracket (Liebherr, titanium LPBF). Reconstruction for issue 430 (grade D). Every number is a Dim with its source; run with the
CadQuery env: python build.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

EST = "est.: plausible, no published value"
S = [
    Source('S1', 'Liebherr-Aerospace starts serial production of 3D printed components', 'Liebherr', '2019-01-17', 'https://www.aviationpros.com/aircraft-maintenance-technology/aircraft-technology/maintenance-providers/accessory-maintenance/press-release/12440689/liebherr-aerospace-transportation-sas-liebherr-aerospace-starts-serial-production-of-3d-printed-components', "copyrighted, cited only", 'context and stated facts only; no image committed'),
]
d = {
    'base_l': Dim(70, 'est.: plausible, no published value', '+-40 %'),
    'base_w': Dim(34, 'est.: plausible, no published value', '+-40 %'),
    'base_t': Dim(6, 'est.: plausible, no published value', '+-50 %'),
    'arm_h': Dim(48, 'est.: plausible, no published value', '+-40 %'),
    'arm_t': Dim(6, 'est.: plausible, no published value', '+-50 %'),
    'sensor_dia': Dim(12.5, 'est.: plausible, no published value; an M12 proximity sensor needs a 12 to 12.5 mm hole', '+-10 %'),
    'bolt_dia': Dim(6.5, 'est.: plausible, no published value', '+-30 %'),
}
v = lambda k: float(d[k].value)


def strut(p, q, r):
    """Cylinder of radius r between points p and q (mm)."""
    p = cq.Vector(*p); q = cq.Vector(*q)
    return cq.Workplane("XY").add(cq.Solid.makeCylinder(r, (q - p).Length, p, q - p))


def fuse(items):
    out = items[0]
    for i in items[1:]:
        out = out.union(i)
    return out


L, W, T, H = v("base_l"), v("base_w"), v("base_t"), v("arm_h")
base = cq.Workplane("XY").box(L, W, T, centered=(True, True, False)).edges("|Z").fillet(6)
base = base.faces(">Z").workplane().rarray(L - 16, 0, 2, 1).hole(v("bolt_dia"))
arm = cq.Workplane("XY").box(v("arm_t"), W, H, centered=(True, True, False)).translate((-L / 2 + 14, 0, T))
arm = arm.cut(cq.Workplane("YZ").workplane(offset=-L / 2 + 14 - 10).center(0, T + H - 16).circle(v("sensor_dia") / 2).extrude(20))
arm = arm.edges("|X and >Z").fillet(10)
gus = (cq.Workplane("XZ").polyline([(0, 0), (30, 0), (0, 32)]).close().extrude(3, both=True)).translate((-L / 2 + 14 + v("arm_t") / 2, 0, T))
assy = fuse([base, arm, gus]).faces("<Z").workplane().center(10, 0).slot2D(30, 10).cutBlind(-2.5)

part = Part(
    slug="liebherr-a350-nlg-proximity-sensor-bracket",
    name='A350 NLG proximity sensor bracket (topology-optimized bracket envelope)',
    catalog_id="liebherr-a350-nlg-proximity-sensor-bracket",
    material='Ti-6Al-4V',
    process='LPBF',
    grade="D",
    grade_reason='no dimensions or drawings are published (press photos only, S1). Size and shape are typical for a landing-gear sensor bracket.',
    sources=S,
    dims=d,
    plausible=['the L shape, 12.5 mm sensor hole, two bolt holes and a gusset, in sensor-bracket proportions'],
    pins_down=['Liebherr says the bracket is the first Airbus system part qualified for titanium AM, on the A350 nose landing gear; reports give it as stiffer and lighter than the machined original'],
    still_guessed=['all dimensions; the real part is likely a freeform organic shape'],
    min_wall=2.5,
    min_hole=6.5,
    section_axis='y',
    view=(1, -1.2, 0.9),
    role='Holds the proximity sensor that detects gear position on the A350 nose landing gear; first titanium AM system part qualified on an Airbus aircraft.',
    method='Envelope and form are estimates: an L bracket 70 x 34 mm with a 48 mm arm, an M12 sensor bore, two 6.5 mm bolt holes, a gusset and a relieved underside.',
    section_suggestion='the 70 x 34 x 6 mm base plate with its bolt holes and 2.5 mm underside slot, full size on T3',
    print_note='At 70 x 34 x 54 mm the bracket does not fit T3 (11 mm builds) at full size; the whole part goes on D40 at about 0.44 scale (the 12.5 mm sensor bore becomes 5.5 mm, the 6 mm walls 2.6 mm), both fine. Print the base plate (70 x 34 x 6 mm) full size on T3 as the section. Titanium is not an FT-1 alloy yet; use AlSi10Mg or 316L.',
)

if __name__ == "__main__":
    finish(part, assy, HERE, tol=0.1, angtol=0.3)
