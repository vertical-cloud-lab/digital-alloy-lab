"""Medacta 3DMetal tibial and femoral cones (EBM titanium alloy, FDA 510(k) K170149, K200075).
Reconstruction for issue 579 (grade C). Heights 20 and 25 mm and sizes XS-L are stated (S1); the footprint is a class estimate.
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
S = medlib.sources_from_catalog(SLUG, used_for={'S1': 'EBM, sizes XS-L, heights 20/25 mm', 'S2': 'femoral cones, four sizes'})
d = {
    'a_top': Dim(34.0, 'S1 stated height 25 mm; footprint est.: typical size-M cone', 'height exact, footprint +-6', unit='mm'),
    'b_top': Dim(29.0, 'S1 stated height 25 mm; footprint est.: typical size-M cone', 'height exact, footprint +-6', unit='mm'),
    'a_bot': Dim(20.0, 'S1 stated height 25 mm; footprint est.: typical size-M cone', 'height exact, footprint +-6', unit='mm'),
    'b_bot': Dim(17.0, 'S1 stated height 25 mm; footprint est.: typical size-M cone', 'height exact, footprint +-6', unit='mm'),
    'height': Dim(25.0, 'S1 stated height 25 mm; footprint est.: typical size-M cone', 'height exact, footprint +-6', unit='mm'),
    'wall': Dim(5.0, 'est.: dense wall plus porous layer; typical cone wall', '+-1.5', unit='mm'),
}
D = {k: float(v.value) for k, v in d.items()}
shape = medlib.frustum_shell(D['a_top'], D['b_top'], D['a_bot'], D['b_bot'], D['height'], D['wall'])


part = Part(
    slug=SLUG, name='Medacta 3DMetal tibial cone, size M, 25 mm high (estimated footprint)',
    catalog_id=SLUG, material='Ti-6Al-4V', process='EBM (electron beam melting)', grade='C',
    grade_reason='the height is stated (S1) but no footprint is; a stated height alone gives a partial envelope, so the grade is C',
    sources=S, dims=d,
    plausible=['elliptical frustum footprint', 'wall thickness'],
    pins_down=['height 20 or 25 mm, sizes XS-L (S1)'],
    still_guessed=['footprint', 'dense inner and porous outer split'],
    min_wall=0.5, min_hole=0.5, section_axis='y',
    method='Elliptical frustum shell (medlib.frustum_shell), wide end up.',
    print_note='The cone (68 x 58 mm) exceeds FT-1; print at 50 %.',
    section_suggestion='a 36 x 30 mm window of the wall fits D40 at full size',
    role='Fills a bone defect in revision knee surgery under the tibial tray, with a dense inner layer for cement and a porous outer layer for ingrowth.',
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, shape, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
