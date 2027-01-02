"""K2M Cascadia TL 3D Interbody (additively manufactured titanium alloy).
Material titanium alloy (Ti-6Al-4V); additive manufacturing (process not named); FDA 510(k) K150481 and later.
Reconstruction for issue 579 (grade B): the 12 x 32 mm footprint, 11 mm height and 7 deg are the stated sell-sheet sizes (S2); the nose, windows and teeth are plausible.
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
S = medlib.sources_from_catalog(SLUG, used_for={'S2': 'sell sheet: footprint, 7-15 mm heights, lordosis, 300-500 um channels, roughness', 'S5': 'about 70 % porosity', 'S1': '510(k) summary: additively manufactured titanium alloy'})
d = {
    'L': Dim(32.0, 'S2 sell sheet (stated)', 'exact'),
    'W': Dim(12.0, 'S2 sell sheet (stated)', 'exact'),
    'H': Dim(11.0, 'S2 sell sheet (stated 7-15 mm); taken as the tall end (est.)', 'exact'),
    'lordosis': Dim(7.0, 'S2 sell sheet (stated)', 'exact', unit="deg"),
    'nose': Dim(7.0, 'est.: bullet nose', '+-2'),
    'tip_w': Dim(4.0, 'est.', '+-1'),
    'win_l': Dim(9.0, 'est.: graft windows', '+-2'),
    'win_w': Dim(5.0, 'est.', '+-1'),
    'sw_h': Dim(4.0, 'est.: transverse windows', '+-1'),
    'tooth_pitch': Dim(1.5, 'est.: endplate teeth', '+-0.4'),
    'tooth_depth': Dim(0.6, 'est.', '+-0.2'),
}
D = {k: float(v.value) for k, v in d.items()}
h_lo = D["H"] - D["L"] * math.tan(math.radians(D["lordosis"]))
cage = medlib.interbody_cage(
    'bullet', D["L"], D["W"], h_lo, D["H"], lord_axis='x', nose=D["nose"], tip_w=D["tip_w"],
    windows=[(-6.5, 0, D["win_l"], D["win_w"], 1.2), (4.5, 0, D["win_l"] - 1, D["win_w"], 1.2)],
    side_windows=[("y", -6.5, D["sw_h"], 6.0, 1.2), ("y", 4.5, D["sw_h"], 5.0, 1.2)],
    tooth_pitch=D["tooth_pitch"], tooth_depth=D["tooth_depth"], inserter_d=4.0, inserter_side="-x")
lat = medlib.Lattice('cubic', {'pore_um': (400, 'S2 sell sheet: 300-500 um channel width (a channel, not a measured pore)'), 'porosity_pct': (70, 'S5 regional page (about 70 %; test report not read)')}, 'Lamellar 3D Titanium Technology is orthogonal channels crossed by windows; a simple cubic lattice is the nearest regular cell (est.)')
part = Part(
    slug=SLUG, name='K2M Cascadia TL 3D interbody, 12 x 32 mm, 11 mm, 7 deg (AM titanium alloy)',
    catalog_id=SLUG, material='Ti-6Al-4V', process='powder bed fusion (AM; process not named)', grade='B',
    grade_reason='the 12 x 32 mm footprint, 11 mm height and 7 deg are the stated sell-sheet sizes (S2); the nose, windows and teeth are plausible.',
    sources=S, dims=d,
    plausible=['bullet nose', 'window sizes and positions', 'teeth', 'inserter hole', 'hourglass section and channels are not drawn'],
    pins_down=['12 x 32 mm, 11 mm, 7 deg (S2)', '300-500 um channels, about 70 % porosity (S2, S5)'],
    still_guessed=['window layout', 'nose shape', 'tooth form'],
    min_wall=1.0, min_hole=0.4, section_axis='y',
    method='Bullet outline extruded and cut by the lordotic wedge; two vertical graft windows, matching side windows, teeth and an inserter hole.',
    print_note='Fits FT-1 at full size; print the whole cage and the lattice coupon.',
    section_suggestion='Full part fits FT-1; print whole.',
    role='Placed from behind and the side (transforaminal lumbar interbody fusion) to hold disc height and bone graft until the vertebrae fuse; used with pedicle screws.', view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, cage, HERE, lattice=lat, field_meta=medlib.field_meta(SLUG))
