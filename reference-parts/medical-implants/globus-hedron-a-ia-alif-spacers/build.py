"""Globus Medical HEDRON A anterior lumbar spacer (3D-printed titanium; IA adds anchor holes).
Material Ti-6Al-4V ELI (ASTM F3001); additive manufacturing (process not named); FDA 510(k) K191391 and later.
Reconstruction for issue 579 (grade B): 24 x 35 mm, 13 mm and 8 deg are the stated size-table values (S1); the window, teeth and inserter are plausible.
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
S = medlib.sources_from_catalog(SLUG, used_for={'S1': 'size table (HEDRON A 24 x 35 mm, 13 mm, 8 deg), porosity, pores', 'S2': '510(k) summary'})
d = {
    'L': Dim(35.0, 'S1 size table (stated lateral width)', 'exact'),
    'W': Dim(24.0, 'S1 size table (stated AP depth)', 'exact'),
    'H': Dim(13.0, 'S1 size table (stated); taken as the anterior height (est.)', 'exact'),
    'lordosis': Dim(8.0, 'S1 size table (stated)', 'exact', unit="deg"),
    'win_l': Dim(20.0, 'est.: central graft window', '+-3'),
    'win_w': Dim(11.0, 'est.', '+-2'),
    'tooth_pitch': Dim(1.6, 'est.: endplate teeth', '+-0.4'),
    'tooth_depth': Dim(0.6, 'est.', '+-0.2'),
}
D = {k: float(v.value) for k, v in d.items()}
h_lo = D["H"] - D["W"] * math.tan(math.radians(D["lordosis"]))
cage = medlib.interbody_cage(
    'd-shape', D["L"], D["W"], h_lo, D["H"], lord_axis='y',
    windows=[(0, 1.0, D["win_l"], D["win_w"], 3.0)],
    side_windows=[],
    tooth_pitch=D["tooth_pitch"], tooth_depth=D["tooth_depth"], inserter_d=5.0, inserter_side="+y")
lat = medlib.Lattice('voronoi', {'pore_um': (300, 'S1 Globus HEDRON page: pores under and over 300 um (design threshold)'), 'porosity_pct': (70, 'S1 Globus HEDRON page: 70 % porosity')}, 'the cell type is not published; a periodic Voronoi foam is used as a stand-in (est.; a diamond cell was too heavy to build)')
part = Part(
    slug=SLUG, name='Globus HEDRON A ALIF spacer, 24 x 35 mm, 13 mm, 8 deg (AM Ti-6Al-4V ELI)',
    catalog_id=SLUG, material='Ti-6Al-4V ELI', process='powder bed fusion (AM; process not named)', grade='B',
    grade_reason='24 x 35 mm, 13 mm and 8 deg are the stated size-table values (S1); the window, teeth and inserter are plausible.',
    sources=S, dims=d,
    plausible=['D-shaped outline', 'single large window', 'teeth', 'inserter hole', 'porous scaffold drawn solid in the envelope'],
    pins_down=['24 x 35 mm, 13 mm, 8 deg (S1)', '70 % porosity, 300 um pores (S1)'],
    still_guessed=['outline shape', 'window', 'whether 13 mm is the anterior or mean height'],
    min_wall=1.0, min_hole=0.4, section_axis='x',
    method='D-shaped outline (flat posterior edge, convex anterior arc) cut by a lordotic wedge across the AP depth; central window and teeth.',
    print_note='Fits FT-1 at full size; print the whole cage and the lattice coupon.',
    section_suggestion='Full part fits FT-1; print whole.',
    role="Placed from the front of the abdomen into the lower lumbar disc space (anterior lumbar interbody fusion); the IA version carries integrated anchors. It carries the spine's compression load while the vertebrae fuse.", view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, cage, HERE, lattice=lat, field_meta=medlib.field_meta(SLUG))
