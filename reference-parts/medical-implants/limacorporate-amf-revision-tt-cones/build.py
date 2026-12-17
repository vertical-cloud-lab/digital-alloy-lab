"""Lima Corporate AMF Revision TT cones (Trabecular Titanium, FDA 510(k) K200653, K234011).
Reconstruction for issue 579 (grade D). One-piece cones, cannulated through (S1); no size or lattice numbers published; a typical tibial cone is drawn.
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
S = medlib.sources_from_catalog(SLUG, used_for={'S1': 'one-piece conically shaped cones, cannulated through', 'S2': 'Trabecular Titanium is EBM'})
d = {
    'a_top': Dim(35.0, 'est.: typical medium tibial cone; no size published', '+-6', unit='mm'),
    'b_top': Dim(30.0, 'est.: typical medium tibial cone; no size published', '+-6', unit='mm'),
    'a_bot': Dim(20.0, 'est.: typical medium tibial cone; no size published', '+-6', unit='mm'),
    'b_bot': Dim(17.0, 'est.: typical medium tibial cone; no size published', '+-6', unit='mm'),
    'height': Dim(30.0, 'est.: typical medium tibial cone; no size published', '+-6', unit='mm'),
    'wall': Dim(5.0, 'est.: dense wall plus porous layer; typical cone wall', '+-1.5', unit='mm'),
}
D = {k: float(v.value) for k, v in d.items()}
shape = medlib.frustum_shell(D['a_top'], D['b_top'], D['a_bot'], D['b_bot'], D['height'], D['wall'])


part = Part(
    slug=SLUG, name='Lima AMF Revision TT cone (estimated envelope)',
    catalog_id=SLUG, material='Ti-6Al-4V', process='EBM (Trabecular Titanium)', grade='D',
    grade_reason='no dimensions are published; only the one-piece cannulated cone form is stated (S1)',
    sources=S, dims=d,
    plausible=['elliptical frustum with a through bore'],
    pins_down=['one-piece cone, cannulated through (S1)'],
    still_guessed=['every dimension', 'the porous layer'],
    min_wall=0.5, min_hole=0.5, section_axis='y',
    method='Elliptical frustum shell (medlib.frustum_shell), wide end up.',
    print_note='The cone (70 x 60 mm) exceeds FT-1; print at 50 %.',
    section_suggestion='a 36 x 30 mm window of the wall fits D40 at full size',
    role='Fills a bone defect in revision knee surgery: bone grows into its porous surface and the revision stem passes through the bore.',
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, shape, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
