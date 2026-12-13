"""QinetiQ AW109 air-data boom hinge from recycled titanium, LPBF. Grade D: a plausible hinge bracket. Issue 430. Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

IN = 25.4
S = [
    Source('S1', 'UK pioneers 3D printing of aircraft parts using recycled titanium', 'QinetiQ', '2026-02',
           'https://www.qinetiq.com/en/news/uk-pioneers-3d-printing-of-aircraft-parts-using-recycled-titanium',
           'copyrighted, cited only', 'photos only, no dimensions; titanium recovered from decommissioned aircraft, 98 % recycled'),
]
d = {
    'base_l': Dim(60.0, 'est.: small hinge bracket', '+-20 mm', unit='mm', note=''),
    'base_w': Dim(30.0, 'est.', '+-10 mm', unit='mm', note=''),
    'base_t': Dim(4.0, 'est.', '+-1.5 mm', unit='mm', note=''),
    'knuckle_od': Dim(16.0, 'est.', '+-4 mm', unit='mm', note=''),
    'pin_dia': Dim(5.0, 'est.', '+-1.5 mm', unit='mm', note=''),
    'knuckle_w': Dim(9.0, 'est.: each of 3 knuckles', '+-3 mm', unit='mm', note=''),
    'bolt': Dim(4.5, 'est.', '+-1 mm', unit='mm', note=''),
}
v = lambda k: d[k].value
L, W, T = v("base_l"), v("base_w"), v("base_t")
base = cq.Workplane("XY").box(L, W, T, centered=(True, True, False)).edges("|Z").fillet(4)
R = v("knuckle_od") / 2
kw = v("knuckle_w")
yk = [-kw, 0, kw]  # three knuckles along Y, the middle one is the moving leaf's
body = base
for i, y in enumerate(yk):
    k = cq.Workplane("XZ").workplane(offset=-(y + kw / 2)).center(-L / 2 + 8, T + R - 2).circle(R).extrude(kw)
    web = cq.Workplane("XY").box(2 * R, kw, T + R - 2, centered=(True, False, False)).translate((-L / 2 + 8, y - kw / 2, 0))
    if i != 1:
        body = body.union(k).union(web)
leaf = cq.Workplane("XY").box(L * 0.6, kw, T, centered=(False, False, False)).translate((-L / 2 + 8, -kw / 2, T + R * 1.2 - T / 2))
mid = cq.Workplane("XZ").workplane(offset=-kw / 2).center(-L / 2 + 8, T + R - 2).circle(R).extrude(kw)
body = body.union(mid.union(leaf)) if False else body
pin = cq.Workplane("XZ").workplane(offset=-(1.5 * kw + 1)).center(-L / 2 + 8, T + R - 2).circle(v("pin_dia") / 2).extrude(3 * kw + 2)
body = body.cut(pin)
body = body.cut(cq.Workplane("XY").workplane(offset=-1).pushPoints([(L / 2 - 10, -9), (L / 2 - 10, 9), (L / 2 - 26, -9), (L / 2 - 26, 9)]).circle(v("bolt") / 2).extrude(T + 2))
SHAPE = cq.Workplane("XY").add(body.val())

part = Part(
    slug='qinetiq-a109-air-data-boom-hinge', sources=S, dims=d,
    name='QinetiQ AW109 air-data boom hinge (recycled titanium)',
    catalog_id='qinetiq-a109-air-data-boom-hinge',
    material='Titanium recovered from decommissioned aircraft (98 % recycled); Ti-6Al-4V assumed',
    process='LPBF',
    grade='D',
    grade_reason='S1 has photos but no dimensions or drawing, and sources disagree on hinge versus bracket; the shape is a plausible three-knuckle hinge base.',
    plausible=['base plate with four bolt holes and two outer knuckles with a pin bore (the middle leaf is not drawn)', 'all dimensions'],
    pins_down=['titanium, hinge part of an air-data boom on an AW109 helicopter'],
    still_guessed=['everything geometric; hinge versus bracket'],
    min_wall=2.0,
    min_hole=4.5,
    section_axis='y',
    view=(1, -1, 0.8),
    role='Hinge part on the air-data boom of a Leonardo AW109 helicopter, printed from titanium recovered from scrapped aircraft; announced by QinetiQ in 2026 (S1).',
    method='Nothing geometric is published (S1 photos are copyrighted and not reproduced). A hand-size (60 x 30 mm) base with two outer knuckles and a 5 mm pin bore stands in.',
    section_suggestion='the whole hinge base at full size (60 x 30 mm base) on the T3 plate, knuckles trimmed to 11 mm tall',
    print_note='Roughly 60 x 30 x 18 mm: flat on the T3 plate the knuckles stand 14 mm above the base, above the 11 mm build height, so the best FT-1 whole-part scale is 0.61; or print the base plate with the first knuckle at full size on its side. Titanium is not an FT-1 alloy; use 316L for geometry.',
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.04, angtol=0.2)
