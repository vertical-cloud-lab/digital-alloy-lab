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
    'top_ML': Dim(48.0, 'est.: a tibial cone sits inside the proximal tibia under a tray of about 64-80 x 42-52 mm, so a mid size is about 40-60 mm side to side by 30-40 mm front to back at the top; the size M cone is drawn 48 x 36 mm at the top, tapering to 34 x 26 mm at the bottom over 25 mm; no footprint is published', '+-6', unit='mm'),
    'top_AP': Dim(36.0, 'est.: a tibial cone sits inside the proximal tibia under a tray of about 64-80 x 42-52 mm, so a mid size is about 40-60 mm side to side by 30-40 mm front to back at the top; the size M cone is drawn 48 x 36 mm at the top, tapering to 34 x 26 mm at the bottom over 25 mm; no footprint is published', '+-5', unit='mm'),
    'bot_ML': Dim(34.0, 'est.: a tibial cone sits inside the proximal tibia under a tray of about 64-80 x 42-52 mm, so a mid size is about 40-60 mm side to side by 30-40 mm front to back at the top; the size M cone is drawn 48 x 36 mm at the top, tapering to 34 x 26 mm at the bottom over 25 mm; no footprint is published', '+-6', unit='mm'),
    'bot_AP': Dim(26.0, 'est.: a tibial cone sits inside the proximal tibia under a tray of about 64-80 x 42-52 mm, so a mid size is about 40-60 mm side to side by 30-40 mm front to back at the top; the size M cone is drawn 48 x 36 mm at the top, tapering to 34 x 26 mm at the bottom over 25 mm; no footprint is published', '+-5', unit='mm'),
    'height': Dim(25.0, 'S1 stated height 25 mm (20 or 25 mm)', 'exact', unit='mm'),
    'wall': Dim(4.0, 'est.: dense inner wall plus porous outer layer; leaves room inside for the tray keel and cement', '+-1.5', unit='mm'),
}
D = {k: float(v.value) for k, v in d.items()}
# medlib.frustum_shell takes semi-axes, so the full widths are halved here
shape = medlib.frustum_shell(D['top_ML'] / 2, D['top_AP'] / 2, D['bot_ML'] / 2, D['bot_AP'] / 2, D['height'], D['wall'])


part = Part(
    slug=SLUG, name='Medacta 3DMetal tibial cone, size M, 25 mm high (estimated footprint)',
    catalog_id=SLUG, material='Ti-6Al-4V', process='EBM (electron beam melting)', grade='C',
    grade_reason='the height is stated (S1) but no footprint is; a stated height alone gives a partial envelope, so the grade is C',
    sources=S, dims=d,
    plausible=['elliptical frustum footprint about 48 x 36 mm, inside a tibia under the tray', 'wall thickness'],
    pins_down=['height 20 or 25 mm, sizes XS-L (S1)'],
    still_guessed=['footprint', 'dense inner and porous outer split'],
    min_wall=0.5, min_hole=0.5, section_axis='y',
    method='Elliptical frustum shell (medlib.frustum_shell), wide end up.',
    print_note="The whole cone (48 x 36 mm at the top, 25 mm tall) is taller than FT-1's 11-15 mm build height in every orientation, and wider than D40; print it at 0.6x on D40, or the half-ring-11mm piece (half of the cone's bottom 11 mm) at full size on T3.",
    section_suggestion='a 36 x 30 mm window of the wall fits D40 at full size',
    role='Fills a bone defect in revision knee surgery under the tibial tray, with a dense inner layer for cement and a porous outer layer for ingrowth.',
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, shape, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
