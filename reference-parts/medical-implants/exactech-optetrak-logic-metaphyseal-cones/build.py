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
    'top_ML': Dim(46.0, 'est.: a tibial cone sits inside the proximal tibia under a tray of about 64-80 x 42-52 mm, so a mid size is about 40-60 mm side to side by 30-40 mm front to back at the top; the medium cone is drawn 46 x 35 mm at the top, tapering to 32 x 25 mm at the bottom over 30 mm; no footprint is published', '+-6', unit='mm'),
    'top_AP': Dim(35.0, 'est.: a tibial cone sits inside the proximal tibia under a tray of about 64-80 x 42-52 mm, so a mid size is about 40-60 mm side to side by 30-40 mm front to back at the top; the medium cone is drawn 46 x 35 mm at the top, tapering to 32 x 25 mm at the bottom over 30 mm; no footprint is published', '+-5', unit='mm'),
    'bot_ML': Dim(32.0, 'est.: a tibial cone sits inside the proximal tibia under a tray of about 64-80 x 42-52 mm, so a mid size is about 40-60 mm side to side by 30-40 mm front to back at the top; the medium cone is drawn 46 x 35 mm at the top, tapering to 32 x 25 mm at the bottom over 30 mm; no footprint is published', '+-6', unit='mm'),
    'bot_AP': Dim(25.0, 'est.: a tibial cone sits inside the proximal tibia under a tray of about 64-80 x 42-52 mm, so a mid size is about 40-60 mm side to side by 30-40 mm front to back at the top; the medium cone is drawn 46 x 35 mm at the top, tapering to 32 x 25 mm at the bottom over 30 mm; no footprint is published', '+-5', unit='mm'),
    'height': Dim(30.0, 'est.: a tibial cone sits inside the proximal tibia under a tray of about 64-80 x 42-52 mm, so a mid size is about 40-60 mm side to side by 30-40 mm front to back at the top; the medium cone is drawn 46 x 35 mm at the top, tapering to 32 x 25 mm at the bottom over 30 mm; no footprint is published', '+-6', unit='mm'),
    'wall': Dim(4.0, 'est.: dense inner wall plus porous outer layer; leaves room inside for the tray keel and cement', '+-1.5', unit='mm'),
}
D = {k: float(v.value) for k, v in d.items()}
# medlib.frustum_shell takes semi-axes, so the full widths are halved here
shape = medlib.frustum_shell(D['top_ML'] / 2, D['top_AP'] / 2, D['bot_ML'] / 2, D['bot_AP'] / 2, D['height'], D['wall'])


part = Part(
    slug=SLUG, name='Exactech Optetrak Logic metaphyseal cone (estimated envelope)',
    catalog_id=SLUG, material='Ti-6Al-4V', process='EBM (electron beam melting; S2)', grade='D',
    grade_reason='no dimensions are published',
    sources=S, dims=d,
    plausible=['elliptical frustum about 46 x 35 mm at the top, inside a tibia under the tray'],
    pins_down=['EBM titanium with a porous outer surface (S1, S2)'],
    still_guessed=['every dimension'],
    min_wall=0.5, min_hole=0.5, section_axis='y',
    method='Elliptical frustum shell (medlib.frustum_shell), wide end up.',
    print_note="The whole cone (46 x 35 mm at the top, 30 mm tall) is taller than FT-1's 11-15 mm build height in every orientation, and wider than D40; print it at 0.5x on D40, or the half-ring-11mm piece (half of the cone's bottom 11 mm) at full size on T3.",
    section_suggestion='a 36 x 30 mm window of the wall fits D40 at full size',
    role='Fills a bone defect in revision knee surgery under the tibial or femoral component and gives bone a porous surface to grow into.',
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, shape, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
