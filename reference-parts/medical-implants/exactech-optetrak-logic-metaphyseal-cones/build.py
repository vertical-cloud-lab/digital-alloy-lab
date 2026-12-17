"""Exactech Optetrak Logic metaphyseal cones (EBM titanium, FDA 510(k) K153595).
Reconstruction for issue 579 (grade D). Nothing about size or porosity is published; a typical cone is drawn.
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
S = medlib.sources_from_catalog(SLUG, used_for={'S1': 'predicates and reference device', 'S2': 'same EBM material as the Link cones'})
d = {
    'a_top': Dim(35.0, 'est.: typical medium cone; no size published', '+-6', unit='mm'),
    'b_top': Dim(30.0, 'est.: typical medium cone; no size published', '+-6', unit='mm'),
    'a_bot': Dim(20.0, 'est.: typical medium cone; no size published', '+-6', unit='mm'),
    'b_bot': Dim(17.0, 'est.: typical medium cone; no size published', '+-6', unit='mm'),
    'height': Dim(30.0, 'est.: typical medium cone; no size published', '+-6', unit='mm'),
    'wall': Dim(5.0, 'est.: dense wall plus porous layer; typical cone wall', '+-1.5', unit='mm'),
}
D = {k: float(v.value) for k, v in d.items()}
shape = medlib.frustum_shell(D['a_top'], D['b_top'], D['a_bot'], D['b_bot'], D['height'], D['wall'])


part = Part(
    slug=SLUG, name='Exactech Optetrak Logic metaphyseal cone (estimated envelope)',
    catalog_id=SLUG, material='Ti-6Al-4V', process='EBM (electron beam melting; S2)', grade='D',
    grade_reason='no dimensions are published',
    sources=S, dims=d,
    plausible=['elliptical frustum'],
    pins_down=['EBM titanium with a porous outer surface (S1, S2)'],
    still_guessed=['every dimension'],
    min_wall=0.5, min_hole=0.5, section_axis='y',
    method='Elliptical frustum shell (medlib.frustum_shell), wide end up.',
    print_note='The cone (70 x 60 mm) exceeds FT-1; print at 50 %.',
    section_suggestion='a 36 x 30 mm window of the wall fits D40 at full size',
    role='Fills a bone defect in revision knee surgery under the tibial or femoral component and gives bone a porous surface to grow into.',
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, shape, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
