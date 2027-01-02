"""3D MAC Titanium Cranial Plate (TCP) System, TCP Implant (patient-specific EBM Ti6Al4V cranial plate, FDA 510(k)
K253116, US Army). Reconstruction for issue 579 (grade D). The implant is individually sized for each patient and the
summary gives no dimension (S1); a typical cranioplasty plate on a skull-radius sphere is drawn.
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
S = medlib.sources_from_catalog(SLUG, used_for={'S1': 'EBM Ti6Al4V (ASTM F2924), individually sized, non-alterable, screw fixation'})
d = {
    'a': Dim(50.0, 'est.: half length of a typical cranioplasty plate; S1 gives no size (individually sized)', '+-25', unit='mm'),
    'b': Dim(40.0, 'est.: half width', '+-20', unit='mm'),
    'thick': Dim(2.0, 'est.: typical solid cranioplasty plate thickness; not published', '+-1', unit='mm'),
    'R': Dim(85.0, 'est.: outer skull radius of curvature, adult head about 85 mm', '+-15', unit='mm'),
    'hole_d': Dim(1.8, 'est.: hole for a commercially available cranial screw (S1 names no system)', '+-0.3', unit='mm'),
    'n_holes': Dim(12, 'est.: perimeter fixation holes', '+-4', unit='count'),
    'edge': Dim(5.0, 'est.: hole inset from the plate edge', '+-2', unit='mm'),
}
D = {k: float(v.value) for k, v in d.items()}
pts = [(D["a"] * math.cos(2 * math.pi * i / 72), D["b"] * math.sin(2 * math.pi * i / 72)) for i in range(72)]
nh = int(D["n_holes"])
holes = [((D["a"] - D["edge"]) * math.cos(2 * math.pi * k / nh), (D["b"] - D["edge"]) * math.sin(2 * math.pi * k / nh)) for k in range(nh)]
shape = medlib.curved_plate(pts, D["thick"], R=D["R"], holes=holes, hole_d=D["hole_d"])


part = Part(
    slug=SLUG, name='3D MAC TCP-type cranial plate, 100 x 80 x 2 mm, skull curvature (representative)',
    catalog_id=SLUG, material='Ti-6Al-4V (ASTM F2924)', process='EBM (electron beam melting)', grade='D',
    grade_reason='the implant is individually sized and no dimension is published (S1); a typical cranioplasty envelope is drawn',
    sources=S, dims=d,
    plausible=['elliptical outline', 'uniform thickness on a skull-radius sphere', 'perimeter screw holes'],
    pins_down=['EBM Ti6Al4V per ASTM F2924, non-load bearing, non-alterable, screw fixation (S1)'],
    still_guessed=['outline and size', 'thickness', 'curvature', 'hole count and positions'],
    min_wall=2.0, min_hole=1.8, section_axis='y',
    method='Elliptical outline wrapped on a skull-radius sphere shell (medlib.curved_plate) with perimeter screw holes.',
    print_note='{fit} Print the full-size end-rim-11mm piece in `print/` on T3: one end of the curved plate, 30 x 47 mm and 10.8 mm tall, with three screw holes and the 2 mm wall.',
    section_suggestion='the end-rim-11mm piece (one end of the plate, 30 x 47 x 10.8 mm) fits T3 at full size',
    role="Closes a hole in the skull after a craniectomy or injury: it is designed on the patient's CT, checked on a printed skull model, and screwed to the surrounding skull.",
    view=(1, -1.3, 1.0),
)
medlib.finish_implant(part, shape, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
