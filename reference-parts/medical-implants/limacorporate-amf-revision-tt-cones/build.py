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
    'top_ML': Dim(52.0, 'est.: a tibial cone sits inside the proximal tibia under a tray of about 64-80 x 42-52 mm, so a mid size is about 40-60 mm side to side by 30-40 mm front to back at the top; the medium cone is drawn 52 x 38 mm at the top, tapering to 36 x 27 mm at the bottom over 30 mm; no footprint is published', '+-6', unit='mm'),
    'top_AP': Dim(38.0, 'est.: a tibial cone sits inside the proximal tibia under a tray of about 64-80 x 42-52 mm, so a mid size is about 40-60 mm side to side by 30-40 mm front to back at the top; the medium cone is drawn 52 x 38 mm at the top, tapering to 36 x 27 mm at the bottom over 30 mm; no footprint is published', '+-5', unit='mm'),
    'bot_ML': Dim(36.0, 'est.: a tibial cone sits inside the proximal tibia under a tray of about 64-80 x 42-52 mm, so a mid size is about 40-60 mm side to side by 30-40 mm front to back at the top; the medium cone is drawn 52 x 38 mm at the top, tapering to 36 x 27 mm at the bottom over 30 mm; no footprint is published', '+-6', unit='mm'),
    'bot_AP': Dim(27.0, 'est.: a tibial cone sits inside the proximal tibia under a tray of about 64-80 x 42-52 mm, so a mid size is about 40-60 mm side to side by 30-40 mm front to back at the top; the medium cone is drawn 52 x 38 mm at the top, tapering to 36 x 27 mm at the bottom over 30 mm; no footprint is published', '+-5', unit='mm'),
    'height': Dim(30.0, 'est.: a tibial cone sits inside the proximal tibia under a tray of about 64-80 x 42-52 mm, so a mid size is about 40-60 mm side to side by 30-40 mm front to back at the top; the medium cone is drawn 52 x 38 mm at the top, tapering to 36 x 27 mm at the bottom over 30 mm; no footprint is published', '+-6', unit='mm'),
    'wall': Dim(4.0, 'est.: dense inner wall plus porous outer layer; leaves room inside for the stem and cement', '+-1.5', unit='mm'),
}
D = {k: float(v.value) for k, v in d.items()}
# medlib.frustum_shell takes semi-axes, so the full widths are halved here
shape = medlib.frustum_shell(D['top_ML'] / 2, D['top_AP'] / 2, D['bot_ML'] / 2, D['bot_AP'] / 2, D['height'], D['wall'])


part = Part(
    slug=SLUG, name='Lima AMF Revision TT cone (estimated envelope)',
    catalog_id=SLUG, material='Ti-6Al-4V', process='EBM (Trabecular Titanium)', grade='D',
    grade_reason='no dimensions are published; only the one-piece cannulated cone form is stated (S1)',
    sources=S, dims=d,
    plausible=['elliptical frustum about 52 x 38 mm at the top with a through bore, inside a tibia under the tray'],
    pins_down=['one-piece cone, cannulated through (S1)'],
    still_guessed=['every dimension', 'the porous layer'],
    min_wall=0.5, min_hole=0.5, section_axis='y',
    method='Elliptical frustum shell (medlib.frustum_shell), wide end up.',
    print_note="The whole cone (52 x 38 mm at the top, 30 mm tall) is taller than FT-1's 11-15 mm build height in every orientation, and wider than D40; print it at 0.5x on D40, or the half-ring-11mm piece (half of the cone's bottom 11 mm) at full size on T3.",
    section_suggestion='a 36 x 30 mm window of the wall fits D40 at full size',
    role='Fills a bone defect in revision knee surgery: bone grows into its porous surface and the revision stem passes through the bore.',
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, shape, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
