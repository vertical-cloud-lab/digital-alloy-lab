"""Stryker Tritanium C anterior cervical cage (additively manufactured Ti-6Al-4V).
Material Ti-6Al-4V; Stryker laser rapid manufacturing (Tritanium In-Growth Technology); FDA 510(k) K171496 and later.
Reconstruction for issue 579 (grade B): footprint, height and lordosis of the representative size are the stated sell-sheet values (S1); the window, teeth and inserter are plausible.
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
S = medlib.sources_from_catalog(SLUG, used_for={'S1': 'size table: 14 x 17 mm footprint, 5-9 mm heights, 6 deg; porosity and pore size', 'S2': '510(k) summary'})
d = {
    'L': Dim(17.0, 'S1 sell sheet (stated width)', '+-0.5'),
    'W': Dim(14.0, 'S1 sell sheet (stated AP length)', '+-0.5'),
    'H': Dim(6.0, 'S1 sell sheet (stated 5-9 mm); taken as the anterior height (est.)', 'exact'),
    'lordosis': Dim(6.0, 'S1 sell sheet (stated)', 'exact', unit="deg"),
    'corner_r': Dim(3.0, 'est.', '+-1'),
    'win_l': Dim(8.0, 'est.: central graft window', '+-2'),
    'win_w': Dim(6.0, 'est.', '+-1.5'),
    'inserter_d': Dim(3.0, 'est.: inserter hole at the anterior face', '+-0.5'),
    'inserter_depth': Dim(4.0, 'est.: through the anterior wall into the graft window', '+-1'),
    'tooth_pitch': Dim(1.0, 'est.: endplate teeth', '+-0.4'),
    'tooth_depth': Dim(0.6, 'est.', '+-0.2'),
}
D = {k: float(v.value) for k, v in d.items()}
h_lo = D["H"] - D["W"] * math.tan(math.radians(D["lordosis"]))
cage = medlib.interbody_cage(
    'rounded-rect', D["L"], D["W"], h_lo, D["H"], lord_axis='y', r=D["corner_r"],
    windows=[(0, 0.5, D["win_l"], D["win_w"], 1.5)],
    side_windows=[],
    tooth_pitch=D["tooth_pitch"], tooth_depth=D["tooth_depth"], inserter_d=0.0)
# inserter hole in the anterior (+y) face, cut here with plain CadQuery: the library's +y/-y inserter cutter
# lands outside the part, so it cut nothing
cage = cage.cut(cq.Workplane("XZ").circle(D["inserter_d"] / 2).extrude(D["inserter_depth"] + 1.0)
                .translate((0, D["W"] / 2 + 1.0, 0)))
lat = medlib.Lattice('voronoi', {'pore_um': (450, 'S1 sell sheet: 400-500 um (midpoint)'), 'porosity_pct': (60, 'S1 sell sheet: 55-65 % (midpoint)')}, 'Tritanium is a randomized (stochastic) structure; a periodic Voronoi foam stands in for it')
part = Part(
    slug=SLUG, name='Stryker Tritanium C cervical cage, 14 x 17 mm, 6 mm, 6 deg (AM Ti-6Al-4V)',
    catalog_id=SLUG, material='Ti-6Al-4V', process="LPBF (Stryker's laser rapid manufacturing)", grade='B',
    grade_reason='footprint, height and lordosis of the representative size are the stated sell-sheet values (S1); the window, teeth and inserter are plausible.',
    sources=S, dims=d,
    plausible=['corner radius', 'graft window size', 'teeth', 'inserter hole', 'porous body drawn solid in the envelope (see the lattice)'],
    pins_down=['14 x 17 mm footprint, 6 mm height, 6 deg (S1)', 'pore 400-500 um, porosity 55-65 % (S1)'],
    still_guessed=['window size', 'whether 6 mm is the anterior or the mean height', 'wall thickness'],
    min_wall=1.0, min_hole=0.4, section_axis='x',
    method='Rounded rectangle extruded, cut by the lordotic wedge across the AP depth; central window, teeth and the anterior inserter hole cut from it.',
    print_note='{fit} Print the whole cage lying flat, and the lattice coupon.',
    section_suggestion='Full part fits FT-1; print whole.',
    role='Placed from the front in the disc space of the neck (anterior cervical discectomy and fusion), it restores disc height and holds bone graft while two vertebrae fuse; usually with a plate or integrated screws.', view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, cage, HERE, lattice=lat, field_meta=medlib.field_meta(SLUG))
