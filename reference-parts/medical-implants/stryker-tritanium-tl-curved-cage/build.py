"""Stryker Tritanium TL curved posterior lumbar cage (additively manufactured Ti-6Al-4V).
Material Ti-6Al-4V; Tritanium In-Growth Technology (laser additive); FDA 510(k) K173476.
Reconstruction for issue 579 (grade B): the 10 x 31 mm footprint, 10 mm height and 6 deg are stated table values
(S1). The lordosis runs across the width, with the convex (anterior) side taller, because the curved cage sits
across the front of the disc. The sell sheet (S1) shows lateral windows through the curved walls and a threaded
inserter attachment at the trailing end; both are drawn, with estimated sizes. The arc radius, windows and teeth
are plausible.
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
S = medlib.sources_from_catalog(SLUG, used_for={
    'S1': 'size table (31 x 10 mm, 8-14 mm, 6 deg), porosity and pore table; images show the lateral windows and '
          'the inserter attachment',
    'S2': '510(k) summary'})
d = {
    'L': Dim(31.0, 'S1 table (stated chord length)', '+-0.5'),
    'W': Dim(10.0, 'S1 table (stated)', '+-0.5'),
    'H': Dim(10.0, 'S1 table (stated 8-14 mm at 6 deg); taken as the anterior (convex-side, tallest) height (est.)',
             'exact'),
    'lordosis': Dim(6.0, 'S1 table (stated)', 'exact', unit="deg"),
    'radius_k': Dim(0.75, 'est.: arc radius as a fraction of the chord', '+-0.2'),
    'win_l': Dim(8.0, 'est.: graft windows either side of a central column', '+-2'),
    'win_w': Dim(3.2, 'est.', '+-0.8'),
    'side_win_l': Dim(6.0, 'est.: lateral windows through the curved walls (shown in S1; size not stated)', '+-2'),
    'side_win_h': Dim(4.0, 'est.: lateral window height, leaving solid bands under the teeth', '+-1'),
    'inserter_d': Dim(4.0, 'est.: threaded inserter hole at the trailing end (S1 shows the attachment; thread not '
                           'modeled)', '+-0.5'),
    'inserter_depth': Dim(5.0, 'est.: hole depth from the end of the cage', '+-1.5'),
    'tooth_pitch': Dim(1.6, 'est.: endplate teeth', '+-0.4'),
    'tooth_depth': Dim(0.6, 'est.', '+-0.2'),
}
D = {k: float(v.value) for k, v in d.items()}
R = D["L"] * D["radius_k"]
_bb = medlib.banana_solid(D["L"], D["W"], 4.0, radius=R).val().BoundingBox()
_yc = (_bb.ymin + _bb.ymax) / 2
depth = _bb.ylen  # the banana's full extent across (front to back), over which the lordosis runs
h_front = D["H"] - depth * math.tan(math.radians(D["lordosis"]))  # concave (posterior) side


def mid_y(x):  # arc midline after the library centers the bounding box
    return -R + math.sqrt(R * R - x * x) - _yc


cage = medlib.interbody_cage(
    'banana', D["L"], D["W"], h_front, D["H"], lord_axis='y', teeth_axis='x', radius=R,
    windows=[(-5.5, mid_y(-5.5), D["win_l"], D["win_w"], 1.2), (5.5, mid_y(5.5), D["win_l"], D["win_w"], 1.2)],
    side_windows=[("y", -5.5, D["side_win_h"], D["side_win_l"], 1.2), ("y", 5.5, D["side_win_h"], D["side_win_l"], 1.2)],
    tooth_pitch=D["tooth_pitch"], tooth_depth=D["tooth_depth"])
# threaded inserter hole at the trailing (-x) end, along the arc's tangent there (plain CadQuery: the library's
# inserter hole sits at y = 0, which misses the end cap of a banana)
half = math.asin((D["L"] / 2 - D["W"] / 2) / R)
a1 = math.pi / 2 + half
cx, cy = R * math.cos(a1), R * math.sin(a1) - R - _yc  # end-cap center in the cage's coordinates
tx, ty = -math.sin(a1), math.cos(a1)  # outward tangent at that end
start = cq.Vector(cx + tx * (D["W"] / 2 + 1.0), cy + ty * (D["W"] / 2 + 1.0), 0.0)
hole = cq.Solid.makeCylinder(D["inserter_d"] / 2, D["inserter_depth"] + 1.0, start, cq.Vector(-tx, -ty, 0.0))
cage = cage.cut(cq.Workplane("XY").add(hole))
lat = medlib.Lattice('voronoi', {'pore_um': (450, 'S1 sell sheet: 400-500 um (midpoint)'), 'porosity_pct': (60, 'S1 sell sheet: 55-65 % (midpoint)')}, 'Tritanium is a randomized (stochastic) structure; a periodic Voronoi foam stands in for it')
part = Part(
    slug=SLUG, name='Stryker Tritanium TL curved cage, 10 x 31 mm, 10 mm, 6 deg (AM Ti-6Al-4V)',
    catalog_id=SLUG, material='Ti-6Al-4V', process="LPBF (Stryker's laser rapid manufacturing)", grade='B',
    grade_reason='the 10 x 31 mm footprint, 10 mm height and 6 deg are stated table values (S1); the arc radius, '
                 'window sizes and teeth are plausible.',
    sources=S, dims=d,
    plausible=['arc radius', 'two graft windows with a central column', 'lateral window and inserter hole sizes',
               'teeth', 'porous body drawn solid in the envelope'],
    pins_down=['31 x 10 mm, 10 mm, 6 deg (S1)', 'pore and porosity (S1)',
               'lateral windows and a threaded inserter attachment at the trailing end (S1 images)'],
    still_guessed=['arc radius', 'window sizes', 'which side the stated height is measured on', 'inserter thread'],
    min_wall=1.0, min_hole=0.4, section_axis='x',
    method='Banana (arc band) outline extruded and cut by a wedge sloping across the width (convex side taller); '
           'two graft windows along the arc midline, lateral windows through both curved walls, teeth stepping '
           'along the length, and a threaded inserter hole along the arc tangent at the trailing end.',
    print_note='{fit} Print the whole cage lying flat, and the lattice coupon.',
    section_suggestion='Full part fits FT-1; print whole.',
    role='Curved cage placed obliquely across the disc space from behind (transforaminal lumbar interbody fusion); holds disc height and graft while the vertebrae fuse, with pedicle screws and rods.', view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, cage, HERE, lattice=lat, field_meta=medlib.field_meta(SLUG))
