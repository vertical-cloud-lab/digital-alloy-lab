"""A350 cargo door surround titanium w-DED parts (Airbus, wire-plasma DED). Reconstruction for issue 430 (grade D). Every number is a Dim with its source; run with the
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
    Source('S1', 'How Airbus is pioneering aircraft manufacturing with titanium 3D printing', 'Airbus', '2026-01-22', 'https://www.airbus.com/en/newsroom/stories/2026-01-how-airbus-is-pioneering-aircraft-manufacturing-with-titanium-3d-printing', "copyrighted, cited only", 'context and stated facts only; no image committed'),
]
d = {
    'chord': Dim(1200, 'est.: plausible, no published value; w-DED parts reach 7 m (S1)', '+-50 %'),
    'radius': Dim(2000, 'est.: plausible, no published value; fuselage-wide arc', '+-30 %'),
    'web_h': Dim(110, 'est.: plausible, no published value', '+-30 %'),
    'web_t': Dim(14, 'est.: plausible, no published value; preform web with machining stock', '+-40 %'),
    'flange_w': Dim(80, 'est.: plausible, no published value', '+-30 %'),
    'flange_t': Dim(16, 'est.: plausible, no published value', '+-40 %'),
    'pads': Dim(4, 'est.: plausible, no published value', '+-30 %'),
    'pad_dia': Dim(60, 'est.: plausible, no published value', '+-30 %'),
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


C, R = v("chord"), v("radius")
half = math.asin(C / 2 / R)
th = half * 2
wh, wt, fw, ft = v("web_h"), v("web_t"), v("flange_w"), v("flange_t")
sect = cq.Workplane("XZ").polyline([(R + z, y) for (z, y) in [(0, 0), (wh, 0), (wh, wt), (ft, wt), (ft, fw), (0, fw)]]).close()
frame = sect.revolve(math.degrees(th), (0, 0, 0), (0, 1, 0)).rotate((0, 0, 0), (0, 0, 1), 0)
# revolve axis is the Y axis of the XZ workplane = global Z; shift so the part is centered
frame = frame.rotate((0, 0, 0), (0, 0, 1), -math.degrees(th) / 2).translate((-R, 0, 0))
assy = frame

part = Part(
    slug="airbus-a350-cargo-door-surround-wded-titanium",
    name='A350 cargo door surround structural titanium frame section (near-net preform, envelope)',
    catalog_id="airbus-a350-cargo-door-surround-wded-titanium",
    material='Ti-6Al-4V',
    process='DED-wire-plasma',
    grade="D",
    grade_reason='Airbus says wire-DED parts up to 7 m long are possible and that parts in the cargo door surround replace forgings (S1); no part is dimensioned. A curved L-section frame of about 1.2 m with machining stock stands in.',
    sources=S,
    dims=d,
    plausible=['frame size and section; the actual cargo-door surround frames are larger and 3D-curved, with machined pockets'],
    pins_down=['Airbus: titanium wire-DED parts in the A350 cargo door surround replace forgings, ultrasonic inspection at Testia Bremen, machined in Airbus factories; w-DED parts up to 7 m long (S1)'],
    still_guessed=['alloy, true part size and section, machining stock'],
    min_wall=14.0,
    min_hole=None,
    section_axis='y',
    section_at=None,
    view=(0.5, -1, 0.7),
    role='Structural titanium frame sections of the A350 cargo door surround, built near-net by wire-plasma DED and machined; unnamed qualified supplier.',
    method="A 1.2 m curved L-section (110 mm web, 80 mm flange, 14 and 16 mm thick preform walls) on a 2 m arc is drawn as the preform of a frame segment. Wire-DED is much coarser than LPBF, so this part is outside FT-1's process scope anyway.",
    section_suggestion="a 100 x 50 mm, 11 mm tall cut of the preform's web and flange corner, at full size on T3",
    print_note='At 1.2 m the frame is far beyond FT-1 (about 0.09 scale on T3 as a whole, where its 14 mm walls are 1.3 mm). w-DED preforms have 3 to 5 mm bead widths, so an LPBF copy is a geometry model only. Print the web-flange corner section at full size on T3.',
)

if __name__ == "__main__":
    finish(part, assy, HERE, tol=0.5, angtol=0.3)
