"""Globus Medical HEDRON P posterior lumbar spacer (3D-printed titanium; T is the curved TLIF version).
Material Ti-6Al-4V ELI (ASTM F3001); additive manufacturing from titanium powder (process not named); FDA 510(k) K191391 and later.
Reconstruction for issue 579 (grade B): 10 x 26 mm, 11 mm and 8 deg are the stated size-table values (S1); nose, window and teeth are plausible.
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
S = medlib.sources_from_catalog(SLUG, used_for={'S1': 'size table (HEDRON P 10 x 26 mm, 7-17 mm, 8 deg), 70 % porosity, 300 um pores', 'S2': '510(k) summary'})
d = {
    'L': Dim(26.0, 'S1 size table (stated)', 'exact'),
    'W': Dim(10.0, 'S1 size table (stated)', 'exact'),
    'H': Dim(11.0, 'S1 size table (stated 7-17 mm); taken as the tall end (est.)', 'exact'),
    'lordosis': Dim(8.0, 'S1 size table (stated)', 'exact', unit="deg"),
    'nose': Dim(6.0, 'est.', '+-2'),
    'tip_w': Dim(3.5, 'est.', '+-1'),
    'win_l': Dim(12.0, 'est.: central graft window', '+-3'),
    'win_w': Dim(4.5, 'est.', '+-1'),
    'tooth_pitch': Dim(1.5, 'est.: endplate teeth', '+-0.4'),
    'tooth_depth': Dim(0.6, 'est.', '+-0.2'),
}
D = {k: float(v.value) for k, v in d.items()}
h_lo = D["H"] - D["L"] * math.tan(math.radians(D["lordosis"]))
cage = medlib.interbody_cage(
    'bullet', D["L"], D["W"], h_lo, D["H"], lord_axis='x', nose=D["nose"], tip_w=D["tip_w"],
    windows=[(-1.5, 0, D["win_l"], D["win_w"], 1.2)],
    side_windows=[("y", -1.5, 4.0, 8.0, 1.2)],
    tooth_pitch=D["tooth_pitch"], tooth_depth=D["tooth_depth"], inserter_d=3.5, inserter_side="-x")
lat = medlib.Lattice('voronoi', {'pore_um': (300, 'S1 Globus HEDRON page: pores under and over 300 um (design threshold)'), 'porosity_pct': (70, 'S1 Globus HEDRON page: 70 % porosity')}, 'the cell type is not published; a periodic Voronoi foam is used as a stand-in (est.; a diamond cell was too heavy to build)')
part = Part(
    slug=SLUG, name='Globus HEDRON P lumbar spacer, 10 x 26 mm, 11 mm, 8 deg (AM Ti-6Al-4V ELI)',
    catalog_id=SLUG, material='Ti-6Al-4V ELI', process='powder bed fusion (AM; process not named)', grade='B',
    grade_reason='10 x 26 mm, 11 mm and 8 deg are the stated size-table values (S1); nose, window and teeth are plausible.',
    sources=S, dims=d,
    plausible=['bullet nose', 'window', 'teeth', 'inserter hole', 'porous scaffold drawn solid in the envelope'],
    pins_down=['10 x 26 mm, 11 mm, 8 deg (S1)', '70 % porosity, 300 um pores (S1)'],
    still_guessed=['window layout', 'cell type'],
    min_wall=1.0, min_hole=0.4, section_axis='y',
    method='Bullet outline extruded, lordotic wedge, central window, side windows and teeth.',
    print_note='Fits FT-1 at full size; print the whole cage and the lattice coupon.',
    section_suggestion='Full part fits FT-1; print whole.',
    role='Straight posterior interbody spacer placed from behind, usually in pairs, to restore disc height and hold graft while the lumbar vertebrae fuse; the curved T version is placed obliquely.', view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, cage, HERE, lattice=lat, field_meta=medlib.field_meta(SLUG))
