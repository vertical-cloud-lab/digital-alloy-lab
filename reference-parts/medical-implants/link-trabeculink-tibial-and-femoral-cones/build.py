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
    'a_top': Dim(36.0, 'est.: typical medium tibial cone; no size published', '+-6', unit='mm'),
    'b_top': Dim(31.0, 'est.: typical medium tibial cone; no size published', '+-6', unit='mm'),
    'a_bot': Dim(21.0, 'est.: typical medium tibial cone; no size published', '+-6', unit='mm'),
    'b_bot': Dim(18.0, 'est.: typical medium tibial cone; no size published', '+-6', unit='mm'),
    'height': Dim(30.0, 'est.: typical medium tibial cone; no size published', '+-6', unit='mm'),
    'wall': Dim(5.0, 'est.: dense wall plus porous layer; typical cone wall', '+-1.5', unit='mm'),
}
D = {k: float(v.value) for k, v in d.items()}
shape = medlib.frustum_shell(D['a_top'], D['b_top'], D['a_bot'], D['b_bot'], D['height'], D['wall'])

lat = medlib.Lattice('diamond', {'pore_um': (715, 'S3 stated range 610-820 um (midpoint)'), 'porosity_pct': (70, 'S3 stated'), 'porous_layer_mm': (1.0, 'S3 stated (augments 1 mm; a cone flyer lists 2 mm)')},
    'est.: TrabecuLink is a regular open trabecular structure; a diamond lattice stands in (cell not published)', coupon={'shape': 'cylinder', 'dia': 8.0, 'height': 2.0, 'base': 1.0})

part = Part(
    slug=SLUG, name='LINK TrabecuLink tibial cone (estimated envelope)',
    catalog_id=SLUG, material='Ti-6Al-4V', process='EBM (electron beam melting)', grade='D',
    grade_reason='no dimensions are published; the shape is a class estimate (S3 page was seen only as a search summary)',
    sources=S, dims=d,
    plausible=['elliptical frustum', 'femoral cones share the same construction'],
    pins_down=['porosity 70 %, pore 610-820 um, depth 1 mm (S3)'],
    still_guessed=['envelope', 'cell type'],
    min_wall=0.4, min_hole=0.6, section_axis='y',
    method='Elliptical frustum shell (medlib.frustum_shell), wide end up.',
    print_note='The cone (72 x 62 mm) exceeds FT-1; print at 50 %.',
    section_suggestion='a 36 x 30 mm window of the wall fits D40 at full size',
    role='Fills a bone defect in revision knee surgery: bone grows into the trabecular outside while cement holds the tray stem inside.',
    view=(1, -1.3, 0.9),
)
medlib.finish_implant(part, shape, HERE, lattice=lat, field_meta=medlib.field_meta(SLUG))
