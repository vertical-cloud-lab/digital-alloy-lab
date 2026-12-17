"""BioArchitects patient-specific cranial and craniofacial plate (EBM Ti-6Al-4V ELI, FDA 510(k) K151692).
Reconstruction for issue 579 (grade D). The plate is patient specific and only the process and material are published (S1); a typical cranioplasty plate on a skull-radius sphere is drawn.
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
S = medlib.sources_from_catalog(SLUG, used_for={'S1': 'EBM Ti-6Al-4V ELI per ASTM F3001'})
d = {
    'a': Dim(40.0, 'est.: half length of a typical cranial defect plate; patient specific', '+-20', unit='mm'),
    'b': Dim(30.0, 'est.: half width', '+-15', unit='mm'),
    'thick': Dim(2.0, 'est.: typical cranioplasty plate thickness; not published', '+-1', unit='mm'),
    'R': Dim(85.0, 'est.: outer skull radius of curvature, adult head about 85 mm', '+-15', unit='mm'),
    'hole_d': Dim(2.0, 'est.: fixation screw hole', '+-0.3', unit='mm'),
}
D = {k: float(v.value) for k, v in d.items()}
pts = [(D["a"] * math.cos(2 * math.pi * i / 60), D["b"] * math.sin(2 * math.pi * i / 60)) for i in range(60)]
holes = []
for k in range(10):
    t = 2 * math.pi * k / 10
    holes.append(((D["a"] - 4) * math.cos(t), (D["b"] - 4) * math.sin(t)))
shape = medlib.curved_plate(pts, D["thick"], R=D["R"], holes=holes, hole_d=D["hole_d"])


part = Part(
    slug=SLUG, name='BioArchitects-type cranial plate, 80 x 60 x 2 mm, skull curvature (representative)',
    catalog_id=SLUG, material='Ti-6Al-4V ELI', process='EBM (electron beam melting)', grade='D',
    grade_reason='the plate is patient specific and no dimension is published; a typical envelope is drawn',
    sources=S, dims=d,
    plausible=['elliptical outline', 'uniform thickness', 'ten perimeter screw holes'],
    pins_down=['EBM Ti-6Al-4V ELI (S1)'],
    still_guessed=['outline', 'thickness', 'curvature', 'hole positions'],
    min_wall=2.0, min_hole=2.0, section_axis='y',
    method='Elliptical outline wrapped on a skull-radius sphere shell (medlib.curved_plate) with perimeter holes.',
    print_note='80 x 60 mm exceeds T3 (112 x 51) in width; print at 80 % on T3, or a 48 mm wide strip cut from the middle at full size.',
    section_suggestion='a 48 x 60 mm strip across the middle fits T3 at full size',
    role="Closes a hole in the skull after a craniectomy or injury: it is fitted to the patient's CT, and screws hold it to the surrounding skull.",
    view=(1, -1.3, 1.0),
)
medlib.finish_implant(part, shape, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
