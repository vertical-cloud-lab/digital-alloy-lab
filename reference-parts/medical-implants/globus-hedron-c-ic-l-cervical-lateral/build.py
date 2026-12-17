"""Globus Medical HEDRON C cervical spacer (3D-printed titanium; IC and L are the integrated-plate and lateral versions).
Material Ti-6Al-4V ELI (ASTM F3001); additive manufacturing (process not named); FDA 510(k) K191391.
Reconstruction for issue 579 (grade B): 14 x 16 mm, 7 mm and 7 deg are the stated size-table values (S1); which side is the AP depth is an assumption.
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
S = medlib.sources_from_catalog(SLUG, used_for={'S1': 'size table (HEDRON C 14 x 16 mm, 5-12 mm, 7 deg), porosity, pores', 'S3': 'cervical 510(k) summary'})
d = {
    'L': Dim(16.0, 'S1 size table (stated length)', 'exact'),
    'W': Dim(14.0, 'S1 size table (stated width); taken as the AP depth (est.)', 'exact'),
    'H': Dim(7.0, 'S1 size table (stated 5-12 mm); taken as the anterior height (est.)', 'exact'),
    'lordosis': Dim(7.0, 'S1 size table (stated)', 'exact', unit="deg"),
    'corner_r': Dim(3.0, 'est.', '+-1'),
    'win_l': Dim(8.0, 'est.', '+-2'),
    'win_w': Dim(6.0, 'est.', '+-1.5'),
    'tooth_pitch': Dim(1.0, 'est.: endplate teeth', '+-0.4'),
    'tooth_depth': Dim(0.6, 'est.', '+-0.2'),
}
D = {k: float(v.value) for k, v in d.items()}
h_lo = D["H"] - D["W"] * math.tan(math.radians(D["lordosis"]))
cage = medlib.interbody_cage(
    'rounded-rect', D["L"], D["W"], h_lo, D["H"], lord_axis='y', r=D["corner_r"],
    windows=[(0, 0, D["win_l"], D["win_w"], 1.5)],
    side_windows=[],
    tooth_pitch=D["tooth_pitch"], tooth_depth=D["tooth_depth"])
lat = medlib.Lattice('voronoi', {'pore_um': (300, 'S1 Globus HEDRON page: pores under and over 300 um (design threshold)'), 'porosity_pct': (70, 'S1 Globus HEDRON page: 70 % porosity')}, 'the cell type is not published; a periodic Voronoi foam is used as a stand-in (est.; a diamond cell was too heavy to build)')
part = Part(
    slug=SLUG, name='Globus HEDRON C cervical spacer, 14 x 16 mm, 7 mm, 7 deg (AM Ti-6Al-4V ELI)',
    catalog_id=SLUG, material='Ti-6Al-4V ELI', process='powder bed fusion (AM; process not named)', grade='B',
    grade_reason='14 x 16 mm, 7 mm and 7 deg are the stated size-table values (S1); which side is the AP depth is an assumption.',
    sources=S, dims=d,
    plausible=['rounded-rectangle outline', 'central window', 'teeth', 'porous scaffold drawn solid in the envelope'],
    pins_down=['14 x 16 mm, 7 mm, 7 deg (S1)', '70 % porosity, 300 um pores (S1)'],
    still_guessed=['which side is AP', 'window size'],
    min_wall=1.0, min_hole=0.4, section_axis='x',
    method='Rounded rectangle, lordotic wedge, central window, teeth.',
    print_note='Fits FT-1 at full size; print the whole cage and the lattice coupon.',
    section_suggestion='Full part fits FT-1; print whole.',
    role='Small spacer placed from the front of the neck between two cervical vertebrae to restore disc height and hold graft until fusion; IC adds an integrated plate and L is the lateral lumbar version.', view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, cage, HERE, lattice=lat, field_meta=medlib.field_meta(SLUG))
