"""FRCE C-130 Hercules blanking plate, aluminum LPBF. Grade D: a plausible rim-stiffened plate with bolt holes. Issue 430. Run with the CadQuery env: python build.py"""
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
           'US-gov public domain', 'names the part (blanking plate for the C-130 Hercules), aluminum; no dimensions or photo'),
]
d = {
    'plate_l': Dim(110.0, 'est.: access-opening cover', '+-50 mm', unit='mm', note=''),
    'plate_w': Dim(70.0, 'est.', '+-30 mm', unit='mm', note=''),
    'plate_t': Dim(2.5, 'est.', '+-1 mm', unit='mm', note=''),
    'rim_w': Dim(8.0, 'est.: bolt flange width', '+-3 mm', unit='mm', note=''),
    'rim_h': Dim(6.0, 'est.: stiffening rim height', '+-3 mm', unit='mm', note=''),
    'bolt': Dim(4.5, 'est.: #8 clearance', '+-1 mm', unit='mm', note=''),
    'nbolt': Dim(10, 'est.', '+-4', unit='mm', note=''),
}
v = lambda k: d[k].value
L, W, T = v("plate_l"), v("plate_w"), v("plate_t")
plate = cq.Workplane("XY").rect(L, W).extrude(T).edges("|Z").fillet(10)
rim = cq.Workplane("XY").workplane(offset=T).rect(L - 2 * v("rim_w"), W - 2 * v("rim_w")).rect(L - 2 * v("rim_w") - 3, W - 2 * v("rim_w") - 3).extrude(v("rim_h"))
body = plate.union(rim)
pts = []
n = int(v("nbolt"))
for i in range(4):
    pts.append((-L / 2 + v("rim_w") / 2 + 1, -W / 2 + v("rim_w") / 2 + 1 + i * (W - v("rim_w") - 2) / 3))
    pts.append((L / 2 - v("rim_w") / 2 - 1, -W / 2 + v("rim_w") / 2 + 1 + i * (W - v("rim_w") - 2) / 3))
for x in (-L / 6, L / 6):
    pts.append((x, -W / 2 + v("rim_w") / 2 + 1)); pts.append((x, W / 2 - v("rim_w") / 2 - 1))
body = body.cut(cq.Workplane("XY").workplane(offset=-1).pushPoints(pts).circle(v("bolt") / 2).extrude(T + 2))
SHAPE = cq.Workplane("XY").add(body.val())

part = Part(
    slug='frce-c130-blanking-plate', sources=S, dims=d,
    name='C-130 Hercules blanking plate (FRCE)',
    catalog_id='frce-c130-blanking-plate',
    material='Aluminum powder (alloy not stated); AlSi10Mg stand-in',
    process='LPBF',
    grade='D',
    grade_reason='S1 names the part and material only; the shape is a plausible blanking (cover) plate.',
    plausible=['110 x 70 mm outline, 2.5 mm plate, stiffening rim, 12 bolt holes', 'all dimensions'],
    pins_down=['aluminum blanking plate for the C-130, delivered 2025'],
    still_guessed=['everything geometric'],
    min_wall=2.5,
    min_hole=4.5,
    section_axis='y',
    view=(1, -1, 0.9),
    role='Blanking plate that closes an opening on the C-130 Hercules; delivered to the C-130 support team in 2025 (S1).',
    method='No photo or dimension is published (S1). A 110 x 70 mm rounded-rectangle plate with a 6 mm rim and 12 clearance holes stands in.',
    section_suggestion="the whole plate at full size (110 x 70 mm) is too wide for T3's 51 mm; print the 100 x 45 mm half",
    print_note="110 x 70 x 8.5 mm: the 70 mm width exceeds the T3 plate's 51 mm, so rotate to a 0.7 scale whole part, or print a **100 x 45 mm half-plate** at full size on T3 (8.5 mm tall fits 11 mm). Thin 2.5 mm plate may curl; add supports under the rim.",
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
