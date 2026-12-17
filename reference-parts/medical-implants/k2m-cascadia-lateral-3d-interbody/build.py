"""K2M Cascadia Lateral 3D Interbody (additively manufactured titanium alloy).
Material titanium alloy (Ti-6Al-4V); additive manufacturing (process not named); FDA 510(k) K150481 and later.
Reconstruction for issue 579 (grade B): 22 x 55 mm, 15 mm and 8 deg are stated GUDID values (S7); windows, corner radius and teeth are plausible.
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
S = medlib.sources_from_catalog(SLUG, used_for={'S7': 'GUDID: 22 x 55 mm, 15 mm, 8 deg', 'S3': 'sell sheet', 'S5': 'about 70 % porosity', 'S2': 'channel width'})
d = {
    'L': Dim(55.0, 'S7 GUDID (stated)', 'exact'),
    'W': Dim(22.0, 'S7 GUDID (stated)', 'exact'),
    'H': Dim(15.0, 'S7 GUDID (stated); taken as the tall edge (est.)', 'exact'),
    'lordosis': Dim(8.0, 'S3, S7 (stated)', 'exact', unit="deg"),
    'corner_r': Dim(5.0, 'est.', '+-2'),
    'win_l': Dim(20.0, 'est.', '+-4'),
    'win_w': Dim(12.0, 'est.', '+-2'),
    'tooth_pitch': Dim(1.6, 'est.: endplate teeth', '+-0.4'),
    'tooth_depth': Dim(0.6, 'est.', '+-0.2'),
}
D = {k: float(v.value) for k, v in d.items()}
h_lo = D["H"] - D["W"] * math.tan(math.radians(D["lordosis"]))
cage = medlib.interbody_cage(
    'rounded-rect', D["L"], D["W"], h_lo, D["H"], lord_axis='y', r=D["corner_r"],
    windows=[(-12.5, 0, D["win_l"], D["win_w"], 3.0), (12.5, 0, D["win_l"], D["win_w"], 3.0)],
    side_windows=[],
    tooth_pitch=D["tooth_pitch"], tooth_depth=D["tooth_depth"])
lat = medlib.Lattice('cubic', {'pore_um': (400, 'S2 sell sheet: 300-500 um channel width (a channel, not a measured pore)'), 'porosity_pct': (70, 'S5 regional page (about 70 %)')}, 'orthogonal channels crossed by windows; simple cubic cell is the nearest regular cell (est.)')
part = Part(
    slug=SLUG, name='K2M Cascadia Lateral 3D interbody, 22 x 55 mm, 15 mm, 8 deg (AM titanium alloy)',
    catalog_id=SLUG, material='Ti-6Al-4V', process='powder bed fusion (AM; process not named)', grade='B',
    grade_reason='22 x 55 mm, 15 mm and 8 deg are stated GUDID values (S7); windows, corner radius and teeth are plausible.',
    sources=S, dims=d,
    plausible=['corner radius', 'two windows with a central bridge', 'teeth', 'hourglass and channels not drawn'],
    pins_down=['22 x 55 mm, 15 mm, 8 deg (S7)', 'channels and porosity (S2, S5)'],
    still_guessed=['window layout', 'corner radius'],
    min_wall=1.0, min_hole=0.4, section_axis='x',
    method='Rounded rectangle, lordotic wedge across the width, two graft windows, teeth.',
    print_note='Does not fit FT-1 whole at full size: laid flat (55 x 22 mm) it is 15 mm tall, over T3\'s 11 mm, and its 57 mm diagonal is too wide for D40. Print the half-length piece (print/half-length.stl, about 28 x 22 x 15 mm, full size), or the whole cage at 0.7x on T3.',
    section_suggestion='Half-length section (22 x 27 mm) at full size on T3.',
    role="Long cage placed from the patient's side (lateral lumbar interbody fusion) so it rests on the strong outer rim of the vertebrae and spans the disc space.", view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, cage, HERE, lattice=lat, field_meta=medlib.field_meta(SLUG))
