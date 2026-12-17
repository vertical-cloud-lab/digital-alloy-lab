"""LINK TrabecuLink tibial and femoral cones (EBM Ti6Al4V, FDA 510(k) K200113, K201364).
Reconstruction for issue 579 (grade D). No size is published; a typical tibial cone is drawn with the porous depth and pore size from S3.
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
S = medlib.sources_from_catalog(SLUG, used_for={'S1': 'EBM Ti6Al4V, solid interior, trabecular exterior', 'S2': 'femoral cones', 'S3': 'porosity 70 %, pore 610-820 um, depth 1-2 mm'})
d = {
    'top_ML': Dim(54.0, 'est.: a tibial cone sits inside the proximal tibia under a tray of about 64-80 x 42-52 mm, so a mid size is about 40-60 mm side to side by 30-40 mm front to back at the top; the medium cone is drawn 54 x 40 mm at the top, tapering to 36 x 28 mm at the bottom over 30 mm; no footprint is published', '+-6', unit='mm'),
    'top_AP': Dim(40.0, 'est.: a tibial cone sits inside the proximal tibia under a tray of about 64-80 x 42-52 mm, so a mid size is about 40-60 mm side to side by 30-40 mm front to back at the top; the medium cone is drawn 54 x 40 mm at the top, tapering to 36 x 28 mm at the bottom over 30 mm; no footprint is published', '+-5', unit='mm'),
    'bot_ML': Dim(36.0, 'est.: a tibial cone sits inside the proximal tibia under a tray of about 64-80 x 42-52 mm, so a mid size is about 40-60 mm side to side by 30-40 mm front to back at the top; the medium cone is drawn 54 x 40 mm at the top, tapering to 36 x 28 mm at the bottom over 30 mm; no footprint is published', '+-6', unit='mm'),
    'bot_AP': Dim(28.0, 'est.: a tibial cone sits inside the proximal tibia under a tray of about 64-80 x 42-52 mm, so a mid size is about 40-60 mm side to side by 30-40 mm front to back at the top; the medium cone is drawn 54 x 40 mm at the top, tapering to 36 x 28 mm at the bottom over 30 mm; no footprint is published', '+-5', unit='mm'),
    'height': Dim(30.0, 'est.: a tibial cone sits inside the proximal tibia under a tray of about 64-80 x 42-52 mm, so a mid size is about 40-60 mm side to side by 30-40 mm front to back at the top; the medium cone is drawn 54 x 40 mm at the top, tapering to 36 x 28 mm at the bottom over 30 mm; no footprint is published', '+-6', unit='mm'),
    'wall': Dim(4.0, 'est.: dense inner wall plus the 1-2 mm trabecular layer (S3); leaves room inside for the tray stem and cement', '+-1.5', unit='mm'),
}
D = {k: float(v.value) for k, v in d.items()}
# medlib.frustum_shell takes semi-axes, so the full widths are halved here
shape = medlib.frustum_shell(D['top_ML'] / 2, D['top_AP'] / 2, D['bot_ML'] / 2, D['bot_AP'] / 2, D['height'], D['wall'])

lat = medlib.Lattice('diamond', {'pore_um': (715, 'S3 stated range 610-820 um (midpoint)'), 'porosity_pct': (70, 'S3 stated'), 'porous_layer_mm': (1.0, 'S3 stated (augments 1 mm; a cone flyer lists 2 mm)')},
    'est.: TrabecuLink is a regular open trabecular structure; a diamond lattice stands in (cell not published)', coupon={'shape': 'cylinder', 'dia': 8.0, 'height': 2.0, 'base': 1.0})

part = Part(
    slug=SLUG, name='LINK TrabecuLink tibial cone (estimated envelope)',
    catalog_id=SLUG, material='Ti-6Al-4V', process='EBM (electron beam melting)', grade='D',
    grade_reason='no dimensions are published; the shape is a class estimate (S3 page was seen only as a search summary)',
    sources=S, dims=d,
    plausible=['elliptical frustum about 54 x 40 mm at the top, inside a tibia under the tray', 'femoral cones share the same construction'],
    pins_down=['porosity 70 %, pore 610-820 um, depth 1 mm (S3)'],
    still_guessed=['envelope', 'cell type'],
    min_wall=0.4, min_hole=0.6, section_axis='y',
    method='Elliptical frustum shell (medlib.frustum_shell), wide end up.',
    print_note="The whole cone (54 x 40 mm at the top, 30 mm tall) is taller than FT-1's 11-15 mm build height in every orientation, and wider than D40; print it at 0.5x on D40, or the half-ring-11mm piece (half of the cone's bottom 11 mm) at full size on T3, or the lattice coupon at full size.",
    section_suggestion='a 36 x 30 mm window of the wall fits D40 at full size',
    role='Fills a bone defect in revision knee surgery: bone grows into the trabecular outside while cement holds the tray stem inside.',
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, shape, HERE, lattice=lat, field_meta=medlib.field_meta(SLUG))
