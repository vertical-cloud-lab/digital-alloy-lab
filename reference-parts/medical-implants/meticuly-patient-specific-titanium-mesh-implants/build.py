"""Meticuly patient-specific titanium mesh implants (FaciMesh/OrbiMesh, LPBF Ti-6Al-4V ELI, FDA 510(k) K232889, K210099, K252958).
Reconstruction for issue 579 (grade B). Thickness 0.4-0.9 mm, length up to 120 mm and screws 1.5-2.3 mm are stated (S2); 50 x 40 x 0.6 mm and the hole grid are chosen inside them.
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
S = medlib.sources_from_catalog(SLUG, used_for={'S1': 'LPBF titanium mesh, screw sizes', 'S2': 'dimension table: thickness 0.4-0.9 mm, length up to 120 mm, screws 1.5-2.3 mm', 'S3': 'cranial mesh, LPBF'})
d = {
    'length': Dim(50.0, 'S2 stated max 120 mm; representative value est.', 'range', unit='mm'),
    'width': Dim(40.0, 'est.: representative, inside the 112 x 51 mm build-plate-limited range', '+-10', unit='mm'),
    'thick': Dim(0.6, 'S2 stated range 0.4-0.9 mm', 'range', unit='mm'),
    'corner': Dim(8.0, 'est.: rounded corner radius', '+-3', unit='mm'),
    'R': Dim(90.0, 'est.: sphere radius for the curved face; facial/cranial curvature is patient specific', '+-40', unit='mm'),
    'mesh_pitch': Dim(5.0, 'est.: perforation grid pitch', '+-1.5', unit='mm'),
    'mesh_hole': Dim(2.0, 'S2 stated screw hole range 1.5-2.3 mm (used for the perforation diameter, est.)', '+-0.3', unit='mm'),
}
D = {k: float(v.value) for k, v in d.items()}
import numpy as _np
corner = D["corner"]
hl, hw = D["length"] / 2, D["width"] / 2
pts = []
for cx, cy, a0 in [(hl - corner, hw - corner, 0), (-hl + corner, hw - corner, 90), (-hl + corner, -hw + corner, 180), (hl - corner, -hw + corner, 270)]:
    for i in range(9):
        a = math.radians(a0 + 90 * i / 8)
        pts.append((cx + corner * math.cos(a), cy + corner * math.sin(a)))
holes = []
m = D["mesh_pitch"]
nx, ny = int(hl // m), int(hw // m)
for i in range(-nx, nx + 1):
    for j in range(-ny, ny + 1):
        x, y = i * m, j * m
        if abs(x) < hl - 4 and abs(y) < hw - 4:
            holes.append((x, y))
shape = medlib.curved_plate(pts, D["thick"], R=D["R"], holes=holes, hole_d=D["mesh_hole"])


part = Part(
    slug=SLUG, name='Meticuly FaciMesh-type titanium mesh, 50 x 40 x 0.6 mm, curved (representative)',
    catalog_id=SLUG, material='Ti-6Al-4V ELI', process='LPBF', grade='B',
    grade_reason='thickness, length and screw sizes are stated in the dimension table (S2); the outline, curvature and hole grid are patient specific and chosen here',
    sources=S, dims=d,
    plausible=['rounded rectangle outline', 'single-curvature sphere', 'uniform perforation grid in place of the real strut pattern'],
    pins_down=['thickness 0.4-0.9 mm, length up to 120 mm, screws 1.5-2.3 mm (S2)'],
    still_guessed=['real outline and curvature (patient specific)', 'mesh pattern and screw-hole positions'],
    min_wall=0.6, min_hole=2.0, section_axis='y',
    method='Rounded-rectangle outline wrapped on a sphere shell (medlib.curved_plate) with a perforation grid.',
    print_note='Fits FT-1 at full size, convex side up; supports under the curved edge help (0.6 mm sheet).',
    section_suggestion='the whole mesh fits FT-1',
    role="Covers a defect in the face or skull: it is fitted to the patient's CT, screwed to the surrounding bone, and the perforations let tissue grow through and fluid drain.",
    view=(1, -1.3, 1.0),
)
medlib.finish_implant(part, shape, HERE, lattice=None, field_meta=medlib.field_meta(SLUG))
