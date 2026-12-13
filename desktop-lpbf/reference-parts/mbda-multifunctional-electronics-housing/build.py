"""MBDA multifunctional AM electronics housing that flew on a missile system (2025). Grade D: plausible finned housing with a conformal internal cooling channel. Issue 430. Run with the CadQuery env: python build.py"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
import cadquery as cq  # noqa: E402
from refpart import Dim, Part, Source, finish  # noqa: E402

IN = 25.4
S = [
    Source('S1', 'MBDA achieves missile system flight with complex multifunctional AM part', 'Metal AM magazine', '2025-10',
           'https://www.metal-am.com/mbda-achieves-missile-system-flight-with-complex-multifunctional-am-part/',
           'copyrighted, cited only', 'page not retrieved (HTTP 403); reported: housing integrates structure, thermal management and shielding, up to 70 % lower internal temperature rise'),
]
d = {
    'box_l': Dim(120.0, 'est.', '+-50 mm', unit='mm', note=''),
    'box_w': Dim(80.0, 'est.', '+-30 mm', unit='mm', note=''),
    'box_h': Dim(40.0, 'est.', '+-15 mm', unit='mm', note=''),
    'wall': Dim(1.5, 'est.: printed thin wall', 'unknown', unit='mm', note=''),
    'fin_t': Dim(1.0, 'est.', 'unknown', unit='mm', note=''),
    'fin_h': Dim(8.0, 'est.', '+-4 mm', unit='mm', note=''),
    'nfin': Dim(9, 'est.', '+-4', unit='mm', note=''),
    'chan': Dim(4.0, 'est.: coolant or heat-pipe passage', 'unknown', unit='mm', note=''),
}
v = lambda k: d[k].value
L, W, H, T = v("box_l"), v("box_w"), v("box_h"), v("wall")
outer = cq.Workplane("XY").box(L, W, H, centered=(True, True, False)).edges("|Z").fillet(6)
body = outer.cut(cq.Workplane("XY").workplane(offset=T).box(L - 2 * T, W - 2 * T, H, centered=(True, True, False)).edges("|Z").fillet(4.5))
n = int(v("nfin"))
for i in range(n):
    x = -L / 2 + 12 + i * (L - 24) / (n - 1)
    body = body.union(cq.Workplane("XY").box(v("fin_t"), W - 16, v("fin_h"), centered=(True, True, False)).translate((x, 0, 0)).translate((0, 0, -v("fin_h")))) if False else body.union(
        cq.Workplane("XY").box(v("fin_t"), W - 16, v("fin_h"), centered=(True, True, False)).translate((x, 0, -v("fin_h") + 0.5)))
# internal serpentine passage inside the floor-side wall region (plausible), drawn as a tube-shaped void in a thickened floor
body = body.union(cq.Workplane("XY").workplane(offset=T).box(L - 2 * T, W - 2 * T, 7, centered=(True, True, False)).cut(
    cq.Workplane("XY").workplane(offset=T + 1.5).pushPoints([(0, y) for y in (-24, -8, 8, 24)]).rect(L - 30, v("chan")).extrude(v("chan"))))
SHAPE = cq.Workplane("XY").add(body.val())

part = Part(
    slug='mbda-multifunctional-electronics-housing', sources=S, dims=d,
    name='MBDA multifunctional AM electronics housing (stand-in)',
    catalog_id='mbda-multifunctional-electronics-housing',
    material='Not stated; AlSi10Mg stand-in',
    process='Metal AM (not named)',
    grade='D',
    grade_reason='S1 (not retrieved) reports function and a thermal result only; no geometry is public, so the box is a generic finned housing with an internal passage floor.',
    plausible=['120 x 80 x 40 mm open box, 1.5 mm walls, nine external fins, four internal parallel passages in a thickened floor', 'all dimensions'],
    pins_down=['a single printed part merging structure, thermal management and shielding; flew on an MBDA missile system, 2025'],
    still_guessed=['everything geometric'],
    min_wall=1.0,
    min_hole=4.0,
    section_axis='y',
    view=(1, -1, 0.8),
    role='Multifunctional printed housing for missile electronics that combines structure, heat removal and shielding; 2025 flight on an MBDA system (S1, via search summary).',
    method='No geometry is published. A finned open box with 1.5 mm walls and a floor with four parallel internal passages stands in.',
    section_suggestion='a 110 x 45 x 11 mm slab of the floor with the passages and four fins at full size on the T3 plate',
    print_note='The housing is 120 x 80 x 48 mm; best FT-1 whole-part scale is about 0.4 (walls then below 0.6 mm, fins at 0.4 mm). Print the **floor section with passages** (110 x 45 x 11 mm) at full size on T3: it tests 1 mm fins and 4 mm internal passages.',
)
if __name__ == "__main__":
    finish(part, SHAPE, HERE, tol=0.05, angtol=0.2)
