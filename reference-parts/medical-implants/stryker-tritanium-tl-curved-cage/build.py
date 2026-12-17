"""Stryker Tritanium TL curved posterior lumbar cage (additively manufactured Ti-6Al-4V).
Material Ti-6Al-4V; Tritanium In-Growth Technology (laser additive); FDA 510(k) K173476.
Reconstruction for issue 579 (grade B): the 10 x 31 mm footprint, 10 mm height and 6 deg are stated table values (S1); the arc radius, windows and teeth are plausible.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py .)
"""
import math
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "_lib"))
from refpart import Dim, Part  # noqa: E402
import medlib  # noqa: E402

SLUG = HERE.name
S = medlib.sources_from_catalog(SLUG, used_for={'S1': 'size table (31 x 10 mm, 8-14 mm, 6 deg), porosity and pore table', 'S2': '510(k) summary'})
d = {
    'L': Dim(31.0, 'S1 table (stated chord length)', '+-0.5'),
    'W': Dim(10.0, 'S1 table (stated)', '+-0.5'),
    'H': Dim(10.0, 'S1 table (stated 8-14 mm at 6 deg); taken as the leading height (est.)', 'exact'),
    'lordosis': Dim(6.0, 'S1 table (stated)', 'exact', unit="deg"),
    'radius_k': Dim(0.75, 'est.: arc radius as a fraction of the chord', '+-0.2'),
    'win_l': Dim(8.0, 'est.: graft windows either side of a central column', '+-2'),
    'win_w': Dim(3.2, 'est.', '+-0.8'),
    'tooth_pitch': Dim(1.6, 'est.: endplate teeth', '+-0.4'),
    'tooth_depth': Dim(0.6, 'est.', '+-0.2'),
}
D = {k: float(v.value) for k, v in d.items()}
h_lo = D["H"] - D["L"] * math.tan(math.radians(D["lordosis"]))
_bb = medlib.banana_solid(D["L"], D["W"], 4.0, radius=D["L"] * D["radius_k"]).val().BoundingBox()
_yc = (_bb.ymin + _bb.ymax) / 2
def mid_y(x):  # arc midline after the library centers the bounding box
    R = D["L"] * D["radius_k"]
    return -R + math.sqrt(R * R - x * x) - _yc
cage = medlib.interbody_cage(
    'banana', D["L"], D["W"], h_lo, D["H"], lord_axis='x', radius=D["L"] * D["radius_k"],
    windows=[(-5.5, mid_y(-5.5), D["win_l"], D["win_w"], 1.2), (5.5, mid_y(5.5), D["win_l"], D["win_w"], 1.2)],
    side_windows=[],
    tooth_pitch=D["tooth_pitch"], tooth_depth=D["tooth_depth"])
lat = medlib.Lattice('voronoi', {'pore_um': (450, 'S1 sell sheet: 400-500 um (midpoint)'), 'porosity_pct': (60, 'S1 sell sheet: 55-65 % (midpoint)')}, 'Tritanium is a randomized (stochastic) structure; a periodic Voronoi foam stands in for it')
part = Part(
    slug=SLUG, name='Stryker Tritanium TL curved cage, 10 x 31 mm, 10 mm, 6 deg (AM Ti-6Al-4V)',
    catalog_id=SLUG, material='Ti-6Al-4V', process="LPBF (Stryker's laser rapid manufacturing)", grade='B',
    grade_reason='the 10 x 31 mm footprint, 10 mm height and 6 deg are stated table values (S1); the arc radius, windows and teeth are plausible.',
    sources=S, dims=d,
    plausible=['arc radius', 'two windows with a central column', 'teeth', 'porous body drawn solid in the envelope; no inserter hole (it sits on the curved heel)'],
    pins_down=['31 x 10 mm, 10 mm, 6 deg (S1)', 'pore and porosity (S1)'],
    still_guessed=['arc radius', 'window sizes', 'which end is taller'],
    min_wall=1.0, min_hole=0.4, section_axis='y',
    method='Banana (arc band) outline extruded and cut by the lordotic wedge; two graft windows along the arc midline and teeth.',
    print_note='Fits FT-1 at full size; print the whole cage and the lattice coupon.',
    section_suggestion='Full part fits FT-1; print whole.',
    role='Curved cage placed obliquely across the disc space from behind (transforaminal lumbar interbody fusion); holds disc height and graft while the vertebrae fuse, with pedicle screws and rods.', view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, cage, HERE, lattice=lat, field_meta=medlib.field_meta(SLUG))
