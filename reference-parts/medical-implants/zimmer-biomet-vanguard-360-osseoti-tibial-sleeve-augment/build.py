"""Zimmer Biomet Vanguard 360 OsseoTi tibial sleeve augments (AM Ti, FDA 510(k) K140883).
Reconstruction for issue 579 (grade D). Full and half sleeves with a Morse taper exist (S1); no size is published; a tapered tubular sleeve is drawn.
Run with the CadQuery env: python build.py (or python ../_lib/runbuild.py <slug>)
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
S = medlib.sources_from_catalog(SLUG, used_for={'S1': 'additive OsseoTi sleeves, Morse taper mount, half and full sleeves', 'S2': 'pore 475 um, porosity 70 %'})
d = {
    'a_top': Dim(19.0, 'est.: typical tibial sleeve (about 38 x 32 mm top, 32 mm tall); no size published', '+-6', unit='mm'),
    'b_top': Dim(16.0, 'est.: typical tibial sleeve (about 38 x 32 mm top, 32 mm tall); no size published', '+-6', unit='mm'),
    'a_bot': Dim(14.0, 'est.: typical tibial sleeve (about 38 x 32 mm top, 32 mm tall); no size published', '+-6', unit='mm'),
    'b_bot': Dim(12.0, 'est.: typical tibial sleeve (about 38 x 32 mm top, 32 mm tall); no size published', '+-6', unit='mm'),
    'height': Dim(32.0, 'est.: typical tibial sleeve (about 38 x 32 mm top, 32 mm tall); no size published', '+-6', unit='mm'),
    'wall': Dim(4.0, 'est.: dense wall plus porous layer; typical cone wall', '+-1.5', unit='mm'),
}
D = {k: float(v.value) for k, v in d.items()}
shape = medlib.frustum_shell(D['a_top'], D['b_top'], D['a_bot'], D['b_bot'], D['height'], D['wall'])

lat = medlib.Lattice('voronoi', {'pore_um': (475, 'S2 stated (average pore)'), 'porosity_pct': (70, 'S2 stated')},
    'OsseoTi is stochastic (S2); a Voronoi foam stands in')

part = Part(
    slug=SLUG, name='Zimmer Biomet Vanguard 360 OsseoTi tibial sleeve (estimated envelope)',
    catalog_id=SLUG, material='Ti-6Al-4V', process='additive manufacturing (OsseoTi)', grade='D',
    grade_reason='no dimensions are published; the shape is a class estimate',
    sources=S, dims=d,
    plausible=['a gently tapered elliptical tube', 'no flutes or half-sleeve cut'],
    pins_down=['porous structure pore 475 um, porosity 70 % (S2)'],
    still_guessed=['every envelope dimension', 'the Morse taper bore profile'],
    min_wall=0.4, min_hole=0.4, section_axis='y',
    method='Elliptical frustum shell (medlib.frustum_shell), wide end up.',
    print_note='{fit} Print the ring-slice-11mm piece (the sleeve\'s bottom 11 mm ring at full size, with the porous outer wall and the stem bore) on T3 or D40, and the lattice coupon at full size.',
    section_suggestion='an 11 mm ring sliced from the bottom of the sleeve fits T3 and D40 at full size',
    role="A sleeve fills the metaphysis in revision knee surgery: the tibial tray's stem sits in its taper and bone grows into its porous outside.",
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, shape, HERE, lattice=lat, field_meta=medlib.field_meta(SLUG))
