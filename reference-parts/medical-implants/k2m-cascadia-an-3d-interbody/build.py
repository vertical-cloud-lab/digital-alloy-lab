"""K2M Cascadia AN 3D Interbody (additively manufactured titanium alloy).
Material titanium alloy (Ti-6Al-4V); additive manufacturing (process not named); FDA 510(k) K150481 and later.
Reconstruction for issue 579 (grade B): 10 x 28 mm, 10 mm are stated sell-sheet sizes (S4) and 6 deg is the GUDID value (S7); the oval outline, windows and teeth are plausible.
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
S = medlib.sources_from_catalog(SLUG, used_for={'S4': 'sell sheet: footprint, 7-15 mm heights, channels', 'S7': 'GUDID: 6 deg', 'S5': 'about 70 % porosity', 'S1': '510(k) summary'})
d = {
    'L': Dim(28.0, 'S4 sell sheet (stated)', 'exact'),
    'W': Dim(10.0, 'S4 sell sheet (stated)', 'exact'),
    'H': Dim(10.0, 'S4 sell sheet (stated 7-15 mm); taken as the tall end (est.)', 'exact'),
    'lordosis': Dim(6.0, 'S7 GUDID (stated)', 'exact', unit="deg"),
    'win_l': Dim(8.0, 'est.', '+-2'),
    'win_w': Dim(5.0, 'est.', '+-1'),
    'tooth_pitch': Dim(1.5, 'est.: endplate teeth', '+-0.4'),
    'tooth_depth': Dim(0.6, 'est.', '+-0.2'),
}
D = {k: float(v.value) for k, v in d.items()}
h_lo = D["H"] - D["L"] * math.tan(math.radians(D["lordosis"]))
cage = medlib.interbody_cage(
    'ellipse', D["L"], D["W"], h_lo, D["H"], lord_axis='x',
    windows=[(-5.5, 0, D["win_l"], D["win_w"], 1.5), (5.0, 0, D["win_l"] - 1, D["win_w"], 1.5)],
    side_windows=[],
    tooth_pitch=D["tooth_pitch"], tooth_depth=D["tooth_depth"])
lat = medlib.Lattice('cubic', {'pore_um': (400, 'S2 sell sheet: 300-500 um channel width (a channel, not a measured pore)'), 'porosity_pct': (70, 'S5 regional page (about 70 %)')}, 'orthogonal channels crossed by windows; simple cubic cell is the nearest regular cell (est.)')
part = Part(
    slug=SLUG, name='K2M Cascadia AN 3D interbody, 10 x 28 mm, 10 mm, 6 deg (AM titanium alloy)',
    catalog_id=SLUG, material='Ti-6Al-4V', process='powder bed fusion (AM; process not named)', grade='B',
    grade_reason='10 x 28 mm, 10 mm are stated sell-sheet sizes (S4) and 6 deg is the GUDID value (S7); the oval outline, windows and teeth are plausible.',
    sources=S, dims=d,
    plausible=['oval convex outline (the sources say convex/kidney)', 'two windows', 'teeth', 'channels and reverse hourglass not drawn'],
    pins_down=['10 x 28 mm, 10 mm (S4); 6 deg (S7)', '300-500 um channels, about 70 % porosity (S4, S5)'],
    still_guessed=['outline', 'windows', 'which end is taller'],
    min_wall=1.0, min_hole=0.4, section_axis='y',
    method='Oval outline extruded, lordotic wedge, two graft windows, teeth.',
    print_note='Fits FT-1 at full size; print the whole cage and the lattice coupon.',
    section_suggestion='Full part fits FT-1; print whole.',
    role='Small lumbar interbody cage with a convex outline placed from the front or oblique approach to restore disc height and hold graft until fusion.', view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, cage, HERE, lattice=lat, field_meta=medlib.field_meta(SLUG))
